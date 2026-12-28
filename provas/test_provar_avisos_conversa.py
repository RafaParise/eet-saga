import struct

import provar_avisos_conversa as P

REF = {"melissan": 11, "oswald": 22}
LOG = f"UVREF responde Dê-nos um {P.FICA}, Oswald.\n" * 2


def dia(**muda):
    return {"antes": {1}, "melissan": {1, 11}, "oswald": {1, 11, 22}} | muda


def test_comparar():
    assert P.comparar(LOG, dia(), REF) == []
    assert len(P.comparar(LOG, dia(antes={11}), REF)) == 1
    assert len(P.comparar(LOG, dia(melissan={1}), REF)) == 1
    assert len(P.comparar(LOG, dia(melissan={11, 22}), REF)) == 1
    assert len(P.comparar(LOG, dia(oswald={1, 11}), REF)) == 1
    assert len(P.comparar(LOG[: len(LOG) // 2], dia(), REF)) == 1
    assert P.comparar(LOG, dia(), REF | {"oswald": None}) == ["oswald: a conversa nao tem a nota"]


def test_nota_sai_da_conversa_da_copia(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/SARMEL01.DLG").write_bytes(b"x\0DisplayStringHead(Player1,302124)\r\nAddJournalEntry(306387,INFO)\r\n")
    assert P.notas(tmp_path) == {"melissan": 306387, "oswald": None}


def test_sem_partida_sai_2(tmp_path):
    assert P.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2


def test_area_so_com_quem_conversa():
    ator = lambda n: b"x".ljust(0x80, b"\0") + n.ljust(8, b"\0") + bytes(0x88)  # noqa: E731
    are = bytearray(0x11C) + ator(b"53HARPY") + ator(b"53OSWALD") + ator(b"53MAJRAS") + b"FIM"
    struct.pack_into("<IH", are, 0x54, 0x11C, 3)
    novo = P.so_com(bytes(are), {"53OSWALD"})
    assert len(novo) == len(are) and novo.endswith(b"FIM") and novo[0x58] == 1 and novo[0x11C + 0x80:0x11C + 0x88] == b"53OSWALD"
