"""guardado.tph: o que ficou com Luth nao vai a venda; o que ficou nas maos, foi vendido ou nunca se achou, vai. Joga o roteiro MONTADO da taverna e do navio num simulador pequeno"""
import re

import pytest
from conftest import JOGO, NORTE
from test_cais import texto

pytestmark = pytest.mark.skipif(not NORTE or not (JOGO / "chitin.key").exists(), reason="precisa do jogo com o 1970 da EET")
VALES = {1: ("id1006", "UVLUTHF", "UVLUTHB"), 2: ("iw1000", "UVLUTHF2", "UVLUTHB2")}
BOLSA = "bag04"


def blocos(baf):
    """[(gatilhos, acoes)]; cada um e (nega, nome, argumentos)"""
    ler = lambda x: [(n == "!", f, [y.strip('"').lower() for y in a.split(",")]) for n, f, a in re.findall(r"(?m)^\s*(!?)(\w+)\((.*)\)\s*(?://.*)?$", x)]  # noqa: E731
    return [(ler(b.split("THEN")[0]), ler(b.split("THEN")[1])) for b in re.split(r"(?m)^END\s*$", baf) if "THEN" in b]


class Jogo:
    def __init__(self, bs, atrasa, maos=(), bolsa=()):
        self.bs, self.atrasa, self.g, self.maos, self.bolsa, self.ouro, self.fim = bs, atrasa, {}, {*maos, BOLSA}, set(bolsa), 0, False

    def tem(self, i):
        return i in self.maos or BOLSA in self.maos and i in self.bolsa

    def vale(self, f, a):
        v = self.g.get(a[0], 0)
        return {"Global": lambda: v == int(a[2]), "GlobalGT": lambda: v > int(a[2]), "GlobalLT": lambda: v < int(a[2]), "PartyHasItem": lambda: self.tem(a[0]), "PartyGoldGT": lambda: self.ouro > int(a[0])}.get(f, lambda: False)()

    def certo(self, gs):
        k = 0
        while k < len(gs):
            n, f, a = gs[k]
            if f == "OR":
                m = int(a[0])
                if not any(self.vale(ff, aa) != nn for nn, ff, aa in gs[k + 1:k + 1 + m]):
                    return False
                k += 1 + m
                continue
            if self.vale(f, a) == n:
                return False
            k += 1
        return True

    def faz(self, f, a, crua):
        if f == "SetGlobal":
            self.g[a[0]] = int(a[2])
        elif f == "IncrementGlobal":
            self.g[a[0]] = self.g.get(a[0], 0) + int(a[2])
        elif f == "TakePartyGold":
            self.ouro = max(0, self.ouro - int(a[0]))
        elif f == "TakePartyItemNum":
            self.maos.discard(a[0])
        elif f == "ActionOverride" and "takecreatureitems(player" in crua:
            self.maos.clear()
        elif f == "StartCutSceneEx" and a[0].endswith("toeet"):  # as outras cenas da area dependem do que aqui nao se simula
            self.fim = True

    def rodar(self, voltas=40):
        for _ in range(voltas):
            fila = []
            for gs, acoes in self.bs:
                if self.fim or not self.certo(gs):
                    continue
                if self.atrasa:  # as acoes de uma passada so valem na seguinte: nao se sabe qual das duas o motor faz
                    fila += acoes
                else:
                    [self.faz(f, a, ",".join(a)) for _n, f, a in acoes]
                if not any(f == "Continue" for _n, f, _a in acoes):
                    break
            [self.faz(f, a, ",".join(a)) for _n, f, a in fila]

    def bau(self, v, poe=(), tira=()):
        self.g |= {VALES[v][2].lower(): 1, f"uvguarda{v}": 1}
        self.rodar(3)
        assert self.g[f"uvguarda{v}"] == 2, "a taverna nao anotou"
        self.g[f"uvguarda{v}"] = 3
        self.maos = self.maos - set(poe) | set(tira)
        self.g[f"uvguarda{v}"] = 4
        self.rodar(3)
        assert self.g[f"uvguarda{v}"] == 0

    def volta(self, v):
        self.g[VALES[v][1].lower()] = 1
        self.rodar()
        assert self.fim and self.g[f"uvguarda{v}"] == 8, (self.g.get(f"uvguarda{v}"), self.g[VALES[v][1].lower()])
        return {k for k, x in self.g.items() if k.startswith("uvj") and x == 99}


@pytest.fixture(scope="module", params=[1, 2])
def vale(request, uma_vez):
    v = request.param
    baf = re.sub(r"//.*", "", texto(uma_vez, VALES[v][0]))  # o descompilador poe o nome do item depois das barras
    copia = {}
    for i, c in re.findall(rf'GlobalGT\("UVG{v}(\w+)","GLOBAL",0\)\s+!PartyHasItem\("[^"]+"\)\s+THEN\s+RESPONSE #100\s+SetGlobal\("(UVJ\d+)","GLOBAL",99\)', baf):
        copia[i.lower()] = c.lower()
    return v, blocos(baf), copia


@pytest.mark.parametrize("atrasa", [False, True])
def test_so_o_guardado_conta(vale, atrasa):
    v, bs, copia = vale
    # uma peca por copia: duas iguais com nomes diferentes dividem a mesma uvjNNN
    a, b, c, d, e, f = [i for i in copia if list(copia.values()).count(copia[i]) == 1][:6]
    def j(**k): return Jogo(bs, atrasa, **k)
    x = j(maos=(a, b, e, f), bolsa=(c,))
    x.bau(v, poe=(a, e, f))
    x.bau(v, tira=(e, f))  # arrependeu-se de duas; uma vendeu, outra ficou nas maos
    x.maos.discard(f)
    assert x.volta(v) == {copia[a], copia[c]}, "a no bau e c na bolsa contam; b e e nas maos, f vendida e d nunca vista, nao"
    assert d not in x.maos
    x = j(maos=(a, b), bolsa=(c,))
    x.ouro = 777
    assert x.volta(v) == set(), "sem abrir o bau as bolsas nao ficam guardadas"
    x = j(maos=(a, b))
    x.bau(v)
    x.maos.discard(a)  # vendida depois de fechar o bau
    assert x.volta(v) == set()
    for preso in (1, 2, 3, 4):  # o bau ficou a meio: a volta nao prende
        x = j(maos=(a,))
        x.g[f"uvguarda{v}"] = preso
        assert x.volta(v) == set()


def test_a_lista_e_a_da_eet(vale):
    v, _bs, copia = vale
    assert len(copia) > 300 and all(len(f"UVG{v}{i}") <= 32 for i in copia)
