import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_passagem as p  # noqa: E402


def test_sav_e_bolsa():
    sto = p.encher(b"STORV1.0" + bytes(0x9C - 8), p.NA_BOLSA)
    lido = p.ler_sav(p.por_no_sav(b"SAV V1.0", "BAG01.STO", sto))
    assert p.itens_sto(lido["BAG01.STO"]) == collections.Counter(dict(p.NA_BOLSA))


def test_baus():
    are = bytearray(0x11C)
    struct.pack_into("<IHHI", are, 0x70, 0x11C, 1, 2, 0x11C + 0xC0)
    bau = bytearray(0xC0)
    bau[:5] = b"Cofre"
    struct.pack_into("<II", bau, 0x40, 0, 2)
    are += bau + b"SW1H16".ljust(20, b"\0") + b"BAG01".ljust(20, b"\0")
    assert p.baus(bytes(are)) == {"Cofre": ["SW1H16", "BAG01"]}


def parada(area, itens, baus=None, ouro=10):
    return {"area": area, "ouro": ouro, "fichas": {}, "itens": collections.Counter(itens), "baus": baus or {}, "bolsa": collections.Counter(A=1)}


def test_comparar_acusa_so_o_que_se_perdeu():
    t = ["SW1H16", "BAG01"]
    ok = {"bg1": parada("BG2600", t), "palacio": parada("BD0103", [], {("BD0103.ARE", "PlayerChest00"): t}), "pegou": parada("BD0103", t),
          "masmorra": parada("AR0602", [], ouro=0), "saida": parada("AR0700", [], {("AR0700.ARE", "UVESCOMB"): t})}
    assert p.comparar(ok) == []
    ok["saida"]["baus"] = {("AR0700.ARE", "UVESCOMB"): t[1:]}
    assert p.comparar(ok) == ["saida: sumiu {'SW1H16': 1}"]


def test_toda_viagem_seleciona_a_equipe():
    viagens = [x for _, x in p.fases() if "MoveToArea" in x]
    assert viagens and all(x.count("game:SelectAll() uvC:MoveToArea(") == x.count("MoveToArea(") for x in viagens)
