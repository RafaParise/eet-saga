#!/usr/bin/env python3
"""provar_cena_alameda.py - P168, numa COPIA: a cena da saida da masmorra de Irenicus na Alameda de Waukeen (a restaurada, ARESTORATIONP #13) toca inteira e devolve o jogo

A prova da passagem pula essa cena. Aqui ela comeca pelo mesmo roteiro da porta (cut01) e ninguem aperta Esc: sao sete roteiros em corrente (cut01, a, b, c, d, e/f, g), e cada um so chama o seguinte se
os atores dele existirem e obedecerem. O ultimo liga CutScene01 = 5 na AR0700; quem pula a cena passa por outro caminho e deixa BD_CUTSCENE_BREAKABLE em 0 sem os sete.
Uso: python3 ferramentas/provar_cena_alameda.py COPIA DESTINO [--so-comparar]     (~3 min: a cena corre de verdade)
Saida 0 = a corrente chegou ao fim, a equipe esta na Alameda e nenhum ator da cena ficou para tras; 1 = parou no meio ou deixou resto; 2 = sem prova.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
from lojas_itens import res  # noqa: E402
from provar_desfile import areas_do_sav, onde_parou  # noqa: E402

E = p.r.eval_
ALAMEDA, ATORES = "ar0700", {"csiren", "csimoen", "csgayl", "csthief1", "csthief2", "csthief3", "csthief4", *(f"cscowl{n}" for n in range(1, 10))}

# na cena o relogio da prova PARA: 'acabou' sai antes dela e o 'fim' so depois. Cada espera vale 40 s e as repetidas somam (26/12: com uma so, a prova desistiu com os magos ainda falando)
PASSOS = "log:UVREF.comecou " + (p.FIM + " ") * 12 + "saves:s,1"


def fases():
    return [(9000, E('SetGlobal("UVP168C","GLOBAL",1)')), (1500, "uvSolta() uvLog('comecou') " + E("StartCutSceneMode()") + " " + E('StartCutSceneEx("cut01",FALSE)')),
            (3000, "uvLog('acabou')"), (6000, "uvSolta() " + E("SaveGame(1)")), (300, "uvLog('fim')")]


def variaveis(are):
    o, n = struct.unpack_from("<II", are, 0x88)
    return {res(are[o + 84 * k:o + 84 * k + 32]).upper(): struct.unpack_from("<i", are, o + 84 * k + 0x28)[0] for k in range(n)}


def gente(are):
    """nomes de arquivo de quem esta na area"""
    o, n = struct.unpack_from("<IH", are, 0x54)
    return {res(are[o + 0x110 * k + 0x80:o + 0x110 * k + 0x88]).lower().lstrip("*") for k in range(n)}


def julgar(areas, lugar):
    are = areas.get(ALAMEDA)
    if are is None:
        return ["a Alameda nao esta no save"]
    fase, sobra = variaveis(are).get("CUTSCENE01", 0), sorted(gente(are) & ATORES)
    return ([] if fase == 5 else [f"a cena parou no passo {fase} de 5"]) + ([] if lugar == ALAMEDA else [f"a equipe esta em {lugar}"]) + ([f"ator que ficou: {', '.join(sobra)}"] if sobra else [])


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        linhas = p.rodar(a.copia, a.destino, {"alameda": fases()}, {"alameda": PASSOS}, base=a.base, ganchos={**pe.GANCHOS, **p.CAPITULO}, juntos=1, extra=pe.AJUDA, prazo=700)["alameda"]
        print(*(x for x in linhas if x.startswith(("nao veio", "ERRO"))), sep="\n")
    s = next((a.destino / "alameda/s").glob("000000001*"), None)
    if not s:
        print("SEM PROVA: a partida nao gravou")
        return 2
    z = julgar(areas_do_sav((s / "BALDUR.SAV").read_bytes()), onde_parou((s / "BALDUR.gam").read_bytes()))
    print("cena da Alameda: " + ("certa, os sete roteiros ate o fim" if not z else "; ".join(z)))
    return int(bool(z))


if __name__ == "__main__":
    sys.exit(main())
