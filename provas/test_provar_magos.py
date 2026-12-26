import provar_magos as m

import pytest


def test_controle_manda():
    certo = {"nada": {"relogio": 0, "anel invisivel": False}, "mago": {"relogio": 900, "anel invisivel": False}, "anel": {"relogio": 900, "anel invisivel": True}, "inata": {"relogio": 0, "anel invisivel": True}}
    r = m.julgar(certo)
    assert all(ok for ok, _ in r) and "anel: CHAMA" in r[2][1] and "inata: nao chama" in r[3][1]
    assert not all(ok for ok, _ in m.julgar({**certo, "mago": {"relogio": 0, "anel invisivel": False}}))
    assert m.julgar({**certo, "anel": {"relogio": 0, "anel invisivel": False}})[2][0] is None  # poder que nao pegou nao prova nada
    assert m.julgar({})[0][0] is None


def test_copia_inata():
    r = m.inato(lambda n, t: b"x" * 40 + b"spwi405\0" + b"y" * 9 if t == "itm" else b"\1" * 64)
    assert r["ring28.itm"] == b"x" * 40 + b"UVPROVA\0" + b"y" * 9 and r["uvprova.spl"][0x1C:0x1E] == b"\4\0"
    with pytest.raises(AssertionError):
        m.inato(lambda n, t: b"nada" * 20)
