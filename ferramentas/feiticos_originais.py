#!/usr/bin/env python3
"""feiticos_originais.py - P399 e P400, componente 2830: a Nevoa da Morte da armadilha e o Abi-Dalzim das criaturas ferem como no Icewind Dale comprado, e o texto diz isso (so le; 01/01/2027). A Furia Animal (P398) e do furia_animal.py.

Uso: python3 ferramentas/feiticos_originais.py JOGO [--original PASTA]     saida 0 = certo; 1 = ha efeito, projetil ou texto errado; 2 = falta o arquivo
  Com o Icewind Dale comprado a mao (a pasta do projeto, por padrao), os numeros daqui sao conferidos contra ele tambem.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from prazos_originais import formas, no_nivel  # noqa: E402

ORIGINAL = Path(__file__).resolve().parent.parent / "Icewind Dale Enhanced Edition"
ACIDO, MAGICO, METADE = 65536, 4194304, 256
DEGRAUS = {1: (4, {1: 7, 2: 5, 3: 5}), 2: (8, {1: 7, 2: 7, 3: 5}), 3: (16, {1: 7, 2: 7})}  # degrau: (acido, {degrau que segura: segundos})
PASSO, ESTADO = 100 / 15, 9  # segundos entre pulsos; quanto dura o estado que lembra o degrau
SEQUENCIA = [4, 8] + [16] * 13  # o que os 15 pulsos tem de tirar de quem fica parado na nevoa
PULSO = {"raio do gatilho": 200, "raio": 200, "espera entre pulsos": 100, "pulsos": 15}
AQUI = {"nevoa": "idwi019", "degrau": "uvnevo%d", "seca": "idwi805"}
LA = {"nevoa": "spwi030", "degrau": "#deathf%d", "seca": "spwi812"}


def campos(e):
    """um efeito de 48 bytes -> o que muda a luta"""
    p1, p2 = struct.unpack_from("<iI", e, 4)
    dados, lados, salva, _, esp = struct.unpack_from("<iiIiI", e, 0x1C)
    return {"op": struct.unpack_from("<H", e)[0], "p1": p1, "p2": p2, "seg": struct.unpack_from("<I", e, 14)[0], "chance": e[18], "res": e[0x14:0x1C].split(b"\0")[0].decode("latin-1").lower(),
            "dados": (dados, lados), "salva": salva & 0xFFFF, "esp": esp}


def efeitos(b, nivel=1):
    return [campos(e) for *_, e in no_nivel(formas(b), nivel)]


def projetil(l, b):
    """{campo: valor} do projetil de area que o feitico lanca"""
    n = struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x26)[0] - 1
    for linha in l.ler("projectl", "ids").decode("latin-1").splitlines():
        c = linha.split()
        if len(c) > 1 and c[0][:1].isdigit() and int(c[0], 0) == n and (p := l.ler(c[1].lower(), "pro")) and len(p) >= 0x300:
            return dict(zip(PULSO, (*struct.unpack_from("<HH", p, 0x204), struct.unpack_from("<H", p, 0x210)[0], p[0x216])))
    return {}


def pulsos(l, n=15, sai=()):
    """[acido de cada pulso], seguindo os efeitos dos tres degraus como o motor: 318 (ou 324, a mesma funcao com aviso) barra o proprio feitico, 328 poe o estado. sai = pulsos em que a criatura esta fora"""
    ordem = [e["res"] for e in efeitos(l.ler(AQUI["nevoa"], "spl")) if e["op"] == 146]
    estado, out = {}, []
    for k in range(n):
        agora, soma = k * PASSO, 0
        for nome in () if k in sai else ordem:
            for e in efeitos(l.ler(nome, "spl")):
                tem = estado.get(e["p1"], -1) > agora
                if e["op"] in (318, 324) and e["res"] == nome and tem == {110: True, 111: False}[e["p2"]]:
                    break
                if e["op"] == 12 and e["p2"] == ACIDO:
                    soma += e["p1"]
                if e["op"] == 328:
                    estado[e["p2"]] = agora + e["seg"]
        out.append(soma)
    return out


def nevoa(l, nomes):
    b, out = l.ler(nomes["nevoa"], "spl"), []
    es = efeitos(b)
    pena = sorted((e["op"], e["p1"], e["seg"], e["salva"]) for e in es if e["op"] in (15, 44))
    if pena != [(15, -2, 6, 1), (44, -2, 6, 1)]:
        out.append(f"Forca e Destreza: {pena}")
    if [(e["p1"], e["seg"]) for e in es if e["op"] == 126] != [(50, 2)]:
        out.append("o passo nao cai a metade")
    ordem = [e["res"] for e in es if e["op"] == 146]
    if sorted(ordem) != [nomes["degrau"] % k for k in DEGRAUS]:
        out.append(f"nao chama os tres degraus do acido: {ordem}")
    for k, (acido, segura) in DEGRAUS.items():
        d = l.ler(nomes["degrau"] % k, "spl")
        if not d:
            out.append(f"falta o degrau {k}")
            continue
        ds = efeitos(d)
        if [(e["p1"], e["p2"], e["salva"]) for e in ds if e["op"] == 12] != [(acido, ACIDO, 0)]:
            out.append(f"degrau {k}: o dano nao e {acido} de acido")
        if nomes is LA and {e["res"]: e["seg"] for e in ds if e["op"] == 206} != {nomes["degrau"] % q: s for q, s in segura.items()}:
            out.append(f"degrau {k}: as esperas nao sao as do original")
    if nomes is AQUI and not any("falta o degrau" in x for x in out) and (v := pulsos(l)) != SEQUENCIA:
        out.append(f"os pulsos tiram {v}, e deviam tirar {SEQUENCIA}")
    if (p := projetil(l, b)) != PULSO:
        out.append(f"projetil: {p}")
    return out


def seca(l, nomes):
    b = l.ler(nomes["seca"], "spl")
    for n in range(1, 41):
        es = efeitos(b, n)
        quer = (min(30, max(16, n)), 8)
        danos = [(e["p2"], e["dados"], e["salva"], e["esp"] & METADE) for e in es if e["op"] == 12]
        if danos != [(MAGICO, quer, 1, METADE)]:
            return [f"no nivel {n}: {danos}, e devia ser {quer[0]}d8 com metade no salvamento"]
        if {e["p2"] for e in es if e["op"] == 324 and e["res"] == nomes["seca"]} != {1, 63}:
            return [f"no nivel {n}: morto-vivo ou evasao nao escapa"]
    return []


def textos(l):
    t = {n: l.txt(struct.unpack_from("<i", l.ler(n, "spl"), 0x50)[0]) for n in ("idwi019", "idwi805")}
    pede = {"idwi019": ("1ª rodada: 4 ", "2ª rodada: 8 ", "16 pontos", "-2 de Força e Destreza", "15 rodadas"), "idwi805": ("1d8 por nível", "16d8", "30d8", "Mortos-vivos")}
    return [f"{n}: o texto nao diz '{x}'" for n, xs in pede.items() for x in xs if x not in t[n]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--original", type=Path, default=ORIGINAL)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    if falta := [n for n in (AQUI["nevoa"], AQUI["seca"]) if not l.ler(n, "spl")]:
        print("SEM O ARQUIVO:", *falta)
        return 2
    erros = [f"Nevoa da Morte, {x}" for x in nevoa(l, AQUI)] + [f"Abi-Dalzim, {x}" for x in seca(l, AQUI)] + textos(l)
    if (a.original / "chitin.key").exists():
        o = Leitor(a.original)
        erros += [f"A REGUA difere do comprado: {x}" for x in nevoa(o, LA) + seca(o, LA)]
    else:
        print("sem o Icewind Dale comprado: so os numeros anotados aqui")
    print(*(erros or ["Nevoa da Morte e Abi-Dalzim: como no original"]), sep="\n")
    return int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
