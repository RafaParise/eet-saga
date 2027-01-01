#!/usr/bin/env python3
"""montar_por_cima.py - a montagem do zero, parte 2 (P84): da base do montar_do_zero.sh ate a candidata inteira, numa copia nova (01/01/2027).

O plano sai do WeiDU.log da LEVA provada, do 970 em diante: nenhuma lista escrita a mao, e componente novo na leva entra sozinho. Quatro diferencas, de proposito:
  sub-racas   ja estao na base, no lugar do Subrace: aqui nao se repetem
  1300        na leva ficou depois da municao por ter sido reposto; aqui entra no lugar dele na ORDEM do instalar_na_prova.sh (fora dela, tiraria os de cima)
  municao     entra depois dos corpos (aparencia e modelos), porque e desenhada em cima deles
  item, bolsa entram depois da aparencia, que eles exigem (na leva ficaram embaixo porque ela foi refeita por cima)
Antes do WeiDU vem o que os nossos scripts gravam por fora dele e receita nenhuma chamava: menu, equipe do Rafael, retratos, vozes, sons. Sem isso a montagem "da certo" e sai sem eles.
No fim: textos, guia, depois_da_leva.sh (todas as leituras), ordem contra a leva e comparar_copias.py (o que a copia tem de diferente da leva, para ler).

Uso: python3 montar_por_cima.py COPIA --leva LEVA [--base BASE] [--aplicar] [--ate PASSO]
  sem --aplicar   so mostra os passos e quais ja estao feitos
  --espera "ARQ|TEXTO"   so comeca quando ARQ tiver uma linha com TEXTO ("PAROU" ou "FIM saida" diferente de 0 desiste)
Cada passo feito deixa a marca em COPIA/.montagem/PASSO; rodar de novo retoma dali. O registro de cada um fica em ~/.cache/eet-por-cima/PASSO.txt.
So em _prova-*. Desfazer: apagar a copia. Rodar em systemd-run (horas). Saida 0 = pronta para as partidas; 1 = parou, e diz onde; 2 = nao comecou.
O univo_vidente (Luth) nao entra aqui: e o ultimo de todos, pelo luth_na_copia.py.
"""
import argparse
import collections
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
E = Path.home() / "Projetos/univo-core/entregas-eet"
REGISTROS = Path.home() / ".cache/eet-por-cima"
LINHA = re.compile(rb"^~([^~]+)~ #\d+ #(\d+)", re.M)
NOSSO, APARENCIA = "univo_eet", "univo_aparencia"


def componentes(jogo):
    """[(mod, numero)] na ordem do WeiDU.log"""
    return [(m.group(1).decode("latin-1").lower().split("/")[0], int(m.group(2))) for m in LINHA.finditer((Path(jogo) / "WeiDU.log").read_bytes())]


def ordem_do_instalador():
    return [int(n) for n in re.search(r'^ORDEM="([\d ]+)"', (AQUI / "instalar_na_prova.sh").read_text(encoding="utf-8"), re.M).group(1).split()]


def de_cima(lista):
    """o que vem depois do univo_eet 970"""
    return lista[lista.index((NOSSO, 970)) + 1:]


def alvo(lista, ordem):
    """a ordem desta montagem: a da leva, com as tres diferencas do cabecalho"""
    r = [x for x in de_cima(lista) if x[0] != "univo_subracas"]
    if (NOSSO, 1300) in r:
        r.remove((NOSSO, 1300))
        antes = set(ordem[:ordem.index(1300)])
        r.insert(max(i for i, (m, n) in enumerate(r) if m == NOSSO and n in antes) + 1, (NOSSO, 1300))
    if ("univo_municao", 0) in r:
        r.remove(("univo_municao", 0))
        corpos = [i for i, x in enumerate(r) if x == ("univo_modelos", 0) or (x[0] == APARENCIA and x[1] < 4)]
        r.insert(max(corpos) + 1, ("univo_municao", 0))
    pintura = [x for x in r if x[0] in ("univo_item", "univo_bolsa")]  # o item exige a aparencia 0 e mexe na janela da 1; a bolsa exige o item. Na leva eles sobraram embaixo porque ela foi refeita (ensaio de 01/01/2027)
    if (APARENCIA, 3) in r and pintura:
        r = [x for x in r if x not in pintura]
        r[r.index((APARENCIA, 3)) + 1:r.index((APARENCIA, 3)) + 1] = pintura
    return r


def blocos(lista):
    """[(mod, [numeros])], juntando os vizinhos do mesmo mod"""
    r = []
    for m, n in lista:
        if r and r[-1][0] == m:
            r[-1][1].append(n)
        else:
            r.append((m, [n]))
    return r


def weidu(mod):
    return [["./weidu", f"{mod}/{mod}.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", "--force-install", "0"]]


def py(nome, *resto, pasta=AQUI):
    return [sys.executable, str(pasta / f"{nome}.py"), *map(str, resto)]


def passos(c, leva, ordem):
    """[(nome, [comandos], componentes que tem de estar no log depois)]"""
    pacote = REGISTROS / "pacote"
    p = [("textos-convertidos", [py("textos_convertidos", c), py("acentos_dobrados", c, "--aplicar")], []),
         ("menu", [py("menu_campanhas", c, "--aplicar")], []),
         ("shaders", [py("consertar_shaders", c, "--aplicar")], []),
         ("equipe", [py("equipe_padrao", c), py("equipe_padrao", c, "--aplicar")], []),
         ("retratos", [py("retratos", c, "--aplicar"), py("retratos", c, "--conferir")], []),
         ("retratos-unicos", [py("retratos_consertar", c, "--aplicar", "--sem-b")], []),
         ("vozes", [py("vozes_feitico", c, "--aplicar"), py("vozes_feitico", c, "--conferir")], []),
         ("sons", [py("sons_que_faltam", c, "--aplicar"), py("sons_que_faltam", c)], []),
         ("ajustes", [["bash", str(AQUI / "ajustes_da_pilha.sh"), str(c)]], [])]
    for i, (mod, nums) in enumerate(blocos(alvo(leva, ordem)), 1):
        quer = [(mod, n) for n in nums]
        if mod == NOSSO:
            cmds = [["bash", str(AQUI / "instalar_na_prova.sh"), str(c), "FALTAM"]]
        elif mod == "iwd2_ui":
            cmds = [py("iwd2_ui", "instalar", c, "--aplicar")]
        elif mod in ("univo_item", "univo_bolsa"):
            cmds = [py("gerar_pintura_" + mod[6:], "montar", c, pasta=E)] + weidu(mod)
        elif mod == "univo_municao":
            cmds = [py("pacote_da_municao", c, pacote, pasta=E), ["mkdir", "-p", str(c / mod)],
                    ["cp", "-r", f"{pacote}/.", str(AQUI.parent / "mods/univo_municao/univo_municao.tp2"), str(c / mod)]] + weidu(mod)
        elif mod == "univo_modelos":
            cmds = [py("modelos_por_cima", "montar", c, pasta=E), py("modelos_por_cima", "instalar", c, "--aplicar", pasta=E), py("modelos_por_cima", "conferir", c, pasta=E)]
        elif mod == APARENCIA and nums == [0, 1, 2, 3]:
            cmds = [["bash", str(AQUI / "refazer_aparencia.sh"), str(c)]]
        elif mod == APARENCIA and nums == [4]:
            cmds = [py("retratos_racas", "instalar", c, "--aplicar"), py("retratos_racas", "conferir", c)]
        else:
            raise SystemExit(f"nao sei montar {mod} {nums}: ensinar aqui antes")
        p.append((f"{i:02d}-{mod}-{nums[0]}", cmds, quer))
    return p + [("borda", [py("borda_escola", c, pasta=E)], []),
                ("textos", [py("corrigir_textos", c, "--aplicar")], []),
                ("guia", [py("missoes", c, "--aplicar")], [])]


def diz(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def repetidos(c):
    """nomes que so diferem na caixa: no Linux sao dois arquivos, e o jogo le qualquer um (BERSES.bmp e berses.bmp, ensaio de 01/01/2027)"""
    r = []
    for d in ("override", "characters", "portraits", "scripts", "sounds"):
        vistos = collections.Counter(x.lower() for x in os.listdir(c / d)) if (c / d).is_dir() else {}
        r += [f"{d}/{n}" for n, k in vistos.items() if k > 1]
    return r


def rodar(nome, cmds, quer, c):
    """0 = os comandos sairam 0 e os componentes estao no log, sem aviso do WeiDU nosso"""
    reg = REGISTROS / f"{nome}.txt"
    with reg.open("w", encoding="utf-8") as f:
        for cmd in cmds:
            if cmd[-1] == "FALTAM":  # retomada: pedir um ja posto o tiraria, com todos os de cima
                ja = set(componentes(c))
                cmd = cmd[:-1] + [str(n) for m, n in quer if (m, n) not in ja]
                if len(cmd) == 3:
                    continue
            f.write(f"$ {' '.join(cmd)}\n")
            f.flush()
            s = subprocess.run(cmd, cwd=c if cmd[0] == "./weidu" else AQUI.parent, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
            if s:
                return s
    ja = set(componentes(c))
    falta = [x for x in quer if x not in ja]
    if falta:
        diz(f"  fora do WeiDU.log: {falta}")
    dois = repetidos(Path(c))
    if dois:
        diz(f"  {len(dois)} nome(s) repetido(s) so com outra caixa: {dois[:6]}")
    return 1 if falta or dois else 0


def folga(dado=5, meta=2):
    """ha disco para mais um passo? GB, pela conta do folga_disco.sh"""
    return subprocess.run(["bash", str(AQUI / "folga_disco.sh")], env={**os.environ, "DADO": str(dado), "META": str(meta)}, stdout=subprocess.DEVNULL).returncode == 0


def esperar(pedido):
    arq, texto = pedido.split("|", 1)
    diz(f"espero '{texto}' em {arq}")
    while True:
        t = Path(arq).read_text(encoding="utf-8", errors="replace") if Path(arq).exists() else ""
        if texto in t:
            return True
        if "PAROU" in t or re.search(r"FIM saida [1-9]", t):
            return False
        time.sleep(20)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("copia", type=Path)
    ap.add_argument("--leva", type=Path, required=True)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/EET-zero/eet")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--ate")
    ap.add_argument("--espera")
    a = ap.parse_args(argv)
    c = a.copia.expanduser().absolute()
    if not (c.name.startswith("_prova-") and c.parent.name == "Jogos"):
        print("so numa copia ~/Jogos/_prova-*")
        return 2
    REGISTROS.mkdir(parents=True, exist_ok=True)
    if a.espera and a.aplicar and not esperar(a.espera):
        diz("PAROU: a base nao acabou certa")
        return 2
    ordem = ordem_do_instalador()
    lista = componentes(a.leva)  # lido depois da espera: a leva pode estar terminando
    plano = passos(c, lista, ordem)
    if a.ate and a.ate not in [n for n, *_ in plano]:
        print("passo desconhecido:", a.ate)
        return 2
    marcas = c / ".montagem"
    if not a.aplicar:
        for n, cmds, quer in plano:
            print("feito" if (marcas / n).exists() else "     ", n, " ".join(str(x) for _, x in quer) or f"{len(cmds)} comando(s)")
        return 0
    if not c.exists():
        if componentes(a.base)[-1:] != [(NOSSO, 970)]:
            diz("PAROU: a base nao termina no 970")
            return 2
        if subprocess.run(["bash", str(AQUI / "folga_disco.sh")]).returncode:
            diz("PAROU: falta disco")
            return 1
        parte = c.with_name(c.name + ".parte")
        if parte.exists():
            shutil.rmtree(parte)
        subprocess.run(["cp", "-a", "--reflink=always", str(a.base), str(parte)], check=True)
        (parte / ".montagem").mkdir()
        parte.rename(c)
        diz("base copiada")
    for n, cmds, quer in plano:
        if (marcas / n).exists():
            continue
        if not folga():
            diz(f"PAROU antes de {n}: disco abaixo do minimo (cheio no meio do WeiDU, a copia fica pela metade). Liberar espaco e rodar de novo: retoma daqui")
            return 1
        s = rodar(n, cmds, quer, c)
        diz(f"PASSO {n} saida {s}")
        if s:
            print("\n".join((REGISTROS / f"{n}.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:])[:1500])
            diz(f"PAROU em {n}")
            return 1
        (marcas / n).write_text(time.strftime("%F %T\n"))
        if n == a.ate:
            diz(f"FIM saida 0 (ensaio ate {n})")
            return 0
    certo = de_cima(componentes(c)) == alvo(lista, ordem)
    diz("ORDEM igual a planejada" if certo else "ORDEM DIFERENTE da planejada")
    with (REGISTROS / "comparar.txt").open("w") as f:
        subprocess.run(py("comparar_copias", a.leva, c), stdout=f, stderr=subprocess.STDOUT)
    diz(f"comparacao com a leva em {REGISTROS / 'comparar.txt'}")
    s = subprocess.run(["bash", "-c", f'Q="{REGISTROS}/depois" bash "{AQUI}/depois_da_leva.sh" "{c}"']).returncode
    diz(f"FIM saida {int(bool(s) or not certo)}")
    return int(bool(s) or not certo)


if __name__ == "__main__":
    sys.exit(main())
