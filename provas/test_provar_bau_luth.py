"""provar_bau_luth: a pilha se le no estoque da loja, o empate de relogio fica com o save de numero maior, e perda de verdade acusa"""
import collections
import struct

import pytest

p = pytest.importorskip("provar_bau_luth")


def loja(*itens):
    b = bytearray(0x9C)
    struct.pack_into("<II", b, 0x34, 0x9C, len(itens))
    for n, q, marca, estoque in itens:
        b += n.encode().ljust(8, b"\0") + struct.pack("<HHHHIII", 0, q, 0, 0, marca, estoque, 0)
    return bytes(b)


def test_pilha_no_estoque():
    assert p.da_loja(loja(("AROW02", 1, 0, 40), ("WAND02", 3, 0, 1))) == {("AROW02", 40, 0, 0, 0): 1, ("WAND02", 3, 0, 0, 0): 1}


def test_empate_fica_com_o_maior(tmp_path, monkeypatch):
    for n in ("000000001-X", "000000001-X-2", "000000001-X-3", "000000001-X-10"):
        (tmp_path / n).mkdir()
        (tmp_path / n / "BALDUR.gam").write_bytes(struct.pack("<8sI", b"GAMEV2.0", 5))
    monkeypatch.setattr(p.v, "gam_de", lambda s: s / "BALDUR.gam")
    assert p.ultimo(tmp_path).name == "000000001-X-10"


def cena(tirou=None, bolsas_entram=True):
    quem = [(n, q, 0, 0, 0) for n, q in p.DADOS] + [(p.SEM_NOME, 0, 0, 0, 0)]
    fica = [] if bolsas_entram else [k for k in quem if k[0].startswith("BAG")]
    bau = [(k[0], max(k[1], 1), *k[2:]) for k in quem if k not in fica]
    bolsas = {n: {"MISC18": 3} for n in p.DENTRO}
    c = collections.Counter
    return {"antes": {"heroi": c(quem), "bau": c(), "bolsas": bolsas}, "guardou": {"heroi": c(fica), "bau": c(bau), "bolsas": bolsas},
            "tirou": {"heroi": c(quem if tirou is None else tirou), "bau": c(), "bolsas": bolsas}}


def test_julgar():
    assert p.julgar(cena()) == []
    assert p.julgar(cena(bolsas_entram=False)) == []  # a tela nao oferece bolsa: ela fica com o heroi
    sumiu, vazou, ficou = (cena(bolsas_entram=False) for _ in range(3))
    sumiu["guardou"]["heroi"] = collections.Counter()
    assert any("BAG02" in r for r in p.julgar(sumiu))
    vazou["tirou"]["bolsas"] = {n: {} for n in p.DENTRO}
    assert any("BAG02" in r for r in p.julgar(vazou))
    ficou["guardou"]["heroi"][("WAND02", 3, 0, 0, 0)] += 1
    assert p.julgar(ficou) == ["nao entrou no bau: WAND02"]
    assert any("AROW02" in r for r in p.julgar(cena(tirou=[("AROW02", 1, 0, 0, 0)])))
