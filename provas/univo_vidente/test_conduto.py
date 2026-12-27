"""conduto.tph: um bloco por bolsa do jogo, a equipe inteira e os convidados entregam, nada e destruido alem do que Luth guarda, e a cena so comeca depois"""
import re
import struct
from pathlib import Path

import pytest
from instalar import weidu
from test_luth1281 import arq

JOGO = Path.home() / "Jogos/_teste-limpo"


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_o_que_sai_e_em_que_ordem(uma_vez):
    t = uma_vez
    weidu(t, "--out", "univo_vidente", "id1006.bcs")
    r = next(p for p in (t / "univo_vidente").iterdir() if p.name.lower() == "id1006.baf").read_text()
    d = arq(t, "id1006.are")
    bolsas = {p.stem.lower() for p in (t / "override").glob("*.itm") if len(b := p.read_bytes()) >= 0x72 and struct.unpack_from("<H", b, 0x1C)[0] == 36 and (p.with_suffix(".sto")).exists()}
    blocos = [" ".join(re.sub(r"//.*", "", b).split()) for b in re.split(r"(?m)^END\s*$", r)]
    tira = [b for b in blocos if "TakePartyItemNum" in b]
    nomes = {re.search(r'PartyHasItem\("([^"]+)"\)', b)[1].lower() for b in tira}
    assert len(nomes) == len(tira) > 100 and bolsas - nomes == {"uvarca", "idkeyr", "iwkeyr"} & bolsas and not nomes & {"uvarca", "idkeyr", "iwkeyr"}
    for b in tira:
        n = re.search(r'PartyHasItem\("([^"]+)"\)', b)[1]
        assert 'Global("UVLUTHB","GLOBAL",1)' in b and f'IncrementGlobal("UVB1{n}","GLOBAL",1)' in b and len(f"UVB1{n}") <= 32
    i = lambda s: next(k for k, b in enumerate(blocos) if s in b)  # noqa: E731
    toma = i('TakeCreatureItems(Player1,ALL)')
    assert blocos[toma].count("TakeCreatureItems(Player") == 6 and 'GiveItemCreate("uvlivr6"' in blocos[toma]
    assert i('TakeCreatureItems("MINSC",ALL)') < i("TakePartyItemNum") < i("PartyGoldGT(499999)") < toma < i('StartCutSceneEx("idtoEET",FALSE)')
    assert "@" not in r and "%" not in r
    assert 'Global("UVLUTHF","GLOBAL",2)' in blocos[i('StartCutSceneEx("idtoEET",FALSE)')].split("THEN")[0]
    n, o = struct.unpack_from("<H", d, 0x74)[0], struct.unpack_from("<I", d, 0x70)[0]
    assert [d[o + 192 * k:o + 192 * k + 8] for k in range(n)] == [b"UVTOMADO"]
