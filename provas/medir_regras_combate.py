#!/usr/bin/env python3
"""medir_regras_combate.py - P276, numa COPIA: regras de ataque do Player's Handbook, contadas no registro de combate da partida.

Seis atacam o mesmo alvo parado, que nao morre, cada um com uma arma que NAO aprendeu, em quatro etapas de um minuto: alvo sem armadura, alvo blindado, alvo
blindado e atordoado, e atacantes cegos. O registro da tela (worldMessageBoxText) sai inteiro para o log e aqui se conta: penalidade por classe, o 1 e o 20.
Uso: python3 medir_regras_combate.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~7 min)
Saida 0 = tudo medido (a linha diz se e igual ao livro); 2 = alguma regra ficou sem medida.
"""
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import medir_regras_vida as mv
import provar_convidado_luta as luta

d, p, r, v, ida, des = luta.d, luta.p, luta.r, luta.v, luta.ida, mv.des
ALVO = "Ogre"
MINUTO = 60000
# quem ataca (nome nos roteiros), classe, arma que ele nao aprendeu, penalidade do livro
GENTE = (("UVT0", "druida", "DAGG01", -3), ("UVT1", "ladrao", "DAGG01", -3), ("UVT2", "clerigo", "BLUN04", -3), ("UVT3", "guerreiro", "SW1H01", -2), ("UVT4", "guerreiro 2", "SW1H01", -2), ("DYNAHEIR", "maga", "DAGG01", -5))
ETAPAS = ("nu", "blindado", "atordoado", "cegos")
OUVE = """
uvVisto = ''
uvTickOuve = uvTick
function uvTick()
  local t = worldMessageBoxText or ''
  if t ~= uvVisto then
    local fim, i = uvVisto:sub(-160), nil
    if #fim > 0 then _, i = t:find(fim, 1, true) end
    uvLog('REG ' .. (t:sub((i or 0) + 1):gsub('[\\r\\n]+', ' // ')))
    uvVisto = t
  end
  return uvTickOuve()
end
"""


def magias():
    return {"UVRCEGO": des.magia(74, 0, 0),
            **{n: luta.no_alvo(b) for n, b in {"UVRVIVE": des.magia(208, 1, 0), "UVRABRE": des.magia(0, -30, 0), "UVRBLIND": des.magia(0, 80, 0), "UVRATORD": des.magia(45, 0, 0)}.items()}}


def fases():
    ev = r.eval_

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)
    cria, vira = d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    alvo = "C:CreateCreature('OGRE01') " + em(ALVO, *parado, "JumpToPoint([1190.650])") + " " + em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in ("UVRVIVE", "UVRABRE")))
    arma = " ".join(em(q, f'CreateItem("{a}",1,0,0)') for q, _, a, _ in GENTE)
    veste = " ".join(em(q, f'XEquipItem("{a}",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)") for q, _, a, _ in GENTE)
    ataca = " ".join(em(q, "ClearActions(Myself)", f'Attack("{ALVO}")') for q, *_ in GENTE)

    def etapa(nome, antes=""):
        return [(2000, f"uvLog('ETAPA {nome}') " + antes), (MINUTO, ataca)]
    return [(cria[0], cria[1]), (vira[0], vira[1]), (4000, alvo), (3000, arma), (4000, veste), *etapa("nu"), *etapa("blindado", em("UVT0", f'ApplySpellRES("UVRBLIND","{ALVO}")')),
            *etapa("atordoado", em("UVT0", f'ApplySpellRES("UVRATORD","{ALVO}")')), *etapa("cegos", " ".join(em(q, 'ApplySpellRES("UVRCEGO",Myself)') for q, *_ in GENTE)), (1000, "uvLog('ETAPA fim') uvLog('fim')")]


def lua():
    return r.MOTOR + OUVE + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    n = len(fases())
    return (v.ABRE + "log:UVREF.fase.6[.] espera:20 foto:luta " + "".join(f"pula:UVREF.fase.{i}[.] foto:etapa{i} " for i in range(8, n, 2)) + f"pula:UVREF.fase.{n}[.]").split()


def registro(log):
    """{etapa: [linhas do registro de combate]}, sem os codigos de cor"""
    out, onde = defaultdict(list), None
    for x in log.splitlines():
        if m := re.search(r"UVREF ETAPA (\w+)", x):
            onde = m[1]
        elif onde and (m := re.search(r"UVREF REG (.*)", x)):
            out[onde] += [y.strip() for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", m[1]).split("//") if y.strip()]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not mv.jogar(a, magias(), lua(), passos()):
        return 2
    reg = registro((a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace"))
    for nome in ETAPAS:
        print(nome, len(reg[nome]), "linhas;", Counter(re.sub(r"[-+]?\d+", "N", x)[:110] for x in reg[nome]).most_common(6))
    return 0 if all(reg[x] for x in ETAPAS) else 2


if __name__ == "__main__":
    sys.exit(main())
