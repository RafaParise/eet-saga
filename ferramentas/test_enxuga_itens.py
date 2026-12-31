"""enxuga_itens.py: o item so troca onde e entregue ou guardado, e o efeito sem funcao sai sem levar os outros."""
import struct

import enxuga_itens as x

MUDA = {"velho": "novo"}


def ef(op, rec="", p1=0, tempo=2, dur=0):
    e = bytearray(48)
    struct.pack_into("<HBBii", e, 0, op, 1, 0, p1, 0)
    e[12] = tempo
    struct.pack_into("<i", e, 14, dur)
    e[20:28] = rec.encode().ljust(8, b"\0")
    return bytes(e)


def lista(n, *efs):
    return x.lista(n, list(efs), MUDA, lambda s: s == "vazio", lambda s: s in ("vazio", "velho", "magia"))


def test_item_troca_so_no_efeito_de_item():
    assert lista("a", ef(122, "VELHO"), ef(146, "VELHO")) == [ef(122, "NOVO"), ef(146, "VELHO")]


def test_efeito_sem_funcao_sai():
    assert lista("a", ef(206, "SUMIU"), ef(326, "VAZIO"), ef(146, "SUMIU"), ef(206, "MAGIA"), ef(206, "MAGIA"), ef(101), ef(101)) == [ef(206, "MAGIA"), ef(101)]
    assert lista("a", ef(0), ef(126)) == [ef(0), ef(126)] and lista("handgf", ef(0), ef(0, p1=2)) == [ef(0, p1=2)]
    assert lista("plat17", ef(126, tempo=0), ef(126)) == [ef(126)]


def test_escudo_volta_ao_que_a_descricao_diz():
    assert lista("dntshd2", ef(86, p1=15, tempo=0, dur=120), ef(89, tempo=0, dur=120), ef(89, p1=10)) == [ef(86, p1=15, tempo=0, dur=102), ef(89, p1=15, tempo=0, dur=102), ef(89, p1=10)]


def test_vagas_e_ficha():
    assert x.nas_vagas(b"??" + b"VELHO\0\0\0ab" + b"OUTRO\0\0\0cd", 2, 2, 10, MUDA) == b"??" + b"NOVO\0\0\0\0ab" + b"OUTRO\0\0\0cd"


def test_roteiro_e_conversa_so_na_acao_que_entrega():
    o = "OB\n0 0 0 0 0 0 0 1 0 0 0 0 \"\"OB\n" * 3
    a = lambda n, s, z="": f"AC\n{n}{o}0 0 0 0 0\"{s}\" \"{z}\" AC\n"  # noqa: E731
    assert x.roteiro((a(82, "VELHO") + a(31, "VELHO") + a(256, "LOJA", "VELHO")).encode(), MUDA).decode() == a(82, "NOVO") + a(31, "VELHO") + a(256, "LOJA", "NOVO")
    assert x.falado('GiveItemCreate("Velho",Player1,1,0,0)\r\nPartyHasItem("VELHO")', MUDA) == 'GiveItemCreate("NOVO",Player1,1,0,0)\r\nPartyHasItem("VELHO")'


def test_tabela_de_tesouro_com_quantidade():
    assert x.tabela("rndtres", b"1 VELHO*2 A,VELHO VELHOS\n", MUDA) == b"1 NOVO*2 A,NOVO VELHOS\n" and x.tabela("tooltip", b"VELHO 1\n", MUDA) == b"VELHO 1\n"


def test_protecao_com_outra_grafia_e_a_mesma():
    """31/12: o Lamento das Virgens trazia spwi205 e SPWI205, e as duas ficavam"""
    assert lista("a", ef(206, "magia"), ef(206, "MAGIA")) == [ef(206, "magia")]


def test_texto_da_armadura_diz_o_que_ela_da():
    velho, novo = x.TEXTO["ohdarmor"]
    assert x.re.sub(velho, novo, "- Carisma: -2\n- Resistência à Magia: +25%\n- Fogo: +25%") == "- Carisma: -2\n- Resistência à Magia: +15%\n- Fogo: +25%"


def test_lista_do_que_aparece_na_mao_perde_o_item_que_saiu():
    d = b"ADIS - 0\nPOTN08 UVUS0000 1\nwand01 UVUS0600 1\n"
    assert x.sem_os_que_sairam(d, {"potn08", "wand01"}) == b"ADIS - 0\n"
    assert x.sem_os_que_sairam(d, {"outro"}) == d
