#!/usr/bin/env python3
"""duet_continuidade.py - leva a EET a uma conta do Duet, com o pacote e a tarefa SÓ dela (pedido do Rafael, 27/12/2026: continuar nas outras contas com o crédito de cada uma)
  python3 duet_continuidade.py CONTA             simulação: tamanho do pacote e a mensagem
  python3 duet_continuidade.py CONTA --aplicar   envia ao canal eet dessa conta e põe o canal na coleta do relógio
CONTA: um dos nomes de ~/.local/share/univo-core/duet-partes.json ({conta: parte da rodada}; fora do git, porque nome de conta pode ser nome de gente). A conta tem de estar logada na janela normal do navegador; tela de outra conta = nada sai. Repetir não duplica.
O pacote sai do repositório PÚBLICO eet-saga (HEAD), que já vem sem arquivo de jogo nem dado pessoal, mais o duet/LEIA-PRIMEIRO.md e os documentos de ideias que passam no filtro dele. E-mail, telefone ou CPF no pacote = não envia.
Saída 0 = enviada ou já estava; 1 = não enviada; 2 = pacote recusado.
"""
import argparse
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PARTES = Path.home() / ".local/share/univo-core/duet-partes.json"
AQUI = Path(__file__).resolve().parent / "duet"
SAGA = Path.home() / "Projetos/eet-saga"
PASSAGEM = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/entrada-duet/DUET-PASSAGEM.md"  # o que a conta principal aprendeu; vai junto quando já chegou
KIT = Path.home() / "Projetos/kit-ia-professor/scripts"
LEVA = ("README.md", "DIFERENCAS.md", "COMPONENTES.md", "MUDANCAS.md", "PEDIDOS.md", "mods", "docs", "ferramentas", "provas")
# ideias, propostas e revisoes do univo-core: passam pelo mesmo filtro do repositorio publico; o que ele acusar fica de fora, com aviso
IDEIAS = ("REGRAS-A-REVER", "QUEBRAS-DE-REGRA-CRUZADO", "MAGIAS-A-REVER", "TEXTO-CONTRA-EFEITO", "PARA-A-EET", "P163-RESISTENCIAS", "P164-ACUMULO", "P165-ESTRESSE", "P176-COMBINACOES",
          "P179-CONTRAFEITICOS", "CENAS-FRAGEIS", "CORRENTE-DOS-CAPITULOS", "CAMINHO-OBRIGATORIO", "MISSOES-COM-RECRUTAVEL", "MORRER-TRANSFORMADO", "NOVIDADES-DOS-MODS", "PODERES-DE-CLASSE", "GRANDE-SAGA")
TEXTO = {".md", ".tph", ".tpa", ".tp2", ".tra", ".baf", ".d", ".lua", ".menu", ".py", ".sh", ".json", ".txt", ".c", ".2da"}
PESSOAL = re.compile(r"\b[\w.+-]+@(?:gmail|hotmail|outlook|yahoo|prof|professor)\.[a-z.]+|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\(\d{2}\) ?9?\d{4}-\d{4}", re.I)


def ideias(pasta=Path(__file__).resolve().parent, codigo=()):
    """[(nome no pacote, bytes)] dos documentos que passam limpos pelo filtro do publicar-eet.py; codigo = padroes de arquivo daqui que o repositorio publico ainda nao tem"""
    f = Path(__file__).resolve().parents[1] / "bin/publicar-eet.py"
    e = importlib.util.spec_from_file_location("publicar_eet", f)
    pub = importlib.util.module_from_spec(e)
    e.loader.exec_module(pub)
    quer = {f"ideias/{n}.md": (Path(pasta) / f"{n}.md").read_bytes() for n in IDEIAS if (Path(pasta) / f"{n}.md").is_file()}
    quer |= {f"em-obra/{a.relative_to(pasta).as_posix()}": a.read_bytes() for c in codigo for a in sorted(Path(pasta).glob(c)) if a.is_file() and a.suffix.lower() in TEXTO}
    out, ruins = pub.varrer(quer)
    fora = {r.split(":")[0] for r in ruins}
    for n in sorted(fora & out.keys()):
        print(f"fora do pacote, o filtro acusou: {n}")
    return [(n, b) for n, b in out.items() if n not in fora]


def montar(saga=SAGA, leia=AQUI / "LEIA-PRIMEIRO.md", passagem=PASSAGEM, extras=()):
    """(bytes do zip, nome) com so texto; ValueError se algum arquivo trouxer dado pessoal"""
    sha = subprocess.run(["git", "-C", str(saga), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    nomes = subprocess.run(["git", "-C", str(saga), "ls-tree", "-r", "-z", "--name-only", "HEAD", "--", *LEVA], capture_output=True, text=True, check=True).stdout.split("\0")
    tar = subprocess.run(["git", "-C", str(saga), "archive", "--format=zip", "HEAD", "--", *{n.split("/")[0] for n in nomes if n}], capture_output=True, check=True).stdout
    ruim, b = [], io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(tar)) as de, zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        partes = [(p.name, p.read_bytes()) for p in (Path(leia), Path(passagem)) if p.name == "LEIA-PRIMEIRO.md" or p.is_file()]
        partes += list(extras) + [(n, de.read(n)) for n in de.namelist() if Path(n).suffix.lower() in TEXTO]
        for n, d in partes:
            if PESSOAL.search(d.decode("utf-8", "replace")):
                ruim.append(n)
            z.writestr(f"eet/{n}", d)
    if ruim:
        raise ValueError("dado pessoal em: " + ", ".join(ruim[:8]))
    return b.getvalue(), f"eet-continuidade-{sha}.zip"


def mensagem(r, parte, nome):
    itens = "\n\n".join(f"{i}. {t}" for i, t in enumerate(r[parte], 1))
    return f"{r.get('titulo', 'Passagem da EET')}, parte: {parte}. " + r["comum"].replace("{zip}", nome) + f"\n\n{itens}\n\nNa revisão de código: {r['revisao']}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("conta")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--rodada", default="rodada.json", help="arquivo de duet/ com as tarefas: {titulo, comum, revisao, PARTE: [itens]}")
    a = ap.parse_args(argv)
    partes = json.loads(PARTES.read_text(encoding="utf-8")) if PARTES.is_file() else {}
    if a.conta not in partes:
        ap.error(f"conta fora de {PARTES}: {', '.join(partes) or 'arquivo vazio ou ausente'}")
    rodada = json.loads((AQUI / a.rodada).read_text(encoding="utf-8"))
    try:
        extras = ideias(codigo=rodada.get("codigo", ()))
        print(f"em-obra/: {sum(n.startswith('em-obra/') for n, _ in extras)} arquivo(s)")
        dados, nome = montar(extras=extras)
    except ValueError as e:
        print(e)
        return 2
    if partes[a.conta] not in rodada:
        ap.error(f"a rodada {a.rodada} nao tem a parte {partes[a.conta]}")
    texto = mensagem(rodada, partes[a.conta], nome)
    print(f"{nome}: {len(dados) // 1024} KB; mensagem de {len(texto)} letras")
    if not a.aplicar:
        print(texto + "\n\nsimulação: use --aplicar")
        return 0
    sys.path.insert(0, str(KIT))
    import duet_falar as df
    import duet_pacote as dp
    canal = json.loads(df.CANAIS.read_text(encoding="utf-8"))["canais"]["eet"]
    with tempfile.TemporaryDirectory(prefix="eet-duet-", dir=Path.home() / ".cache") as t:
        arq = Path(t) / nome
        arq.write_bytes(dados)
        nav = df.Navegador()
        try:
            r = df.enviar(nav, "eet", df.endereco(canal, a.conta), texto, True, anexo=arq)
            if r.startswith("canal errado"):  # depois de abrir canal de outra conta, a 1a tela cai na conversa geral e a 2a acerta (27/12)
                r = df.enviar(nav, "eet", df.endereco(canal, a.conta), texto, False, anexo=arq)
        except (RuntimeError, TimeoutError, ValueError) as e:
            r = f"falhou ({str(e)[:200]})"
        finally:
            nav.fechar()
    print(f"{a.conta}: {r}")
    if r not in ("enviada", "já estava"):
        return 1
    dp.vigiar(a.conta, "eet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
