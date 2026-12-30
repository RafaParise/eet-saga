"""P330: a lista dos itens que a punga em combate nunca tira."""
import struct
from pathlib import Path

import itens_historia as ih
import pytest
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-pccand"


def test_le_o_roteiro_e_a_conversa():
    bcs = b'SC\nCR\nCO\nTR\n16450 0 0 0 0 "KEY09" "" OB\n0 0 ""OB\nTR\nCO\nRS\nRE\n100AC\n116OB\n0 0 ""OB\nOB\n0 ""OB\n0 0 0 0 0"MISC8T" "" AC\nRE\n'
    assert ih.citados_bcs(bcs, {0x4042: "PartyHasItem"}, {116: "TakePartyItem"}) == {("PartyHasItem", "key09"), ("TakePartyItem", "misc8t")}
    assert ih.citados_bcs(bcs, {1: "PartyHasItem"}, {11: "TakePartyItem"}) == set()
    assert ih.citados_dlg(['!PartyHasItem("Key09") Global("x","GLOBAL",1)', 'HasItem("sw1h32",[PC])']) == {("PartyHasItem", "key09"), ("HasItem", "sw1h32")}


def conversa(estado, resposta, acao):
    """um .dlg com um texto em cada uma das tres tabelas"""
    textos = [x.encode("latin-1") for x in (estado, resposta, acao)]
    cab, corpo, tabelas = bytearray(b"DLG V1.0" + bytes(0x2C)), b"", b""
    for k, (campo, t) in enumerate(zip((0x18, 0x20, 0x28), textos)):
        struct.pack_into("<II", cab, campo, len(cab) + 8 * k, 1)
        tabelas += struct.pack("<II", len(cab) + 24 + len(corpo), len(t))
        corpo += t
    return bytes(cab) + tabelas + corpo


def test_a_conversa_conta_nas_tres_tabelas():
    d = conversa('PartyHasItem("Blun30a")', '!HasItem("sw1h32",[PC])', 'TakePartyItem("misc8t")')
    assert ih.citados_dlg(ih.textos_dlg(d)) == {("PartyHasItem", "blun30a"), ("HasItem", "sw1h32"), ("TakePartyItem", "misc8t")}
    assert ih.textos_dlg(b"") == []


def test_numeros_aceita_hexa_e_decimal():
    assert ih.numeros("0x4042 PartyHasItem(S:Item*)\n116 TakePartyItem(S:Item*)\n1 See(O:x)", ih.EQUIPE) == {0x4042: "PartyHasItem", 116: "TakePartyItem"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_a_lista_do_jogo_inteiro(tmp_path):
    l = Leitor(COPIA)
    v = ih.levantar(l)
    assert {"key09", "blun30a", "keyalbi", "misc8t", "sw1h51", "misc9r", "key14"} <= set(v)  # chaves de porta, o bebe da Cernd, a mascara funeraria em pedacos
    assert not {"dagg01", "potn08", "arow01", "plat10", "misc07"} & set(v)  # adaga, pocao de cura, flecha, armadura +1, ouro
    assert all(len(i) <= 8 and struct.unpack_from("<I", l.ler(i, "itm"), 0x18)[0] & 4 for i in v)
    assert len(v) < 4096  # o que cabe na biblioteca
