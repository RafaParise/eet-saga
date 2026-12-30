#!/usr/bin/env python3
"""provar_ver_longe.py - P336, em partida: a Clarividencia (2290, parte 12) mostra AO VIVO um lugar ja explorado, com a criatura de la, recusa lugar virgem e, lancada pelo inimigo, nao abre o mapa.

Na BG2700, um ogro longe da equipe. 1: ela lanca com a area virgem e clica no ogro (o mapa nao aceita); ao sair, o mapa da regiao apareceu. 2: lanca de novo e clica (ve o ogro) e, no fim do prazo, a nevoa volta. 3: um inimigo lanca.
Uso: provar_ver_longe.py COPIA DESTINO [--arquivos PASTA] [--so-comparar]    ~3 min; --arquivos poe as .spl da pasta por cima durante a prova (copia sem o 2290)
Saida 0 = como o texto diz, lido nas fotos; 1 = diferente; 2 = falta foto.
"""
import argparse
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_invocados as pi  # noqa: E402
import provar_resistencias as q  # noqa: E402
E = pi.E
from PIL import Image, ImageChops, ImageStat  # noqa: E402
AREA, DE, LA = "BG2700", (4700, 1804), (1538, 484)
FOTOS = ("0antes", "1mapa", "1virgem", "1depois", "2mapa", "2vivo", "2acabou", "3inimigo")
NOMAPA = lambda p: f"{160 + round(p[0] * .1875)},{round(p[1] * .1875)}"  # BG2700 (5120x3840) na tela do mapa em 1280x720, medido na foto de 29/12


def fases():
    ve = lambda p: E(f"MoveViewPoint([{p[0]}.{p[1]}],INSTANT)")
    lanca = E('ActionOverride(Player1,ReallyForceSpellRES("spwi301",Myself))')
    return [(1500, "if not uvC then uvC = C or CLUAConsole:new() end"), (8000, f"game:SelectAll() uvC:MoveToArea('{AREA}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{DE[0]}.{DE[1]}]))")),
            (1500, E(f'ActionOverride(Player1,CreateCreature("uvlonge",[{LA[0]}.{LA[1]}],0))') + " " + ve(DE)), (3000, "uvLog('antes.')"),
            (3000, "uvLog('lanca1.') " + lanca), (3500, "uvLog('livre1.')"), (1000, ve(LA)), (3000, "uvLog('depois1.')"), (1000, ve(DE)),
            (3000, "uvLog('lanca2.') " + lanca), (12000, "uvLog('livre2.')"), (800, ve(LA)), (3000, "uvLog('acabou2.')"), (800, ve(DE)),
            (1500, E(f'ActionOverride(Player1,CreateCreature("uvlini",[{DE[0] + 90}.{DE[1]}],0))')), (3000, "uvLog('lanca3.') " + E('ActionOverride("uvlini",ReallyForceSpellRES("spwi301",Myself))')), (3000, "uvLog('fim3.')"), (400, "uvLog('fim')")]


def ler(p):
    """[(o que, certo?, medida)]"""
    f = {n: Image.open(p / f"{n}.png").convert("RGB") for n in FOTOS}
    barra = lambda a, b: ImageStat.Stat(ImageChops.difference(f[a].crop((0, 520, 150, 720)), f[b].crop((0, 520, 150, 720))).convert("L")).mean[0]  # noqa: E731  o canto da barra do jogo: some na tela do mapa
    luz = lambda n: ImageStat.Stat(f[n].crop((200, 60, 1080, 480)).convert("L")).mean[0]  # noqa: E731
    out = [("a equipe lanca e o mapa abre", min(barra("0antes", "1mapa"), barra("0antes", "2mapa")) > 20, barra("0antes", "1mapa")),
           ("lugar virgem: o mapa nao aceita", barra("1mapa", "1virgem") < 3, barra("1mapa", "1virgem")),
           ("o mapa da regiao aparece", luz("1depois") > 8, luz("1depois")),
           ("lugar explorado: a tela vai para la", barra("0antes", "2vivo") < 3, barra("0antes", "2vivo")),
           ("e ao vivo, sem a nevoa", luz("2vivo") > 1.3 * luz("2acabou"), luz("2vivo") / max(luz("2acabou"), .1)),
           ("no fim do prazo a nevoa volta", abs(luz("2acabou") - luz("1depois")) < 3, luz("2acabou") - luz("1depois")),
           ("o inimigo lanca e o mapa nao abre", barra("0antes", "3inimigo") < 3, barra("0antes", "3inimigo"))]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--arquivos", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args()
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        over = a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(q.p.BASE, base)
        molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
        arq = {"uvlonge.cre": bytes(q.bicho(molde, "uvlonge", {0x270: pi.INIMIGO}, efs=((185, 0, 2),))), "uvlini.cre": bytes(q.bicho(molde, "uvlini", {0x270: pi.INIMIGO}))}
        ha = {x.name.lower(): x for x in over.iterdir()}
        if ruim := [n for n in arq if n in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim}")
        arq |= {x.name.lower(): x.read_bytes() for x in (a.arquivos.glob("*.spl") if a.arquivos else ())}
        era = {n: ha[n].read_bytes() for n in arq if n in ha}
        vigia = ("log:UVREF.antes[.] espera:1 foto:0antes log:UVREF.lanca1[.] espera:2.5 foto:1mapa clique:{0} espera:1.5 foto:1virgem pula:UVREF.livre1[.] log:UVREF.depois1[.] espera:1 foto:1depois "
                 "log:UVREF.lanca2[.] espera:2.5 foto:2mapa clique:{0} espera:1.5 foto:2vivo pula:UVREF.livre2[.] log:UVREF.acabou2[.] espera:1 foto:2acabou "
                 "log:UVREF.lanca3[.] espera:2 foto:3inimigo log:UVREF.fim").format(NOMAPA(LA))
        try:
            for n, b in arq.items():
                (ha.get(n) or over / n).write_bytes(b)
            for x in q.p.rodar(a.copia, a.destino, {"longe": fases()}, {"longe": vigia}, base=base, juntos=1)["longe"]:
                if x.startswith(("ERRO", "nao")):
                    print(x)
        finally:
            for n in arq:
                ha[n].write_bytes(era[n]) if n in era else (over / n).unlink(missing_ok=True)
    if falta := [n for n in FOTOS if not (a.destino / "longe" / f"{n}.png").exists()]:
        print("SEM PROVA: faltam", falta)
        return 2
    r = ler(a.destino / "longe")
    for o, certo, v in r:
        print("ok  " if certo else "ERRO", o, f"({v:.1f})")
    return int(not all(x[1] for x in r))


if __name__ == "__main__":
    sys.exit(main())
