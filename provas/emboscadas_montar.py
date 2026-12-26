#!/usr/bin/env python3
"""emboscadas_montar.py - emboscadas de viagem do Baldur's Gate 1 sorteadas e à altura da equipe (P239 e P240; univo-core, 26/12/2026)

Como é: em 11 áreas de emboscada o roteiro escolhe pela HORA um bando fixo ("2 ogros", "5+5 bandidos"), igual para uma pessoa de nível 1 e para seis de nível 8.
Fica: a hora manda, mas sorteia entre o bando dela (50), o da hora anterior e o da seguinte (25 cada); a quantidade sai da mesma conta dos pontos do mapa (encontros_montar: verba =
534 x soma dos níveis / 100, bandos com o conjurador no fim da fila). Quem nasce é cópia (UVZ*) com a experiência que deixa a área perto da original.
Intactos: Dorn, Molkar, Lamalha e tudo o que não usa o relógio RandomSpawn. As do BG2 (ar0041 a ar0046) já têm 5 a 16 inimigos e grupos de aventureiros: não mudam.
A força da equipe vira um número (UVFORCA, na área): nível médio (LevelPartyGT) e quantos são (NumInPartyGT). Depois de sortear ela volta a 0, para a visita seguinte.
Uso: python3 emboscadas_montar.py medir JOGO            experiência e quantidade por área, antes e depois
     python3 emboscadas_montar.py montar JOGO PASTA     escreve em PASTA (vazia) os .baf e as fichas UVZ*; quem instala é consertos_emboscadas.tph
"""
import argparse
import collections
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import encontros_montar as m

AREAS = "bg5600 bg5601 bg5700 bg5701 bg5801 bg5900 bg5901 bg6000 bg6001 bg6100 oh1000".split()
FORCAS = (2, 6, 12, 18, 30, 42, 60, 90)  # soma dos níveis que cada UVFORCA (1 a 8) representa
NIVEIS, GENTE = (14, 9, 7, 5, 4, 3, 2, 1, 0), ((4, 6), (2, 4), (0, 2))  # LevelPartyGT(n - 1) -> nível n; NumInPartyGT(x) -> quantos
RELOGIO = '!GlobalTimerNotExpired("RandomSpawn","MYAREA")'
CRIA = re.compile(r'^\s*CreateCreature\w*\("([^"]+)",\[(-?\d+)\.(-?\d+)\],(\w+)\).*$', re.M)


def blocos(baf):
    return re.split(r"\n(?=IF\n)", "\n" + baf.strip("\n"))


def sorteado(b):
    """é um dos blocos de bando por hora? (os da história têm outra condição além do relógio e da hora)"""
    cond = [x.split("//")[0].strip() for x in b.split("THEN")[0].splitlines()[1:]]
    cond = [x for x in cond if x and x != "IF"]
    solto = ("Time", "OR(", "InMyArea(Player1)", '!GlobalTimerNotExpired("DNAMBUSH","MYAREA")')
    return RELOGIO in cond and all(x == RELOGIO or x.startswith(solto) for x in cond) and bool(CRIA.search(b))


def contagem(criaturas):
    """[(o que o encontro cita, quantos)]: os bandos das criaturas, ou a própria criatura se nenhum bando a tem. A conta é por espécie: 5 bandidos + 5 arqueiros não autorizam 10 arqueiros"""
    return list(collections.Counter(m.BANDO_DE.get(c, c) for c in (x.lower() for x in criaturas)).items())


def quem(fonte, nome, soma, antes):
    """[fichas] que nascem deste bando ou bicho com esta soma de níveis; antes = quantos o original punha"""
    verba = m.BASE * soma // 100
    if nome in fonte.inteiros:
        conta, sai = 1, []
        for c in fonte.inteiros[nome]:
            sai.append(c)
            conta += fonte.pe(c)[0]
            if conta >= verba:
                break
        return sai
    p = fonte.pe(nome)[0]
    teto = max(antes, next((q for lim, q in m.SOLTO if p <= lim), 1))
    return [nome] * (min(teto, max(1, verba // p)) if p else antes)


def forca():
    """os blocos que medem a equipe, do mais forte ao mais fraco, um por UVFORCA e por tamanho de equipe"""
    r = []
    for nivel in NIVEIS:
        for mais_de, gente in GENTE:
            k = max(i for i, s in enumerate(FORCAS, 1) if s <= max(2, max(1, nivel) * gente))
            r.append(f'IF\n  {RELOGIO}\n  Global("UVFORCA","MYAREA",0)\n  LevelPartyGT({nivel - 1})\n  NumInPartyGT({mais_de})\nTHEN\n  RESPONSE #100\n    SetGlobal("UVFORCA","MYAREA",{k})\nEND\n')
    return r


def area(fonte, baf, preco=None):
    """(baf novo, [(experiência antes, quantos antes, {força: (experiência, quantos)})]); preco = None só mede, com a experiência inteira"""
    bs = blocos(baf)
    onde = [i for i, b in enumerate(bs) if sorteado(b)]
    if not onde:
        return None, []
    opcoes = []  # por bloco: [[(espécie, quantos dela o original punha)]] de cada resposta
    pontos = list(dict.fromkeys((int(x), int(y)) for i in onde for _, x, y, _ in CRIA.findall(bs[i])))
    for i in onde:
        opcoes.append([contagem(c for c, *_ in cr) for r in bs[i].split("RESPONSE")[1:] if (cr := CRIA.findall(r))])
    novos, contas = [], []
    for z, i in enumerate(onde):
        cond = "\n".join(x.split("//")[0].rstrip() for x in bs[i].split("THEN")[0].strip("\n").splitlines()[1:])
        meus = [CRIA.findall(r) for r in bs[i].split("RESPONSE")[1:]]
        perto = [(int(x), int(y)) for cr in meus for _, x, y, _ in cr]
        x0, y0 = perto[0]
        lugares = list(dict.fromkeys(perto + sorted(pontos, key=lambda p: (p[0] - x0) ** 2 + (p[1] - y0) ** 2)))
        resto = "\n".join(x.rstrip() for x in CRIA.sub("", bs[i].split("RESPONSE")[1].split("END")[0]).splitlines()[1:] if x.strip())
        inteiros = [sum(fonte.pe(c.lower())[1] for c, *_ in cr) for cr in meus]
        por = {}
        for k, soma in enumerate(FORCAS, 1):
            resp = [(50 // len(opcoes[z]), n, q) for ns in opcoes[z] for n, q in ns[:2]]
            for v in (z - 1, (z + 1) % len(onde)):
                n, q = opcoes[v][0][0]
                if n not in [r[1] for r in resp] and fonte.pe(fonte.inteiros[n][0] if n in fonte.inteiros else n)[0] <= max(8, m.BASE * soma // 100):
                    resp.append((25, n, q))
            texto, xp, qt, total = [], 0, 0, sum(r[0] for r in resp)
            for peso, n, q in resp:
                sai = quem(fonte, n, soma, q)
                xp, qt = xp + peso * sum(fonte.pe(c)[1] for c in sai) / total, qt + peso * len(sai) / total
                texto.append(f"  RESPONSE #{peso}\n{resto}\n    SetGlobal(\"UVFORCA\",\"MYAREA\",0)\n" + "".join(
                    f'    CreateCreature("{fonte.barata(c, preco) if preco else c}",[{x}.{y}],S)\n' for c, (x, y) in zip(sai, (lugares * 8)[:len(sai)])))
            por[soma] = (xp, qt)
            novos.append(f'IF\n{cond}\n  Global("UVFORCA","MYAREA",{k})\nTHEN\n' + "".join(texto) + "END\n")
        contas.append((sum(inteiros) / len(inteiros), sum(map(len, meus)) / len(meus), por))
    fica = [b for i, b in enumerate(bs) if i not in onde]
    corte = sum(i < onde[0] for i in range(len(bs)) if i not in onde)
    return "\n".join([b.strip("\n") + "\n" for b in fica[:corte] + forca() + novos + fica[corte:]]), contas


def sem_ficha(roteiros, fonte):
    """conjuradores do 1660 citados nos roteiros e que o jogo ainda não tem (o CreateCreature de ficha que falta não cria ninguém, sem aviso)"""
    citadas = {c.lower() for t in roteiros for c, *_ in CRIA.findall(t)}
    return {c for c in citadas if c in m.FICHAS and c not in fonte.cre}


def media(contas, soma):
    """(experiência antes, depois, quantos antes, depois) da área"""
    n = len(contas)
    return tuple(sum(x) / n for x in zip(*((a, c[soma][0], q, c[soma][1]) for a, q, c in contas)))


def preco_da(contas, somas=(6, 18, 30)):
    r = sum(media(contas, s)[0] / max(1, media(contas, s)[1]) for s in somas) / len(somas)
    return min(m.PRECOS, key=lambda p: abs(p - min(1.0, r)))


def ler_baf(jogo, nomes):
    """{área: roteiro em texto}, tirado do jogo pelo WeiDU"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        (Path(t) / "lang").symlink_to((jogo / "lang").resolve())
        subprocess.run(["weidu", "--game", str(jogo), "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--out", t, *[f"{n}.bcs" for n in nomes]],
                       cwd=t, capture_output=True, stdin=subprocess.DEVNULL, timeout=110)
        return {n: p.read_text(encoding="latin1") for n in nomes if (p := Path(t) / f"{n}.baf").exists()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("acao", choices=("medir", "montar"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    a = ap.parse_args(argv)
    import lojas_itens
    fonte, bafs = m.Fonte(lojas_itens.Leitor(a.jogo)), ler_baf(a.jogo, AREAS)
    fonte.prefixo = "uvz"
    if len(bafs) != len(AREAS):
        print("sem o roteiro de", *sorted(set(AREAS) - set(bafs)))
        return 2
    prontas = {}
    for n, t in bafs.items():
        if "UVFORCA" in t:
            print(f"{n}: já montada; parta do jogo sem elas")
            return 2
        preco = preco_da(area(fonte, t)[1])
        prontas[n], contas = area(fonte, t, preco)
        print(f"{n}: {len(contas)} horas, experiência x{preco}", *(f"| soma {s}: {x[0]:.0f}->{x[1] * preco:.0f} xp, {x[2]:.1f}->{x[3]:.1f} inimigos" for s in (6, 18, 30) if (x := media(contas, s))))
    if a.acao == "medir":
        return 0
    if not a.pasta or a.pasta.exists() and any(a.pasta.iterdir()):
        print("montar pede uma PASTA vazia")
        return 2
    a.pasta.mkdir(parents=True, exist_ok=True)
    for n, t in prontas.items():
        (a.pasta / f"{n}.baf").write_text(t, encoding="latin1")
    orfas = sem_ficha(prontas.values(), fonte)
    for n, d in fonte.novas.items():
        if n.startswith("uvz") or n in orfas:
            (a.pasta / f"{n}.cre").write_bytes(d)
    if orfas:
        print("AVISO: o jogo não tem o 1660; foram junto, sem nome próprio:", *sorted(orfas))
    print(f"{len(prontas)} roteiros e {sum(n.startswith('uvz') for n in fonte.novas)} fichas em {a.pasta}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    sys.exit(main())
