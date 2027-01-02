#!/usr/bin/env python3
"""provar_mapa.py - P8, numa COPIA: o mapa-mundi grande em cada jogo da saga (foto) e uma viagem feita com o mouse, da borda da area ate o destino.

A partida comeca do zero no save de base com o mapa DESTA instalacao, revela alguns lugares, abre o mapa em cada REGIAO e, na Rota do Leao, clica na borda e no destino.
Uso: python3 ferramentas/provar_mapa.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET [--so-viagem | --so-comparar]   (~3 min; so a viagem, ~2)
Saida 0 = a equipe chegou a pe ao destino, pelo mapa; as fotos (mapa-REGIAO.png) sao para olhar. 1 = nao chegou; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_classes as k  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from mapa import arquivo  # noqa: E402

REGIOES = (("costa", "BG2700"), ("dragonspear", "BD1000"), ("norte", "ID1000"), ("norte2", "IW1000"), ("amn", "AR0700"))
VISTAS = ("BG2300 BG2600 BG2800 BG3200 BG3300 BG4800 BG0900 BD1000 BD2000 BD3000 BD4000 BD7000 BD7100 ID1000 ID2000 ID2100 ID3000 ID4000 ID5000 ID6000 "
          "IW1000 IW2000 IW3000 IW4000 AR0700 AR0300 AR0020 AR1100 AR1200 AR1300 AR1700 AR1900 AR2000 AR2600 AR2700 AR2800").split()
ORIGEM, DESTINO = "BG2700", "BG2800"
BORDA, CHEGADO, LUGAR, VIAJAR = "955,360", "915,312", "765,233", "WORLD_MAP/TRAVEL_BUTTON"  # em 1280x720: borda leste (leva a equipe ate la), de novo ao lado dela (abre o mapa), destino, botao; ver borda.png e escolha.png


def trocar_mapa(sav, wmp):
    """o .sav com o worldmap.wmp desta instalacao: o mapa mora no save, e o de base e de antes do mapa grande"""
    out, p, n = bytearray(sav[:8]), 8, 0
    while p < len(sav):
        q = int.from_bytes(sav[p:p + 4], "little")
        nome = sav[p + 4:p + 4 + q]
        t = int.from_bytes(sav[p + 8 + q:p + 12 + q], "little")
        dado = sav[p + 12 + q:p + 12 + q + t]
        if nome.split(b"\0")[0].lower() == b"worldmap.wmp":
            c, n = zlib.compress(wmp), n + 1
            out += sav[p:p + 4 + q] + len(wmp).to_bytes(4, "little") + len(c).to_bytes(4, "little") + c
        else:
            out += sav[p:p + 12 + q] + dado
        p += 12 + q + t
    if n != 1:
        raise ValueError(f"{n} mapas no save de base")
    return bytes(out)


def fases():
    out = [(600, r.eval_(f'RevealAreaOnMap("{a}")')) for a in VISTAS]
    for nome, area in REGIOES:
        out += [(8000, f"uvC:MoveToArea('{area}')"), (9000, f"uvLog('CHEGOU {nome}')")]
    x = "4700.1804"
    out += [(8000, f"uvC:MoveToArea('{ORIGEM}')"), (1500, r.eval_(f"ActionOverride(Player1,JumpToPoint([{x}]))")),
            (1500, r.eval_("MoveViewPoint([4800.1804],INSTANT)")), (38000, "uvLog('BORDA')"), (4000, r.eval_("SaveGame(1)"))]
    return out + [(1000, "uvLog('fim')")]


def lua():
    return r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    texto = v.ABRE
    for nome, _ in REGIOES:
        texto += f"log:CHEGOU.{nome} " * 3 + f"clique:LEFT_SIDEBAR/16310 espera:1.2 clique:AREA_MAP_TITLE/WORLD_MAP_BUTTON|AREA_MAP_TITLE2/WORLD_MAP_BUTTON espera:2.5 foto:mapa-{nome} tecla:Escape espera:1 tecla:Escape "
    texto += "log:UVREF.BORDA " * 3 + f"foto:borda clique:{BORDA} espera:9 clique:{CHEGADO} espera:3 foto:escolha clique:{LUGAR} espera:2 foto:marcado clique:{VIAJAR} espera:12 foto:chegou "
    return (texto + "log:UVREF.fim log:UVREF.fim saves:save,1 foto:fim").split()


def emboscadas(wmp):
    """Areas de emboscada que o mapa sorteia nas estradas (24/12/2026: a viagem parou numa delas e a prova culpava o mapa)."""
    out = set()
    n, o = struct.unpack_from("<II", wmp, 8)
    for m in range(n):
        lo, lq = struct.unpack_from("<II", wmp, o + 0xB8 * m + 0x28)
        for k in range(lq):
            p = lo + 0xD8 * k + 0x2C
            out |= {wmp[p + 8 * z:p + 8 * z + 8].split(b"\0")[0].decode("latin-1").upper() for z in range(5)}
    return out - {"", "NONE"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so-viagem", action="store_true", help="sem as fotos das regioes")
    a = ap.parse_args(argv)
    global REGIOES
    if a.so_viagem:
        REGIOES = ()
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(a.base, base)
        sav = arquivo(base, "baldur.sav")
        sav.write_bytes(trocar_mapa(sav.read_bytes(), arquivo(a.copia, "override/worldmap.wmp").read_bytes()))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), k.GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", passos(), ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    s = v.ultimo(a.destino / "partida" / "save")
    if not s:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    g = v.gam_de(s).read_bytes()
    o = int.from_bytes(g[0x20:0x24], "little")
    area = g[o + 0x18:o + 0x20].split(b"\0")[0].decode("latin-1").upper()
    if area not in (ORIGEM, DESTINO) and area in emboscadas(Leitor(a.copia).ler("worldmap", "wmp")):
        print(f"SEM PROVA: emboscada na estrada ({area}), sorteio do proprio jogo; repetir")
        return 2
    print(f"viagem pelo mapa: de {ORIGEM} a {area}" + ("" if area == DESTINO else f" FALHOU: esperava {DESTINO}"))
    return int(area != DESTINO)


if __name__ == "__main__":
    sys.exit(main())
