import struct

import conferir_componente as c


def spl(nome, resto=b"\1" * 40):
    b = bytearray(0x60) + resto
    struct.pack_into("<I", b, 8, nome)
    return bytes(b)


def test_numero_de_texto_diferente_com_o_mesmo_texto_e_igual():
    assert c.diferenca(spl(1), spl(2), ".spl", [b"x", b"Cura"], [b"x", b"y", b"Cura"]) == ""


def test_texto_ou_conteudo_diferente_aparece():
    assert "texto" in c.diferenca(spl(1), spl(1), ".spl", [b"x", b"Cura"], [b"x", b"Dano"])  # mesmo arquivo, texto trocado no dialog.tlk
    assert "texto" in c.diferenca(spl(1), spl(2), ".spl", [b"x", b"Cura"], [b"x", b"y", b"Dano"])
    assert "conteúdo" in c.diferenca(spl(1), spl(1, b"\2" * 40), ".spl", [b"x", b"Cura"], [b"x", b"Cura"])
    assert "bytes" in c.diferenca(b"2DA a", b"2DA ab", ".2da", [], [])


def test_componente_ausente_e_sem_prova(tmp_path):
    assert c.comparar(tmp_path, tmp_path, "970") == 2
