"""conferir_itens_do_norte.py com um jogo de mentira: aceita so a frase no fim, e ve cada desvio do aprovado"""
import struct

import pytest

c = pytest.importorskip("conferir_itens_do_norte")
DOC = """| BG1 | Ferraria (`taerum`) | 1 |
| BG2 | Hue (`ohnhuegr`) | 1 |

## Fora: feitos por encomenda

- Escudo (`beetshld`)

## BG1

| Adaga +1 (`udagg2a`) | arma | Vale | Ferraria | - |
## BG2

| Elmo (`cdx`) | elmo | Targos | Hue | - |
"""
OUT = [{"arquivo": "udagg2a", "loja": "taerum", "encomenda": False, "frase": "Saiu do Norte.", "lugar": "Vale"}, {"arquivo": "beetshld", "loja": "", "encomenda": True, "frase": "x", "lugar": "y"}]


def itm(texto, preco=10):
    d = bytearray(0x72)
    struct.pack_into("<I", d, 0x34, preco)
    struct.pack_into("<i", d, c.DESC, texto)
    return bytes(d)


def sto(*nomes):
    d = bytearray(b"STORV1.0".ljust(0x9C, b"\0"))
    struct.pack_into("<II", d, 0x34, 0x9C, len(nomes))
    return bytes(d) + b"".join(n.encode().ljust(28, b"\0") for n in nomes)


class L:
    def __init__(self, textos, **arq):
        self.t, self.a = textos, arq

    def txt(self, i):
        return self.t[i]

    def ler(self, n, e):
        return self.a[f"{n}_{e}"]

    def nomes(self, e):
        return [n[:-4] for n in self.a if n.endswith("_" + e)]


SEM = L(["Era de um rei.", "Escudo."], udagg2a_itm=itm(0), beetshld_itm=itm(1), taerum_sto=sto("sw1h01"))


def com(texto="Era de um rei.\n\nSaiu do Norte.", preco=10, escudo="Escudo.", loja=("sw1h01", "udagg2a")):
    return L([texto, escudo], udagg2a_itm=itm(0, preco), beetshld_itm=itm(1), taerum_sto=sto(*loja))


def test_documento_e_lista():
    vende, fora = c.aprovado(DOC)
    assert vende == {"udagg2a": "taerum", "cdx": "ohnhuegr"} and fora == {"beetshld"}
    certo = OUT + [{"arquivo": "cdx", "loja": "ohnhuegr", "encomenda": False}]
    assert c.lista(certo, (vende, fora)) == []
    assert len(c.lista(OUT, (vende, fora))) == 1 and len(c.lista(certo[:1] + certo[2:], (vende, fora))) == 1
    assert "agora em ribald" in c.lista([{**certo[2], "loja": "ribald"}, *OUT], (vende, fora))[0]


def test_itens_e_lojas():
    assert c.itens(OUT, SEM, com()) == [] and c.lojas({"beetshld"}, SEM, com()) == []
    for ruim, diz in ((com("Era de uma rainha. Saiu do Norte."), "original mudou"), (com("Era de um rei."), "esperava a frase"), (com("Era de um rei. Saiu do Norte. Saiu do Norte."), "esperava a frase"),
                      (com(preco=11), "alem da descricao"), (com(escudo="Escudo. Saiu do Norte."), "fora da venda")):
        assert any(diz in x for x in c.itens(OUT, SEM, ruim)), diz
    assert c.lojas({"beetshld"}, SEM, com(loja=("sw1h01", "beetshld"))) == ["taerum: vende a encomenda beetshld"]
