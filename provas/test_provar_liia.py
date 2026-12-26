"""provar_liia.py sem jogo"""
import struct
import zlib

import provar_liia as a
import pytest


def test_controle_troca_roteiro_e_gatilho_sem_mudar_o_tamanho():
    d = b"CRE dw#mg238" + b"DW#TG8\0\0" + b"fim"
    n = a.invocadora(d)
    assert len(n) == len(d) and b"DW#MG400" in n and b"DW#TG21\0" in n
    with pytest.raises(ValueError):
        a.invocadora(b"CRE liia")


def test_le_a_area_de_dentro_do_save():
    x = b"AREA" * 9
    z, nome = zlib.compress(x), b"BG0108.ARE\0"
    assert a.areas(b"SAV V1.0" + struct.pack("<I", len(nome)) + nome + struct.pack("<II", len(x), len(z)) + z) == {"bg0108.are": x}


def test_hostil_ou_morto_reprova_e_ausente_nao_vale():
    paz = [("eltan", 128, False), ("liia", 29, False)]
    assert a.julgar(paz)[0] is True and a.julgar([*paz, ("flamen", 255, False)])[0] is False and a.julgar([*paz, ("flamen", 128, True)])[0] is False
    assert a.julgar([]) [0] is None and a.julgar(paz[:1])[0] is None
