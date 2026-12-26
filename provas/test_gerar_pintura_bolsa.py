"""Testes da pintura da bolsa: a lógica em Lua (luajit, com o motor de mentira da pintura do item) e a separação dos materiais."""
import subprocess

import gerar_pintura_bolsa as g
import numpy as np
import pytest
import test_gerar_pintura_item as ti

TABELA = "uvBoVazio = 10 uvBoIco = { SACO = 1, CINTO = 2 } uvBoCor = { { [1] = 30, [2] = 31 }, { [0] = 40, [4] = 41 } }\n"
MOCHILA = """
function guarda(quem, ...) characters[quem] = characters[quem] or { equipment = {} } for i, r in ipairs({ ... }) do characters[quem].equipment['group' .. i] = { item = { res = r, name = 'nome ' .. r, icon = 'I' .. r } } end end
"""


def lua(codigo):
    partes = [ti.FALSO, (ti.g.FONTE / "m_uvitem.lua").read_text(encoding="utf-8"), ti.JANELA, (ti.g.FONTE / "m_uvitja.lua").read_text(encoding="utf-8"), TABELA, (g.FONTE / "m_uvitzc.lua").read_text(encoding="utf-8"), MOCHILA, codigo]
    r = subprocess.run(["luajit", "-"], input="\n".join(partes), capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return r.stdout.splitlines()


def test_a_bolsa_entra_depois_das_armas_e_uma_linha_por_codigo():
    assert lua("veste(1, 'SW1') guarda(1, 'SACO', 'POCAO', 'cinto', 'SACO') uvItAbre() for _, l in ipairs(uvItLinhas) do print(l.res, #l.partes) end") == ["SW1\t1", "CINTO\t2", "SACO\t2"]


def test_quem_so_tem_bolsa_abre_a_janela_e_quem_nao_tem_nada_recebe_o_aviso():
    s = lua("guarda(1, 'SACO') guarda(2) uvItAbre() print(uvItPeca().res, uvItRotulo(1), uvItRotulo(2)) uvItOutra() print(uvItPeca(), uvItTexto())")
    assert s[0] == "SACO\tDetalhe\tTecido" and s[1].startswith("nil\t") and "bolsa que se pinte" in s[1]


def test_clicar_no_vazio_da_lista_pede_para_escolher():
    s = lua("guarda(1, 'SACO') uvItAbre() uvItLinha = 0 print(uvItPeca(), uvItTexto())")
    assert s == ["nil\tEscolha na lista o que pintar."]


def test_paga_por_parte_sem_magia_nenhuma_e_a_cor_e_do_codigo():
    s = lua("""guarda(1, 'SACO') guarda(2, 'SACO') uvItAbre() uvItParte = 2 uvItClica(6) uvItPaga() print(entregue()) faz(uvFila[1].acoes) uvFila = {}
uvItAbre() uvItOutra() print(uvItPeca().pintada, uvItPeca().cor[2], uvItPeca().cor[1]) uvItVolta() print(entregue()) faz(uvFila[1].acoes) uvFila = {} uvItAbre() print(uvItPeca().pintada, uvItPeca().cor[2])""")
    assert s[0].startswith("TakePartyGold(20) ") and 'SetGlobal("UVI_SACO_2","GLOBAL",6)' in s[0] and "ApplySpell" not in s[0]
    assert s[1] == "true\t5\t30" and "ApplySpell" not in s[2] and s[3] == "false\t31"


def test_na_mochila_so_a_parte_pintada_ganha_desenho():
    s = lua("""guarda(1, 'SACO', 'CINTO') tela = inventoryScreen faz(uvItPinta('Elow', 'SACO', { [2] = 200 })) uvAparTick()
for i = 1, 5 do io.write(tostring(uvItIcTem('group1', i)), ' ') end print(uvItIcTem('group2', 1)) print(uvItIcBam('group1', 3), uvItIcQuadro('group1', 3))""")
    assert s == ["false false true false false false", "UVBOIC8\t2"]


def test_a_arma_continua_com_o_desenho_dela():
    s = lua("""veste(1, 'SW1') tela = inventoryScreen faz(uvItPinta('Elow', 'SW1', { [0] = 200 })) uvAparTick() print(uvItIcBam('weapon1', 1)) uvItAbre() print(uvItFigBam(1, false), uvBoTem(false), uvItRotulo(1))""")
    assert s == ["UVICC8", "UVIFC8\tfalse\tMetal"]


def test_previa_mostra_a_de_fabrica_e_so_troca_a_parte_escolhida():
    s = lua("""guarda(1, 'CINTO') uvItAbre() print(uvBoTem(false), uvBoTem(true), uvBoFabrica(), uvItFigQuadro(1, false)) uvItParte = 2 uvItClica(6)
print(uvBoTem(true), uvItFigBam(4, true), uvItFigQuadro(4, true), uvItFigQuadro(1, true), uvItFigQuadro(4, false))""")
    assert s == ["true\tfalse\tUVBOF02\t10", "true\tUVBOG05\t8\t10\t10"]


def test_reparte_respeita_a_cor_e_a_caixa():
    # pano azul, cordão vermelho dentro da caixa, e um vermelho solto fora dela, que é pano
    cor = np.array([[32, 96, 208]] * 6 + [[160, 32, 56]] * 6 + [[160, 32, 56]])
    xy = np.array([[i, 50] for i in range(6)] + [[15 + i, 20] for i in range(6)] + [[40, 55]])
    p = g.reparte("IBAG04", cor, xy).tolist()
    assert p == [g.PANO] * 6 + [g.DETALHE] * 6 + [g.PANO]


def test_o_que_esta_dentro_da_bolsa_nao_se_pinta():
    cor, xy = np.array([[224, 0, 0]] * 5 + [[122, 64, 48]] * 5), np.array([[i, 0] for i in range(5)] + [[i, 20] for i in range(5)])
    p = g.reparte("IBAG05", cor, xy)
    assert p.tolist() == [g.FORA] * 5 + [g.COURO] * 5
    assert g.FORA not in g.original(cor, p, g.tons(cor, p, False), [[(i, i, i)] * 12 for i in range(256)])


@pytest.mark.parametrize("claro_primeiro", (False, True))
def test_tom_segue_a_claridade(claro_primeiro):
    cor = np.array([[v] * 3 for v in range(10, 250, 10)])
    t = g.tons(cor, np.full(len(cor), g.COURO), claro_primeiro)
    d = np.diff(t)
    assert {t[0], t[-1]} == {0, 11} and ((d <= 0) if claro_primeiro else (d >= 0)).all()
