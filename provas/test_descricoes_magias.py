import struct

import descricoes_magias as D
import pytest


def spl(nome, desc, tipo=1):
    b = bytearray(0x72)
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<i", b, 0x50, desc)
    return bytes(b)


def itm(op, res):
    b = bytearray(0x72)
    struct.pack_into("<I", b, 0x6A, 0x72)
    ef = bytearray(48)
    struct.pack_into("<H", ef, 0, op)
    ef[20:20 + len(res)] = res.encode()
    return bytes(b + ef)


def sto(item="", cura=""):
    b = bytearray(0x9C)
    struct.pack_into("<II", b, 0x70, 0x9C, 1)
    return bytes(b) + cura.encode().ljust(12, b"\0") + item.encode().ljust(28, b"\0")


@pytest.mark.parametrize("texto,quer", [("", "vazia"), ("Oi, amigo.", "sem ficha"), ("Medo\nNível: 1", "ficha com outro nome"), ("Luz\nNível: 1", "")])
def test_defeito(texto, quer):
    assert D.defeito("Luz", texto) == quer


@pytest.fixture
def jogo(tmp_path, monkeypatch):
    (tmp_path / "override").mkdir()
    monkeypatch.setattr(D, "ler_tlk", lambda p: ["", "Luz", "Oi, amigo.", "Luz\nNível: 1"])
    return tmp_path


def test_so_inimigo_nao_reprova(jogo):
    (jogo / "override/IWWI001.spl").write_bytes(spl(1, 2))
    (jogo / "override/x.itm").write_bytes(itm(146, "IWWI001"))
    assert D.main([str(jogo)]) == 0


@pytest.mark.parametrize("arq,dado", [("x.itm", itm(147, "iwwi001")), ("t.sto", sto(cura="IWWI001")), ("l.2da", b"1 IWWI001 x")])
def test_o_jogador_alcanca(jogo, arq, dado):
    (jogo / "override/IWWI001.spl").write_bytes(spl(1, 2))
    (jogo / "override" / arq).write_bytes(dado)
    assert D.main([str(jogo)]) == 1


def test_descricao_certa_passa_mesmo_ensinada(jogo):
    (jogo / "override/IWWI001.spl").write_bytes(spl(1, 3))
    (jogo / "override/x.itm").write_bytes(itm(147, "IWWI001"))
    assert D.main([str(jogo)]) == 0


def test_artigo_e_pontuacao_nao_contam():
    assert D.defeito("Capa de Medo", "Capa do Medo\nNível: 4") == ""
    assert D.defeito("Ajudar", "Ajuda\nNível: 2") == "ficha com outro nome"


def test_a_da_lista_reprova_sozinha_e_a_escondida_nao(jogo):
    (jogo / "override/SPWI101.spl").write_bytes(spl(1, 2))
    assert D.main([str(jogo)]) == 1
    (jogo / "override/HideSpl.2da").write_bytes(b"1 SPWI101 1")
    (jogo / "override/x.itm").write_bytes(itm(147, "SPWI101"))
    assert D.main([str(jogo)]) == 0


def test_speldesc_nao_e_caminho(jogo):
    (jogo / "override/IWWI001.spl").write_bytes(spl(1, 2))
    (jogo / "override/speldesc.2da").write_bytes(b"IWWI001 5")
    assert D.main([str(jogo)]) == 0


def test_item_a_venda_com_nome_de_magia_nao_conta(jogo):
    (jogo / "override/OHBGLOV1.spl").write_bytes(spl(1, 2))
    (jogo / "override/t.sto").write_bytes(sto(item="OHBGLOV1"))
    assert D.main([str(jogo)]) == 0


def test_sem_magia_e_falta_de_dado(jogo):
    assert D.main([str(jogo)]) == 2
