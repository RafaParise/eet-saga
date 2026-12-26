import struct

import encontros as e


def area(pontos=(), descanso=None, script=b"AR0001"):
    d = bytearray(0x11C)
    d[0x94:0x94 + len(script)] = script
    struct.pack_into("<II", d, 0x60, len(d), len(pontos))
    for nomes, base, mx, liga in pontos:
        z = bytearray(200)
        for j, n in enumerate(nomes):
            z[0x24 + 8 * j:0x24 + 8 * j + len(n)] = n
        struct.pack_into("<HH", z, 0x74, len(nomes), base)
        struct.pack_into("<HH", z, 0x84, mx, liga)
        d += z
    if descanso:
        nomes, mx, dia, noite = descanso
        struct.pack_into("<I", d, 0xC0, len(d))
        z = bytearray(228)
        for j, n in enumerate(nomes):
            z[0x48 + 8 * j:0x48 + 8 * j + len(n)] = n
        struct.pack_into("<HH", z, 0x98, len(nomes), 3)
        struct.pack_into("<HHHH", z, 0xA4, mx, 1, dia, noite)
        d += z
    return bytes(d)


IDS = {"trigger": b"0x4037 RandomNum(I:Range*,I:Value*)\n0x4001 True()\n", "action": b"7 CreateCreature(S:N*,P:L*,I:F*)\n30 SetGlobal(S:N*,S:A*,I:V*)\n"}


class Leitor:
    def __init__(self, **a):
        self.a = a

    def nomes(self, ext):
        return {n for (n, x) in self.a["arq"] if x == ext}

    def ler(self, n, ext):
        return IDS.get(n) if ext == "ids" else self.a["arq"][n, ext]


OBJ = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\nOB\n'  # o jogo escreve ""OB: aspas vazias antes do nome (26/12: a leitura dava "ob" como criatura)


def roteiro(trig, acao, cre):
    return f'SC\nCR\nCO\nTR\n{trig} 2 1 0 0 "" "" OB\nOB\nTR\nCO\nRS\nRE\n100AC\n{acao}OB\n{OBJ}{OBJ}0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n0 100 200 0 0"{cre}" "" AC\nRE\nRS\nCR\nSC\n'.encode()


def test_le_as_origens_e_deixa_a_historia_de_fora():
    arq = {("bg0001", "are"): area([((b"GIBBER", b"XVART"), 4, 6, 1), ((b"WOLF",), 1, 1, 1), ((b"OGRE",), 1, 1, 0)], ((b"WOLF",), 10, 8, 8)),
           ("ar0001", "bcs"): roteiro(16439, 7, "XVART"), ("solto", "bcs"): roteiro(16439, 7, "XVART")}
    areas, linhas = e.medir(Leitor(arq=arq))
    assert areas == ["bg0001"] and [x[0] for x in linhas] == ["ponto", "ponto", "ponto", "descanso", "roteiro"]
    # 6 de dois tipos: bom; um lobo só: pobre; ponto desligado: não conta; descanso de 10 lobos: pobre, é sempre o mesmo bicho
    assert [e.pobre(x) for x in linhas] == [False, True, False, True, False] and linhas[-1][3] == ["xvart"]
    arq["ar0001", "bcs"] = roteiro(16385, 7, "SAREVOK")  # sem sorteio: é da história
    assert "roteiro" not in [x[0] for x in e.medir(Leitor(arq=arq))[1]]


def test_roteiro_que_sorteia_num_bloco_e_cria_no_outro():
    junto = (roteiro(16439, 30, "SPAWN") + roteiro(16385, 7, "XVART")).decode()
    assert e.roteiros(junto, {16439}, {7}) == ["xvart"]


def test_emboscada_de_viagem():
    d = bytearray(16 + 0xB8 + 0xD8 * 2)
    struct.pack_into("<II", d, 8, 1, 16)
    struct.pack_into("<II", d, 16 + 0x28, 16 + 0xB8, 2)
    for i, chance in enumerate((20, 0)):
        z = 16 + 0xB8 + 0xD8 * i
        d[z + 0x2C:z + 0x32] = b"BG5600"
        struct.pack_into("<I", d, z + 0x54, chance)
    assert {k: dict(v) for k, v in e.viagens(bytes(d)).items()} == {"bg5600": {20: 1}}


def test_pasta_que_nao_e_jogo_sai_2(tmp_path):
    assert e.main([str(tmp_path)]) == 2


def test_conta_do_motor():
    """26/12: a conta dos fóruns dava zero criatura com base 1; o executável garante uma."""
    assert [e.nascem(*x) for x in ((200, 6, 4, 6), (200, 6, 7, 6), (1, 6, 4, 6), (200, 60, 4, 6), (1, 6, 0, 3))] == [3, 1, 1, 6, 3]
    assert e.base_para(6, 6, 4) == 400 and e.nascem(400, 6, 4, 6) == 6 and e.nascem(399, 6, 4, 6) == 5


def test_ponto_curto():
    cre = lambda f: b"CRE V1.0" + bytes(16) + struct.pack("<I", f)  # noqa: E731
    arq = {("bg0001", "are"): area([((b"GIBBER", b"WOLF"), 400, 6, 1), ((b"WOLF",), 400, 6, 1), ((b"WOLF",), 1, 6, 0)]), ("gibber", "cre"): cre(4), ("wolf", "cre"): cre(7)}
    todos, faltam = e.curtos(Leitor(arq=arq), 6, 6)
    assert todos == 2 and [(x[2], x[5]) for x in faltam] == [(400, 3)]


def test_grupo_do_bg2_nao_e_uma_criatura_so():
    """26/12: o ponto com RDKOBOLD contava como "sempre a mesma criatura"; é um grupo do spawngrp.2da, com xamã dentro."""
    tab = b"2DA V1.0\n0\n RDGnoll RDKobold\nDifficulty 20 15\n1 gnlwar01 Kobarc01\n2 * Kobsha01\n"
    arq = {("ar0001", "are"): area([((b"RDKOBOLD",), 200, 6, 1)]), ("spawngrp", "2da"): tab}
    le = Leitor(arq=arq)
    assert e.grupos(le) == {"rdgnoll": (20, ["gnlwar01"]), "rdkobold": (15, ["kobarc01", "kobsha01"])}
    linhas = e.medir(le)[1]
    assert linhas[0][3] == ["kobarc01", "kobsha01"] and not e.pobre(linhas[0])
    assert e.curtos(le, 30, 6)[1][0][5] == 4  # verba 60, poder do grupo 15
