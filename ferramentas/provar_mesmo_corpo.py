#!/usr/bin/env python3
"""provar_mesmo_corpo.py - P377, componente 2650, em partida numa COPIA: cada corpo novo aparece, com a arma na mao, e anda como o corpo do Icewind Dale que ele substitui.

Numero igual no ini nao basta: um corpo do tipo 7000 com passo 7 chegou junto do homem, que tem 9 (medida do 2640, 30/12/2026). Por isso o velho e o novo andam na MESMA partida.
A chegada so e vista em degraus de ~0,6 s (as 29 chegadas de 30/12: 4,2 4,8 5,6 6,6 8,2...): numa reta de 4 a 5 s, diferenca menor que ~14% nao aparece. O gemeo sem o ajuste erraria de 29 a 75%, e isso aparece.
Quem anda e a ficha do jogo, com os itens dela, sem os roteiros. Se a copia ainda nao tem o 2650, os corpos novos entram so durante a prova, pela mesma regra do componente.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_mesmo_corpo.py COPIA DESTINO [--so-comparar] [--so A,B,C]     3 partidas, ~1 min e meio cada
Saida 0 = todo corpo novo a menos de 8% do velho; 1 = algum fora; 2 = sem prova. A arma na mao se ve na foto DESTINO/passo-X/anda*.png: olhar.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesma_aparencia as ma  # noqa: E402
import mesmo_corpo as mc  # noqa: E402
import provar_passo as pp  # noqa: E402

HOMEM, ERRO = pp.HOMEM, 0.08
# a primeira pista e o homem; a ultima encosta (provar_passo.py), e por isso e outro homem, que nao conta
PARTIDAS = {"A": [("elemeart", 0xE24B), ("elemeart", 0x7F6B), ("elemfire", 0x7F6C)],
            "B": [("sawarsp", 0xE261), ("sawarsp", 0x7F6E), ("sarguard", 0x7F6F)],
            "C": [("giantfir", 0xE24E), ("giantfir", 0x7F6D), ("tanarri", 0xE091)]}
REGUA = {0x7F6B: 0xE24B, 0x7F6C: 0xE24B, 0x7F6D: 0xE24E, 0x7F6E: 0xE261, 0x7F6F: 0xE261, 0xE091: 0xE261}  # corpo novo: o velho de mesmo passo e mesmo tipo do seu


def andarilho(b, num, nome):
    """a ficha com outro corpo, neutra, sem roteiro nem conversa; os itens ficam"""
    b = bytearray(b)
    struct.pack_into("<I", b, 0x28, num)
    b[0x248:0x270] = bytes(40)
    b[0x23F], b[0x240], b[0x270] = 20, 0, 128
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    b[0x2CC:0x2D4] = bytes(8)
    return bytes(b)


def ini_novo(gemeo, velho):
    """o ini que o componente faz: o do gemeo com o passo, o circulo e o espaco do velho"""
    m = mc.ler_ini(velho)
    for x in mc.MEDIDAS:
        gemeo, n = re.subn(rf"^{x}=\d+", f"{x}={m[x]}", gemeo, flags=re.M)
        assert n == 1, x
    return gemeo


def julgar(tempos):
    """tempos: {partida: {corpo: ms, "homem": ms}} -> [(certo ou None, texto)]"""
    p = {c: 9 * t["homem"] / ms for t in tempos.values() if t.get("homem") for c, ms in t.items() if c != "homem"}
    out = []
    for novo, velho in REGUA.items():
        if novo not in p or velho not in p:
            out.append((None, f"0x{novo:04x}: {'ele' if novo not in p else f'0x{velho:04x}'} nao chegou"))
        else:
            out.append((abs(p[novo] / p[velho] - 1) <= ERRO, f"0x{novo:04x} anda a {p[novo]:.2f}; 0x{velho:04x}, o de antes, a {p[velho]:.2f}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so", default="A,B,C")
    a = ap.parse_args(argv)
    q, l = pp.q, pp.Leitor(a.copia.resolve())
    over = a.copia.resolve() / "override"
    if not a.so_comparar:
        n = {v: k for k, v in ma.ids(l, "animate").items()}
        novos = {over / f"{c:04x}.ini": ini_novo(pp.corpo(l, n[g]), pp.corpo(l, n[g + "_IWD"])).encode("latin1") for g, c in mc.NOVOS.items() if not pp.corpo(l, c)}
        molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
        homem = struct.pack("<I", HOMEM)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        area = q.v.c.txt((g := gam.read_bytes())[struct.unpack_from("<I", g, 0x20)[0] + 0x18:][:8]).lower()
        gam.write_bytes(q.mm.forte(g))
        d = l.ler(area, "are")
        o, k = struct.unpack_from("<IH", d, 0x54)
        retas = pp.pistas(pp.pl.ler_busca(l.ler(area + "sr", "bmp")), [struct.unpack_from("<HH", d, o + 272 * i + 0x20) for i in range(k)], 5)
        for x in a.so.split(","):
            postos = dict(novos)
            for i in (0, 4):
                postos[over / f"uvpas{i:02}.cre"] = q.bicho(molde, f"uvpas{i:02}", ficha={0x28 + k: z for k, z in enumerate(homem)})
            for i, (ficha, num) in enumerate(PARTIDAS[x], 1):
                postos[over / f"uvpas{i:02}.cre"] = andarilho(l.ler(ficha, "cre"), num, f"uvpas{i:02}")
            ls = q.p.rodar(a.copia, a.destino, {f"passo-{x}": pp.fases(retas)}, {f"passo-{x}": "log:UVREF.andando espera:1 foto:anda1 espera:2 foto:anda2 log:UVREF.fim"}, base=base, juntos=1, postos=postos)[f"passo-{x}"]
            (a.destino / f"linhas-{x}.txt").write_text("\n".join(ls))
    tempos = {}
    for x, casos in PARTIDAS.items():
        f = a.destino / f"linhas-{x}.txt"
        ls = f.read_text().splitlines() if f.exists() else []
        print(*(f"{x}: {y}\n" for y in ls if y.startswith(("ERRO", "nao"))), sep="", end="")
        ch = pp.chegadas(ls)
        tempos[x] = {c: ch[i] for i, c in enumerate(["homem", *(c for _, c in casos)]) if i in ch}
    fim = julgar(tempos)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'FORA':9} {texto}")
    return 2 if any(ok is None for ok, _ in fim) else int(any(not ok for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
