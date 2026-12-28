#!/usr/bin/env python3
"""provar_telas_convidado.py - P228, numa COPIA: com 6 na equipe e a biblioteca convidados.so, abrir mochila, ficha e magias dos dois convidados.

Cobra: cada tela abre NO convidado; um item dele passa para o protagonista pelo retrato; salvar com a mochila dele aberta grava a equipe certa;
ao fechar, as seis vagas sao as de antes; ninguem some, nenhum item some nem se duplica.
Uso: python3 ferramentas/provar_telas_convidado.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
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
import provar_volta as v  # noqa: E402

MUNDO, MOCHILA, FICHA, MAGO = 0, 3, 4, 5
PARADAS = ("juntos", "dentro", "depois")
AJUDA = """
function uvQuem(nome) for _, x in ipairs(uvConvidados()) do if x.dica:upper():find(nome, 1, true) then return x end end end
function uvEstado(onde) uvLog('estado ' .. onde .. ' ' .. table.concat({uvConvEstado()}, ' ')) end
function uvAbre(nome, tela)
  local x = uvQuem(nome)
  uvLog('convidado ' .. nome .. ' ' .. x.id .. ' ' .. x.retrato .. ' ' .. x.vida .. '/' .. x.vidaMax)
  uvConvTela(x.id)
  e:GetActiveEngine():OnLeftPanelButtonClick(tela)
end
function uvNaTela(onde)
  local n = onde == 'ficha' and currentID or id  -- a ficha tem a variavel dela
  uvEstado(onde) uvLog('tela ' .. onde .. ' ' .. tostring(n) .. ' ' .. tostring(characters[n] and characters[n].name))
end
"""


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]"""
    def fecha(onde):
        return [(4000, False, f"e:GetActiveEngine():OnLeftPanelButtonClick({MUNDO})"), (2500, True, f"uvEstado('{onde}')")]
    cria = [(ms, True, x) for ms, x in d.fases()[1:4]]
    out = [*cria, (2000, True, "uvLog('lista ' .. uvConvDiag()) uvLog('quantos ' .. #uvConvidados()) uvEstado('antes')")]
    out += [(2500, True, f"uvAbre('MINSC', {MOCHILA})"), (9000, False, "uvNaTela('mochila')"), (4000, False, "worldScreen:OnQuickSaveButtonClick(false)"),
            (2000, False, "uvEstado('salvou')"), *fecha("fechou-mochila")]
    out += [(2500, True, f"uvAbre('DYNAHEIR', {FICHA})"), (3500, False, "uvNaTela('ficha')"), *fecha("fechou-ficha")]
    out += [(2500, True, f"uvAbre('DYNAHEIR', {MAGO})"), (3500, False, "uvNaTela('magias')"), *fecha("fechou-magias")]
    out += [(6000, True, p.OLHA + r.eval_("SaveGame(1)")), (1000, True, "uvLog('fim')")]
    return out


def onde(texto):
    """o numero da fase que contem o texto (o log dela sai DEPOIS de rodar)"""
    return next(i for i, (_, _, x) in enumerate(fases(), 1) if texto in x)


def lua():
    return r.MOTOR + AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(texto):
        return f"log:UVREF.fase.{onde(texto)}[.] "
    return (v.ABRE + fase("SaveGame(1)") + "espera:2 saves:juntos,1 log:UVREF.quantos.2 " + fase("uvNaTela('mochila')")
            + "espera:1 foto:mochila clique:INVENTORY/quiver0 espera:1 foto:pegou clique:RIGHT_SIDEBAR/Infinity_OnPortraitLClick espera:2 foto:deu "
            + fase("uvEstado('salvou')") + "saves:dentro,2 foto:salvou " + fase("uvNaTela('ficha')") + "espera:1 foto:ficha "
            + fase("uvNaTela('magias')") + "espera:1 foto:magias " + fase("uvLog('fim')") + "foto:fim saves:depois,3").split()


def comparar(s, log):
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    est = {n: [int(float(x)) for x in t.split()] for n, t in re.findall(r"UVREF estado (\S+) ([-\d. ]+)", log)}
    ids = {n: int(float(i)) for n, i in re.findall(r"UVREF convidado (\S+) ([-\d.]+)", log)}
    antes = est.get("antes")
    if not antes:
        return ["a biblioteca nao respondeu: " + "; ".join(re.findall(r"UVREF ERRO .*|UVCONV .*", log))[:400]]
    cobra(antes[0] == -1 and antes[7] == 6, f"antes: vaga trocada sem tela aberta, ou sem 6 na equipe: {antes}")
    for n in ("fechou-mochila", "fechou-ficha", "fechou-magias"):
        cobra(est.get(n) == antes, f"{n}: as vagas nao voltaram: {antes} -> {est.get(n)}")
    for n, q in (("mochila", "MINSC"), ("salvou", "MINSC"), ("ficha", "DYNAHEIR"), ("magias", "DYNAHEIR")):
        x = est.get(n)
        cobra(x and x[0] == 5 and x[6] == ids.get(q) and x[1:6] == antes[1:6], f"{n}: {q} ({ids.get(q)}) devia estar na vaga 5: {x}")
    for n, q in (("mochila", "MINSC"), ("ficha", "DYNAHEIR"), ("magias", "DYNAHEIR")):
        x = re.search(rf"UVREF tela {n} (.*)", log)
        cobra(x and q in x.group(1).upper(), f"{n}: a tela abriu em {x and x.group(1)}")
    for erro in re.findall(r"UVREF ERRO (.*)", log) + re.findall(r"UVCONV vaga .*", log):
        ruim.append(erro)

    def tudo(x):
        return Counter(i for lado in ("equipe", "fora") for n, y in x[lado].items() if lado == "equipe" or n.upper() in d.DOIS for i in y["itens"])
    a = s["juntos"]
    for quando in PARADAS:
        x = s[quando]
        cobra(set(x["equipe"]) == set(a["equipe"]) and len(x["equipe"]) == 6, f"{quando}: a equipe mudou: {sorted(x['equipe'])}")
        for q in d.DOIS:
            y = next((y for n, y in x["fora"].items() if n.upper() == q), None)
            cobra(y and y["ea"] == d.FAMILIAR and y["area"] == a["equipe"]["Player1"]["area"], f"{quando}: {q} nao esta como convidado: {y and (y['area'], y['ea'])}")
        cobra(tudo(x) == tudo(a), f"{quando}: item sumiu ou dobrou: {tudo(a) - tudo(x)} {tudo(x) - tudo(a)}")
    minsc = {q: next(Counter(y["itens"]) for n, y in s[q]["fora"].items() if n.upper() == "MINSC") for q in PARADAS}
    heroi = {q: Counter(s[q]["equipe"]["Player1"]["itens"]) for q in PARADAS}
    saiu = minsc["juntos"] - minsc["depois"]
    cobra(sum(saiu.values()) == 1 and heroi["depois"] - heroi["juntos"] == saiu, f"o item nao passou do Minsc ao protagonista: saiu {dict(saiu)}, entrou {dict(heroi['depois'] - heroi['juntos'])}")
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
        os.environ["UVABRIU_SO"] = str(convidados.compilar())  # o foto_jogo a poe no LD_PRELOAD do jogo
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:estado|tela|convidado|quantos|lista|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(s)
    ruim = comparar(lidas, log)
    print(*ruim or ["mochila, ficha e magias dos dois convidados: abrem neles, o item passa e nada se perde"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
