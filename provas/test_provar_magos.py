import provar_magos as m

import pytest


def test_controle_manda():
    certo = {"nada": {"relogio": 0, "anel invisivel": False}, "mago": {"relogio": 900, "anel invisivel": False}, "anel": {"relogio": 900, "anel invisivel": True}, "inata": {"relogio": 0, "anel invisivel": True}}
    r = m.julgar(certo)
    assert all(ok for ok, _ in r) and "anel: CHAMA" in r[2][1] and "inata: nao chama" in r[3][1]
    assert not all(ok for ok, _ in m.julgar({**certo, "golpe-novo": {"relogio": 9, "anel invisivel": True}}))
    assert not all(ok for ok, _ in m.julgar({**certo, "mago": {"relogio": 0, "anel invisivel": False}}))
    assert m.julgar({**certo, "anel": {"relogio": 0, "anel invisivel": False}})[2][0] is None  # poder que nao pegou nao prova nada
    assert m.julgar({})[0][0] is None


def test_copia_inata():
    r = m.inato(lambda n, t: b"x" * 40 + b"spwi405\0" + b"y" * 9 if t == "itm" else b"\1" * 64)
    assert r["ring28.itm"] == b"x" * 40 + b"UVPROVA\0" + b"y" * 9 and r["uvprova.spl"][0x1C:0x1E] == b"\4\0"
    with pytest.raises(AssertionError):
        m.inato(lambda n, t: b"nada" * 20)


def test_as_acoes_da_prova_existem_no_jogo():
    """UseItemAbility nao existe: o anel nunca foi usado e a prova disse "nao chama" (26/12/2026)"""
    import re
    from pathlib import Path
    ids = Path.home() / "Jogos/_prova-p165/override"
    ids = next((x for x in ids.glob("*") if x.name.lower() == "action.ids"), None) if ids.is_dir() else None
    if not ids:
        pytest.skip("sem o jogo")
    ha = {m.lower() for m in re.findall(r"^\S+\s+(\w+)\(", ids.read_text(encoding="latin1"), re.M)}
    usadas = {a.lower() for caso in m.CASOS for _, x in m.fases(caso) for a in re.findall(r"ActionOverride\([^,]+,(\w+)\(", x)}
    assert usadas and usadas <= ha, usadas - ha


def test_caso_pedido_sem_save_nao_passa_calado():
    """em 26/12/2026 o golpe nao deixou save e a prova saiu 0"""
    certo = {"nada": {"relogio": 0, "anel invisivel": False}, "mago": {"relogio": 900, "anel invisivel": False}}
    assert all(ok for ok, _ in m.julgar(certo))
    assert [ok for ok, _ in m.julgar(certo, ["golpe"])] == [True, True, None]
