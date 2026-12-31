"""o juiz da prova dos poderes de 30/12 (P341, P200): aprova o certo e reprova cada defeito que ela existe para pegar"""
import collections
import copy
import struct
import types

import provar_poderes_novos as e


def boa():
    """quatro saves de uma partida como o livro manda"""
    out = []
    for i, k in enumerate((8, 16, 40, 48)):
        s = {"hora": 100 + 14 * i, "acertos": {n: k for n in e.LUTA}, "perdeu": {n: 0 for n in e.LUTA}, "ganchos": {n: [] for n in e.LUTA}}
        s["perdeu"] |= {"d2": 9, "d17": 18, "dd": 9, "m1": [28, 56, 100, 100][i], "m2": 3 * k, "t2": 4 * k}
        s["ganchos"] |= {n: [(248, 280 - 14 * i), (249, 280 - 14 * i)] for n in ("m2", "t2")} | ({"m1": [(248, 40 - 14 * i), (249, 40 - 14 * i)]} if i < 2 else {})
        out.append(s)
    return out


def errados(s):
    return {t.split(":")[0] for certo, t in e.julgar_luta(s) if certo is False}


def test_a_luta_certa_passa():
    assert [certo for certo, _ in e.julgar_luta(boa())] == [True] * len(e.LUTA)


def test_cada_defeito_da_luta_reprova_so_o_dele():
    def com(n, campo, valores):
        s = copy.deepcopy(boa())
        for x, y in zip(s, valores):
            x[campo][n] = y
        return errados(s)
    assert com("n0", "perdeu", (0, 0, 0, 3)) == {"n0"}                       # a arma sozinha feriu: a conta dos outros nao valeria
    assert com("d2", "perdeu", (9, 20, 50, 60)) == {"d2"}                    # soma em todo golpe
    assert com("dd", "perdeu", (18, 18, 18, 18)) == {"dd"}                   # usada duas vezes, somou duas
    assert com("d17", "ganchos", ([(248, 30)], [], [], [])) == {"d17"}       # acertou e nao acabou
    assert com("m1", "perdeu", (28, 56, 100, 130)) == {"m1"}                 # passou de 1 turno
    assert com("m2", "perdeu", (56, 112, 280, 336)) == {"m2"}                # 7 por acerto: somou duas vezes
    assert com("m2", "ganchos", [[(248, 280), (248, 281), (249, 280)]] * 4) == {"m2"}
    assert com("t2", "perdeu", (0, 0, 0, 0)) == {"t2"}                       # o tiro nao leva a marca


def test_pouco_acerto_ou_save_que_falta_e_sem_prova():
    s = boa()
    s[0]["acertos"]["t2"], s[0]["perdeu"]["t2"] = 3, 10
    assert not errados(s) and all(certo for certo, _ in e.julgar_luta(s))    # o arco comeca devagar: vale o total
    for i in range(4):
        s[i]["acertos"]["d2"] = 2 + i
    assert [t for certo, t in e.julgar_luta(s) if certo is None][0].startswith("d2")
    assert e.julgar_luta(boa()[:3])[0][0] is None


def test_a_arma_conta_e_nao_fere():
    b = bytearray(0x72 + 56 + 48)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 56)
    b[0x72 + 0x16] = b[0x72 + 0x18] = 6
    struct.pack_into("<HH", b, 0x72 + 0x1E, 0, 1)
    b[0x72 + 56:0x72 + 58] = b"\x65\0"  # o efeito de quem a veste continua o primeiro
    x = e.arma(bytes(b), "d2")
    n, j = struct.unpack_from("<HH", x, 0x72 + 0x1E)
    z = 0x72 + 56 + 48 * j
    assert (n, j) == (1, 1) and x[0x72 + 0x16] == x[0x72 + 0x18] == 0 and x[0x72 + 56] == 0x65
    assert struct.unpack_from("<H", x, z)[0] == 265 and x[z + 20:z + 28].rstrip(b"\0") == b"UVKD2" and len(x) == z + 48


def test_anoes():
    f = {}
    for quem, (_, bonus) in e.ANOES.items():
        for quando, ca in (("antes", 10), ("com", 10 - bonus), ("volta", 10 - bonus)):
            f[quem, quando] = {"ca": f"{ca} // x", "resiste": "corte 5"}
    assert all(certo for certo, _ in e.julgar_anoes(f))
    f["UVT0", "volta"]["ca"] = "6 // x"            # a recarga dobrou
    f["UVT1", "com"]["resiste"] = "corte 55"       # os 50% do jogo original continuam
    assert [certo for certo, _ in e.julgar_anoes(f)] == [False, True, True, False]
    del f["UVT1", "com"]
    assert e.julgar_anoes(f)[-1][0] is None
    assert e.ler_fichas("x UVREF FICHA UVT0-com ca -3 // Base: 10\n") == {("UVT0", "com"): {"ca": "-3 // Base: 10"}} and e.armadura("-3 // a") == -3


def test_corte(monkeypatch):
    monkeypatch.setattr(e.c, "ler_cre", lambda f: f.x)

    class Ficha(dict):
        def __init__(self, nivel, corte, postura=0):
            super().__init__({0x234: nivel})
            self.x = {k: collections.Counter({(op, x, "SPDWD0"): 1 for op in e.CORTE} if x else {}) for k, x in (("efeitos", corte), ("passageiros", postura))}
    julga = lambda *cortes: [certo for certo, _ in e.julgar_corte([{"UVT0": Ficha(1, 0), "UVT1": Ficha(17, x)} for x in cortes])]  # noqa: E731
    assert julga(15, 15) == [True, True] and julga(27, 27) == [True, False]   # os degraus nao somam
    assert [e.couro(n) for n in (1, 11, 12, 13, 14, 16, 17, 40)] == [0, 0, 3, 3, 9, 9, 15, 15]
    assert julga(0, 0) == [True, False]    # a ficha pronta no nivel, sem o que a classe da: foi o que a 1a rodada deixou passar
    assert [x for x, _ in e.julgar_corte([{"UVT0": Ficha(1, 0), "UVT1": Ficha(17, 15, 50)}] * 2)] == [True, False]   # os 50% do jogo original, que tem prazo
    assert e.julgar_corte([{"UVT0": Ficha(1, 0), "UVT1": Ficha(1, 0)}] * 2)[1][0] is None  # nao subiu
    assert e.julgar_corte([])[0][0] is None
    assert {x: i for x, (i, *_) in e.SOBE.items()} == {x: i for i, x in enumerate([*e.ANOES, *e.DISCIPULOS], 1) if x in e.SOBE}


def feitico(*efs):
    """um feitico de uma habilidade com estes efeitos (op, p1, p2, recurso)"""
    b = bytearray(0x72 + 40)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    return bytes(b) + b"".join(struct.pack("<HBBiIBBIBB8sIIiII", op, 1, 0, p1, p2, 1, 0, 0, 100, 0, r.encode(), 0, 0, 0, 0, 0) for op, p1, p2, r in efs), "uvds"


def test_discipulos(monkeypatch):
    m = types.SimpleNamespace(degraus={("DRAGON_DISCIPLE", "Sopro"): [(3, "p1"), (17, "p1")], ("DRAGON_DISCIPLE", "Garras e mordida"): [(7, "p2")]},
                              spl={e.COR: feitico((328, 0, 211, "")), "p1": feitico((326, 211, 0, "da1"), (326, 212, 0, "da2")), "p2": feitico((326, 211, 0, "da3")),
                                   "da1": feitico((171, 0, 0, "SOPA")), "da2": feitico((171, 0, 0, "SOPB")), "da3": feitico((171, 0, 0, "GARA"))})
    assert e.esperado(m, 15) == {"SOPA": 1, "GARA": 1} and e.esperado(m, 17) == {"SOPA": 2, "GARA": 1}
    monkeypatch.setattr(e.c, "ler_cre", lambda f: f.x)

    class Ficha(dict):
        def __init__(self, memo, afins=1, nivel=15):
            super().__init__({0x234: nivel})
            self.x = {"memo": memo, "efeitos": {(332, 0, "A"): afins}}
    certa = {"SOPA": 1, "GARA": 1}
    julga = lambda f, g: [certo for certo, _ in e.julgar_discipulos(m, [{x: f for x in e.DISCIPULOS}, {x: g for x in e.DISCIPULOS}])]  # noqa: E731
    assert julga(Ficha(certa), Ficha(certa)) == [True] * 8
    assert julga(Ficha({}), Ficha({}))[0] is False                                  # o defeito do recado 0439
    assert julga(Ficha(certa), Ficha({"SOPA": 2, "GARA": 1}))[2] is False           # a recarga dobrou
    assert julga(Ficha({**certa, "SOPB": 1}), Ficha(certa))[0] is False             # sopro de outra cor
    assert julga(Ficha(certa, 2), Ficha(certa))[1] is False
    assert julga(Ficha(certa, nivel=1), Ficha(certa)) == [None, None]               # nao subiu
    assert e.julgar_discipulos(m, [{}])[0][0] is None
