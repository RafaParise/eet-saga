import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_itens_iwd2 as g

VELHA, NOVA = "Este punhal foi fazido por anões.", "Anões fizeram este punhal."
BLOCO = "\n\nESTATÍSTICAS:\n\nDano: 1d4\n\nEspecial:\n- Resistência: +{}\n{}\nPeso: 1"
TROCAS = [[10, VELHA + BLOCO.format(5, "- Fogo: 50%"), NOVA + BLOCO.format(10, "- Fogo: 50%")],
          [11, VELHA + BLOCO.format(5, ""), NOVA + BLOCO.format(5, "")],
          [12, "Um anel.\n\nPeso: 0", "Anel simples.\n\nPeso: 0"]]


def test_copia_com_outro_numero_troca_a_historia_e_guarda_a_frase_do_norte():
    r = g.regras(TROCAS)
    fim = "\n\nSaiu do Norte em 1322, com saqueadores."
    assert g.trocar(TROCAS[1][1] + fim, r) == TROCAS[1][2] + fim
    assert g.trocar(TROCAS[0][1] + fim, r) == TROCAS[0][2] + fim


def test_correcao_de_um_item_nao_vaza_para_o_vizinho_da_mesma_historia():
    r = g.regras(TROCAS)
    assert "Resistência: +5" in g.trocar(TROCAS[1][1], r) and "Resistência: +10" in g.trocar(TROCAS[0][1], r)


def test_numero_que_outro_componente_mudou_fica():
    x = TROCAS[1][1].replace("1d4", "1d6")
    assert "Dano: 1d6" in g.trocar(x, g.regras(TROCAS))


def test_texto_de_fora_da_lista_nao_muda_e_repetir_nao_muda():
    r = g.regras(TROCAS)
    assert g.trocar("Outra coisa.\n\nPeso: 1", r) is None
    t = [a for _, a, _ in TROCAS] + ["Outra coisa."]
    p = g.planejar(t, r)
    depois = [p.get(i, x) for i, x in enumerate(t)]
    assert set(p) == {0, 1, 2} and g.planejar(depois, r) == {}
    assert g.conferir_instalado(depois, r) == [] and len(g.conferir_instalado(t, r)) == 2


def test_linha_a_mais_entra_no_lugar():
    a, d = "X.\n\nESTATÍSTICAS:\n\nInteligência: +1\nPeso: 4", "Y.\n\nESTATÍSTICAS:\n\nInteligência: +1\nConhecimento: +5\nPeso: 4"
    assert g.trocar(a, g.regras([[1, a, d]])) == d


@pytest.mark.parametrize("ruim", [[[1, "A.\n\nPeso: 1", "B~.\n\nPeso: 1"]], [[1, "A.\n\nPeso: 1", "B.\n\nPeso: 1"], [2, "A.\n\nPeso: 2", "C.\n\nPeso: 2"]],
                                  [[1, "A.\n\nDano: 1\nPeso: 1", "B.\n\nPeso: 1"]]])
def test_lista_ruim_para_antes_de_escrever(ruim):
    with pytest.raises(ValueError):
        g.regras(ruim)


def test_escreve_um_string_set_por_texto(tmp_path):
    g.escrever(tmp_path / "s", {7: "50% de chance\nlinha"})
    assert (tmp_path / "s/itens_iwd2.tph").read_text().endswith("STRING_SET 7 @7\n") and (tmp_path / "s/itens_iwd2.tra").read_text() == "@7 = ~50% de chance\nlinha~\n"


@pytest.mark.skipif(not g.TROCAS.is_file(), reason="sem a lista neste aparelho")
def test_a_lista_de_verdade_se_devolve():
    assert len(g.regras(json.loads(g.TROCAS.read_text(encoding="utf-8")))) == 175


def test_historia_que_outro_componente_reescreveu_e_acusada():
    r = g.regras(TROCAS)
    assert g.ausentes([a for _, a, _ in TROCAS], r) == [] == g.ausentes([d for _, _, d in TROCAS], r)
    assert g.ausentes([TROCAS[0][1], "Um anel reescrito.\n\nPeso: 0"], r) == ["Um anel."]


def test_linha_que_outro_componente_ja_trocou_fica_como_ele_deixou():
    x = TROCAS[0][1].replace("- Resistência: +5", "- Resistência a corte: +7%")
    assert "- Resistência a corte: +7%" in g.trocar(x, g.regras(TROCAS))
