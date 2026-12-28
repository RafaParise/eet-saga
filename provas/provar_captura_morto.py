#!/usr/bin/env python3
"""provar_captura_morto.py - P283, numa COPIA com o 1650: o convidado que morreu antes da captura (Dragonspear > BG2) acaba como um dos seis que morreu.

E a partida da provar_captura_convidado.py da EET com dois mortos logo antes do roteiro da passagem (K#TELBGT): o Coran, 8o da equipe, e o UVT4, um dos seis, de regua.
No jogo, quem morre larga tudo no chao: morto tem 0 itens na ficha, e a pilha fica na area. Conta tambem o que sobra dessas pilhas depois da passagem, dos dois.
Uso: python3 provar_captura_morto.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = os dois mortos iguais em tudo; 1 = o convidado diferente; 2 = sem prova
"""
import struct
import sys
import zlib
from pathlib import Path

import provar_ida_ao_vale as ida

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_captura_convidado as cap  # noqa: E402

originais, REGUA = cap.fases, "UVT4"
MARCA = {"CORAN": cap.ITEM, REGUA: "AMUL25"}  # um item que so o dono larga ali


def fases():
    """a mesma partida, com as mortes junto da ultima ordem antes do save"""
    fs = originais()
    i = next(i for i, x in enumerate(fs) if "uvQuem('dois')" in x[2])
    return [*fs[:i], (5000, True, fs[i][2] + " " + " ".join(cap.r.eval_(f'Kill("{q}")') for q in MARCA)), *fs[i + 1:]]


def ler(save):
    """{mortos: {nome: (dentro da equipe?, area, alianca, itens)}, chao: {area: copias do item da prova}}"""
    g = cap.v.gam_de(save).read_bytes()
    mortos, chao, k = {}, {}, 8
    for dentro, desloc in ((True, 0x20), (False, 0x30)):
        o, n = struct.unpack_from("<II", g, desloc)
        for q in range(o, o + 352 * n, 352):
            co, _ = struct.unpack_from("<II", g, q + 4)
            nome = cap.p.c.txt(g[co + 0x280:co + 0x2A0]).upper()
            if nome in MARCA and struct.unpack_from("<I", g, co + 0x20)[0] & 0x800:
                mortos[nome] = (dentro, cap.p.c.txt(g[q + 0x18:q + 0x20]).upper(), g[co + 0x270], struct.unpack_from("<I", g, co + 0x2C0)[0])
    b = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes()
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = cap.p.c.txt(b[k + 4:k + 4 + t]).upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome.endswith(".ARE"):
            a = zlib.decompress(b[k:k + c])
            io, n = struct.unpack_from("<I", a, 0x78)[0], struct.unpack_from("<H", a, 0x76)[0]
            chao[nome[:-4]] = {"itens": n, **{q: sum(a[io + 20 * j:io + 20 * j + 8].split(b"\0")[0].upper() == i.encode() for j in range(n)) for q, i in MARCA.items()}}
        k += c
    return {"mortos": mortos, "chao": chao}


def comparar(a, z):
    if set(a["mortos"]) != set(MARCA) or any(x[3] for x in a["mortos"].values()) or not all(sum(x[q] for x in a["chao"].values()) for q in MARCA):
        return [f"SEM PROVA: antes os dois deviam estar mortos, sem nada, com as coisas no chao: {a}"]
    if not any(x.startswith("AR06") for x in z["chao"]):
        return [f"SEM PROVA: a passagem nao chegou ao BG2: {sorted(z['chao'])}"]
    ruim = []
    c, u = (z["mortos"].get(q) for q in MARCA)
    if not c or not u or (c[0], c[1], c[3]) != (u[0], u[1], u[3]):
        ruim.append(f"o convidado morto devia acabar como o morto da equipe (na equipe?, area, itens): {c} e {u}")
    fc, fu = (sum(x[q] for x in z["chao"].values()) > 0 for q in MARCA)
    if fc != fu:
        ruim.append(f"a pilha de um ficou e a do outro nao: convidado {fc}, equipe {fu}")
    return ruim


def main(argv):
    pastas = [x for x in argv if not x.startswith("-")]
    if len(pastas) != 2:
        print(__doc__)
        return 2
    cap.fases = fases
    cap.main([*argv, "--base", str(ida.BASE), "--equipe", str(ida.equipe())])  # joga; a comparacao dela e de convidado vivo, a daqui e outra
    registro = Path(pastas[1]) / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    s = [cap.v.ultimo(Path(pastas[1]) / "partida" / n) for n in cap.PARADAS]
    if not all(s):
        print("SEM PROVA: a partida nao gravou os dois saves")
        return 2
    a, z = map(ler, s)
    print("---- mortos\nantes", a, "\nbg2", z)
    ruim = comparar(a, z)
    if not any(sum(x[q] for x in z["chao"].values()) for q in MARCA):
        print("AVISO: as pilhas dos dois sumiram do chao na passagem")
    print(*ruim or ["o convidado morto acaba como um dos seis mortos"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
