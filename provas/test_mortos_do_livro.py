"""mortos_do_livro.py: magia, projetil e lista de mentira; o jogo de verdade e conferido por --provar e a partida por medir_pulsos.py."""
import struct

import mortos_do_livro as m

CASO = dict(linha=["Duração: 1 turno", f"Duração: {m.TEXTO}"], itens=["cdid521"])
EFEITOS = bytes(range(0x30)) * 3


def spl(habs):
    """habs = [(nivel, projetil)], todas com os mesmos tres efeitos"""
    b = bytearray(0x72 + 0x28 * len(habs))
    struct.pack_into("<IHI", b, 0x64, 0x72, len(habs), len(b))
    for k, (nivel, pro) in enumerate(habs):
        p = 0x72 + 0x28 * k
        struct.pack_into("<H", b, p + 0x10, nivel)
        struct.pack_into("<HH", b, p + 0x1E, 3, 3 * k)
        struct.pack_into("<H", b, p + 0x26, pro + 1)
    return bytes(b) + EFEITOS * len(habs)


def pro(pulsos):
    b = bytearray(0x300)
    b[0x216] = pulsos
    return bytes(b)


def jogo():
    ids = "IDS V1.0\n473 UWARD\n" + "".join(f"{600 + n} {m.arq(n).upper()}\n" for _, n in m.degraus())
    item = bytearray(0x72)
    return {"sppr521.spl": spl([(n, 600 + c) for n, c in m.degraus()]), "uward.pro": pro(10), "projectl.ids": ids.encode(), "cdid521.itm": bytes(item),
            **{f"{m.arq(c)}.pro": pro(10 * c) for _, c in m.degraus()}}


def erros(j, texto=CASO["linha"][1]):
    return m.conferir(lambda n, e: j[f"{n}.{e}"], lambda r: f"Nome\n{texto}\nÁrea", CASO)


def test_um_turno_por_nivel_e_o_contador_cabe_num_byte():
    assert m.degraus()[0] == (1, 9) and m.degraus()[-1] == (25, 25) and len(m.degraus()) == 17
    assert max(m.POR_NIVEL * c for _, c in m.degraus()) <= 255


def test_o_jogo_certo_passa():
    assert erros(jogo()) == []


def test_pega_pulso_projetil_nivel_efeito_e_texto_errados():
    j = jogo()
    assert any("uvward12" in x for x in erros({**j, "uvward12.pro": pro(12)}))
    trocado = [(n, 600 + c + (c == 14)) for n, c in m.degraus()]
    assert erros({**j, "sppr521.spl": spl(trocado)}) == ["nivel 14: projetil 615, devia ser 614"]
    assert "niveis errados" in erros({**j, "sppr521.spl": spl([(1, 473)])})[0]
    b = bytearray(j["sppr521.spl"])
    b[-1] ^= 1
    assert erros({**j, "sppr521.spl": bytes(b)}) == ["nivel 25: efeitos diferentes dos do primeiro"]
    assert "o texto nao diz" in erros(j, "Duração: 1 turno")[0]
    item = bytearray(0x72)
    struct.pack_into("<i", item, 0x54, 7)
    assert "pergaminho" in erros({**j, "cdid521.itm": bytes(item)})[0]


def test_copia_com_outro_desenho_vale_e_copia_com_outra_regra_nao():
    j = jogo()
    habs = [(n, 700 if c == 14 else 600 + c) for n, c in m.degraus()]
    j = {**j, "sppr521.spl": spl(habs), "projectl.ids": j["projectl.ids"] + b"700 uvpr077\n"}
    copia = bytearray(pro(140))
    copia[0x201], copia[0x21A], copia[0x21C:0x222] = 4, 1, b"UWARDX"
    assert erros({**j, "uvpr077.pro": bytes(copia)}) == []
    for onde, valor in ((0x216, 10), (0x206, 9), (0x210, 5), (0x201, 8), (0x30, 1)):  # pulsos, raio, espera, marca de area, fora da area
        x = bytearray(copia)
        x[onde] = valor
        assert erros({**j, "uvpr077.pro": bytes(x)}) == ["nivel 14: projetil 700, devia ser 614"], hex(onde)


def test_so_isso_pega_mudanca_fora_do_combinado():
    a, d = spl([(1, 473)]), jogo()["sppr521.spl"]
    assert m.so_isso(a, d)
    for onde in (0x30, 0x72 + 0x12, 0x72 + 0x28 * 5 + 0xE, 0x72 + 0x28 * 5 + 0x20, len(d) - 5):
        x = bytearray(d)
        x[onde] ^= 1
        assert not m.so_isso(a, bytes(x)), hex(onde)
    assert not m.so_isso(a, d + b"\0")


def test_a_linha_so_se_for_a_do_jogo():
    assert m.linha_nova("Nome\r\nDuração: 1 turno\r\nÁrea") == ["Duração: 1 turno", f"Duração: {m.TEXTO}"]
    assert m.linha_nova("Duração: 1 turno/nível") is None


def test_o_componente_avisa_e_nao_toca_no_que_nao_conhece():
    t = m.gerar(CASO)
    assert "ficou como estava" in t and t.count("ADD_PROJECTILE") == 17 and "WRITE_BYTE 0x216 250" in t
