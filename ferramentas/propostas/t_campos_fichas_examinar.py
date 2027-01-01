from funcao import examinar

# tab e tem minimos para passar nas verificacoes de pertença
tab = {
    "raca": {1, 2, 3, 4, 5, 6, 7, 8},
    "classe": {1, 2, 3, 4, 5, 6, 7},
    "sexo": {1, 2},
    "tendencia": {0, 1, 2, 3, 4, 5, 6, 7, 8, 9},
}
tem = {"bcs": set(), "bs": set(), "dlg": set(), "bmp": set()}

def txt(x):
    return bool(x)

def make_d(**kw):
    # base: 1000 bytes zeros
    d = bytearray(1000)
    # offset 8: longo, curto (int32 little)
    d[8:16] = kw.get("longo", 1).to_bytes(4, "little", signed=True) + kw.get("curto", 1).to_bytes(4, "little", signed=True)
    # offset 0x24: vida, maxima (uint16 little)
    d[0x24:0x28] = kw.get("vida", 10).to_bytes(2, "little") + kw.get("maxima", 10).to_bytes(2, "little")
    # offset 0x270: ea, geral, raca, classe, _esp, sexo (6 bytes)
    d[0x270] = kw.get("ea", 0)
    d[0x271] = kw.get("geral", 0)
    d[0x272] = kw.get("raca", 1)
    d[0x273] = kw.get("classe", 1)
    d[0x274] = kw.get("_esp", 0)
    d[0x275] = kw.get("sexo", 1)
    # offset 0x27B: tendencia
    d[0x27B] = kw.get("tendencia", 0)
    # atributos (0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E)
    for i, pos in enumerate((0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E)):
        d[pos] = kw.get(f"attr{i}", 10)
    # protecao 0x54:0x59 (5 bytes)
    for i in range(5):
        d[0x54 + i] = kw.get(f"prot{i}", 1)
    # roteiro bcs positions
    for i, pos in enumerate((0x248, 0x250, 0x258, 0x260, 0x268)):
        val = kw.get(f"bcs{i}", "")
        if val:
            d[pos:pos+8] = val.encode("latin-1") + b"\0" * (8 - len(val))
    # dialogo 0x2CC
    val = kw.get("dlg", "")
    if val:
        d[0x2CC:0x2CC+8] = val.encode("latin-1") + b"\0" * (8 - len(val))
    # retrato 0x34, 0x3C
    for i, pos in enumerate((0x34, 0x3C)):
        val = kw.get(f"bmp{i}", "")
        if val:
            d[pos:pos+8] = val.encode("latin-1") + b"\0" * (8 - len(val))
    # biografia offset 0x1CC (0xA4 + 4*74)
    bio = kw.get("bio", 1)
    d[0x1CC:0x1D0] = bio.to_bytes(4, "little", signed=True)
    return bytes(d)

# 1) caso comum: tudo valido, sem defeitos
d = make_d()
assert examinar(d, tab, tem, txt) == []

# 2) nome vazio: longo=0 e curto=0 -> txt devolve False
d = make_d(longo=0, curto=0)
assert examinar(d, tab, tem, txt) == [("nome", "")]

# 3) raca invalida (fora de tab) e raca=0 (limite: 0 invalido para raca/classe/sexo)
d = make_d(raca=99)
assert examinar(d, tab, tem, txt) == [("raca", 99)]
d = make_d(raca=0)
assert examinar(d, tab, tem, txt) == [("raca", 0)]

# 4) classe invalida e classe=0
d = make_d(classe=99)
assert examinar(d, tab, tem, txt) == [("classe", 99)]
d = make_d(classe=0)
assert examinar(d, tab, tem, txt) == [("classe", 0)]

# 5) sexo invalido e sexo=0
d = make_d(sexo=99)
assert examinar(d, tab, tem, txt) == [("sexo", 99)]
d = make_d(sexo=0)
assert examinar(d, tab, tem, txt) == [("sexo", 0)]

# 6) tendencia invalida (fora de tab)
d = make_d(tendencia=99)
assert examinar(d, tab, tem, txt) == [("tendencia", 99)]

# 7) vida: maxima=0 -> defeito vida
d = make_d(maxima=0, vida=5)
assert examinar(d, tab, tem, txt) == [("vida", "5/0")]

# 8) raca humanoide (1..7) -> checa atributos e protecao
# 8a) atributos: min == 0
d = make_d(raca=1, attr2=0)  # attr2 em 0x23B
assert examinar(d, tab, tem, txt) == [("atributos", [10, 10, 0, 10, 10, 10])]
# 8b) protecao: all zero (not any)
d = make_d(raca=1, prot0=0, prot1=0, prot2=0, prot3=0, prot4=0)
assert examinar(d, tab, tem, txt) == [("protecao", [0, 0, 0, 0, 0])]

# 9) roteiro bcs: r nao vazio, nao em tem["bcs"], nao em tem["bs"]
d = make_d(bcs0="script1")
assert examinar(d, tab, tem, txt) == [("roteiro", "script1")]

# 10) dialogo dlg: r nao vazio, nao em tem["dlg"]
d = make_d(dlg="mydialog")
assert examinar(d, tab, tem, txt) == [("dialogo", "mydialog")]

# 11) retrato bmp: r nao vazio, nao em tem["bmp"]
d = make_d(bmp0="portrait")
assert examinar(d, tab, tem, txt) == [("retrato", "portrait")]

# 12) recrutavel=True: bio vazio (txt(bio) False)
d = make_d(bio=0)
assert examinar(d, tab, tem, txt, recrutavel=True) == [("biografia", 0)]

# 13) limites: raca=1 (valido, limite inferior HUMANOIDE), raca=7 (limite superior)
d = make_d(raca=1)
assert examinar(d, tab, tem, txt) == []
d = make_d(raca=7)
assert examinar(d, tab, tem, txt) == []
# raca=8 (fora HUMANOIDE, mas valido em tab) -> nao checa atributos/protecao
d = make_d(raca=8)
assert examinar(d, tab, tem, txt) == []

# 14) VAZIOS: r="" ou r="none" nao gera defeito
d = make_d(bcs0="")  # vazio
assert examinar(d, tab, tem, txt) == []
d = make_d(bcs0="none")  # "none" em VAZIOS
assert examinar(d, tab, tem, txt) == []

# 15) bcs mas r em tem["bs"] -> nao defeito (ext=="bcs" and r in tem["bs"])
tem2 = {"bcs": set(), "bs": {"script1"}, "dlg": set(), "bmp": set()}
d = make_d(bcs0="script1")
assert examinar(d, tab, tem2, txt) == []

print("CERTO")
