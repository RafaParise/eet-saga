#!/usr/bin/env python3
"""provar_entrega_esquecida.py - numa COPIA: o que ficou por entregar num jogo (talento, cor, corpo) nao cai em quem tem o mesmo nome no save carregado depois (revisao do Duet de 27/12)

  python3 provar_entrega_esquecida.py COPIA DESTINO [--instalado]     ~4 min

Duas partidas, pelos botoes de verdade: Carregar de dentro do jogo, e Sair + Continuar no menu principal. Antes de sair, um pedido fica na fila para o protagonista; o save carregado e o mesmo, entao o nome bate.
Sem --instalado entram na copia, so durante a prova, o m_uvapar.lua e os botoes do projeto. Com --instalado vale o que a copia tem (numa montagem de antes do conserto: sai 1, e prova que a partida enxerga o defeito).
Saida 0 = nada entregue; 1 = o pedido caiu no save carregado; 2 = sem prova.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_talentos_menu as tm  # noqa: E402

MODS = Path(__file__).resolve().parent.parent / "mods"
# a fila espera ate `uvAparQuando`: o pedido fica pendente enquanto os botoes levam ao outro jogo. No menu principal o atalho da prova (uvEntra) para: quem clica e a prova
LUA = """
local uvLeva = uvEntra
function uvEntra(onde)
  if not uvPedi then return uvLeva(onde) end
  if uvViu ~= onde then uvViu = onde uvLog('tela ' .. onde .. (onde == 'menu' and ' continuar ' .. tostring(startEngine:HasGameToContinue()) or '')) end
  return ''
end
function uvPede(ms)
  uvPedi = uvAparNaVaga(0)
  uvAparEntrega(uvPedi, { 'SetGlobal("UVENTREGUE","GLOBAL",1)' })
  uvAparQuando = Infinity_GetClockTicks() + ms
  uvLog('pedido na fila ' .. #uvFila)
end
"""
VE = (1500, "uvLog('depois fila ' .. #uvFila .. ' entregue ' .. uvLe('UVENTREGUE'))")
# o Continuar so acende com o nome do ultimo save gravado no perfil (GetContinueSaveGameName); carregar nao grava esse nome, e o perfil da prova nasce sem ele (01/01/2027: o clique caia num botao apagado)
CAMPANHAS = ("", " SOA", " TOB", " BG1", " SOD", " EET")
INI = [f"Game Options/Last Save{c}={p.BASE.name}" for c in CAMPANHAS]
CASOS = {"carregar": [(3000, ""), (55000, "uvPede(25000)"), VE, (1000, "uvLog('fim')")], "continuar": [(3000, ""), (65000, "uvPede(45000)"), VE, (1000, "uvLog('fim')")]}
SAI = f"log:UVREF.pedido {f.OPCOES} espera:2 "
PASSOS = {"carregar": SAI + "clique:ESC_MENU/LOAD_GAME_BUTTON espera:1.5 clique:637,390 log:UVREF.tela.lista espera:1.5 foto:lista clique:LOAD/LOAD_BUTTON espera:14 foto:carregou log:UVREF.fim",
          "continuar": SAI + "clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 log:UVREF.tela.menu espera:3 foto:menu clique:START_MAIN/CONTINUE_BUTTON espera:16 foto:continuou espera:25 log:UVREF.fim"}


def postos(copia):
    ui = next(x for x in (copia / "override").iterdir() if x.name.lower() == "ui.menu")
    um, _, _ = tm.no_weidu(copia, ui.read_text(encoding="utf-8", errors="surrogateescape"), "entrega_esquecida.tph", {})
    return {ui: um, copia / "override/M_UVAPAR.lua": (MODS / "univo_aparencia/m_uvapar.lua").read_bytes()}


def julgar(linhas):
    """0 = nada entregue; 1 = entregue; 2 = sem prova"""
    if "pedido na fila 1" not in linhas or "fim" not in linhas or not any(x.startswith("tela ") for x in linhas):
        return 2
    return {"depois fila 0 entregue 0": 0, "depois fila 0 entregue 1": 1}.get(next((x for x in linhas if x.startswith("depois ")), ""), 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--instalado", action="store_true")
    o = ap.parse_args(argv)
    copia = o.copia.resolve()
    r = p.rodar(copia, o.destino, CASOS, PASSOS, extra=LUA, juntos=1, ini=INI, postos=None if o.instalado else lambda: postos(copia))
    saidas = []
    for nome in CASOS:
        linhas = [x.strip() for x in r.get(nome) or []]
        saidas.append(julgar(linhas))
        print(nome, ("certo: nada entregue", "ERRADO: o pedido do jogo de antes caiu no save carregado", "SEM PROVA")[saidas[-1]], "|", *linhas[-4:], sep="  ")
    return 2 if 2 in saidas else max(saidas)


if __name__ == "__main__":
    sys.exit(main())
