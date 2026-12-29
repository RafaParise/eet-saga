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


def itm(texto, preco=10, cita="udagg2a", op=324):
    d = bytearray(0x72 + 48)
    struct.pack_into("<I", d, 0x34, preco)
    struct.pack_into("<i", d, 0x50, -1)
    struct.pack_into("<i", d, c.DESC, texto)
    struct.pack_into("<IHI", d, 0x64, 0x72, 0, 0x72)
    struct.pack_into("<HH", d, 0x6E, 0, 1)
    struct.pack_into("<H", d, 0x72, op)
    d[0x72 + 20:0x72 + 28] = cita.encode().ljust(8, b"\0")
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


EXCL, DICA = "2DA V1.0\n0\n V\nudagg2a 1\n", "2DA V1.0\n-1\n A B\nudagg2a 7 8\n"
SEM = L(["Era de um rei.", "Escudo."], udagg2a_itm=itm(0), beetshld_itm=itm(1), taerum_sto=sto("sw1h01"), itemexcl_2da=EXCL.encode(), tooltip_2da=DICA.encode())
DE = {"udagg2a": "uvn007"}


def com(texto="Era de um rei.\n\nSaiu do Norte.", preco=10, original=0, loja=("sw1h01",), cita="uvn007", excl="uvn007 1\n", dica="uvn007 7 8\n"):
    return L(["Era de um rei.", "Escudo.", texto], udagg2a_itm=itm(original), uvn007_itm=itm(2, preco, cita), beetshld_itm=itm(1), taerum_sto=sto(*loja), itemexcl_2da=(EXCL + excl).encode(), tooltip_2da=(DICA + dica).encode())


def test_documento_e_lista():
    vende, fora = c.aprovado(DOC)
    assert vende == {"udagg2a": "taerum", "cdx": "ohnhuegr"} and fora == {"beetshld"}
    certo = OUT + [{"arquivo": "cdx", "loja": "ohnhuegr", "encomenda": False}]
    assert c.lista(certo, (vende, fora)) == []
    assert len(c.lista(OUT, (vende, fora))) == 1 and len(c.lista(certo[:1] + certo[2:], (vende, fora))) == 1
    assert "agora em ribald" in c.lista([{**certo[2], "loja": "ribald"}, *OUT], (vende, fora))[0]


def test_copias_do_tph():
    assert c.copias('  ~uvn007 udagg2a 1550~\n// ~uvn008 x 1~\n  PATCH_FOR_EACH uv_l IN ~uvn007 udagg2a~ ~uvn012 cdx~ BEGIN\n    AddStoreItem("ribald","uvn012",1,1)\n  ~uvn012 CDX 1551~') == {"udagg2a": "uvn007", "cdx": "uvn012"}


def test_magia_com_o_mesmo_nome_fica():
    sem, igual = (L(x.t, **x.a, **({"udagg2a_spl": b""} if m else {})) for x, m in ((SEM, True), (com(cita="udagg2a"), True)))
    assert c.itens(OUT, sem, igual, DE) == [] and c.itens(OUT, SEM, igual, DE)


def test_itens_tabelas_e_lojas():
    assert c.itens(OUT, SEM, com(), DE) == [] and c.tabelas(SEM, com(), DE) == [] and c.lojas({"beetshld"}, SEM, com()) == []
    for ruim, diz in ((com("Era de uma rainha. Saiu do Norte."), "texto original mudou"), (com("Era de um rei."), "esperava a frase"), (com("Era de um rei. Saiu do Norte. Saiu do Norte."), "esperava a frase"),
                      (com(preco=11), "alem da descricao"), (com(original=2), "o original mudou"), (com(cita="udagg2a"), "ainda cita o original")):
        assert any(diz in x for x in c.itens(OUT, SEM, ruim, DE)), diz
    assert c.itens(OUT, SEM, com(), {}) == ["udagg2a: a venda e sem copia"] and "com copia" in c.itens(OUT, SEM, com(), {**DE, "beetshld": "uvn008"})[0]
    assert len(c.tabelas(SEM, com(excl=""), DE)) == 1 and len(c.tabelas(SEM, com(dica="uvn007 7 9\n"), DE)) == 1
    assert c.lojas({"beetshld"}, SEM, com(loja=("sw1h01", "beetshld"))) == ["taerum: vende a encomenda beetshld"]


def test_gemeos():
    de = {a: f"uvj{i:03d}" for i, a in enumerate(c.GEMEOS)}

    def junto(a, b):
        return f'IF\n  OR(2)\n    PartyHasItem("{a}")\n    PartyHasItem("{b}")\nTHEN\nEND\n'

    def espera(a, b):
        return (f'IF\n  Global("uv_ja_{b}","GLOBAL",0)\nTHEN\n    AddStoreItem("ribald","{de[a]}",1,1)\nEND\n'
                f'IF\n  Global("uv_ja_{b}","GLOBAL",1)\nTHEN\n    RemoveStoreItem("ribald","{de[a]}",1)\nEND\n')
    for f in (junto, espera):
        t = "".join(f(a, b) for a, b in c.GEMEOS.items())
        assert c.gemeos(t, de) == []
        assert len(c.gemeos(t.replace("myrloch", "outra"), de)) == 1
    solta = f'IF\nTHEN\n    AddStoreItem("taerum","{de["cdmyr"]}",1,1)\nEND\n'  # uma venda que nao espera
    assert len(c.gemeos(t + solta, de)) == 1


def test_outra_versao_compara_com_o_original_da_mesma_montagem(tmp_path, monkeypatch):
    """28/12: SEM de uma montagem anterior acusava todo item que OUTRO componente mudou; a copia errada tem de continuar reprovando"""
    tph = tmp_path / "n.tph"
    tph.write_text("  ~uvn007 udagg2a 1550~\n", encoding="utf-8")
    monkeypatch.setattr(c, "DOC", tph)
    monkeypatch.setattr(c.norte, "levantar", lambda l: (OUT, 0))
    monkeypatch.setattr(c, "aprovado", lambda texto: ({}, set()))
    monkeypatch.setattr(c, "lista", lambda out, doc: [])
    monkeypatch.setattr(c, "gemeos", lambda texto, de: [])

    def roda(preco_copia, *opcoes):
        novo = com(preco=preco_copia)
        novo.a["udagg2a_itm"] = itm(0, 11)
        monkeypatch.setattr(c, "Leitor", lambda p: {"sem": SEM, "com": novo}[str(p)])
        return c.main(["sem", "com", "--tph", str(tph), *opcoes])
    assert roda(11) == 1 and roda(11, "--outra-versao") == 0 and roda(10, "--outra-versao") == 1
