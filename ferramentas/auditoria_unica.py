#!/usr/bin/env python3
"""auditoria_unica.py - P148 do EET: um comando que roda TODAS as conferências do jogo e diz, pedido a pedido, o que passou, o que falhou e o que NÃO foi testado.

Uso: python3 auditoria_unica.py [--jogo JOGO] [--md ARQUIVO] [--so NOME,NOME]      (~1 min; padrão: a versão final)
Só chama os scripts de ferramentas/ do EET. Nunca abre o jogo, nunca escreve no jogo nem no placar ~/.cache/eet-final: guarda a saída de cada conferência em
~/.cache/uvtel-eet/auditoria/. A lista das leituras e das provas antigas sai do próprio provar_final.sh, então prova nova posta lá entra aqui sozinha.
Prova em jogo só vale com a impressão digital igual à deste jogo (regra do provar_final.sh); resultado de outra cópia aparece, mas conta como falta.
Saída 0 = tudo passou e nada ficou sem teste; 1 = há falha, prova que falta ou parte sem programa; 2 = uso errado.
"""
import argparse
import datetime
import os
import re
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(os.environ.get("EET_RAIZ") or Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)")
SAIDA = Path(os.environ.get("EET_AUDITORIA") or Path.home() / ".cache/uvtel-eet/auditoria")
FINAL = Path.home() / "Jogos/EET-iwd/eet"
LIMITE_S, JUNTOS = 300, 6

# nome: argumentos ({jogo} = a pasta do jogo). Saída 0 = passou.
NOVAS = {
    "feiticos": "auditar_feiticos.py {jogo}",
    "progressao-tabelas": "auditar_progressao.py {jogo}",
    "itens-texto": "auditar_itens_texto.py {jogo}",
    "corpos-racas": "corpos_racas.py {jogo}",
    # corpos_armas.py fica de fora: e o P120 (boneco proprio para cada arma), que o Rafael passou para a versao 2
    "aparencias": "gerar_aparencias.py conferir {jogo}",
    "tintas": "gerar_tintas.py conferir {jogo}",
    "racas-livro": "gerar_racas.py conferir {jogo}",
    "catalogo": "catalogo.py {jogo} --conferir",
}
COMPARACOES = {"matriz": "matriz_mods.py {jogo}", "versao-dele": "comparar_versao_dele.py {jogo}", "so-acrescimo": "so_acrescimo.py {jogo} --antes {antes}"}
# Provas em jogo dos P138 a P146: estao no provar_final.sh.
PROVAS_NOVAS = ["surtos", "formas", "progressao", "duplas", "corpos", "racas-jogo"]

# Cada pedido: as conferências que o provam; `falta` = parte do critério de pronto sem programa (segura a saída); `nao_da` = não há como testar, com o motivo.
PEDIDOS = {
    "P107": ("catálogo único de criaturas, itens, magias e animações", ["catalogo"], [], []),
    "P138": ("feitiços", ["feiticos", "magias", "magia_iwd", "itens-texto"], ["lançar em jogo, com o save conferido, as magias de risco: invocar, parar o tempo, sequência e contingência"], []),
    "P139": ("classes e kits", ["progressao-tabelas", "progressao", "classes", "hla"], ["usar cada poder em jogo"], []),
    "P140": ("classe dupla e multiclasse", ["duplas", "unidas", "tela", "cancelar", "semkit", "pericias"], [], []),
    "P141": ("progressão nível a nível", ["progressao-tabelas", "progressao"], [], []),
    "P142": ("personagens depois das mudanças", ["fichas", "campos", "recrutas", "wiki", "lote", "dispensados", "recrutaveis-nivel"], [], []),
    "P143": ("corpos femininos", ["corpos-racas", "corpos", "aparencias"], [], []),
    "P144": ("lobisomem macho e fêmea", ["corpos", "formas"], [], ["figura da fêmea no inventário: fixa no motor (nota do EET, 24/12)"]),
    "P145": ("transformações", ["formas"], ["gravar, carregar e morrer durante cada forma"], []),
    "P146": ("magia desvairada", ["surtos"], [], []),
    "P147": ("itens em todas as animações", ["aparencias"], ["cruzar item, corpo, movimento e direção: não existe programa"], []),
}


def texto_final():
    return (RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8")


def leituras():
    """{nome: argumentos} do bloco `leitura)` do provar_final.sh"""
    bloco = re.search(r"^leitura\)\n(.*?);;", texto_final(), re.S | re.M)
    out = {}
    for x in re.split(r"\s&\s|\n|\s&$|; ", bloco[1] if bloco else ""):
        if m := re.fullmatch(r"\s*r ([\w-]+) python3 \$F/(.+?)\s*&?\s*", x):
            out[m[1]] = m[2].replace('"$JOGO"', "{jogo}")
    return out


def provas():
    m = re.search(r'TODAS="([^"]+)"', texto_final())
    return list(dict.fromkeys((m[1].split() if m else []) + PROVAS_NOVAS))


def foto_de_antes(jogo):
    """a foto da história original; um clone não a tem ao lado, então vale a da versão final. A de antes do PPE é a base de que a
    montagem do zero partiu: os números de texto dela valem nas duas; a de antes do EET_end só vale na final velha"""
    for p in (jogo.parent, FINAL.parent):
        for passo in ("ppe", "eet-end"):
            if xs := sorted((p / "_fotos").glob(f"eet-ANTES-{passo}-*")):
                return str(xs[-1])
    return "falta-a-foto"


def conferir(nome, args, jogo, pasta):
    """(nome, 'passou'|'FALHOU'|'NÃO RODOU', detalhe)"""
    # $F e $Q sao do provar_final.sh, nao do ambiente: sem trocar aqui, tres leituras quebravam procurando a pasta "$F" (01/01/2027)
    args = args.replace("$F", "ferramentas").replace("$Q", str(pasta))
    cmd = [sys.executable, *(x.format(jogo=jogo, antes=foto_de_antes(jogo)) for x in shlex.split(os.path.expandvars(args)))]
    cmd[1] = f"ferramentas/{cmd[1]}"
    if not (RAIZ / cmd[1]).is_file():
        return nome, "NÃO RODOU", f"não existe {cmd[1]}"
    try:
        r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, errors="replace", timeout=LIMITE_S, stdin=subprocess.DEVNULL,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    except subprocess.TimeoutExpired:
        return nome, "NÃO RODOU", f"passou de {LIMITE_S} s"
    (pasta / f"{nome}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    linhas = [x.strip() for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    if "Traceback (most recent call last)" in r.stderr:  # script que quebrou não é defeito do jogo, e não pode passar por um
        return nome, "NÃO RODOU", linhas[-1][:200]
    resumo = r"\d+ (\S+ )?(achad|defeito|n[uú]meros diferentes|corre[cç]|celula|c[eé]lula|diferen|faltando|sem motivo)"
    tem = [x for x in linhas if r.returncode == 0 or re.search(r"\b[1-9]", x)]  # "0 casos" numa falha esconde a linha que reprovou
    conta = [x for x in tem if re.search(resumo, x)] or [x for x in tem if re.search(r"\d", x)]
    return nome, "passou" if r.returncode == 0 else "FALHOU", (conta or linhas or [""])[-1][:200]


def valem(jogo, nomes):
    """[(nome, 'passou'|'FALTA PROVAR', detalhe)] pela impressão digital. O `vale` do provar_final.sh só lê."""
    r = subprocess.run(["bash", "ferramentas/provar_final.sh", "vale", *nomes], cwd=RAIZ, capture_output=True, text=True, env={**os.environ, "JOGO": str(jogo)})
    certas = {m[1] for x in r.stdout.splitlines() if (m := re.match(r"([\w-]+): vale$", x))}
    return [(n, "passou" if n in certas else "FALTA PROVAR", "" if n in certas else "nenhuma prova numa cópia idêntica a este jogo") for n in nomes]


def por_pedido(res):
    """[(pedido, título, 'passou'|'FALTA', [o que falta], [não dá])]"""
    out = []
    for p, (titulo, nomes, falta, nao_da) in PEDIDOS.items():
        ruins = [f"{n}: {res[n][0] if n in res else 'NÃO RODOU'}" for n in nomes if n not in res or res[n][0] != "passou"]
        ruins += [f"sem teste: {x}" for x in falta]
        out.append((p, titulo, "FALTA" if ruins else "passou", ruins, nao_da))
    return out


def relatorio(jogo, grupos, pedidos, quando):
    c = lambda x: str(x).replace("|", "/")  # noqa: E731
    t = [f"# Auditoria única ({quando})", f"Jogo: `{jogo.name if jogo != FINAL else 'versão final'}`. Gerado por `auditoria_unica.py`. Não editar à mão.", "",
         "## Por pedido", "| Pedido | O quê | Resultado | O que falta |", "|---|---|---|---|"]
    t += [f"| {p} | {o} | {r} | {c('; '.join(f)) or '-'} |" for p, o, r, f, _ in pedidos]
    t += ["", "## Não dá para testar", *([f"- {p}: {x}" for p, _, _, _, n in pedidos for x in n] or ["- nada"])]
    for titulo, xs in grupos:
        t += ["", f"## {titulo}: {sum(r == 'passou' for _, r, _ in xs)} de {len(xs)}", "| Conferência | Resultado | Detalhe |", "|---|---|---|"]
        t += [f"| {n} | {r} | {c(d) or '-'} |" for n, r, d in xs]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=FINAL)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--so", type=lambda s: s.split(","), help="só estas leituras (para conferir um conserto)")
    a = ap.parse_args(argv)
    jogo, t0 = a.jogo.resolve(), time.time()
    if not (jogo / "chitin.key").is_file():
        print(f"{jogo}: não é uma pasta do jogo")
        return 2
    antigas = leituras()
    todas = {**antigas, **NOVAS, **COMPARACOES}
    if a.so and (erradas := [n for n in a.so if n not in todas]):
        print(f"não conheço: {', '.join(erradas)}. Há: {', '.join(todas)}")
        return 2
    pasta = SAIDA / jogo.name
    pasta.mkdir(parents=True, exist_ok=True)
    fila = a.so or list(todas)
    if any("$Q/texto" in todas[n] for n in fila):  # as leituras do lado mau leem o texto tirado do jogo: primeiro ele, depois elas
        nome, r, d = conferir("texto-do-jogo", 'texto_do_jogo.py {jogo} "$Q/texto"', jogo, pasta)
        print(f"texto do jogo: {r} {d}")
    with ThreadPoolExecutor(JUNTOS) as f:
        feitas = f.map(lambda n: conferir(n, todas[n], jogo, pasta), fila)
        jogadas = [] if a.so else valem(jogo, provas())
        res = {n: (r, d) for n, r, d in feitas}
    if a.so:
        print(*(f"{r:10} {n}: {d}" for n, (r, d) in res.items()), sep="\n")
        return int(any(r != "passou" for r, _ in res.values()))
    res.update({n: (r, d) for n, r, d in jogadas})
    grupos = [("Leituras de antes", [(n, *res[n]) for n in antigas]), ("Leituras novas", [(n, *res[n]) for n in NOVAS]),
              ("Comparações", [(n, *res[n]) for n in COMPARACOES]), ("Provas em jogo", jogadas)]
    pedidos = por_pedido(res)
    texto = relatorio(jogo, grupos, pedidos, datetime.datetime.now().strftime("%d/%m/%Y %Hh%M"))
    (pasta / "RELATORIO.md").write_text(texto, encoding="utf-8")
    if a.md:
        a.md.write_text(texto, encoding="utf-8")
    ruins = [n for n, (r, _) in res.items() if r != "passou"]
    pedidos_ruins = [p for p, _, r, _, _ in pedidos if r != "passou"]
    # sem leitura nem prova encontrada, o provar_final.sh mudou de forma: "tudo passou" de lista vazia seria mentira
    vazio = not antigas or len(jogadas) <= len(PROVAS_NOVAS)
    print(f"{'PASSOU' if not (ruins or pedidos_ruins or vazio) else 'FALTA'}: {len(res) - len(ruins)} de {len(res)} conferências, "
          f"{len(pedidos) - len(pedidos_ruins)} de {len(pedidos)} pedidos, em {time.time() - t0:.0f} s. Relatório: {pasta / 'RELATORIO.md'}")
    if vazio:
        print("não achei as listas do provar_final.sh: a auditoria não vale")
    for estado in ("FALHOU", "NÃO RODOU", "FALTA PROVAR"):
        if xs := [n for n in ruins if res[n][0] == estado]:
            print(f"{estado}: " + ("; ".join(f"{n} ({res[n][1]})" for n in xs) if estado != "FALTA PROVAR" else ", ".join(xs)))
    print(*(f"{p} {o}: {'; '.join(f)}" for p, o, r, f, _ in pedidos if r != "passou"), sep="\n")
    return int(bool(ruins or pedidos_ruins or vazio))


if __name__ == "__main__":
    sys.exit(main())
