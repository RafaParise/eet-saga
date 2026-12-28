#!/usr/bin/env python3
"""provar_retratos_convidado.py - P228, numa COPIA com o 1650: os retratos do 7o e do 8o da equipe, clicados com o mouse.

Cobra: cada retrato seleciona so o dono; o botao direito abre a mochila dele; na mochila do Minsc, a flecha largada no retrato da Dynaheir fica com ela;
outro clique passa a mochila para ela; ao fechar, as seis vagas sao as de antes, ninguem some e nenhum item some nem se duplica.
Uso: python3 ferramentas/provar_retratos_convidado.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~2 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou. As fotos se olham a mao.
"""
import argparse
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import provar_dois_convidados as d  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_telas_convidado as t  # noqa: E402
import provar_volta as v  # noqa: E402

RETRATO = {"DYNAHEIR": "1173,484", "MINSC": "1235,484"}  # 1280x720, menu UV_CONVIDADOS, em ordem de retrato
PARADAS = ("juntos", "depois")
AJUDA = """
function uvMede() -- na partida, e nao ao ler este arquivo: o jogo registra as funcoes dele depois
  local troca = Infinity_SwapWithPortrait
  Infinity_SwapWithPortrait = function(v)
    uvEstado('entrega')
    local r = troca(v)
    uvLog('entregou ' .. v .. ' ' .. tostring(r) .. ' [' .. tostring(TEXT_inventoryError) .. ']')
    return r
  end
end
function uvMarca(onde)
  local s = {}
  for n, x in ipairs(uvConvL) do s[#s + 1] = x.dica:upper():match('MINSC') or x.dica:upper():match('DYNAHEIR') s[#s] = s[#s] .. (x.sel and '=1' or '=0') end
  uvLog('marca ' .. onde .. ' ' .. table.concat(s, ' '))
end
"""


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]. Os dois perto um do outro: de longe o jogo nao deixa passar item (RANGE_SWAPITEM)"""
    return [*[(ms, True, x) for ms, x in d.fases()[1:4]],
            (9000, True, r.eval_('ActionOverride("DYNAHEIR",JumpToPoint([1050.745]))') + " uvMede() game:SelectAll() uvEstado('antes') uvMarca('todos')"), (9000, True, "uvMarca('minsc')"), (10000, True, "uvMarca('dynaheir') uvEstado('mundo')"),
            (10000, False, "uvNaTela('mochila')"), (8000, False, "uvNaTela('deu')"), (4000, False, "uvNaTela('troca')"),
            (3000, False, f"e:GetActiveEngine():OnLeftPanelButtonClick({t.MUNDO})"), (6000, True, "uvEstado('fechou') " + p.OLHA + r.eval_("SaveGame(1)")),
            (1000, True, "uvLog('fim')")]


def lua():
    return r.MOTOR + t.AJUDA + AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(texto):
        return f"log:UVREF.fase.{next(i for i, (_, _, x) in enumerate(fases(), 1) if texto in x)}[.] "
    m, y = RETRATO["MINSC"], RETRATO["DYNAHEIR"]
    return (v.ABRE + fase("SaveGame(1)") + "saves:juntos,1 " + fase("uvMarca('todos')") + f"espera:1 foto:todos clique:{m} espera:2 foto:minsc "
            + fase("uvMarca('minsc')") + f"clique:{y} espera:2 foto:dynaheir " + fase("uvMarca('dynaheir')") + f"direito:{m} espera:3 foto:mochila "
            + fase("uvNaTela('mochila')") + f"clique:INVENTORY/quiver0 espera:1 foto:pegou clique:{y} espera:2 foto:deu "
            + fase("uvNaTela('deu')") + f"clique:{y} espera:2 foto:troca " + fase("uvLog('fim')") + "foto:fim saves:depois,2").split()


def comparar(s, log):
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    est = {n: [int(float(x)) for x in y.split()] for n, y in re.findall(r"UVREF estado (\S+) ([-\d. ]+)", log)}
    marca = dict(re.findall(r"UVREF marca (\S+) (.*)", log))
    antes = est.get("antes")
    if not antes:
        return ["a biblioteca nao respondeu: " + "; ".join(re.findall(r"UVREF ERRO .*|UVCONV .*", log))[:400]]
    cobra(antes[0] == -1 and antes[7] == 6, f"antes: vaga trocada sem tela aberta, ou sem 6 na equipe: {antes}")
    for n in ("mundo", "fechou"):
        cobra(est.get(n) == antes, f"{n}: as vagas nao voltaram: {antes} -> {est.get(n)}")
    for n, m, y in (("todos", 1, 1), ("minsc", 1, 0), ("dynaheir", 0, 1)):
        x = marca.get(n, "")
        cobra(f"MINSC={m}" in x and f"DYNAHEIR={y}" in x, f"{n}: selecao errada: {x}")
    for n, q in (("mochila", "MINSC"), ("troca", "DYNAHEIR")):
        x = re.search(rf"UVREF tela {n} (.*)", log)
        cobra(x and q in x.group(1).upper(), f"{n}: a tela devia ser de {q}: {x and x.group(1)}")
    ruim += re.findall(r"UVREF ERRO (.*)", log) + re.findall(r"UVCONV vaga.*", log)

    def itens(x, q):
        return next((Counter(y["itens"]) for n, y in x["fora"].items() if n.upper() == q), Counter())
    a, z = s["juntos"], s["depois"]
    cobra(set(z["equipe"]) == set(a["equipe"]) and len(z["equipe"]) == 6, f"a equipe mudou: {sorted(z['equipe'])}")
    for q in d.DOIS:
        y = next((y for n, y in z["fora"].items() if n.upper() == q), None)
        cobra(y and y["ea"] == d.FAMILIAR, f"{q} nao esta como convidado: {y and y['ea']}")
    for n in a["equipe"]:
        cobra(Counter(a["equipe"][n]["itens"]) == Counter(z["equipe"].get(n, {"itens": []})["itens"]), f"os itens de {n} mudaram")
    saiu = itens(a, "MINSC") - itens(z, "MINSC")
    entrou = itens(z, "DYNAHEIR") - itens(a, "DYNAHEIR")
    cobra(sum(saiu.values()) == 1 and saiu == entrou, f"a flecha nao passou do Minsc a Dynaheir: saiu {dict(saiu)}, entrou {dict(entrou)}")
    cobra(not itens(z, "MINSC") - itens(a, "MINSC") and not itens(a, "DYNAHEIR") - itens(z, "DYNAHEIR"), "item trocado de dono sem ninguem pedir")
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
        if not convidados.serve(a.copia):
            sys.exit("a biblioteca nao conhece o executavel desta copia")
        if "UV_CONVIDADOS" not in (a.copia / "override" / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:estado|tela|marca|entregou|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(s)
    ruim = comparar(lidas, log)
    print(*ruim or ["os dois retratos selecionam, abrem a mochila, recebem o item e nada se perde"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
