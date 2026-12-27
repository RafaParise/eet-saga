"""medir_magias_livro.py: as contas, com ficha de mentira; a partida e a prova de verdade."""
import struct

import medir_magias_livro as m


def ficha(efeitos):
    b = bytearray(0x2D4 + 0x108 * len(efeitos))
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efeitos))
    for i, (dono, tempo, prazo) in enumerate(efeitos):
        q = 0x2D4 + 0x108 * i
        struct.pack_into("<H", b, q + 0x1C, tempo)
        struct.pack_into("<I", b, q + 0x20, prazo)
        b[q + 0x8C:q + 0x8C + len(dono)] = dono.encode()
    return bytes(b)


def test_vence_pega_o_maior_prazo_e_pula_o_permanente():
    assert m.vence(ficha([("SPWI212", 0, 100), ("spwi212", 0, 90), ("SPWI212", 1, 999), ("UVK01", 0, 50)])) == {"SPWI212": 100, "UVK01": 50}


def test_a_conta_separa_execucao_de_duracao():
    # ordem no segundo 10; sai 1,2 s depois e dura 162 s
    ordem = 10
    prazos = {"UVK00": (ordem + m.MARCA) * m.TIQUES, "UVNW212": int((ordem + 1.2 + 162) * m.TIQUES)}
    assert m.medir(prazos, "UVNW212", "UVK00", 162) == 1.2
    assert m.medir(prazos, "SPWI212", "UVK00", 162) is None


def test_nomes_cabem_e_nao_se_repetem():
    n = [m.nome(x) for *_, x, _ in m.lances()] + [k for *_, k in m.lances()]
    assert len(set(n)) == len(n) and max(map(len, n)) <= 8


def test_toda_magia_nova_tem_a_velha_para_comparar():
    x = [x for *_, x, _ in m.lances()]
    assert {i[1:] for i in x if i[0] == "n"} == {i[1:] for i in x if i[0] == "v"}
    assert set(m.dl.REGRAS) <= {i[1:] for i in x}
