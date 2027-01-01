from funcao import levantar


class MockL:
    def __init__(self, itm_nomes=(), sto_nomes=(), cre_nomes=(), are_nomes=(),
                 itm_dados={}, sto_dados={}, cre_dados={}, are_dados={}, txt_map={}):
        self._nomes = {"itm": itm_nomes, "sto": sto_nomes, "cre": cre_nomes, "are": are_nomes}
        self._dados = {"itm": itm_dados, "sto": sto_dados, "cre": cre_dados, "are": are_dados}
        self._txt = txt_map

    def nomes(self, tipo):
        return self._nomes.get(tipo, ())

    def ler(self, nome, tipo):
        return self._dados.get(tipo, {}).get(nome, b"")

    def txt(self, ref):
        return self._txt.get(ref, "")


def p32(v):
    return v.to_bytes(4, "little", signed=False)


def p16(v):
    return v.to_bytes(2, "little", signed=False)


def pi32(v):
    return v.to_bytes(4, "little", signed=True)


def make_itm(cat=0x01, ident=1, geral=2, flags=0, enc=0, ataques=(1,), tamanho=0x72):
    d = bytearray(tamanho)
    d[:4] = b"ITM "
    d[8:16] = pi32(geral) + pi32(ident)
    d[0x18:0x1C] = p32(flags)
    d[0x1C:0x1E] = p16(cat)
    d[0x64:0x68] = p32(0x70)
    d[0x68:0x6A] = p16(len(ataques))
    d[0x60:0x64] = p32(enc)
    for i, atk in enumerate(ataques):
        pos = 0x70 + 0x38 * i
        if pos + 1 <= len(d):
            d[pos] = atk
    return bytes(d)


def make_sto(tipo=1, nome_ref=10, itens=(("pocao", 5, 0),), items_offset=0x54):
    n = len(itens)
    d = bytearray(items_offset + 28 * n)
    d[:8] = b"STORV1.0"
    d[8:16] = p32(tipo) + pi32(nome_ref)
    d[0x34:0x38] = p32(items_offset)
    d[0x38:0x3C] = p32(n)
    for i, (item, estoque, infinito) in enumerate(itens):
        p = items_offset + 28 * i
        d[p:p+8] = item.encode("latin-1") + b"\0" * (8 - len(item))
        d[p+20:p+28] = p32(estoque) + p32(infinito)
    return bytes(d)


def make_cre(q=1, itens=("espada",), items_offset=0x2DC):
    d = bytearray(items_offset + 20 * q)
    d[:8] = b"CRE V1.0"
    d[0x2BC:0x2C4] = p32(items_offset) + p32(q)
    for k, item in enumerate(itens):
        d[items_offset + 20 * k:items_offset + 20 * k + 8] = item.encode("latin-1") + b"\0" * (8 - len(item))
    return bytes(d)


def make_are(q=1, itens=("arco",), items_offset=0x8C):
    d = bytearray(items_offset + 20 * q)
    d[:8] = b"AREAV1.0"
    d[0x76:0x78] = p16(q)
    d[0x78:0x7C] = p32(items_offset)
    for k, item in enumerate(itens):
        d[items_offset + 20 * k:items_offset + 20 * k + 8] = item.encode("latin-1") + b"\0" * (8 - len(item))
    return bytes(d)


# 1. Caso comum: tudo válido
l = MockL(
    itm_nomes=("item1",),
    sto_nomes=("loja1",),
    cre_nomes=("cre1",),
    are_nomes=("area1",),
    itm_dados={"item1": make_itm(cat=0x01, ident=1, geral=2, ataques=(1, 2))},
    sto_dados={"loja1": make_sto(tipo=1, nome_ref=10, itens=(("pocao", 5, 0),))},
    cre_dados={"cre1": make_cre(q=1, itens=("espada",))},
    are_dados={"area1": make_are(q=1, itens=("arco",))},
    txt_map={1: "Espada Longa", 2: "Espada", 10: "Loja Central"}
)
itens, lojas, onde = levantar(l)
assert "item1" in itens
assert itens["item1"]["cat"] == 0x01
assert itens["item1"]["unico"] is True
assert "loja1" in lojas
assert lojas["loja1"]["nome"] == "Loja Central"
assert "pocao" in lojas["loja1"]["itens"][0][0]
assert "espada" in onde
assert "sto:loja1" in onde["pocao"]
assert "cre:cre1" in onde["espada"]
assert "are:area1" in onde["arco"]

# 2. Listas vazias
l = MockL(itm_nomes=(), sto_nomes=(), cre_nomes=(), are_nomes=())
itens, lojas, onde = levantar(l)
assert itens == {}
assert lojas == {}
assert onde == {}

# 3. ITM: magic bytes inválidos
l = MockL(itm_nomes=("bad",), itm_dados={"bad": b"XXXX" + b"\0" * 100})
itens, lojas, onde = levantar(l)
assert itens == {}

# 4. ITM: tamanho < 0x72 (limite exato: 0x71 falha, 0x72 passa)
l = MockL(itm_nomes=("small",), itm_dados={"small": make_itm(tamanho=0x71)})
itens, lojas, onde = levantar(l)
assert itens == {}
l = MockL(itm_nomes=("exact",), itm_dados={"exact": make_itm(tamanho=0x72)})
itens, lojas, onde = levantar(l)
assert "exact" in itens

# 5. ITM: categoria não está em EQUIPAMENTO
l = MockL(itm_nomes=("noequip",), itm_dados={"noequip": make_itm(cat=0x99)},
          txt_map={1: "Item", 2: "Item"})
itens, lojas, onde = levantar(l)
assert "noequip" in itens
assert itens["noequip"]["unico"] is False

# 6. ITM: ident vazio -> unico False
l = MockL(itm_nomes=("noident",), itm_dados={"noident": make_itm(ident=0, geral=1)},
          txt_map={1: "Item"})
itens, lojas, onde = levantar(l)
assert itens["noident"]["unico"] is False

# 7. ITM: base(ident) == base(geral) -> unico False
l = MockL(itm_nomes=("same",), itm_dados={"same": make_itm(ident=1, geral=2)},
          txt_map={1: "Espada +1", 2: "Espada"})
itens, lojas, onde = levantar(l)
assert itens["same"]["unico"] is False

# 8. STO: magic bytes inválidos
l = MockL(sto_nomes=("badsto",), sto_dados={"badsto": b"BADSTOXX" + b"\0" * 100})
itens, lojas, onde = levantar(l)
assert lojas == {}

# 9. CRE: magic bytes inválidos
l = MockL(cre_nomes=("badcre",), cre_dados={"badcre": b"BADCREXX" + b"\0" * 1000})
itens, lojas, onde = levantar(l)
assert onde == {}

# 10. ARE: magic bytes inválidos
l = MockL(are_nomes=("badare",), are_dados={"badare": b"BADAREXX" + b"\0" * 1000})
itens, lojas, onde = levantar(l)
assert onde == {}

# 11. STO: múltiplos itens na loja
l = MockL(sto_nomes=("multi",), sto_dados={"multi": make_sto(itens=(("a", 1, 0), ("b", 2, 1)))},
          txt_map={10: "Multi"})
itens, lojas, onde = levantar(l)
assert len(lojas["multi"]["itens"]) == 2
assert "a" in onde and "sto:multi" in onde["a"]
assert "b" in onde and "sto:multi" in onde["b"]

# 12. CRE: múltiplos itens
l = MockL(cre_nomes=("multicre",), cre_dados={"multicre": make_cre(q=2, itens=("x", "y"))})
itens, lojas, onde = levantar(l)
assert "x" in onde and "cre:multicre" in onde["x"]
assert "y" in onde and "cre:multicre" in onde["y"]

# 13. ARE: múltiplos itens
l = MockL(are_nomes=("multiare",), are_dados={"multiare": make_are(q=2, itens=("u", "v"))})
itens, lojas, onde = levantar(l)
assert "u" in onde and "are:multiare" in onde["u"]
assert "v" in onde and "are:multiare" in onde["v"]

# 14. ITM: arremesso (ataque 2) e corpo (ataque 1)
l = MockL(itm_nomes=("throw",), itm_dados={"throw": make_itm(ataques=(2,))},
          txt_map={1: "Dardo", 2: "Dardo"})
itens, lojas, onde = levantar(l)
assert itens["throw"]["arremesso"] is True
assert itens["throw"]["corpo"] is False
l = MockL(itm_nomes=("melee",), itm_dados={"melee": make_itm(ataques=(1,))},
          txt_map={1: "Espada", 2: "Espada"})
itens, lojas, onde = levantar(l)
assert itens["melee"]["arremesso"] is False
assert itens["melee"]["corpo"] is True

# 15. ITM: duas_maos (flag 2)
l = MockL(itm_nomes=("twohand",), itm_dados={"twohand": make_itm(flags=2)},
          txt_map={1: "Machado", 2: "Machado"})
itens, lojas, onde = levantar(l)
assert itens["twohand"]["duas_maos"] is True

print("CERTO")
