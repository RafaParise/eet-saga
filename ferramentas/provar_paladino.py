#!/usr/bin/env python3
"""provar_paladino.py - P96, numa COPIA: a Protecao contra o Mal do paladino (SPCL213) e por toque e dura 60 s, como no BG1 e no BG2.

O primeiro companheiro lanca no segundo. Confere no save: logo depois, o segundo tem os efeitos e quem lancou nao; 65 s depois, ninguem tem.
Uso: python3 ferramentas/provar_paladino.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]   (~1 min 40 s: os 60 s da magia correm de verdade)
Saida 0 = certo; 1 = efeito em quem nao devia, ou que nao acaba; 2 = a partida nao acabou.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_volta as v  # noqa: E402

MAGIA, QUEM, ALVO = "SPCL213", f"{v.MARCA}0", f"{v.MARCA}1"
E = p.r.eval_
FASES = [(1500, E(f'ActionOverride("{QUEM}",JumpToObject("{ALVO}"))')), (6000, E(f'ActionOverride("{QUEM}",ForceSpellRES("{MAGIA}","{ALVO}"))')),
         (4000, "uvLog('magia') " + E("SaveGame(1)")), (31000, "uvLog('meio')"), (31000, "uvLog('espera')"), (5000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def efeitos(ficha, magia=MAGIA):
    """os numeros dos efeitos que a magia deixou na ficha do save"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    passo, op, fonte = (264, 8, 0x8C) if ficha[0x33] else (48, 0, 0x14)
    return sorted({struct.unpack_from("<H", ficha, i + op)[0] for i in range(o, o + n * passo, passo) if ficha[i + fonte:i + fonte + 8].split(b"\0")[0].decode("latin1").upper() == magia})


def equipe(save):
    """{nome interno: efeitos da magia}"""
    return {c[0x280:0x2A0].split(b"\0")[0].decode("latin1"): efeitos(c) for _, c in v.criados(v.gam_de(save).read_bytes())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes())[:2]))
        r = p.rodar(a.copia, a.destino, {"toque": FASES}, {"toque": "log:UVREF.magia foto:magia log:UVREF.meio log:UVREF.espera log:UVREF.fim saves:fim,2 foto:fim"}, base={"toque": pasta})
        print(*(x for x in r["toque"] if x.startswith("ERRO")), sep="\n", end="")
    saves = sorted((a.destino / "toque/fim").glob("000000001-*"), key=lambda x: struct.unpack_from("<I", v.gam_de(x).read_bytes(), 8)[0])
    if len(saves) < 2:
        print(f"SEM PROVA: {len(saves)} save(s)")
        return 2
    logo, depois = equipe(saves[0]), equipe(saves[-1])
    print(f"logo depois: {logo}\n65 s depois: {depois}")
    certo = {100, 219} <= set(logo.get(ALVO, ())) and not logo.get(QUEM, [1]) and not any(set(x) & {100, 219} for x in depois.values())
    print("certo: o tocado fica protegido, quem lancou nao, e acaba" if certo else "ERRADO")
    return int(not certo)


if __name__ == "__main__":
    sys.exit(main())
