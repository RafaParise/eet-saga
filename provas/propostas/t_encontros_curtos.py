from funcao import curtos


class LeitorMock:
    def __init__(self, cre_files=None, are_files=None, tda_files=None, cre_data=None, are_data=None, tda_data=None):
        # cre_files: nomes base (sem .cre), ex.: ["goblin", "kobold"]
        self._cre_files = cre_files or []
        self._are_files = are_files or []
        self._tda_files = tda_files or []
        # cre_data: chave = nome base (sem .cre)
        self._cre_data = cre_data or {}
        self._are_data = are_data or {}
        self._tda_data = tda_data or {}

    def nomes(self, tipo):
        if tipo == "cre":
            return self._cre_files
        if tipo == "are":
            return self._are_files
        if tipo == "2da":
            return self._tda_files
        return []

    def ler(self, nome, tipo):
        if tipo == "cre":
            return self._cre_data.get(nome, b"")
        if tipo == "are":
            return self._are_data.get(nome, b"")
        if tipo == "2da":
            return self._tda_data.get(nome, b"")
        return b""


def u32(v):
    return v.to_bytes(4, "little")


def u16(v):
    return v.to_bytes(2, "little")


def make_cre(power):
    """CRE válido com power no offset 0x18."""
    d = bytearray(0x20)
    d[:4] = b"CRE "
    d[0x18:0x1C] = u32(power)
    return bytes(d)


def make_are(nome_ponto, criaturas, base, mx, liga, offset=0x11C):
    """ARE com um ponto de surgimento."""
    d = bytearray(max(0x11C, offset + 200))
    d[0x60:0x68] = u32(offset) + u32(1)
    z = offset
    d[z:z+32] = nome_ponto.encode("latin1") + b"\0" * (32 - len(nome_ponto))
    d[z+0x74:z+0x78] = u16(len(criaturas)) + u16(base)
    d[z+0x84:z+0x88] = u16(mx) + u16(liga)
    for i, c in enumerate(criaturas):
        slot = z + 0x24 + 8 * i
        c_bytes = c.encode("latin1")[:8]
        d[slot:slot+8] = c_bytes + b"\0" * (8 - len(c_bytes))
    return bytes(d)


def make_spawngrp(grupos):
    """spawngrp.2da: grupos = {nome: (poder, [criaturas])}."""
    linhas = ["2DA V1.0", "0"]
    nomes = list(grupos.keys())
    linhas.append(" ".join([""] + nomes))
    linhas.append(" ".join(["DIFFICULTY"] + [str(grupos[n][0]) for n in nomes]))
    for i in range(10):
        tem = False
        partes = [str(i)]
        for n in nomes:
            crs = grupos[n][1]
            partes.append(crs[i] if i < len(crs) else "*")
            if crs[i] if i < len(crs) else "*" != "*":
                tem = True
        if tem:
            linhas.append(" ".join(partes))
    return "\n".join(linhas).encode("latin1")


# 1. Caso comum: dois pontos, ambos ficam abaixo do mínimo (power 4 -> 2, power 7 -> 1, minimo=3)
leitor = LeitorMock(
    cre_files=["goblin", "kobold"],
    are_files=["ar0100.are", "ar0200.are"],
    tda_files=["spawngrp.2da"],
    cre_data={
        "goblin": make_cre(4),
        "kobold": make_cre(7),
    },
    are_data={
        "ar0100.are": make_are("PONTO1", ["goblin"], base=10, mx=5, liga=1),
        "ar0200.are": make_are("PONTO2", ["kobold"], base=10, mx=5, liga=1),
    },
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=3)
assert todos == 2, f"DEFEITO: devolve {todos}; o certo seria 2, porque há 2 pontos ligados com mx>0 e criaturas"
assert len(faltam) == 2, f"DEFEITO: devolve {len(faltam)}; o certo seria 2, porque ambos (power 4 -> 2, power 7 -> 1) ficam abaixo de 3"
assert {f[0] for f in faltam} == {"ar0100.are", "ar0200.are"}
assert {f[1] for f in faltam} == {"PONTO1", "PONTO2"}

# 2. Lista vazia de ARE: nenhum ponto
leitor = LeitorMock(are_files=[], tda_files=["spawngrp.2da"], tda_data={"spawngrp.2da": make_spawngrp({})})
todos, faltam = curtos(leitor, soma=100, minimo=1)
assert todos == 0 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (0, []), porque não há áreas"

# 3. ARE vazio (len < 0x11C): pula o arquivo
leitor = LeitorMock(
    are_files=["pequeno.are"],
    tda_files=["spawngrp.2da"],
    are_data={"pequeno.are": b"x" * 100},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=1)
assert todos == 0 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (0, []), porque ARE < 0x11C é ignorado"

# 4. Ponto sem liga (liga=0): não conta em todos nem em faltam
leitor = LeitorMock(
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", ["goblin"], base=10, mx=5, liga=0)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=1)
assert todos == 0 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (0, []), porque liga=0 pula o ponto"

# 5. Ponto sem mx (mx=0): não conta
leitor = LeitorMock(
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", ["goblin"], base=10, mx=0, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=1)
assert todos == 0 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (0, []), porque mx=0 pula o ponto"

# 6. Ponto sem criaturas (cr vazio): não conta
leitor = LeitorMock(
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", [], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=1)
assert todos == 0 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (0, []), porque cr vazio pula o ponto"

# 7. Limite exato: q == minimo não entra em faltam
# nascem = min(5, max(1, 10*100//100//4)) = min(5, max(1, 2)) = 2
# Para q == minimo, use minimo=2
leitor = LeitorMock(
    cre_files=["goblin"],
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    cre_data={"goblin": make_cre(4)},
    are_data={"ar0100.are": make_are("PONTO1", ["goblin"], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=2)
assert todos == 1 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (1, []), porque q==minimo (2) não é < minimo"

# 8. Um a menos: q == minimo-1 entra em faltam (q=2, minimo=3)
todos, faltam = curtos(leitor, soma=100, minimo=3)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque q=2 < 3"

# 9. Um a mais: q > minimo não entra
# Com soma=200: nascem = min(5, max(1, 10*200//100//4)) = min(5, max(1, 5)) = 5
# minimo=4 -> 5 < 4 é False
todos, faltam = curtos(leitor, soma=200, minimo=4)
assert todos == 1 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (1, []), porque q=5 >= 4"

# 10. Creature não está em grupos nem em CRE: forca=0 -> nascem=mx
leitor = LeitorMock(
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", ["desconhecido"], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
# forca=0 -> nascem = mx = 5
todos, faltam = curtos(leitor, soma=100, minimo=6)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque forca=0 dá nascem=mx=5 < 6"

# 11. Grupo em spawngrp.2da fornece poder e criaturas
leitor = LeitorMock(
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", ["rdkobold"], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({"rdkobold": (3, ["kobold1", "kobold2"])})},
)
# grupo rdkobold tem poder 3, criaturas kobold1/kobold2
# forca["kobold1"] = 3, forca["kobold2"] = 3 (vem do grupo)
# nascem = min(5, max(1, 10*100//100//3)) = min(5, max(1, 33)) = 5
todos, faltam = curtos(leitor, soma=100, minimo=6)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque grupo dá poder 3 -> nascem=5 < 6"

# 12. Sem spawngrp.2da: grupos retorna {} e forca vem só de CRE
# nascem = min(5, max(1, 10*100//100//4)) = min(5, max(1, 2)) = 2
leitor = LeitorMock(
    cre_files=["goblin"],
    are_files=["ar0100.are"],
    tda_files=[],  # sem spawngrp
    cre_data={"goblin": make_cre(4)},
    are_data={"ar0100.are": make_are("PONTO1", ["goblin"], base=10, mx=5, liga=1)},
    tda_data={},
)
todos, faltam = curtos(leitor, soma=100, minimo=3)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque sem 2da usa poder do CRE (4) -> nascem=2 < 3"

# 13. Múltiplas criaturas no ponto: pega o max das nascem
# goblin power 4 -> nascem=2; kobold power 7 -> nascem=1; max = 2
leitor = LeitorMock(
    cre_files=["goblin", "kobold"],
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    cre_data={"goblin": make_cre(4), "kobold": make_cre(7)},
    are_data={"ar0100.are": make_are("PONTO1", ["goblin", "kobold"], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=3)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque max(2,1)=2 < 3"
todos, faltam = curtos(leitor, soma=100, minimo=2)
assert todos == 1 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (1, []), porque max(2,1)=2 >= 2"

# 14. CRE inválido (não começa com CRE ): poder=0
leitor = LeitorMock(
    cre_files=["invalido"],
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    are_data={"ar0100.are": make_are("PONTO1", ["invalido"], base=10, mx=5, liga=1)},
    tda_data={"spawngrp.2da": make_spawngrp({})},
    cre_data={"invalido": b"LIXO"},
)
# poder=0 -> nascem=mx=5
todos, faltam = curtos(leitor, soma=100, minimo=6)
assert todos == 1 and len(faltam) == 1, f"DEFEITO: devolve ({todos}, {len(faltam)}); o certo seria (1, 1), porque CRE inválido dá poder=0 -> nascem=mx=5 < 6"

# 15. Vários pontos na mesma área (q=2 no ARE)
def make_are_dois(pontos):
    """ARE com dois pontos."""
    d = bytearray(0x11C + 200 * len(pontos))
    d[0x60:0x68] = u32(0x11C) + u32(len(pontos))
    for i, (nome, cr, base, mx, liga) in enumerate(pontos):
        z = 0x11C + 200 * i
        d[z:z+32] = nome.encode("latin1") + b"\0" * (32 - len(nome))
        d[z+0x74:z+0x78] = u16(len(cr)) + u16(base)
        d[z+0x84:z+0x88] = u16(mx) + u16(liga)
        for j, c in enumerate(cr):
            slot = z + 0x24 + 8 * j
            c_bytes = c.encode("latin1")[:8]
            d[slot:slot+8] = c_bytes + b"\0" * (8 - len(c_bytes))
    return bytes(d)

leitor = LeitorMock(
    cre_files=["goblin"],
    are_files=["ar0100.are"],
    tda_files=["spawngrp.2da"],
    cre_data={"goblin": make_cre(4)},
    are_data={"ar0100.are": make_are_dois([
        ("PONTO1", ["goblin"], 10, 5, 1),
        ("PONTO2", ["goblin"], 10, 5, 1),
    ])},
    tda_data={"spawngrp.2da": make_spawngrp({})},
)
todos, faltam = curtos(leitor, soma=100, minimo=2)
assert todos == 2 and faltam == [], f"DEFEITO: devolve ({todos}, {faltam}); o certo seria (2, []), porque dois pontos ligados com nascem=2 >= 2"

print("CERTO")
