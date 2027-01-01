"""test_mau_bem_pago.py - P331 com o WeiDU de verdade, em pasta temporaria: o que cada escolha ma passa a pagar, e nada mais muda na conversa"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402
from test_moradores_do_vale import brinquedo, instalar  # noqa: E402
from test_virtude import grafo  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/mau_bem_pago.tph"
CADA = {("bodhi", 22, 0): (36750, 45000), ("bodhi", 22, 1): (36750, 45000), ("bodhi", 22, 2): (36750, 45000), ("firkra02", 34, 0): (40500, 44500), ("trevil01", 39, 0): (0, 37500),
        ("lehtin", 23, 0): (0, 25750), ("lehtin", 24, 0): (0, 25750), ("uddemon", 7, 9): (0, 25000), ("naliaj", 280, 0): (0, 25000), ("cerndj", 111, 0): (0, 25000),
        ("uddemon", 8, 0): (0, 74500), ("uddemon", 8, 2): (0, 74500)}
EQUIPE = {("inspect", 19, 0): 10000, ("welther", 1, 0): 15000, ("welther", 1, 1): 15000}
OURO = {("trevil01", 39, 0): (1000, 3000)}


def paga(x):
    """({pessoa: experiencia}, experiencia da equipe, ouro, o resto das acoes)"""
    um = {}
    for p, v in re.findall(r"AddXPObject\((\w+),(\d+)\)", x):
        um[p] = um.get(p, 0) + int(v)
    q = r"AddXPObject\(\w+,\d+\)|AddexperienceParty\(\d+\)|GiveGoldForce\(\d+\)"
    return um, sum(map(int, re.findall(r"AddexperienceParty\((\d+)\)", x))), sum(map(int, re.findall(r"GiveGoldForce\((\d+)\)", x))), re.sub(r"\s+", "", re.sub(q, "", x))


def test_so_a_paga_muda(tmp_path):
    l = Leitor(COPIA)
    nomes = sorted({k[0] for k in (*CADA, *EQUIPE)})
    antes = {f"{n}.dlg": l.ler(n, "dlg") for n in nomes} | {"xplist.2da": l.ler("xplist", "2da"), "sarvie01.cre": l.ler("sarvie01", "cre")}
    brinquedo(tmp_path, [TPH], antes.items(), [(f"{n}.ids", l.ler(n, "ids")) for n in l.nomes("ids")])
    um, dois = instalar(tmp_path, 0, 1)
    assert um == dois
    seis = lambda v: {f"Player{i}": v for i in range(1, 7)} if v else {}  # noqa: E731
    for n in nomes:
        a, d = grafo(n, antes[f"{n}.dlg"]), grafo(n, um[f"{n}.dlg"])
        assert a.keys() == d.keys()
        for (_, f), v in a.items():
            assert v[:2] == d[n, f][:2] and len(v[2]) == len(d[n, f][2])
            for i, (x, y) in enumerate(zip(v[2], d[n, f][2])):
                k, p, q = (n, f, i), paga(x[2]), paga(y[2])
                assert (x[0], x[1], x[3], p[3]) == (y[0], y[1], y[3], q[3]), k
                assert (p[0], q[0]) == tuple(map(seis, CADA[k])) if k in CADA else p[0] == q[0], (k, p, q)
                assert q[1] - p[1] == EQUIPE.get(k, 0) and (p[2], q[2]) == OURO.get(k, (p[2], p[2])), (k, p, q)
    x = lambda t, n: re.search(rf"{n}\s+(\d+)", t.decode("latin1"))[1]  # noqa: E731
    assert [x(um["xplist.2da"], n) for n in ("Saved_Ardic_Bad_Sarson01", "Saved_Ardic_Good_Sarson01")] == ["7000", "7000"]
    assert len(antes["xplist.2da"].split()) == len(um["xplist.2da"].split())
    muda = [i for i in range(len(um["sarvie01.cre"])) if um["sarvie01.cre"][i] != antes["sarvie01.cre"][i]]
    assert struct.unpack_from("<I", um["sarvie01.cre"], 0x14)[0] == 9000 and set(muda) <= {0x14, 0x15}


def test_junto_com_a_conta_de_virtude(tmp_path):
    """2200 antes ou depois: a mesma paga, a mesma conta"""
    import virtude as v
    l, vistos = Leitor(COPIA), []
    nomes = sorted({k[0] for k in (*CADA, *EQUIPE)})
    antes = [(f"{n}.dlg", l.ler(n, "dlg")) for n in nomes] + [("xplist.2da", l.ler("xplist", "2da")), ("sarvie01.cre", l.ler("sarvie01", "cre"))]
    antes += [(f"{n}.bcs", l.ler(n, "bcs")) for n in ("baldur", "baldur25", "bdbaldur")]
    ids = [(f"{n}.ids", l.ler(n, "ids")) for n in l.nomes("ids")] + [("xplevel.2da", l.ler("xplevel", "2da"))]  # o virtude.tph le a tabela desde o P401
    for i, ordem in enumerate(([v.ATOS.with_name("virtude.tph"), TPH], [TPH, v.ATOS.with_name("virtude.tph")])):
        t = tmp_path / str(i)
        t.mkdir()
        brinquedo(t, ordem, antes, ids)
        (t / "m/lib/virtude_atos.tph").write_bytes(v.ATOS.read_bytes())
        fim = instalar(t, 0)[0]
        vistos.append({(n, *k): [(x[0], x[1], x[3], sorted(re.findall(r"\w+\([^()]*\)", x[2]))) for x in r[2]] for n in nomes for k, r in grafo(n, fim[f"{n}.dlg"]).items()})
    assert vistos[0] == vistos[1]
    assert any("UVVIRT" in a for r in vistos[0].values() for x in r for a in x[3]) and any("37500" in a for r in vistos[0].values() for x in r for a in x[3])
