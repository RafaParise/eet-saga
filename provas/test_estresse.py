"""Testes do estresse (P165): o aviso das telas, o sorteio que se repete e o vigia do log."""
import random
import subprocess
import time

import estresse as t

MENU = """`
function x() end
`
menu
{
\tname 'UM'
\talign center center
\tonOpen "startEngine:OnQuitButtonClick()"
\tlabel
\t{
\t\tarea 0 0 1024 768
\t}
\tbutton
\t{
\t\tarea 100 100 50 20
\t\taction
\t\t"
\t\t\tstartEngine:OnQuitButtonClick()
\t\t\tstartEngine:OnMultiPlayerButtonClick()
\t\t"
\t}
}
menu
{
\tname 'CHOOSE_SPELLS'
\tlabel
\t{
\t\tarea 0 0 1 1
\t}
}
"""


def test_todo_menu_avisa_menos_o_que_derruba_e_ninguem_sai_do_jogo():
    m = t.avisa_tela(MENU)
    assert m.count("uvTela('UM')") == 1 and "uvTela('CHOOSE" not in m and "OnQuitButtonClick" not in m and "OnMultiPlayer" not in m and m.count("{") == m.count("}") and m.index("uvTela('UM')") > m.index("onOpen")


def test_mira_no_botao_da_tela_aberta_e_a_semente_repete():
    mapa = t.alvos(MENU)
    assert len(mapa["UM"]) == 1
    x, y = mapa["UM"][0]
    um, dois = ([t.sorteia(r, ["UM"], mapa) for _ in range(400)] for r in (random.Random(5), random.Random(5)))
    perto = sum(a[0] != "tecla" and abs(a[1] - x) < 5 and abs(a[2] - y) < 5 for a in um)
    assert um == dois and 180 < perto < 300 and {a[0] for a in um} == {"clique", "direito", "tecla"}
    assert all(a[0] == "tecla" or 0 <= a[1] < 1284 for a in um)


def test_vigia_ve_tela_erro_e_silencio(tmp_path):
    log = tmp_path / "jogo.log"
    log.write_text("INFO: LUA: UVREF tela UM\nERROR: attempt to index field '?' (a nil value)\nERROR: attempt to call global 'x'\n")
    v = t.Vigia(log)
    v.batida = time.monotonic() - 99
    assert v.olha("clique 1 2") == ["UM"] and time.monotonic() - v.batida < 1
    assert len(v.erros) == 1 and v.erros[0][1] == "clique 1 2" and v.olha() == ["UM"] and len(v.erros) == 1


def test_o_erro_guardado_e_a_mensagem_e_nao_a_linha_do_traceback(tmp_path):
    log = tmp_path / "jogo.log"
    log.write_text("INFO: [string \"menu\"]:4: attempt to index field '?' (a nil value)\nstack traceback:\n\tx\n")
    v = t.Vigia(log)
    v.olha("clique 1 2")
    assert [z[0] for z in v.erros] == ["INFO: [string \"menu\"]:4: attempt to index field '?' (a nil value)"]


def test_voltar_ao_menu_e_por_clique_e_a_saida_direta_fica_so_para_comparar(monkeypatch, tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/UI.MENU").write_text(MENU)
    visto = {}
    monkeypatch.setattr(t.p, "rodar", lambda copia, destino, casos, passos, **k: visto.update(casos=casos, passos=passos))
    for inicio, direta, gente in (("mundo", False, False), ("menu", False, True), ("menu-direto", True, False), ("criacao", False, True), ("nivel", False, False)):
        t.rodar(tmp_path, tmp_path / "d", [11], 5, 10, None, None, 1, inicio)
        assert ("QuitGame" in str(visto["casos"])) == direta and ("ESC_MENU/QUIT_GAME_BUTTON" in visto["passos"]["s11"]) == gente
        assert ("uvEntra = function" in str(visto["casos"])) == (inicio not in ("mundo", "nivel"))
        assert visto["passos"]["s11"].endswith("espera:120")


def test_na_criacao_o_sorteio_tem_rumo_e_fora_dela_nao_muda():
    r, mapa = random.Random(3), {"pronto CHARGEN_NAME": [(712, 322)], "pronto CHARGEN_RACE": [(804, 675)]}
    nome = [t.rumo(r, ["CHARGEN", "CHARGEN_NAME"], mapa) for _ in range(300)]
    raca = [t.rumo(r, ["CHARGEN", "CHARGEN_RACE"], mapa) for _ in range(300)]
    assert ("texto", "ze", "", 120) in nome and ("clique", 712, 322, 250) in nome and not any(a and a[0] == "texto" for a in raca)
    assert 80 < raca.count(("clique", 804, 675, 250)) < 160 and 10 < raca.count(None) < 70  # sobra sorteio comum: Voltar e Escape também se provam
    assert any(a and a[1:3] == (1007, 675) for a in (t.rumo(r, ["CHARGEN"], mapa) for _ in range(200)))
    assert t.rumo(r, ["WORLD_ACTIONBAR", "INVENTORY"], mapa) is None


def test_loja_espera_o_mundo_e_nao_abre_por_cima_do_menu():
    """01/01/2027: a loja pedida por relógio abriu por cima do menu principal e o clique seguinte derrubou o jogo"""
    lua = """agora, feito = 0, {}
function uvLog() end
function Infinity_GetClockTicks() return agora end
function uvA(a) feito[#feito + 1] = a end
""" + t.LUA + t.no_mundo('ActionOverride(Player1,StartStore("X",Player1))') + "\n" + t.no_mundo("RestParty()") + """
local function passo(q, ...) agora = q for _, n in ipairs({...}) do uvTela(n) end return #feito end
print(passo(100, 'START_MAIN'), passo(1000, 'WORLD_ACTIONBAR', 'START_MAIN'), passo(2000, 'INVENTORY'), passo(2400, 'WORLD_ACTIONBAR'), passo(2600, 'WORLD_ACTIONBAR'), passo(2700, 'WORLD_ACTIONBAR'), passo(2800, 'WORLD_ACTIONBAR'), feito[1])
"""
    saiu = subprocess.run(["luajit", "-"], input=lua, capture_output=True, text=True, check=True).stdout.split()
    assert saiu == ["0", "0", "0", "0", "1", "2", "2", 'ActionOverride(Player1,StartStore("X",Player1))']
