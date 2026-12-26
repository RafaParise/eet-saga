import struct

import manda_em_si as m

SAI, TROCA, FORA = 'ActionOverride("Boo",LeaveParty())', 'ActionOverride("Boo",ChangeAIScript("",DEFAULT))', 'ActionOverride("Aerie",LeaveParty())'


def test_le_as_acoes_do_arquivo():
    a = (SAI + '\r\nSetGlobal("X","GLOBAL",1)').encode()
    d = bytearray(0x34)
    struct.pack_into("<II", d, 0x28, 0x34, 1)
    assert m.acoes(bytes(d + struct.pack("<II", 0x3C, len(a)) + a)) == [[SAI, 'SetGlobal("X","GLOBAL",1)']]


def test_ordem_a_si_antes_de_sair_e_suspeita_mesmo_com_a_saida_por_ultimo():
    assert m.suspeita([TROCA, "SetGlobal(1)", SAI, FORA], {"boo"}) == ("antes", TROCA, [SAI, FORA])
    assert m.suspeita([TROCA, SAI], {"boo"}) == ("antes", TROCA, [SAI])


def test_as_duas_formas_de_sair():
    assert m.suspeita([SAI, "LeaveParty()", "EscapeArea()"], {"boo"}) == ("duas", "LeaveParty()", [SAI, "LeaveParty()", "EscapeArea()"])


def test_o_jogo_original_nao_e_suspeito():
    assert m.suspeita([SAI, 'ActionOverride("Boo",Enemy())'], {"boo"}) is None
    assert m.suspeita([TROCA, FORA], {"boo"}) is None and m.suspeita([TROCA, SAI], {"aerie"}) is None
