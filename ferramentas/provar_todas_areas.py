#!/usr/bin/env python3
"""provar_todas_areas.py - P82, numa COPIA: o motor entra em cada area da saga que a partida alcanca; a que derruba, prende ou mata sai pelo nome.

Ate tres partidas dividem a lista (cada uma pede a sua vaga). Quem diz onde o heroi esta e o proprio jogo: um roteiro de prova nele grava em UVAQUI o numero da area
(AreaCheck), e o "vi" so sai quando o numero e o da area pedida. Antes o "vi" saia pelo relogio e a prova era o save: morto ou no limbo, o heroi seguia "visitando"
(01/01/2027, 541 areas), e area com a marca 1, "nao salvar aqui", nunca vai para o save (18). A cada 20 areas ainda salva, para o areas_abertas.py.
Parou? As confirmadas nao se repetem, e a partida nova comeca pela area que nao veio. Se ela abre, quem segurou foi a anterior (PRENDEU, ou MATOU se o heroi morreu la);
se nem do comeco ela abre, e NAO ABRIU, ou CENA se o jogo esta numa cena (ela cala o roteiro do heroi: DisableAI; a foto decide). PRENDEU quase sempre e cena ou conversa: olhar uma a uma, nao e defeito por si.
Uso: python3 ferramentas/provar_todas_areas.py COPIA DESTINO --base SAVE_DO_EET [--so AREA,AREA | --novas] [--partes 3] [--fotos]
     ~5 s por area e por parte: a saga inteira leva ~35 min; --novas = so as que nenhuma prova guardada tem; --fotos = duas fotos por area, AREA_ida e AREA (~12 s a mais)
Saida 0 = entrou e saiu de todas; 1 = ha area que derrubou, prendeu, matou ou nao abriu; 2 = a prova nao aconteceu. Resultado em DESTINO/resultado.json (ENTROU = todas as confirmadas)
"""
import argparse
import json
import re
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import areas_abertas as aa  # noqa: E402
import classes_do_livro as cl  # noqa: E402
import medir_estados as me  # noqa: E402
import equipe_padrao as eq  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

AQUI = Path(__file__).resolve().parent
SPL, BCS, CADA, TENTA = "uvqvivo.spl", "uvaqui.bcs", 20, 60
# o que mata ou some com o heroi sem passar pela vida (o 208 nao segura): matar, petrificar, prender, labirinto, dreno de nivel, desintegrar; e o que tira o comando dele
IMUNE = (3, 5, 13, 24, 39, 45, 55, 109, 128, 134, 175, 185, 209, 210, 211, 213, 216, 217, 235, 238, 241)
# a tela de capitulo nao desenha a barra lateral, que e quem chama o uvTick: sem um gancho nela a partida para ali (01/01/2027, bg1000)
GANCHOS = {**r.GANCHOS, "name 'CHAPTER'": "uvCapitulo()"}
VOLTA = """
function uvCapitulo()
  local t = Infinity_GetClockTicks()
  if t - uvD < 700 then return '' end
  uvD = t
  if chapterScreen:IsDoneButtonClickable() then uvLog('capitulo.') chapterScreen:OnDoneButtonClick() end
  return ''
end
local de = Infinity_GetINIValue('Program Options', 'UVDE', 1)
local ate = Infinity_GetINIValue('Program Options', 'UVATE', 0)
local fica = Infinity_GetINIValue('Program Options', 'UVFICA', 1500)
local pediu, acordado = 0, 0
local function uvOnde() return tonumber(Infinity_GetScriptVarInt('UVAQUI')) or 0 end
local function uvVai(a) pediu = Infinity_GetClockTicks() game:SelectAll() uvC:MoveToArea(a) end
uvP = setmetatable({}, {__index = function(_, n)
  if n == 1 then return {1500, function() %(pronto)s %(vivo)s %(roteiro)s end} end
  if n == 2 then return {500, function() if uvOnde() == 0 then uvN = uvN - 1 return end uvLog('roteiro vivo.') end} end
  local k = n - 3
  local i, f = 1 + math.floor(k / 3), k %% 3
  local g = de + i - 1
  local a = g <= ate and uvAreas[g]
  if not a then
    if f == 0 then return {5000, function() %(pronto)s%(salva)s end} end
    return {60000, function() uvLog('fim.') end}
  end
  if f == 0 then return {800, function() %(pronto)suvLog('vai ' .. a .. '.') uvVai(a) end} end
  if f == 1 then
    return {fica, function()
      %(pronto)s
      if uvOnde() == g then uvLog('vi ' .. a .. '.') return end
      uvN = uvN - 1
      if Infinity_GetInCutsceneMode() then uvLog('cena ' .. a .. '.') pediu = Infinity_GetClockTicks() uvQ = pediu + 2000 return end
      if Infinity_GetClockTicks() - pediu > 8000 and acordado ~= g then  -- cena que deixou o roteiro do heroi desligado (bd0112): liga e ouve de novo antes de culpar a area
        acordado = g
        uvLog('acorda ' .. a .. '.')
        %(acorda)s
        uvQ = Infinity_GetClockTicks() + 3000
        return
      end
      if Infinity_GetClockTicks() - pediu > 8000 then uvLog('de novo ' .. a .. ', esta em ' .. uvOnde()) uvVai(a) end
      uvQ = Infinity_GetClockTicks() + 500
    end}
  end
  if i %% %(cada)d == 0 then return {3500, function() %(pronto)s%(salva)s end} end
  return {50, function() end}
end})
"""


def lua(areas):
    return (r.MOTOR + "uvAreas = {" + ",".join(f"'{a.upper()}'" for a in areas) + "}\n"
            + VOLTA % {"pronto": p.PRONTO, "salva": r.eval_("SaveGame(1)"), "cada": CADA, "acorda": r.eval_("DisableAI(Player1,FALSE)"), "vivo": r.eval_('ApplySpellRES("uvqvivo",Player1)'),
                       "roteiro": r.eval_('ActionOverride(Player1,ChangeAIScript("uvaqui",OVERRIDE))')})


def baf(areas):
    """o roteiro do heroi: grava em UVAQUI o numero da area em que ele esta (a partir de 1); fora da lista, -1"""
    bloco = 'IF\n  {}\n  !Global("UVAQUI","GLOBAL",{})\nTHEN\n  RESPONSE #100\n    SetGlobal("UVAQUI","GLOBAL",{})\nEND\n'
    t = "".join(bloco.format(f'AreaCheck("{a.upper()}")', i, i) for i, a in enumerate(areas, 1))
    return t + 'IF\n  Global("UVAQUI","GLOBAL",0)\nTHEN\n  RESPONSE #100\n    SetGlobal("UVAQUI","GLOBAL",-1)\nEND\n'


def vivo():
    """feitico para sempre: a vida nao passa de 1 para baixo, e nada do IMUNE pega"""
    return cl.cabeca([(1, b"".join([me.ef(208, 1, 0, 9), *(me.ef(101, 0, op, 9) for op in IMUNE)]))], alvo=5, alcance=1)


def passos(areas, fotos=False):
    """espera cada area duas vezes 40 s; a cada CADA, e no fim, copia os saves"""
    t = v.ABRE
    for i, a in enumerate(areas, 1):
        if fotos:
            t += f"log:UVREF.vai.{a.upper()}[.] espera:5 foto:{a.lower().replace('#', '_')}_ida "
        t += f"log:UVREF.vi.{a.upper()}[.] " * 2
        if fotos:
            t += f"espera:1.5 foto:{a.lower().replace('#', '_')} "
        if i % CADA == 0 and i < len(areas):
            t += "espera:4 saves:saves,0 "
    return (t + "log:UVREF.fim[.] " * 2 + "espera:1 saves:saves,0").split()


MORTE = "SPRITE_IS_DEADPLAYER0"


def dividir(areas, n):
    """n fatias seguidas de tamanho parecido: [(primeira, ultima)], contando de 1"""
    c = [round(len(areas) * i / n) for i in range(n + 1)]
    return [(a + 1, b) for a, b in zip(c, c[1:]) if b > a]


def onde_parou(texto, areas):
    """(quantas confirmadas, culpada, como). como: None = foi ate o fim; senao CAIU, MATOU, PRENDEU, CENA (abriu numa cena que nao devolveu o heroi) ou NAO ABRIU."""
    viu = re.findall(r"UVREF vi (\S+)\.", texto)
    n = next((i for i, a in enumerate(areas) if a.upper() not in viu), len(areas))
    if "UVREF fim." in texto and n == len(areas) and MORTE not in texto:
        return n, None, None
    antes, alvo = areas[n - 1] if n else None, areas[n] if n < len(areas) else None
    if "(o jogo morreu)" in texto:  # mandou entrar na seguinte? entao foi ela
        return n, alvo if alvo and (f"UVREF vai {alvo.upper()}." in texto or not antes) else antes, "CAIU"
    if MORTE in texto:
        foi = re.findall(r"UVREF vai (\S+)\.", texto[:texto.index(MORTE)])  # a ultima em que mandou entrar: a conversa de chegada mata antes do "vi" (ar3026)
        return n, foi[-1].lower() if foi else alvo, "MATOU"
    return (n, antes, "PRENDEU") if antes else (n, alvo, "CENA" if f"UVREF cena {alvo.upper()}." in texto else "NAO ABRIU")


def parte(copia, destino, base, areas, de, ate, fotos=False):
    """roda a fatia; quando para, recomeca pela primeira area sem confirmacao, e so desiste dela se nem do comeco ela abrir"""
    vistos, ruim, parado = [], [], 0
    for vez in range(TENTA):
        if de > ate:
            break
        pasta, fatia = destino / f"p{de:04d}-{vez:02d}", areas[de - 1:ate]
        v.partida(copia, pasta, base, "uvN=1", passos(fatia, fotos), ["--sem-depuracao", "--ini", f"UVDE={de}", "--ini", f"UVATE={ate}", "--ini", f"UVFICA={12000 if fotos else 1500}"])
        log = pasta / "jogo.log"
        texto = log.read_text("utf-8", errors="replace") if log.exists() else ""
        if "UVREF roteiro vivo." not in texto:  # sem o roteiro nao ha medida: o problema e da partida, nao da area
            parado += 1
            if parado >= 3:
                break
            continue
        parado = 0
        n, quem, como = onde_parou(texto, fatia)
        vistos += fatia[:n]
        de += n
        if como in ("NAO ABRIU", "CENA") and ruim and ruim[-1][1] == "PRENDEU":  # nao abriu nem do comeco: a anterior levou a culpa dela
            ruim.pop()
        if como:
            ruim.append([quem, como])
            if n < len(fatia) and quem == fatia[n]:
                de += 1
    ruim += [[a, "SEM PROVA"] for a in areas[de - 1:ate]]
    (destino / f"parte{ate:04d}.json").write_text(json.dumps({"vistos": vistos, "ruim": ruim}), "utf-8")
    return 0


def julgar(areas, vistos, ruim):
    """{estado: [areas]}, cada area num estado so; ENTROU soma as confirmadas, mesmo as que depois prenderam ou mataram"""
    como = dict(ruim)
    out = {"ABRIU": [], "CAIU": [], "MATOU": [], "PRENDEU": [], "CENA": [], "NAO ABRIU": [], "SEM PROVA": []}
    for a in areas:
        out[como.get(a) or ("ABRIU" if a in vistos else "SEM PROVA")].append(a)
    return {**out, "ENTROU": [a for a in areas if a in vistos]}


def lista(copia, novas):
    if aa.main([str(copia)]):
        sys.exit(2)
    fora = set(json.loads(aa.REF.read_text("utf-8"))["r"]["fora"])
    ja = {x for _, l in json.loads(aa.CACHE.read_text("utf-8")).values() for x in l} if novas else set()
    return sorted(set(Leitor(copia).nomes("are")) - fora - ja)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--so")
    ap.add_argument("--novas", action="store_true")
    ap.add_argument("--partes", type=int, default=3)
    ap.add_argument("--fotos", action="store_true")
    ap.add_argument("--fatia", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.fatia:
        return parte(a.copia, a.destino, a.base, json.loads((a.destino / "areas.json").read_text("utf-8")), *map(int, a.fatia.split(",")), a.fotos)
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    over = a.copia / "override"
    menu, postos = over / "ui.menu", [over / r.LUA, over / SPL, over / BCS]
    if any(x.exists() for x in postos):
        sys.exit("outra prova esta usando esta copia")
    if a.destino.exists():
        sys.exit(f"ja existe {a.destino}: use outra pasta")
    areas = a.so.lower().split(",") if a.so else lista(a.copia, a.novas)
    a.destino.mkdir(parents=True)
    (a.destino / "areas.json").write_text(json.dumps(areas), "utf-8")
    original = lembra(menu)
    from uma_saida import uma_saida
    signal.signal(signal.SIGTERM, uma_saida)
    fila = []
    try:
        postos[0].write_text(lua(areas), "utf-8")
        postos[1].write_bytes(vivo())
        postos[2].write_bytes(b"SC\n" + eq.compilar(a.copia, baf(areas)) + b"SC\n")
        menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
        fila = [subprocess.Popen(["bash", str(AQUI / "vaga.sh"), sys.executable, str(Path(__file__).resolve()), str(a.copia), str(a.destino), "--base", str(a.base), "--fatia", f"{x},{y}", *(["--fotos"] if a.fotos else [])]) for x, y in dividir(areas, a.partes)]
        saidas = [f.wait() for f in fila]
    finally:
        for f in fila:
            if f.poll() is None:
                f.terminate()
                f.wait()
        devolve(menu, original)
        for x in postos:
            x.unlink(missing_ok=True)
    ps = [json.loads(f.read_text("utf-8")) for f in sorted(a.destino.glob("parte*.json"))]
    res = julgar(areas, {x for q in ps for x in q["vistos"]}, [x for q in ps for x in q["ruim"]])
    (a.destino / "resultado.json").write_text(json.dumps(res, indent=1), "utf-8")
    for k, x in res.items():
        print(f"{k}: {len(x)}", *(x if k not in ("ABRIU", "ENTROU") else []))
    if any(saidas) or res["SEM PROVA"] or not res["ENTROU"]:
        print("SEM PROVA completa: saidas das partes", *saidas)
        return 2
    return int(len(res["ABRIU"]) < len(areas))


if __name__ == "__main__":
    sys.exit(main())
