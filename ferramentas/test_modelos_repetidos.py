"""test_modelos_repetidos.py - sem o jogo: decodificador, regra de cada tipo, estado, repeticao e decisao"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelos_repetidos as m


def lento(x, rle, n):
    out, i = [], 0
    while len(out) < n and i < len(x):
        if x[i] == rle:
            out += [rle] * (x[i + 1] + 1)
            i += 1
        else:
            out.append(x[i])
        i += 1
    return bytes(out[:n])


def test_soltar_igual_ao_lento():
    r = np.random.default_rng(1)
    for _ in range(300):  # muito zero: zero seguido de zero e o caso que engana
        x = bytes(r.choice([0, 0, 0, 1, 2, 5], 40).astype("u1")) + b"\7\7"
        assert m.soltar(x, 0, 30).tobytes() == lento(x, 0, 30)


def bam(quadros, ciclos):
    """BAM V1 sem compressao: quadros = matrizes; ciclos = listas de numeros"""
    nf, dados, ent = len(quadros), b"", b""
    of = 24
    op = of + 12 * nf + 4 * len(ciclos)
    ol = op + 1024
    tab = [q for c in ciclos for q in c]
    ini = ol + 2 * len(tab)
    for q in quadros:
        ent += struct.pack("<HHhhI", q.shape[1], q.shape[0], 0, 0, ini + len(dados) | 0x80000000)
        dados += q.astype("u1").tobytes()
    cs, p = b"", 0
    for c in ciclos:
        cs += struct.pack("<HH", len(c), p if c else 0xFFFF)
        p += len(c)
    return b"BAM V1  " + struct.pack("<HBBIII", nf, len(ciclos), 0, of, op, ol) + ent + cs + bytes(1024) + struct.pack(f"<{len(tab)}H", *tab) + dados


def test_ciclo_vazio_abre_e_figura_sem_sombra():
    q = np.array([[0, 1, 1, 0], [0, 5, 6, 0], [0, 7, 8, 1]])
    a = m.abrir(bam([q], [[], [0]]))
    assert a and a[1] == [(), (0,)]
    assert m.pontos(a, 0).tolist() == [[5, 6], [7, 8]]


def test_marca_vale_o_espelho_e_separa_a_cor():
    q, p1, p2 = np.array([[2, 3, 0], [4, 2, 2]], "u1"), np.arange(256, dtype="u4"), np.arange(256, dtype="u4") * 7
    f, c = m.marca(q, [p1, p2])
    assert (f, c) == m.marca(q[:, ::-1], [p1, p2])
    assert c[0] != c[1] and f != m.marca(np.array([[2, 0, 3], [4, 2, 2]], "u1"), [p1])[0]


class Falso:
    def __init__(self, arqs):
        self.arqs = arqs

    def ler(self, n, ext):
        return self.arqs.get(n.lower(), b"")


def test_medir_acha_falta_direcao_vazia_quadro_inexistente_e_corpo_que_some(monkeypatch):
    cheio, vazio = np.full((4, 4), 9), np.zeros((4, 4))
    monkeypatch.setattr(m, "_l", Falso({"bom": bam([cheio], [[0]] * 3), "meio": bam([cheio, vazio], [[0], [1], [0]]), "ruim": bam([cheio], [[0], [3], [0]]), "some": bam([vazio], [[0]] * 3), "nuvem": bam([cheio], [[0]])}), raising=False)
    movs = {"andar": [[("BOM", 0, 3)]], "golpe": [[("MEIO", 0, 3)]], "parado": [[("RUIM", 0, 3)]], "morto": [[("SOME", 0, 3)]], "dano": [[("NADA", 0, 3)]], "guarda": [[("NUVEM", 9, 3)]]}
    falta, quebra, formas, cores, some = m.medir((movs, [""]))
    assert falta == {"golpe": "1 de 3 direcoes sem figura", "parado": "1 de 3 direcoes sem figura", "dano": "falta NADA"}
    assert quebra == ["RUIM cita o quadro 3 de 1"] and some == {"morto"} and len(formas) == len(cores[0]) == 1


def test_regra_dos_tipos():
    sem = lambda n: False  # noqa: E731
    assert m.movimentos("monster", {"resref": "mdas", "split_bams": "1"}, sem)["andar"] == [[("MDASG11", 0, 9)]]
    drag = m.movimentos("multi_new", {"resref": "mdr1", "split_bams": "1", "quadrants": "9"}, lambda n: n == "MDR11100")
    assert len(drag["cair"]) == 9 and drag["cair"][0][8] == ("MDR141" + "18", 17, 1)
    assert m.movimentos("monster_icewind", {"resref": "mgho"}, lambda n: n.endswith("E"))["andar"] == [[("MGHOWK", 0, 5), ("MGHOWKE", 5, 3)]]
    g = m.gente("character", {"resref": "chmb", "resref_armor_base": "b", "resref_armor_specific": "c", "armor_max_code": "4", "split_bams": "1"})
    assert g["andar 4"] == ["CHMC4G11", "CHMB4G11"]


def r(nome, formas, cores, usa=(), estado="inteira", tipo="monster", **ver):
    return {"nome": nome, "formas": frozenset(formas), "cores": frozenset(cores), "ver": ver, "estado": estado, "tipo": tipo, "usa": set(usa)}


def test_repeticao_e_decisao():
    a = {1: r("A", "xy", "pq", s="1"), 2: r("B", "xy", "pq", s="1"), 3: r("C", "xy", "pq", s="2"), 4: r("D", "xy", "zw", s="1"), 5: r("E", "k", "k", estado="quebrada"), 0x10: r("F", "", "", tipo="do-motor", estado="do-motor")}
    rep = m.repetidas(a)
    assert rep == [("gemea", [1, 2], []), ("mesmo-desenho", [1, 3], ["s"]), ("recolor", [1, 4], [])]
    assert m.pendencias(a, rep, ["zz"], {}) == [("quebrada", "E", None), ("do-motor", "F", None), ("gemea", "B", None), ("orfao", "ZZ", None)]
    d = {"B": "junta: em A", "E": "fica: assim", "ZZ": "fica: x", "familias": [{"padrao": "^F$", "decisao": "descarta: sem uso"}]}
    assert m.pendencias(a, rep, ["zz"], d) == [("do-motor", "F", "descarta: sem uso"), ("gemea", "B", "junta: em A")]


def test_low_e_gemea_do_normal():
    kv = lambda n: {"animation_type": n, "ellipse": "16"}  # noqa: E731
    assert m.visivel(kv("5000"), "character") == m.visivel(kv("6000"), "character")
    assert m.visivel(kv("5000"), "monster") != m.visivel(kv("6000"), "monster")


def test_sem_nome_so_se_encerra_sem_uso_ou_pelo_numero():
    a = {1: r("SEM NOME", "", "", estado="quebrada"), 2: r("SEM NOME", "", "", estado="quebrada", usa=[("ficha", "alguem")]), 0xFFFF: r("SEM NOME", "", "", tipo="do-motor", estado="do-motor", usa=[("tabela", "splprot")])}
    assert m.pendencias(a, [], [], {"FFFF": "fica: e o nenhum"}) == [("quebrada", "SEM NOME", None)]  # a 2: alguem ficou num numero que saiu da lista
    assert "FFFF" not in m.decisao(1, a, {"FFFF": "fica: e o nenhum"})
    motivos = json.loads(m.MOTIVOS.read_text())
    assert "SEM NOME" not in motivos and motivos["FFFF"].startswith("fica:")
