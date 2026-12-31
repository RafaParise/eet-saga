import struct
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import efeitos_certos as x


def ef48(op, p1=0, p2=0, rec=b""):
    return struct.pack("<HBBiiBBiBB8siiiii", op, 1, 0, p1, p2, 1, 0, 0, 100, 0, rec, 0, 0, 0, 0, 0)


def cre(versao, corpo, n):
    b = bytearray(0x2D4)
    b[0x33] = versao
    struct.pack_into("<II", b, 0x2C4, 0x2D4, n)
    return bytes(b) + corpo


def test_efeito_da_ficha_nas_duas_versoes():
    v2 = bytearray(264)
    struct.pack_into("<iiiii", v2, 8, 206, 1, 0, 3, 4)
    v2[0x28:0x30] = b"SPWI101\0"
    a, = x.da_ficha(cre(1, bytes(v2), 1))
    assert (a["op"], a["p1"], a["p2"], a["rec"].lower()) == (206, 3, 4, "spwi101")
    assert [e["op"] for e in x.da_ficha(cre(0, ef48(59) + ef48(275), 2))] == [59, 275]
    assert x.da_ficha(cre(1, b"", 3)) == [] and x.da_ficha(b"CRE ") == []


def test_acha_so_no_que_se_usa(monkeypatch):
    e = {"op": 59}
    m = {"globais": [e], "niveis": []}
    b = SimpleNamespace(spl={"aa": 0, "bb": 0}, magia={"aa": m, "bb": m}, eff={"cc": e, "dd": e})
    monkeypatch.setattr(x.ir, "sem_funcao", lambda _, z: ("soma zero", str(z["op"])))
    assert x.achados(b, {"aa"}, [], {"cc"}) == {("soma zero", "59"): {"aa.spl", "cc.eff"}}


def test_no_eff_o_dado_nao_e_nivel_e_o_genero_posto_existe(monkeypatch):
    b = SimpleNamespace(genero_posto={66})
    monkeypatch.setattr(x.ir, "sem_funcao", lambda _, z: ("nivel impossivel", "x") if z["dados"][0] else ("alvo que ninguem e", "y") if z["op"] == 177 else None)
    e = {"op": 45, "dados": (2, 10), "p1": 0, "p2": 0}
    assert x.sem_funcao(b, e) and x.sem_funcao(b, e, True) is None
    g = {"op": 177, "dados": (0, 0), "p1": 66, "p2": 7}
    assert x.sem_funcao(b, g) is None and x.sem_funcao(b, dict(g, p1=67)) and x.sem_funcao(b, dict(g, p2=5))


def test_eff_em_uso_segue_a_corrente(monkeypatch):
    c = lambda r, op=177: {"op": op, "rec": r}  # noqa: E731
    b = SimpleNamespace(magia={"m": {"globais": [c("A")], "niveis": [(1, {}, [c("n", 146)])]}}, itm={"i": 0}, eff={"a": c("b"), "b": c("a"), "d": c("e")})
    monkeypatch.setattr(x.ir, "efeitos", lambda _: [(0, c("I1", 248))])
    assert x.eff_usados(b, []) == {"a", "b", "i1"}


def test_motivo_escrito():
    m = {"soma zero\\|59\\|co.*": "fica: porque sim"}
    assert x.decisao("soma zero", "59", "coran.cre", m) == "fica: porque sim" and x.decisao("soma zero", "10", "coran.cre", m) is None
