import pytest

import provar_tela_criacao as t

LOG = "x UVREF classes 1 - <2#10#Guerreiro|1#11#Mago>\nUVREF kits 1 2 <0#10#Guerreiro|1#25151#Berserker>\nUVREF kits nil nil <>\n"


@pytest.fixture
def over(tmp_path):
    (tmp_path / "clsrcreq.2da").write_text("2DA V1.0\n0\n HUMAN ELF\nMAGE 1 1\nFIGHTER 1 1\nBERSERKER 1 1\nMONK 0 1\n")
    (tmp_path / "KITLIST.2da").write_text("2DA V1.0\n*\n ROWNAME LOWER MIXED\n0 RESERVE * *\n1 BERSERKER 25179 25151\n2 KENSAI 25181 25153\n")
    (tmp_path / "K_F_H.2DA").write_text("2DA V1.0\n*\n KIT\n1 0\n2 1\n")
    return tmp_path


def test_tela_igual_a_tabela(over):
    assert len(t.ler(LOG)) == 2
    assert t.julgar(t.ler(LOG), over) == []


def test_kit_que_falta_kit_que_sobra_e_nome_repetido(over):
    assert "falta o kit BERSERKER" in t.julgar(t.ler("UVREF kits 1 2 <0#10#Guerreiro>"), over)[0]
    assert "sobra" in t.julgar(t.ler(LOG.replace("#Berserker", "#Berserker|2#25153#Kensai")), over)[0]
    assert "2 vezes" in t.julgar(t.ler(LOG.replace("#Berserker", "#Berserker|9#25151#Berserker")), over)[0]


def test_classe_que_falta_e_classe_que_sobra(over):
    r = t.julgar(t.ler("UVREF classes 1 - <2#10#Guerreiro|20#12#Monge>"), over)
    assert r == ["HUMAN classes: falta MAGE", "HUMAN classes: sobra MONK"]


def test_a_foto_dos_kits_espera_o_jogo_anotar_a_classe_certa():
    p = t.passos([1], [2]).split()
    assert p.index("log:UVREF.kits.1.12.") < p.index("foto:r1-c2")
    assert "foto:r3-classes-fim" in t.passos([3], []) and "kits" not in t.passos([3], [])


def test_o_xama_nao_tem_pagina_de_kits():
    p = t.passos([1], [10, 11])
    assert "kits.1.20" in p and "kits.1.21" not in p and p.endswith("foto:r1-c11-depois")


def test_o_mesmo_nome_com_outra_maiuscula_e_repetido(over):  # o gnomo mago via "Ilusionista" e "ilusionista" (25/12)
    assert "2 vezes" in t.julgar(t.ler("UVREF kits 1 2 <0#10#berserker|1#25151#Berserker>"), over)[0]
