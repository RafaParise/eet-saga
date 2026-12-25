import struct

import acertos_fichas as d
import pytest


def textos(*ts):
    return d.Textos([(0, [(d.SEM_SOM, t.encode()) for t in ts]) for _ in "ab"])


def ficha(a, b, tam=0x72):
    x = bytearray(tam)
    struct.pack_into("<ii", x, 8, a, b)
    return bytes(x)


def par(b, o=8):
    return struct.unpack_from("<ii", b, o)


def test_item_guarda_o_nome_de_nao_identificado():
    t = textos("Armadura", "Errado")
    assert par(d.dar_nome(ficha(0, 1), "itm", "Certo", t)) == (0, 2) and t.le(2) == "Certo" and t.novos == 1


def test_item_de_nome_unico_e_criatura_trocam_os_dois():
    t = textos("Errado", "Outro")
    assert par(d.dar_nome(ficha(0, 0), "itm", "Certo", t)) == (2, 2)
    assert par(d.dar_nome(ficha(0, 1), "cre", "Certo", t)) == (2, 2) and t.novos == 1


def test_usa_o_texto_que_ja_existe_e_nao_repete():
    t = textos("Errado", "Certo")
    b = d.dar_nome(ficha(-1, 0), "cre", "Certo", t)
    assert par(b) == (1, 1) and t.novos == 0 and d.dar_nome(b, "cre", "Certo", t) == b


def test_texto_com_voz_nao_serve():
    voz = struct.pack("<H8sII", 3, b"SOM", 0, 0)
    t = d.Textos([(0, [(voz, b"Certo")]) for _ in "ab"])
    assert t.numero("Certo") == 1


def test_descricao_so_deste_item():
    t = textos("x", "CA: +2 e peso")
    b = bytearray(ficha(0, 0))
    struct.pack_into("<ii", b, 0x50, -1, 1)
    certo = d.dar_descricao(bytes(b), "CA: +2", "CA: +3", t)
    assert par(certo, 0x50) == (-1, 2) and t.le(1) == "CA: +2 e peso" and t.le(2) == "CA: +3 e peso"
    assert d.dar_descricao(certo, "CA: +2", "CA: +3", t) == certo


def magia(alvo, mira, dura, codigos=(100, 219)):
    b = bytearray(0x72 + 40 + 48 * len(codigos))
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
    b[0x72 + 0xC] = alvo
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(codigos), 0)
    for i, c in enumerate(codigos):
        p = 0x72 + 40 + 48 * i
        struct.pack_into("<HB", b, p, c, mira)
        struct.pack_into("<I", b, p + 0xE, dura)
    return bytes(b)


def test_poder_volta_alvo_mira_e_duracao():
    assert d.dar_poder(magia(5, 1, 7200), magia(1, 2, 60)) == magia(1, 2, 60)


def test_poder_com_outros_efeitos_para():
    with pytest.raises(ValueError):
        d.dar_poder(magia(5, 1, 7200, (100, 9)), magia(1, 2, 60))


def test_poder_casa_pelo_codigo_do_efeito():
    certo = d.dar_poder(magia(5, 1, 7200, (219, 100)), magia(1, 2, 60, (100, 219)))
    assert certo == magia(1, 2, 60, (219, 100))
