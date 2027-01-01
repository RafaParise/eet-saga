from funcao import das_classes


class MockLer:
    def __init__(self, kitlist="", nomes=None, arquivos=None, txt_map=None):
        self._kitlist = kitlist
        self._nomes = nomes or []
        self._arquivos = arquivos or {}
        self._txt_map = txt_map or {}

    def ler(self, nome, tipo):
        if nome == "kitlist" and tipo == "2da":
            return self._kitlist.encode("latin1")
        val = self._arquivos.get(nome, b"")
        if isinstance(val, str):
            return val.encode("latin1")
        return val

    def nomes(self, tipo):
        return self._nomes

    def txt(self, num):
        return self._txt_map.get(num, "")


# 1. Caso comum: clab/luabbr funcionam (prefixo), kit em dono com lowercase match
l = MockLer(
    kitlist="\n".join([
        "2DA V1.0", "2", "COL1 COL2 COL3 COL4 COL5 COL6",
        "0 KIT1 0 123 0 kit_a",  # lowercase no kitlist
    ]),
    nomes=["clabma01", "luabbr01", "kit_a"],
    arquivos={
        "clabma01": "GA_FIREBALL GA_LIGHTNING",
        "luabbr01": "GA_HEAL",
        "kit_a": "GA_POISON",
    },
    txt_map={123: "Mago"},
)
r = das_classes(l)
assert "fireball" in r and "tabela clabma01" in r["fireball"]
assert "lightning" in r and "tabela clabma01" in r["lightning"]
assert "heal" in r and "tabela luabbr01" in r["heal"]
assert "poison" in r and "Mago" in r["poison"]

# 2. kitlist vazio (apenas cabeçalho) - loop não executa, dono vazio
l = MockLer(kitlist="2DA V1.0\n2\nCOL1 COL2 COL3 COL4 COL5 COL6\n", nomes=["clabma01"], arquivos={"clabma01": "GA_TEST"})
r = das_classes(l)
assert "test" in r and "tabela clabma01" in r["test"]

# 3. Linha com len(p) <= 5 (exatamente 5) - não entra no if, dono não tem essa chave
# O arquivo KIT_X NÃO é processado porque não está em dono e não começa com clab/luabbr
l = MockLer(
    kitlist="\n".join(["2DA V1.0", "2", "COL1 COL2 COL3 COL4 COL5 COL6", "0 KIT1 0 123 0"]),
    nomes=["KIT_X"],
    arquivos={"KIT_X": "GA_X"},
)
r = das_classes(l)
assert r == {}, "linha curta no kitlist -> kit não entra em dono -> arquivo ignorado"

# 4. p[3] não é dígito - nome vazio, usa p[1] (KIT1)
l = MockLer(
    kitlist="\n".join(["2DA V1.0", "2", "COL1 COL2 COL3 COL4 COL5 COL6", "0 KIT1 0 abc 0 kit_y"]),
    nomes=["kit_y"],
    arquivos={"kit_y": "GA_Y"},
)
r = das_classes(l)
assert "y" in r and "KIT1" in r["y"]

# 5. Limite: 6 partes (entra no if), p[3] é dígito, usa txt
l = MockLer(
    kitlist="\n".join(["2DA V1.0", "2", "COL1 COL2 COL3 COL4 COL5 COL6", "0 KIT1 0 123 0 kit_w"]),
    nomes=["kit_w"],
    arquivos={"kit_w": "GA_W"},
    txt_map={123: "NomeW"},
)
r = das_classes(l)
assert "w" in r and "NomeW" in r["w"]

# 6. Arquivo 2da vazio (sem GA_) - retorna vazio
l = MockLer(nomes=["clabempty"], arquivos={"clabempty": ""})
r = das_classes(l)
assert r == {}

# 7. Nome não começa com clab/luabbr e não está em dono - ignorado
l = MockLer(nomes=["outro2da"], arquivos={"outro2da": "GA_IGNORADO"})
r = das_classes(l)
assert r == {}

# 8. Múltiplos GA_ na mesma linha
l = MockLer(nomes=["clabmulti"], arquivos={"clabmulti": "GA_A GA_B GA_C"})
r = das_classes(l)
assert set(r.keys()) == {"a", "b", "c"}
assert all("tabela clabmulti" in r[k] for k in r)

# 9. nome em maiúsculas não casa: o leitor de verdade só devolve minúsculas (lido em lojas_itens.py)
l = MockLer(
    kitlist="\n".join(["2DA V1.0", "2", "COL1 COL2 COL3 COL4 COL5 COL6", "0 KIT1 0 123 0 KIT_A"]),
    nomes=["KIT_A"],  # uppercase - NÃO matcha com 'kit_a' em dono
    arquivos={"KIT_A": "GA_POISON"},
    txt_map={123: "Mago"},
)
r = das_classes(l)
assert r == {}

print("CERTO")
