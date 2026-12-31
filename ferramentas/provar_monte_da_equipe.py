#!/usr/bin/env python3
"""provar_monte_da_equipe.py - P381, numa COPIA com o componente 2660: o monte do chao do Black Pits 1 e o dos seis so quando os seis estao na equipe, e nunca ha dois.

Monta o save de cada caso com as fichas prontas da copia (characters/*.chr), leva a equipe a oh9310, clica no monte e grava. Quem diz qual monte ficou ligado e o save que o motor escreveu.
  seis     os seis dele, em outra ordem que a da lista: liga o UVSEISMO e desliga o UVARSEN
  cinco    cinco deles e um guerreiro do jogo com o NOME do sexto na tela: fica o do 730 (a ficha manda, nao o nome)
Uso: python3 provar_monte_da_equipe.py COPIA DESTINO [--casos seis,cinco] [--so-ler]     (~1,5 min cada; usar o eet-vaga.sh)
Saida 0 = certo nos dois e a tela do monte abriu; 1 = monte errado; 2 = faltou save. As fotos (chao, monte) tem de ser olhadas.
Depois da primeira luta o faxineiro do jogo (bpgarb.bcs) apaga do chao, montes tambem, uma dagg01, blun01, sw1h07, staf01, bow05 e arow01: por isso a prova deixa a arena parada (BPINTRO 99, BATTLE_COMPLETE -1), e os dois montes tem de sair com todas as pecas.
"""
import argparse
import re
import struct
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_arsenal as ca  # noqa: E402
import gerar_itens_da_equipe as g  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_monte as pm  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

DELES = ("OGBERSER", "OFSORCER", "OBBLADE", "OEPRIEST", "OCTOTEMI", "ODSHADOW")
CASOS = {"seis": DELES, "cinco": (*DELES[:5], "BGFIGHT")}
LIGADO = {"seis": g.MONTE, "cinco": "UVARSEN"}
PASSOS = f"log:UVREF.fase.3[.] log:UVREF.fase.5[.] log:UVREF.pronto foto:chao clique:640,360 log:UVREF.saque foto:monte log:UVREF.gravou saves:save,1 {p.FIM}"


def ficha(copia, nome):
    """(nome na tela, CRE) do .chr"""
    d = next(f for f in (copia / "characters").iterdir() if f.name.lower() == f"{nome}.chr".lower()).read_bytes()
    o, n = struct.unpack_from("<II", d, 0x28)
    return d[8:0x28], d[o:o + n]


def com_equipe(gam, gente):
    """o save com esta equipe [(nome, CRE)]; o lugar e o resto de cada um vem do Player1 do save. As fichas e a lista nova vao para o fim: nada do que existe anda"""
    d = bytearray(gam)
    o, _ = struct.unpack_from("<II", d, 0x20)
    molde, lista = bytes(d[o:o + 0x160]), bytearray()
    for i, (nome, cre) in enumerate(gente):
        m = bytearray(molde)
        struct.pack_into("<HHII", m, 0, int(i == 0), i, len(d), len(cre))
        x, y = struct.unpack_from("<HH", m, 0x20)
        struct.pack_into("<HH", m, 0x20, x + 24 * (i % 3), y + 20 * (i // 3))
        m[0xC0:0xE0] = nome[:32].ljust(32, b"\0")
        d += cre
        lista += m
    struct.pack_into("<II", d, 0x20, len(d), len(gente))
    return bytes(d + lista)


def do_sav(sav, nome):
    """um arquivo de dentro do BALDUR.SAV"""
    k = 8
    while k < len(sav):
        t, = struct.unpack_from("<I", sav, k)
        n = sav[k + 4:k + 4 + t].split(b"\0")[0].decode("latin-1").lower()
        _, junto = struct.unpack_from("<II", sav, k + 4 + t)
        if n == nome:
            return zlib.decompress(sav[k + 12 + t:k + 12 + t + junto])
        k += 12 + t + junto
    return b""


def montes(are):
    """{monte: (ligado, quantos itens)}"""
    co, cn = struct.unpack_from("<IH", are, 0x70)
    out = {}
    for c in range(co, co + 192 * cn, 192):
        n = are[c:c + 32].split(b"\0")[0].decode("latin-1").upper()
        if n in ("UVARSEN", g.MONTE):
            out[n] = (not struct.unpack_from("<I", are, c + 0x28)[0] & 0x20, len(ca.monte(are, n)))
    return out


def fases(x, y):
    e = pm.E
    parada = e('SetGlobal("BPINTRO","GLOBAL",99)') + " " + e('SetGlobal("BATTLE_COMPLETE","GLOBAL",-1)')  # a arena quieta: sem a abertura, a luta nem o faxineiro
    antes = pm.fases("oh9310", x, y)[:5]
    return [antes[0], (1500, parada), *antes[1:], (5000, "uvLog('pronto')"), (4000, pm.ABERTO), (1500, "Infinity_PopMenu('WORLD_CONTAINER')"), (1500, e("EndCutSceneMode()")), (4000, e("SaveGame(1)")), (1000, "uvLog('gravou')"), (500, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-ler", action="store_true", help="julga a partida que ja esta em DESTINO")
    a = ap.parse_args(argv)
    casos = a.casos.split(",")
    r = {c: re.findall(r"UVREF (.*)", (a.destino / c / "jogo.log").read_text(errors="replace")) for c in casos} if a.so_ler else jogar(a.copia, a.destino, casos)
    return julgar(a.destino, casos, r, {n: q for n, (_, q) in montes(Leitor(a.copia).ler("oh9310", "are")).items()})


def jogar(copia, destino, casos):
    x, y = pm.monte(Leitor(copia), "oh9310")
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        base = {}
        for c in casos:
            gente = [ficha(copia, n) for n in CASOS[c]]
            if c == "cinco":
                gente[5] = (ficha(copia, DELES[5])[0], gente[5][1])
            base[c] = Path(t) / c / "000000007-Prova"
            base[c].mkdir(parents=True)
            for f in p.BASE.iterdir():
                (base[c] / f.name).write_bytes(com_equipe(f.read_bytes(), gente) if f.name.lower() == "baldur.gam" else f.read_bytes())
        return p.rodar(copia, destino, {c: fases(x, y) for c in casos}, dict.fromkeys(casos, PASSOS), base=base, juntos=1)


def julgar(destino, casos, r, inteiro):
    pior = 0
    for c in casos:
        sav = next(iter(sorted((destino / c / "save").glob("000000001-*/BALDUR.SAV"))), None)
        are = do_sav(sav.read_bytes(), "oh9310.are") if sav else b""
        saque = next((z.split()[-1] in ("true", "1") for z in r[c] if z.startswith("saque ")), False)
        if not are:
            print(f"{c}: SEM SAVE", *(z for z in r[c] if re.match("ERRO|nao", z)), sep="\n   ")
            pior = 2
            continue
        m = montes(are)
        certo = saque and len(m) == 2 and [n for n, (liga, _) in m.items() if liga] == [LIGADO[c]] and all(q == inteiro[n] for n, (_, q) in m.items())
        print(f"{c}: {'certo' if certo else 'ERRADO'}: {m}, tela do monte {'abriu' if saque else 'NAO abriu'}")
        pior = max(pior, int(not certo))
    return pior


if __name__ == "__main__":
    sys.exit(main())
