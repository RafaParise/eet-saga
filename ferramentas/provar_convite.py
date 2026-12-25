#!/usr/bin/env python3
"""provar_convite.py - P33, numa COPIA com o univo_eet 780: com 6 na equipe, a Neera do BG1 e convidada PELA CONVERSA, a missao dela anda
(as duas conversas do caminho, o Meklin em Baldur's Gate e o fim na casa do Adoy), ela e dispensada pela conversa e, aberta uma vaga, entra na equipe de verdade.

A prova pula a espera (prazos vencidos por SetGlobal) e as lutas (RedWizards=4, AdoyLeft=1); as falas e respostas sao as do jogo.
Uso: python3 ferramentas/provar_convite.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~4 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

PARADAS = ("antes", "convidada", "enredo", "fim", "dispensada", "entrou")
FAMILIAR, NEUTRO = 3, 128
RESPOSTAS = {"convite": "Venha conosco como convidada", "conversa 1": "Nós lidamos com a nossa porção", "conversa 2": "Do que você precisa",
             "Meklin": "E quem seria você", "depois do Meklin": "aprender com os teus erros", "fim no Adoy": "Ahem", "dispensa": "Espere por mim aqui", "volta": "Por favor junte-se a nós"}
FALA = """
uvAcha = {'como convidada', 'bito d'}
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < 700 then return '' end
  uvD = t
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() return '' end
  local k = uvUltima and n or 1  -- a despedida do criado: a 1a resposta o chama de volta, a ultima o deixa ir
  for i = n, 1, -1 do
    for _, a in ipairs(uvAcha) do if tostring(worldPlayerDialogChoices[i].text):find(a, 1, true) then k = i end end
  end
  uvLog('responde ' .. tostring(worldPlayerDialogChoices[k].text))
  worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[k].marker)
  return ''
end
"""


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    ev = r.eval_

    def ela(acao):
        return ev(f'ActionOverride("NEERA",{acao})')

    def vai(area):
        return (12000, f"game:SelectAll() uvC:MoveToArea('{area}')")
    salva, fala = p.OLHA + ev("SaveGame(1)"), ela("StartDialogNoSet(Player1)")
    junto = ela("JumpToObject(Player1)")
    return [
        (6000, salva), vai("BG3300"),
        (4000, " ".join((ela('SetGlobal("NEERA_MEETING","LOCALS",1)'), ela("SetNumTimesTalkedTo(1)"), junto))),
        (9000, ev('SetGlobal("RedWizards","BG3300",4)')), (6000, salva),
        (9000, ev('SetGlobal("NEERATIMER","GLOBAL",1)')),
        (9000, ev("AddXPObject(Player1,90000)") + " " + ev('SetGlobal("NEERATIMER2","GLOBAL",1)') + " " + fala), (6000, salva),
        vai("BG0200"), (15000, ev('ActionOverride("NEMEKLIN",JumpToObject("NEERA"))')),
        vai("OH2010"), (9000, ev('SetGlobal("AdoyLeft","OH2010",1)')), (6000, salva),
        (9000, "uvAcha = {'Espere por mim aqui'} " + fala), (6000, salva),
        (6000, "uvAcha, uvUltima = {}, true " + ev('ActionOverride("UVT0",LeaveParty())')), (9000, "uvAcha, uvUltima = {'Por favor junte-se'}, false " + fala), (6000, salva), (1000, "uvLog('fim')")]


def lua():
    return (r.MOTOR + FALA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n")


def passos():
    # os saves saem nas fases 1, 5, 8, 13, 15 e 18; o jogo guarda so 4 rapidos, entao cada parada espera por tempo
    t, nomes = v.ABRE, iter(PARADAS)
    for i, (_, x) in enumerate(fases(), 1):
        t += f"log:UVREF.fase.{i}[.] " * 2
        if "SaveGame" in x:
            nome = next(nomes)
            t += f"espera:3 foto:{nome} saves:{nome},0 "
    return t.split()


def comparar(s, log):
    """[defeitos] das seis paradas e das falas no log"""
    ruim, a = [], s["antes"]["equipe"]

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    cobra(len(a) == 6, f"antes: a equipe devia ter 6, tem {len(a)}")
    ditas = re.findall(r"UVREF responde (.*)", log)
    for onde, trecho in RESPOSTAS.items():
        cobra(any(trecho in d for d in ditas), f"{onde}: a resposta '{trecho}' nao apareceu")
    for quando, area in (("convidada", "BG3300"), ("enredo", "BG3300"), ("fim", "OH2010"), ("dispensada", "OH2010")):
        eq, x, g = s[quando]["equipe"], s[quando]["fora"].get("NEERA"), s[quando]["globais"]
        dentro = quando != "dispensada"
        cobra(set(eq) == set(a), f"{quando}: a equipe mudou: {sorted(eq)}")
        cobra(eq.get("Player1", {}).get("area") == area, f"{quando}: a equipe devia estar em {area}")
        cobra(g.get("uvconvneera", 0) == int(dentro), f"{quando}: UVCONVNEERA = {g.get('uvconvneera')}")
        if not x:
            ruim.append(f"{quando}: ela sumiu do save")
            continue
        cobra(x["area"] == area, f"{quando}: ela em {x['area']}")
        cobra(x["ea"] == (FAMILIAR if dentro else NEUTRO), f"{quando}: alianca {x['ea']}")
        cobra("MINHP1" not in x["itens"], f"{quando}: ela continua sem poder morrer (minhp1)")
    cobra(s["enredo"]["globais"].get("neera_plot") == 2, f"enredo: NEERA_PLOT = {s['enredo']['globais'].get('neera_plot')}")
    cobra(s["fim"]["globais"].get("meklinspawn") == 1, "fim: o Meklin nao apareceu")
    cobra("NEERA" in s["entrou"]["equipe"] and len(s["entrou"]["equipe"]) == 6, f"entrou: equipe {sorted(s['entrou']['equipe'])}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        p.jogar(a, lua(), passos(), 5)
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = p.ler(s)
        print(nome, len(x["equipe"]), "na equipe em", x["equipe"].get("Player1", {}).get("area"), "| ela:", x["fora"].get("NEERA") or x["equipe"].get("NEERA"),
              {k: n for k, n in x["globais"].items() if k in ("uvconvneera", "neera_plot", "neeraparty", "meklinspawn")})
    ruim = comparar(lidas, (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace"))
    print(*ruim or ["Neera: convite, missao, dispensa e entrada pela conversa, com 6 na equipe"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
