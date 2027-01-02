#!/usr/bin/env python3
"""provar_chegadas_siege.py - P82, numa COPIA: no Siege, quem ja foi da equipe no BG1 e saiu chega onde o jogo o espera, ou some na chegada como a Imoen do epilogo? (telemetria, 02/01/2027)

Edwin e Baeloth (BD1000), Dorn e Khalid (BD2000), Neera (BD2100), Rasaad (BD7000) e Jaheira (BD7100): a area faz MoveGlobal, um SmallWait, e so depois troca o roteiro. O roteiro do BG1
se apaga depois do capitulo 7 quando falta a marca K#PartySoD, e para eles ninguem poe a marca. Esse caminho so existe para quem ja entrou na equipe (BeenInParty).
Uma partida: no capitulo 7 cada um entra na equipe e sai; a equipe passa por uma area neutra, grava (os sete vivos na lista), vira capitulo 8 e visita as cinco areas; grava de novo.
Quem decide e o save: no lugar com o roteiro do Siege = chegou; sem area, no ponto exato da chegada e com o roteiro antigo = apagado; qualquer outra coisa nao prova nada.
Uso: python3 ferramentas/provar_chegadas_siege.py COPIA DESTINO [--so-comparar]      (~4 min, pela eet-vaga.sh)
Saida 0 = os sete chegaram; 1 = algum foi apagado na chegada; 2 = algum sem prova.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imoen_no_save as de  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_gatilhos_iwd as i  # noqa: E402
from provar_imoen_epilogo import FOLGA, poe, rapidos, vai  # noqa: E402

E = i.E
CHEGA = {"EDWIN": ("BD1000", (1611, 2308)), "BAELOTH": ("BD1000", (1963, 398)), "DORN": ("BD2000", (1545, 3215)), "KHALID": ("BD2000", (2900, 1310)),
         "NEERA": ("BD2100", (1715, 1185)), "RASAAD": ("BD7000", (2050, 1500)), "JAHEIRA": ("BD7100", (3595, 295))}
NEUTRA = "BD4600"  # sem cena nem inimigo (provar_imoen_epilogo, CAMINHO)


def fases():
    out = [(300, "uvSempreUltima = true " + poe(SPRITE_IS_DEADSAREVOK=1, CHAPTER=7))] + vai("BG0108", 700, 480) + i.IMORTAL
    for n in CHEGA:  # um por vez: a equipe tem seis lugares
        out += [(1500, E(f'MoveGlobal("BG0108","{n}",[720.520])')), (1500, E(f'ActionOverride("{n}",JoinParty())')), (3000, E(f'ActionOverride("{n}",LeaveParty())'))]
    out += [(3000, f"uvC:MoveToArea('{NEUTRA}')"), (12000, E("SaveGame(1)"))]
    areas = dict.fromkeys(a for a, _ in CHEGA.values())
    for k, a in enumerate(areas):
        out += [(4000, (poe(CHAPTER=8) + " " if not k else "") + f"uvC:MoveToArea('{a}')"), (12000, f"uvLog('visita {a} capitulo ' .. uvLe('CHAPTER'))")]
        if k == len(areas) - 2:  # a ultima (BD7100) abre uma cena, e em cena pode nao gravar: o save daqui ja julga os outros seis
            out += [(4000, E("SaveGame(1)"))]
    out += [(4000, E("SaveGame(1)"))]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(FOLGA, "uvLog('fim')")]


def passos():
    """cada area tem a SUA espera: ate 02/01/2027 as cinco esperavam a mesma frase, a primeira visita satisfazia todas e sobravam 80 s para as outras quatro"""
    areas = list(dict.fromkeys(a for a, _ in CHEGA.values()))
    return " ".join([f"log:UVREF.visita.{areas[0]}"] * 5 + [f"log:UVREF.visita.{a}" for a in areas[1:] for _ in "12"] + [p.FIM, p.FIM, "saves:s1,1", "foto:fim"])


def julga(nome, antes, depois):
    """('chegou' | 'apagado' | 'sem prova', o que se viu) pelas criaturas com esse nome no save neutro e no do fim"""
    area, ponto = CHEGA[nome]
    if not any(c["onde"] == "fora da equipe" for c in antes):
        return "sem prova", "nao estava na lista antes das visitas"
    c = next((c for c in depois if c["onde"] == "fora da equipe"), None)
    if not c:
        return "sem prova", "saiu da lista"
    viu = f"{c['area'] or 'sem area'} {c['ponto']}, roteiro {c['roteiro']}"
    if c["area"].upper() == area and c["roteiro"].upper().startswith("BD"):
        return "chegou", viu
    if not c["area"] and tuple(c["ponto"]) == ponto and not c["roteiro"].upper().startswith("BD"):
        return "apagado", viu
    return "sem prova", viu


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so-comparar", action="store_true")
    o = a.parse_args(argv)
    if not o.so_comparar:
        for x in p.rodar(o.copia, o.destino, {"sete": fases()}, {"sete": passos()}, ganchos={**i.pe.GANCHOS, **p.CAPITULO}, juntos=1,
                         extra=i.pe.AJUDA + i.ULTIMA)["sete"]:
            if x.startswith(("ERRO", "nao", "visita")):
                print(" ", x)
    saves = rapidos(o.destino / "sete")
    if len(saves) < 2:
        print(f"SEM PROVA: {len(saves)} saves, esperava 2")
        return 2
    viu = {n: julga(n, de.procura(saves[0], n), de.procura(saves[-1], n)) for n in CHEGA}
    for n, (q, por) in viu.items():
        print(f"{n}: {q} ({por})")
    todos = {q for q, _ in viu.values()}
    return 1 if "apagado" in todos else 2 if "sem prova" in todos else 0


if __name__ == "__main__":
    sys.exit(main())
