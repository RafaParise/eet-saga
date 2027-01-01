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


def corpo(*linhas):
    return "Um machado.\n\nESTATÍSTICAS:\n" + "\n".join(linhas) + "\nPeso: 1"


def test_o_salvamento_sai_do_arquivo_e_nao_do_nome():
    medo = "- Medo: 50% de chance de medo (Jogada de Salvamento de Vontade)"
    dreno = "- Vampírica: 1d4 (Jogada de Salvamento de Fortitude para evitar)"
    t = [corpo(medo), corpo(medo.replace("50%", "33%")), corpo(dreno), corpo(dreno), "Fala: a Jogada de Salvamento de Vontade."]
    m = {0: [[(24, 0, 1, ""), (12, 0, 4, "")]], 1: [[(24, 0, 2, "")]], 2: [[(12, 0, 4, "")]]}  # o texto 3 nao tem item: segue a linha igual
    p, sem = g.salvamentos(t, m)
    assert ["contra Feitiço)" in p[0], "contra Sopro)" in p[1], "contra Morte para evitar)" in p[2], p[3] == p[2], 4 in p, sem] == [True, True, True, True, False, []]
    assert g.salvamentos([p.get(i, x) for i, x in enumerate(t)], m) == ({}, [])


def test_sem_acordo_ou_sem_medida_o_texto_fica():
    y = "- Vampírica: 1d4 (Jogada de Salvamento de Fortitude para evitar)"
    p, sem = g.salvamentos([corpo(y)] * 3, {0: [[(12, 0, 4, "")]], 1: [[(12, 0, 16, "")]]})
    assert "contra Morte" in p[0] and "contra Petrificação/Transmutação" in p[1] and sem == [(2, y)] and 2 not in p


def test_bonus_diz_todos_os_salvamentos_que_o_item_da():
    p, sem = g.salvamentos([corpo("- Bônus de Jogada de Salvamento: +1 em Fortitude")], {0: [[(33, 1, 0, ""), (35, 1, 0, ""), (36, 1, 0, ""), (37, 9, 0, "")]]})
    assert "- Bônus de Jogada de Salvamento: +1 contra Morte, Petrificação/Transmutação e Sopro\n" in p[0] and not sem


def test_a_chance_escrita_e_a_do_arquivo():
    rup = "- Ruptura: {}todo morto-vivo ou extraplanar atingido precisa passar numa Jogada de Salvamento de Fortitude ou é destruído"
    t = [corpo("- Atordoamento: 50% de chance (Jogada de Salvamento de Fortitude)"), corpo(rup.format("")), corpo(rup.format("")), corpo(rup.format("50% de chance. "))]
    m = {0: [[(45, 0, 4, "", 25)]], 1: [[(13, 0, 4, "", 50)]], 2: [[(13, 0, 4, "", 100)]], 3: [[(13, 0, 4, "", 50), (13, 1, 4, "", 25)]]}
    p, _ = g.salvamentos(t, m)
    novo = "- Ruptura: 50% de chance de o morto-vivo ou extraplanar atingido precisar passar numa Jogada de Salvamento contra Morte ou ser destruído"
    assert "Atordoamento: 25%" in p[0] and novo in p[1] and "Ruptura: todo" in p[2] and novo in p[3]
    assert g.salvamentos([p[i] for i in range(4)], m) == ({}, [])


def test_nome_que_o_corretor_acertou_depois_nao_falta():
    r = g.regras(TROCAS)
    jogo = [d.replace("Anel simples", "Anel liso") for _, _, d in TROCAS]
    assert g.conferir_instalado(jogo, r) == ["1 historias novas que nao estao no jogo"]
    assert g.conferir_instalado(jogo, r, pares=[("Anel simples", "Anel liso")]) == []
    assert g.conferir_instalado(jogo, r, pares=[("Anel simples", "Anel torto")])
