"""P275: de que tipo e cada armadilha, e quem acha. Sem jogo."""
import struct

import armadilhas as a
import fontes_armadilha as f

EFS = {"teia": [(109, 0, 0, "")], "dardo": [(12, 5, 0x100000, "")], "fogo": [(12, 5, 0x80000, "")], "flechafogo": [(12, 5, 0x80000, ""), (12, 5, 0x100000, "")], "veneno": [(25, 1, 2, "")]}
NOME = {"teia": "Teia", "dardo": "", "fogo": "", "flechafogo": "Armadilha", "veneno": "Armadilha"}


def test_classe():
    r = {k: a.classe([k], NOME, EFS.get) for k in EFS}
    assert r == {"teia": "magica", "dardo": "mecanica", "fogo": "duvidosa", "flechafogo": "mecanica", "veneno": "mecanica"}
    assert a.classe(["spin708"], {"spin708": ""}, lambda m: [(12, 5, 0x10000, "")]) == "mecanica"
    assert a.classe([], NOME, EFS.get) == a.classe(None, NOME, EFS.get) == "nenhuma" and a.classe(["dardo", "teia"], NOME, EFS.get) == "magica"


def test_acoes_por_nome_e_por_numero():
    b = b'AC\n113OB\n0 0 0""OB\nOB\n0 0 0""OB\nOB\n2215 0 0 0 0"" "" OB\nAC\nAC\n181OB\n0 0 0 0 0"IWIN281" "" OB\nAC\n'
    assert a.acoes(b, {113: "ForceSpell", 181: "ForceSpellRES"}) == [("ForceSpell", ["spwi215"]), ("ForceSpellRES", ["iwin281"])]


def test_so_armada_e_so_gatilho_com_armadilha():
    d = bytearray(0x200 + 3 * 0xC4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0x5C, 0x200), struct.pack_into("<H", d, 0x5A, 3)
    for i, (tipo, armada) in enumerate(((0, 1), (0, 0), (2, 1))):
        o = 0x200 + i * 0xC4
        d[o:o + 2] = b"T%d" % i
        struct.pack_into("<H", d, o + 0x20, tipo), struct.pack_into("<HHH", d, o + 0x68, 30, 40, armada)
        d[o + 0x7C:o + 0x80] = b"ROTO"
    assert a.da_area(bytes(d)) == [("chao", "T0", 30, 40, "roto")]


def test_corrente_de_quem_acha():
    tudo = {"x": [(146, 0, 0, "y")], "y": [(150, 0, 0, "")], "sorte": [(91, 5, 0, "")], "pior": [(91, -5, 0, "")], "p": [(147, 0, 0, "y")], "volta": [(146, 0, 0, "volta")], "protege": [(206, 0, 0, "y")]}
    assert [f.como(n, tudo) for n in ("x", "sorte", "pior", "p", "volta", "protege")] == [{"revela"}, {"pericia +5"}, set(), {"ensina y: revela"}, set(), set()]
