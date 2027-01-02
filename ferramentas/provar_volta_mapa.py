#!/usr/bin/env python3
"""provar_volta_mapa.py - P284, numa COPIA: do BG2 da para voltar ao BG1 viajando pelo mapa? (26/12/2026)

O mapa-mundi do EET liga os portoes de Athkatla (AR0020) a Nashkel (BG4800). Ao comecar o BG2, o roteiro da AR0602 tira de Nashkel so a marca 2 (a que revela pelo vizinho).
A prova poe a equipe nos portoes com um mapa em que so Nashkel aparece, sai pelo portao e procura no mapa, por dentro do jogo, um destino que aceite a viagem. Casos (marca de Nashkel no save):
  13 = visitada e depois passada pelo roteiro (quem jogou o BG1)     15 = controle, tem de viajar     0 = controle, nao pode viajar
Uso: python3 ferramentas/provar_volta_mapa.py COPIA DESTINO --base SAVE_NO_BG2 [--casos 15,0,13] [--so-comparar]   (~1,5 min por caso)
Saida 0 = os dois controles deram o esperado (a resposta do 13 sai escrita); 1 = controle errado, a prova nao vale; 2 = alguma partida nao acabou.
"""
import argparse
import re
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_classes as k  # noqa: E402
import provar_mapa as pm  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from mapa import arquivo  # noqa: E402

ORIGEM, DESTINO = "AR0020", "BG4800"
PERTO = "843.420"  # a chegada ExitNE da AR0020: de la se alcanca a borda de cima
# a saida e o arco do portao, nao a borda preta: celulas 14 do ar0020sr.bmp, em volta de (1064,210) na area; aqui em pixel da tela 1280x720 (26/12)
BORDAS = ("831,273", "815,285", "850,262", "831,290")
ESPERADO = {15: True, 0: False}
PROCURA = r"""
function uvProcura()
  local n, primeiro = 0, nil
  for y = 4, 726, 6 do for x = 4, 1166, 6 do
    worldMapScreen:OnMapMouseDown(x, y)
    if worldMapScreen:IsTravelButtonClickable() then n = n + 1; if not primeiro then primeiro = {x, y} end end
  end end
  if primeiro then
    worldMapScreen:OnMapMouseDown(primeiro[1], primeiro[2])
    uvLog('DESTINO ' .. n .. ' em ' .. primeiro[1] .. ',' .. primeiro[2])
    worldMapScreen:TravelToSelected()
  else uvLog('DESTINO nenhum') worldMapScreen:OnCancelButtonClick() end
end
"""


def so_nashkel(wmp, marca):
    """o mapa com a origem aberta, Nashkel com a marca do caso e o resto apagado: destino que aceitar a viagem so pode ser ela"""
    d, achou = bytearray(wmp), set()
    n, o = struct.unpack_from("<II", d, 8)
    for m in range(n):
        q, oa = struct.unpack_from("<II", d, o + 0xB8 * m + 0x20)
        for p in range(oa, oa + 0xF0 * q, 0xF0):
            a = bytes(d[p:p + 8]).split(b"\0")[0].decode("latin-1").upper()
            struct.pack_into("<I", d, p + 0x30, {ORIGEM: 15, DESTINO: marca}.get(a, 0))
            achou |= {a} & {ORIGEM, DESTINO}
    if len(achou) != 2:
        raise ValueError(f"o mapa nao tem {ORIGEM} e {DESTINO}")
    return bytes(d)


def fases():
    juntos = "; ".join(r.eval_(f"ActionOverride(Player{i},JumpToPoint([{PERTO}]))") for i in range(1, 7))
    return [(9000, f"uvC:MoveToArea('{ORIGEM}')"), (2500, juntos), (1500, r.eval_("MoveViewPoint([843.300],INSTANT)")), (75000, "uvLog('PORTOES')"),
            (5000, r.eval_("SaveGame(1)")), (500, "uvLog('fim')")]


def lua():
    # a 1a fase existe para o uvA criar o console (uvC) que o MoveToArea usa
    f = [(500, "uvA('SetGlobal(\"UVMAPA\",\"GLOBAL\",1)')")] + fases()
    return r.MOTOR + PROCURA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in f) + "}\n"


def ganchos():
    """no mapa-mundi aberto pela borda a procura roda uma vez, um segundo depois de abrir"""
    return {**k.GANCHOS, "name 'WORLD_MAP'": "uvMapa()"}


MAPA = r"""
uvAbriu = 0
function uvMapa()
  -- 4 s depois de mandar viajar o mapa ainda esta aberto: o unico lugar que aceitou o clique era a propria area (26/12, marca 0). Fecha, e o save diz que ninguem saiu
  if uvAbriu < 0 then
    if uvAbriu < -1 and Infinity_GetClockTicks() + uvAbriu > 4000 then uvAbriu = -1 uvLog('NAO SAIU') worldMapScreen:OnCancelButtonClick() end
    return ''
  end
  if uvAbriu == 0 then uvAbriu = Infinity_GetClockTicks() uvLog('MAPA aberto') end
  if Infinity_GetClockTicks() - uvAbriu > 3000 then uvAbriu = -Infinity_GetClockTicks() local ok, e = pcall(uvProcura) if not ok then uvLog('ERRO ' .. tostring(e)) end end
  return ''
end
"""


def passos():
    t = v.ABRE + "log:UVREF.PORTOES " * 3 + "foto:portoes "
    for i, b in enumerate(BORDAS):
        t += f"clique:{b} espera:7 clique:{b} espera:5 foto:borda{i} "
    return (t + "log:UVREF.fim " * 3 + "saves:save,1 foto:fim").split()


def area_do(save):
    g = v.gam_de(save).read_bytes()
    o = int.from_bytes(g[0x20:0x24], "little")
    return g[o + 0x18:o + 0x20].split(b"\0")[0].decode("latin-1").upper()


def foi(log, onde):
    """a equipe viajou? None = a partida nao diz. "NAO SAIU" vale sem o save: o mapa seguia aberto 4 s depois da ordem de viajar (26/12, marca 0: o mapa nao fecha e o save do fim nunca vem)"""
    achado = re.findall(r"UVREF DESTINO (.*)", log)
    if not achado:
        return None
    if achado[0] == "nenhum" or "UVREF NAO SAIU" in log:
        return False
    return None if onde is None else onde != ORIGEM


def julgar(viajou):
    """(saida, frase): sem os dois controles certos o caso do meio nao diz nada"""
    if any(viajou.get(m) is None for m in ESPERADO) or None in viajou.values():
        return 2, "falta partida"
    if errado := [m for m, e in ESPERADO.items() if viajou[m] is not e]:
        return 1, f"controle errado: marca {errado}; a prova nao vale"
    return 0, f"do BG2 a Nashkel pelo mapa, quem ja a visitou: {'VOLTA' if viajou.get(13) else 'NAO volta'}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--casos", default="15,0,13")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    casos = [int(x) for x in a.casos.split(",")]
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override/ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        original, wmp = lembra(menu), arquivo(a.copia, "override/worldmap.wmp").read_bytes()
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua() + MAPA, encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), ganchos()).encode("utf-8"))
            for m in casos:
                pasta = a.destino / f"marca{m}"
                shutil.rmtree(pasta, ignore_errors=True)
                shutil.copytree(a.base, pasta / "base")
                sav = arquivo(pasta / "base", "baldur.sav")
                sav.write_bytes(pm.trocar_mapa(sav.read_bytes(), so_nashkel(wmp, m)))
                v.partida(a.copia, pasta / "partida", pasta / "base", "uvN=1", passos(), ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    viajou = {}
    for m in casos:
        p = a.destino / f"marca{m}/partida"
        s, log = v.ultimo(p / "save"), (p / "jogo.log").read_text(errors="replace") if (p / "jogo.log").is_file() else ""
        onde, achado = area_do(s) if s else None, re.findall(r"UVREF DESTINO (.*)", log)
        viajou[m] = foi(log, onde)
        print(f"marca {m}: mapa {'aberto' if 'UVREF MAPA' in log else 'NAO abriu'}, destino {achado[0] if achado else '-'}, equipe em {onde}")
    saida, frase = julgar(viajou)
    print(frase)
    return saida


if __name__ == "__main__":
    sys.exit(main())
