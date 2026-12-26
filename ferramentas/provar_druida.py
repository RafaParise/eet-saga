#!/usr/bin/env python3
"""provar_druida.py - P94 e P199, numa COPIA com o componente 1380: o druida soma as formas e resistencias do Baldur's Gate as do Icewind Dale?

subir    os quatro tipos de druida sobem pela tela do jogo ate 7, 18 e 24 e recarregam: formas (7) e +10% de resistencia (18, 21 e 24) so de quem o original da, sem dobrar, com as do Icewind Dale no lugar
formas   um druida 24 vira Urso Marrom > Urso Polar > Lobo > Urso Negro > Lobo da Neve e volta a ser gente: a cada passo a garra na mao e SO a da forma nova, e no fim nenhuma
Uso: python3 ferramentas/provar_druida.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~4 min)   Saida 0 = tudo certo; 1 = defeito; 2 = sem prova
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_kits_livro as k  # noqa: E402
import provar_volta as v  # noqa: E402
from fontes_classes import poderes  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

DRUIDA, XP, NIVEIS = 11, (35001, 3450001, 4700001), (7, 18, 24)
TIPOS = (("clabdr01", 0), ("clabdr02", 0x4010), ("clabdr03", 0x4011), ("clabdr04", 0x4012))
FORMAS = (("SPCL611", "BRBRP"), ("CDIDRPB", "CDIA481"), ("SPCL612", "WOLFM"), ("SPCL613", "BRBLP"), ("CDIDRWW", "UVFWW"))
GARRAS = {g for _, g in FORMAS}
VOLTA = "SPINHUM"


def armas(ficha):
    """as garras de forma que a ficha do save carrega"""
    o, n = struct.unpack_from("<II", ficha, 0x2BC)
    return sorted({x for i in range(n) if (x := v.c.txt(ficha[o + 20 * i:o + 20 * i + 8]).upper()) in GARRAS})


def em_ordem(gams):
    """um save por passo, pelo relogio do jogo: com o PC cheio a copia do passo 5 ja trazia o save do 6 (26/12)"""
    return [g for _, g in sorted({struct.unpack_from("<I", g, 8)[0]: g for g in gams}.items())]


def fases_formas():
    e, quem = p.r.eval_, f"{v.MARCA}0"
    out = []
    for m in [m for m, _ in FORMAS] + [VOLTA]:
        out += [(4000, e(f'ActionOverride("{quem}",ReallyForceSpellRES("{m}",Myself))')), (4500, f"uvLog('virou {m}') " + e("SaveGame(1)"))]
    return out + [(500, "uvLog('fim')")]


def conferir_formas(lidas):
    """lidas = [garras na ficha] por passo"""
    return [f"{m}: na mao {tem}, esperava {[g] if g else []}" for (m, g), tem in zip((*FORMAS, (VOLTA, None)), lidas) if tem != ([g] if g else [])]


def subir(a, l):
    d = {t: (poderes(l.ler(t, "2da").decode("latin-1")), []) for t, _ in TIPOS}
    ap = {f"AP_SPCL92{n}": k.duram(l.ler(f"spcl92{n}", "spl")) for n in (5, 6, 7)}
    k.DO_KIT = ("AP_SPCL92",)
    pc.CASOS = tuple((t, DRUIDA, cod << 16, (0, 1), XP, tuple(((n,),) for n in NIVEIS)) for t, cod in TIPOS)
    pc.PARTIDAS = ((0, 1, 2, 3),)
    pc.CERTO = "os quatro druidas sobem com o que o Baldur's Gate e o Icewind Dale dao, somado e sem dobrar"

    def conferir(i, n, _med, ficha):
        t, nivel = pc.CASOS[i][0], NIVEIS[min(n, 2)]
        ruim = [] if ficha[0x234] == nivel else [f"nivel {ficha[0x234]}, esperava {nivel}"]
        return [f"{t}, {pc.PARADAS[n]}: {x}" for x in ruim + k.erros(ficha, nivel, *d[t], ap)]
    pc.conferir = conferir
    return pc.main([str(a.copia), str(a.destino / "subir"), "--base", str(a.base), "--equipe", str(a.equipe), "--sem-depuracao"] + (["--so-comparar"] if a.so_comparar else []))


def formas(a):
    destino = a.destino / "virar"
    if not a.so_comparar:
        pasta = destino / "base"
        shutil.rmtree(destino, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2)
        gam = v.gam_de(pasta)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, pc.nua(ficha, DRUIDA, 0, (24, 1)))]))
        passos = " ".join(f"log:UVREF.virou.{m} espera:2 foto:{i}-{m.lower()} saves:s{i},{i}" for i, m in enumerate([m for m, _ in FORMAS] + [VOLTA], 1))
        p.rodar(a.copia, destino, {"formas": fases_formas()}, {"formas": passos + " log:UVREF.fim"}, base={"formas": pasta})
    saves = em_ordem(v.gam_de(x).read_bytes() for x in (destino / "formas").glob("s[0-9]*/000000001-*"))
    if len(saves) != len(FORMAS) + 1:
        print(f"SEM PROVA: {len(saves)} saves diferentes, esperava {len(FORMAS) + 1}")
        return 2
    lidas = [armas({v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(g)}[f"{v.MARCA}0"]) for g in saves]
    print("garras por passo:", lidas)
    ruim = conferir_formas(lidas)
    print(*ruim or ["cada forma troca a anterior, e ele volta a ser gente"], sep="\n")
    return int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.copia)
    if b"SPCL611" not in l.ler("clabdr01", "2da").upper():
        print("falta o componente 1380")
        return 2
    return max(formas(a), subir(a, l))


if __name__ == "__main__":
    sys.exit(main())
