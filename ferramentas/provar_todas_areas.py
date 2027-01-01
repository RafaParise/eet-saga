#!/usr/bin/env python3
"""provar_todas_areas.py - P82, numa COPIA: o motor entra em cada area da saga que a partida alcanca; a que derruba ou prende o jogo sai pelo nome.

Ate tres partidas dividem a lista (cada uma pede a sua vaga). O heroi nao morre (efeito 208), entra, fica ~1,5 s com roteiros e gente ligados e segue. A cada 20 areas salva:
a prova e o proprio save, que guarda toda area visitada. Area que derruba (CAIU) ou nao deixa sair em 80 s (PRENDEU) fica anotada, e a volta recomeca do ultimo save pulando so ela.
PRENDEU quase sempre e cena ou conversa que segura a equipe: olhar uma a uma, nao e defeito por si.
Uso: python3 ferramentas/provar_todas_areas.py COPIA DESTINO --base SAVE_DO_EET [--so AREA,AREA | --novas] [--partes 3]     ~5 s por area e por parte: a saga inteira leva ~35 min; --novas = so as que nenhum save de prova tem
Saida 0 = entrou em todas; 1 = ha area que derrubou, prendeu ou nao abriu; 2 = a prova nao aconteceu. Resultado em DESTINO/resultado.json
"""
import argparse
import json
import re
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import areas_abertas as aa  # noqa: E402
import classes_do_livro as cl  # noqa: E402
import medir_estados as me  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

AQUI = Path(__file__).resolve().parent
SPL, CADA, TENTA = "uvqvivo.spl", 20, 40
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
local uvL = {}
for i = Infinity_GetINIValue('Program Options', 'UVDE', 1), Infinity_GetINIValue('Program Options', 'UVATE', 0) do
  if uvAreas[i] and Infinity_GetINIValue('Program Options', 'UVPULA' .. i, 0) == 0 then table.insert(uvL, uvAreas[i]) end
end
uvP = setmetatable({}, {__index = function(_, n)
  if n == 1 then return {1500, function() %s %s end} end
  local k = n - 2
  local i, f = 1 + math.floor(k / 3), k %% 3
  local a = uvL[i]
  if not a then
    if f == 0 then return {5000, function() %s%s end} end
    return {60000, function() uvLog('fim.') end}
  end
  if f == 0 then return {800, function() %suvLog('vai ' .. a .. '.') game:SelectAll() uvC:MoveToArea(a) end} end
  if f == 1 then return {1200, function() %suvLog('vi ' .. a .. '.') end} end
  if i %% %d == 0 then return {3500, function() %s%s end} end
  return {50, function() end}
end})
"""


def lua(areas):
    salva = r.eval_("SaveGame(1)")
    return (r.MOTOR + "uvAreas = {" + ",".join(f"'{a.upper()}'" for a in areas) + "}\n"
            + VOLTA % (p.PRONTO, r.eval_('ApplySpellRES("uvqvivo",Player1)'), p.PRONTO, salva, p.PRONTO, p.PRONTO, CADA, p.PRONTO, salva))


def vivo():
    """feitico que nao deixa a vida passar de 1 para baixo, para sempre"""
    return cl.cabeca([(1, me.ef(208, 1, 0, 9))], alvo=5, alcance=1)


def passos(areas):
    """espera cada area duas vezes 40 s; a cada CADA, e no fim, copia os saves"""
    t = v.ABRE
    for i, a in enumerate(areas, 1):
        t += f"log:UVREF.vi.{a.upper()}[.] " * 2
        if i % CADA == 0 and i < len(areas):
            t += "espera:4 saves:saves,0 "
    return (t + "log:UVREF.fim[.] " * 2 + "espera:1 saves:saves,0").split()


def dividir(areas, n):
    """n fatias seguidas de tamanho parecido: [(primeira, ultima)], contando de 1"""
    c = [round(len(areas) * i / n) for i in range(n + 1)]
    return [(a + 1, b) for a, b in zip(c, c[1:]) if b > a]


def onde_parou(texto, areas):
    """(posicao da area culpada, 'CAIU' | 'PRENDEU' | None se foi ate o fim). Culpada = a ultima em que a partida mandou entrar, tenha entrado ou nao"""
    if "UVREF fim." in texto:
        return len(areas), None
    foi = set(re.findall(r"UVREF vai (\w+)\.", texto))
    n = max((i for i, a in enumerate(areas) if a.upper() in foi), default=0)
    return n, "CAIU" if "(o jogo morreu)" in texto else "PRENDEU"


def resto(lista, n):
    """o que falta depois de parar na posicao n: volta ao que o ultimo save ja guardou (um a cada CADA) e tira so a culpada"""
    return lista[n // CADA * CADA:n] + lista[n + 1:]


def parte(copia, destino, base, areas, de, ate):
    """roda a fatia; quando uma area para o jogo, recomeca do ultimo save pulando so ela"""
    ruim, parado, falta = [], 0, list(range(de, ate + 1))
    for vez in range(TENTA):
        if not falta:
            break
        pasta = destino / f"p{de:04d}-{vez:02d}"
        fatia = [areas[i - 1] for i in falta]
        pula = [x for i in range(falta[0], falta[-1] + 1) if i not in falta for x in ("--ini", f"UVPULA{i}=1")]
        v.partida(copia, pasta, base, "uvN=1", passos(fatia), ["--sem-depuracao", "--ini", f"UVDE={falta[0]}", "--ini", f"UVATE={falta[-1]}", *pula])
        log = pasta / "jogo.log"
        texto = log.read_text("utf-8", errors="replace") if log.exists() else ""
        n, como = onde_parou(texto, fatia)
        if como is None:
            falta = []
            break
        parado = 0 if "UVREF vi " in texto else parado + 1
        if parado >= 3:  # tres partidas sem entrar em area nenhuma: o problema e da partida, nao da area
            break
        ruim.append([fatia[n], como])
        falta = resto(falta, n)
    ruim += [[areas[i - 1], "SEM PROVA"] for i in falta]
    (destino / f"parte{ate:04d}.json").write_text(json.dumps(ruim), "utf-8")
    return 0


def julgar(areas, abertas, ruim):
    """{estado: [areas]}; quem esta no save abriu, mesmo que depois tenha prendido"""
    como = dict(ruim)
    out = {"ABRIU": [], "CAIU": [], "PRENDEU": [], "NAO ABRIU": [], "SEM PROVA": []}
    for a in areas:
        e = como.get(a)
        out[e if e in ("CAIU", "SEM PROVA", "PRENDEU") else "ABRIU" if a in abertas else "NAO ABRIU"].append(a)
    return out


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
    ap.add_argument("--fatia", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.fatia:
        return parte(a.copia, a.destino, a.base, json.loads((a.destino / "areas.json").read_text("utf-8")), *map(int, a.fatia.split(",")))
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    over = a.copia / "override"
    menu, postos = over / "ui.menu", [over / r.LUA, over / SPL]
    if any(x.exists() for x in postos):
        sys.exit("outra prova esta usando esta copia")
    if a.destino.exists():
        sys.exit(f"ja existe {a.destino}: use outra pasta")
    areas = a.so.lower().split(",") if a.so else lista(a.copia, a.novas)
    a.destino.mkdir(parents=True)
    (a.destino / "areas.json").write_text(json.dumps(areas), "utf-8")
    original = menu.read_bytes()
    from uma_saida import uma_saida
    signal.signal(signal.SIGTERM, uma_saida)
    fila = []
    try:
        postos[0].write_text(lua(areas), "utf-8")
        postos[1].write_bytes(vivo())
        menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
        fila = [subprocess.Popen(["bash", str(AQUI / "vaga.sh"), sys.executable, str(Path(__file__).resolve()), str(a.copia), str(a.destino), "--base", str(a.base), "--fatia", f"{x},{y}"]) for x, y in dividir(areas, a.partes)]
        saidas = [f.wait() for f in fila]
    finally:
        for f in fila:
            if f.poll() is None:
                f.terminate()
                f.wait()
        menu.write_bytes(original)
        for x in postos:
            x.unlink(missing_ok=True)
    abertas = {x for s in aa.saves(a.destino) for x in aa.areas_do_sav(s)}
    ruim = [x for f in sorted(a.destino.glob("parte*.json")) for x in json.loads(f.read_text("utf-8"))]
    res = julgar(areas, abertas, ruim)
    (a.destino / "resultado.json").write_text(json.dumps(res, indent=1), "utf-8")
    for k, x in res.items():
        print(f"{k}: {len(x)}", *(x if k != "ABRIU" else []))
    if any(saidas) or res["SEM PROVA"] or not res["ABRIU"]:
        print("SEM PROVA completa: saidas das partes", *saidas)
        return 2
    return int(len(res["ABRIU"]) < len(areas))


if __name__ == "__main__":
    sys.exit(main())
