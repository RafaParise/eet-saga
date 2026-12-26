"""P168: o juiz da cena da Alameda. Sem jogo."""
import struct

import provar_cena_alameda as c


def _are(fase, *quem):
    b = bytearray(0x11C)
    struct.pack_into("<IH", b, 0x54, len(b), len(quem))
    for q in quem:
        x = bytearray(0x110)
        x[0x80:0x80 + len(q)] = q.encode()
        b += x
    struct.pack_into("<II", b, 0x88, len(b), 1)
    v = bytearray(84)
    v[:10] = b"CutScene01"
    struct.pack_into("<i", v, 0x28, fase)
    return bytes(b + v)


def test_corrente_inteira_parada_ou_com_resto():
    assert c.julgar({"ar0700": _are(5, "AMNG1")}, "ar0700") == []
    assert c.julgar({"ar0700": _are(3, "CSIREN")}, "ar0700") == ["a cena parou no passo 3 de 5", "ator que ficou: csiren"]
    assert c.julgar({"ar0700": _are(5)}, "ar0300") == ["a equipe esta em ar0300"] and c.julgar({}, "") == ["a Alameda nao esta no save"]


def test_espera_o_fim_da_cena_e_nao_o_marco_que_sai_antes_dela():
    """26/12: a prova desistiu 40 s depois, com os magos encapuzados ainda falando; a cena corre por uns 3 minutos com o relogio da prova parado"""
    assert "acabou" not in c.PASSOS and c.PASSOS.count("log:UVREF.fim") * 40 >= 300
    assert c.PASSOS.index("saves:") > c.PASSOS.rindex("log:UVREF.fim")
