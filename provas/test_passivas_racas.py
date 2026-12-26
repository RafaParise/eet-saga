import struct

import passivas_racas as p

SOMA = {"OPEN_LOCKS": -5, "FIND_TRAPS": 0, "PICK_POCKETS": 5, "MOVE_SILENTLY": 5, "HIDE_IN_SHADOWS": 10, "DETECT_ILLUSION": 0, "SET_TRAPS": 0}
ATR = {"MOD_STR": "0", "MOD_DEX": "1", "MOD_CON": "-1", "MOD_INT": "0", "MOD_WIS": "0", "MOD_CHR": "0"}


def texto(trancas, fim="- +1 Destreza, -1 Constituição."):
    return f"ELFOS: ... têm as seguintes características:\n- 90% de resistência a sono.\n– {trancas} Abrir Trancas, +5% Bater Carteiras, +5% Mover-se em Silêncio, +10% Esconder-se nas Sombras.\n{fim}"


def test_texto_certo_e_sinal_trocado():
    assert p.numeros_errados(texto("-5%"), SOMA, ATR) == []
    assert p.numeros_errados(texto("+5%"), SOMA, ATR) == [("Abrir Trancas", 5, -5)]


def test_atributo_que_o_texto_esquece_ou_inventa():
    assert p.numeros_errados(texto("-5%", "- +1 de Destreza, -1 de Constituição, -2 de Carisma."), SOMA, ATR) == [("Carisma", -2, 0)]
    assert p.numeros_errados(texto("-5%", "- +1 Destreza."), SOMA, ATR) == [("Constituição", 0, -1)]


def magia(*efs):
    """um cabecalho com os efeitos (opcode, alvo, p2)"""
    b = bytearray(0x72 + 40)
    b[:4] = b"SPL "
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for op, alvo, p2 in efs:
        e = bytearray(48)
        struct.pack_into("<HBBii", e, 0, op, alvo, 0, 0, p2)
        b += e
    return bytes(b)


def test_encanto_sem_o_teste_da_raca():
    m = {"SEM": magia((5, 2, 3)), "METADE": magia((324, 2, p.ELFO), (5, 2, 3)), "CERTA": magia((324, 2, p.MEIO), (318, 2, p.ELFO), (5, 2, 3)), "EMSI": magia((5, 1, 3)),
         "TERREMOTO": magia((39, 2, 0)), "IWIN169": magia((39, 2, 0)), "IDITM99": magia((5, 2, 3))}
    assert p.encantos(m.get, m) == [("IWIN169", "elfo"), ("IWIN169", "meio-elfo"), ("METADE", "meio-elfo"), ("SEM", "elfo"), ("SEM", "meio-elfo")]
