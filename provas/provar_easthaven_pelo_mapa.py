#!/usr/bin/env python3
"""provar_easthaven_pelo_mapa.py - numa COPIA: com o Hjollder MORTO, quem venceu o Icewind Dale 1 vai de Kuldahar a taverna do Luth (ID1006) pelo mapa do mundo, com o mouse, e volta? (P284; pc-linux, 27/12/2026)

Usa vitoria_no_hjollder.tph e saida_de_easthaven.tph. O mapa do mundo do save-base e trocado pelo da copia, como num jogo novo.
Uso: ~/.cache/eet-vaga.sh python3 provar_easthaven_pelo_mapa.py COPIA DESTINO [--so-comparar] [--so-fotos]      ~4 min
  --so-fotos: tira as fotos das bordas e do mapa, sem clicar no destino (para achar os pontos do clique)
Saida 0 = foi e voltou inteira; 1 = nao; 2 = sem prova
"""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path

import provar_vitoria_hjollder as h
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from provar_mapa import trocar_mapa  # noqa: E402

t, E = h.t, h.E
AQUI = Path(__file__).parent
PARADAS = (("casa", "ID2109"), ("easthaven", "ID1000"), ("taverna", "ID1006"), ("kuldahar", "ID2100"))
# na volta a borda e ao sul da saida do acampamento (to1200, y 2065 a 2210), que leva a outro lugar (leste/f4)
# em 1280x720, com a equipe no meio da tela: o fim da area cai em x 385 (Kuldahar) e 846 (Easthaven), visto em leste/f2. borda: (area, ponto da equipe, clique na borda); lugar: o destino no mapa do mundo; o ultimo, a borda de novo, ao lado da equipe (a camera andou: leste/f3), que abre o mapa. A faixa de viagem sao os ultimos 32 pontos da area, por dentro, e o grupo todo tem de chegar perto do ponto (CSearchBitmap::TRAVEL_WIDTH, CGameSprite::LeaveArea): os dois cliques ficam juntos e abaixo da equipe, porque em cima de alguem eles so o selecionam (leste/v1, v2)
# quem venceu ja viu a abertura de cada capitulo; sem isso Kuldahar para na tela do Prologo (f1, 27/12)
PASSADOS = {"IWD_CHAPTER": 6}
IDA, VOLTA = ("ID2100", "274.2119", "394,366", "62,300", "368,300"), ("ID1000", "3790.2360", "690,475", "918,215", "690,440")


def fases(so_fotos=False):
    salva = lambda n: [(1500, f"game:SelectAll() game:CenterOnGroupLeader() uvLog('{n}.') " + E("SaveGame(1)")), (5000, f"uvLog('{n} salva.')")]  # noqa: E731
    vai = lambda a: f"game:SelectAll() uvC:MoveToArea('{a}')"  # noqa: E731

    def borda(n, lado):
        area, onde, *_ = lado
        junta = " ".join(E(f"ActionOverride(Player{i},JumpToPoint([{onde}]))") for i in range(1, 7))
        # o relogio da prova anda com a interface a vista; com o mapa aberto ele para, e a fase longa cobre a viagem
        return [(3000, vai(area)), (9000, junta), (2500, f"game:SelectAll() game:CenterOnGroupLeader() uvLog('{n}.')"), (45000, f"uvLog('{n} passou')")]
    if so_fotos:  # so as duas bordas, ~1 min: sem convidados, sem a vitoria
        marca = " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in {**h.COMUM, **PASSADOS, "Move_To_HoW": 1}.items())
        return [(2000, marca + " " + E('RevealAreaOnMap("ID1000")') + " " + E('AddWorldmapAreaFlag("ID1000",VISIBLE_EXPLORABLE)') + " " + E('RevealAreaOnMap("ID2100")')), *borda("borda1", IDA)[:3], (15000, "uvLog('segue')"), *borda("borda2", VOLTA)[:3], (15000, "uvLog('fim')")]
    return [*t.extras(), (3000, E("ActionOverride(Player1,AddXPObject(Player1,60000))") + " " + " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in {**h.COMUM, **h.CASOS["fim"][0], **PASSADOS}.items())),
            (4000, "uvLog('parte') " + vai("ID1105")), (30000, E('ActionOverride("HJOLLDER",DestroySelf())')), *salva("casa"),
            *borda("borda1", IDA), *salva("easthaven"), (2000, E('SetGlobal("CDOpeningCut","ID1006",1)') + " " + vai("ID1006")), (14000, "uvLog('na taverna')"), *salva("taverna"),
            *borda("borda2", VOLTA), *salva("kuldahar"), (1000, "uvLog('fim')")]


def lua(so_fotos=False):
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases(so_fotos)) + "}\n"


def passos(so_fotos=False):
    log = lambda n, x="log": f"{x}:UVREF.{n}.salva[.] "  # noqa: E731

    def viaja(n, lado):
        s = f"log:UVREF.{n}[.] " * 3 + f"foto:{n} clique:{lado[2]} espera:9 foto:{n}-perto clique:{lado[4]} espera:4 foto:{n}-mapa "
        return s + ("tecla:Escape espera:1 " if so_fotos else f"clique:{lado[3]} espera:2 foto:{n}-marcado clique:WORLD_MAP/TRAVEL_BUTTON espera:12 foto:{n}-foi ")
    if so_fotos:
        return (t.v.ABRE + viaja("borda1", IDA) + "tecla:Escape " + viaja("borda2", VOLTA) + "log:UVREF.fim").split()
    return (t.v.ABRE + log("casa") * 3 + "foto:casa saves:casa,0 " + viaja("borda1", IDA) + log("easthaven") * 3 + "foto:easthaven saves:easthaven,0 "
            + log("taverna") * 3 + "foto:taverna saves:taverna,0 " + viaja("borda2", VOLTA) + log("kuldahar") * 3 + "foto:kuldahar saves:kuldahar,0 log:UVREF.fim").split()


def julgar(lido):
    if falta := [n for n, _ in PARADAS if n not in lido]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    ruim = []
    for n, area in PARADAS:
        x = lido[n]
        if x["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x['area']}, esperava {area}")
        elif fora := {k: a for k, a in x["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x["equipe"] != lido["casa"]["equipe"] or len(x["cinco"]) != 5:
            ruim.append(f"{n}: {x['equipe']} na equipe e {len(x['cinco'])} convidados e familiares, esperava 5 e 5")
    return ruim


def ler(destino):
    out = {}
    for n, _ in PARADAS:
        if s := t.v.ultimo(destino / "partida" / n):
            x = t.vi.pas.ler(s)
            out[n] = {"area": x["area"].upper(), "equipe": len(x["fichas"]), "cinco": {k: y["area"].upper() for k, y in t.os_cinco(t.p.ler(s)).items()}}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-fotos", action="store_true")
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        with tempfile.TemporaryDirectory() as tmp:
            os_dois = Path(tmp) / "os_dois.tph"
            os_dois.write_text("".join((AQUI / n).read_text(encoding="utf-8") for n in ("vitoria_no_hjollder.tph", "saida_de_easthaven.tph")), encoding="utf-8")
            r = rc.consertar(a.copia, os_dois, ["id1105", "id9603", "id2109", *h.CIDADE], juntos=("idlu2109.bcs",), outros=("worldmap.wmp", "id1000sr.bmp"))
            novos = {(n if "." in n else f"{n}.bcs"): b for n, (b, _t) in r.items() if b}
            base = Path(tmp) / "base"
            shutil.copytree(a.base, base)
            sav = next(x for x in base.iterdir() if x.suffix.lower() == ".sav")
            sav.write_bytes(trocar_mapa(sav.read_bytes(), novos["worldmap.wmp"]))
            a.base = base
            ov = a.copia / "override"
            ha = {x.name.lower(): x for x in ov.iterdir()}
            antes = {n: ha[n].read_bytes() if n in ha else None for n in novos}
            try:
                for n, b in novos.items():
                    ha.get(n, ov / n).write_bytes(b)
                t.p.jogar(a, lua(a.so_fotos), passos(a.so_fotos), 4)
            finally:
                for n, b in antes.items():
                    if b is not None:
                        ha[n].write_bytes(b)
                    else:
                        (ov / n).unlink(missing_ok=True)
    if a.so_fotos:
        print("fotos em", a.destino / "partida")
        return 0
    lido = ler(a.destino)
    for n, x in lido.items():
        print(f"{n}: {x['area']}, {x['equipe']} na equipe, {x['cinco']}")
    ruim = julgar(lido)
    print(*ruim or ["foi a taverna do Luth pelo mapa e voltou, sem o Hjollder"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
