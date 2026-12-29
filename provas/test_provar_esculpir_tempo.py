"""o juizo da provar_esculpir_tempo.py, sem partida (univo-core, 29/12/2026)"""
import struct

import provar_esculpir_tempo as p


def lidos(dobra):
    """dobra(jeito, magia, codigo) = este efeito dura o dobro?"""
    return {i: {op: p.MAGIAS[m][2] * (2 if dobra(jeito, m, op) else 1) - 2.9 for op in p.MAGIAS[m][0]} for i, (jeito, m, _) in enumerate(p.CASOS)}


def test_so_o_icone_dobra_e_defeito():
    s, linhas = p.julgar(lidos(lambda j, m, op: j == p.CONSERTO or j == p.HOJE and (m == p.ESCUDO or op == 142)))
    assert s == 1 and any("SPWI232" in x and "[28, 30, 84, 85]" in x for x in linhas) and linhas[-1].endswith("na escolha chega")


def test_tudo_dobra():
    assert p.julgar(lidos(lambda j, *_: j != p.SEM))[0] == 0


def test_conserto_que_nao_pega_e_dito():
    s, linhas = p.julgar(lidos(lambda j, m, _: j == p.HOJE and m == p.ESCUDO))
    assert s == 1 and linhas[-1].endswith("na escolha NAO chega")


def test_sem_o_controle_nao_ha_prova():
    assert p.julgar(lidos(lambda j, *_: j == p.CONSERTO))[0] == 2  # a biblioteca nao estava ligada
    assert p.julgar({0: {}})[0] == 2


def test_escolha_guarda_um_328_por_nome():
    molde = bytearray(0x72 + 80)
    struct.pack_into("<I", molde, 0x64, 0x72)
    b = p.escolha(bytes(molde), ("SPWI232", "UVRMFO"))
    fo, = struct.unpack_from("<I", b, 0x6A)
    assert (len(b) - fo) == 96 and struct.unpack_from("<H", b, 0x72 + 0x1E)[0] == 2
    assert [struct.unpack_from("<H", b, fo + 48 * i)[0] for i in (0, 1)] == [328, 328] and b[fo + 48 + 20:fo + 48 + 26] == b"UVRMFO"
    assert struct.unpack_from("<i", b, fo + 8)[0] == p.ESTADO and struct.unpack_from("<I", b, fo + 44)[0] == 1
