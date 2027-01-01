from funcao import ruins


class MockL:
    def inicializar(self):
        self._nomes = {"itm": [], "sto": []}
        self._arquivos = {}
        self._textos = {}

    def nomes(self, tipo):
        return self._nomes.get(tipo, [])

    def ler(self, nome, tipo):
        return self._arquivos.get((nome, tipo), b"")

    def txt(self, idx):
        return self._textos.get(idx, "")


def caso_comum():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa valida"
    total, fora = ruins(l)
    assert total == 1
    assert fora == []


def lista_vazia():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = []
    l._nomes["sto"] = []
    total, fora = ruins(l)
    assert total == 0
    assert fora == []


def sto_nao_em_itens():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["outro"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0
    assert fora == []


def sto_len_limite_0x9C_um_a_menos():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9B)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def sto_len_limite_0x9C_exato():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def sto_len_limite_0x9C_um_a_mais():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9D)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def sto_offset8_limite_5_um_a_menos():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (4).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def sto_offset8_limite_5_exato():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def sto_offset8_limite_5_um_a_mais():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (6).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def itm_len_limite_0x72_um_a_menos():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x71)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def itm_len_limite_0x72_exato():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def itm_len_limite_0x72_um_a_mais():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x73)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def itm_offset0x1C_limite_36_um_a_menos():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (35).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def itm_offset0x1C_limite_36_exato():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 1


def itm_offset0x1C_limite_36_um_a_mais():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (37).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "Placa"
    total, fora = ruins(l)
    assert total == 0


def texto_vazio():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = ""
    total, fora = ruins(l)
    assert total == 1
    assert fora == [("bolsa1", "")]


def texto_limite_1():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "a"
    total, fora = ruins(l)
    assert total == 1
    assert fora == []


def texto_limite_60():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "a" * 60
    total, fora = ruins(l)
    assert total == 1
    assert fora == []


def texto_limite_61():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1"]
    l._nomes["sto"] = ["bolsa1"]
    sto = bytearray(0x9C)
    sto[8:12] = (5).to_bytes(4, "little")
    sto[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto)
    itm = bytearray(0x72)
    itm[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm)
    l._textos[1] = "a" * 61
    total, fora = ruins(l)
    assert total == 1
    assert fora == [("bolsa1", "a" * 60)]


def multiplas_bolsas():
    l = MockL()
    l.inicializar()
    l._nomes["itm"] = ["bolsa1", "bolsa2", "bolsa3"]
    l._nomes["sto"] = ["bolsa1", "bolsa2", "bolsa3"]
    sto1 = bytearray(0x9C)
    sto1[8:12] = (5).to_bytes(4, "little")
    sto1[0x0C:0x10] = (1).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa1", "sto")] = bytes(sto1)
    itm1 = bytearray(0x72)
    itm1[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa1", "itm")] = bytes(itm1)
    l._textos[1] = "OK"
    sto2 = bytearray(0x9C)
    sto2[8:12] = (5).to_bytes(4, "little")
    sto2[0x0C:0x10] = (2).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa2", "sto")] = bytes(sto2)
    itm2 = bytearray(0x72)
    itm2[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa2", "itm")] = bytes(itm2)
    l._textos[2] = ""
    sto3 = bytearray(0x9C)
    sto3[8:12] = (5).to_bytes(4, "little")
    sto3[0x0C:0x10] = (3).to_bytes(4, "little", signed=True)
    l._arquivos[("bolsa3", "sto")] = bytes(sto3)
    itm3 = bytearray(0x72)
    itm3[0x1C:0x1E] = (36).to_bytes(2, "little")
    l._arquivos[("bolsa3", "itm")] = bytes(itm3)
    l._textos[3] = "a" * 61
    total, fora = ruins(l)
    assert total == 3
    assert fora == [("bolsa2", ""), ("bolsa3", "a" * 60)]


caso_comum()
lista_vazia()
sto_nao_em_itens()
sto_len_limite_0x9C_um_a_menos()
sto_len_limite_0x9C_exato()
sto_len_limite_0x9C_um_a_mais()
sto_offset8_limite_5_um_a_menos()
sto_offset8_limite_5_exato()
sto_offset8_limite_5_um_a_mais()
itm_len_limite_0x72_um_a_menos()
itm_len_limite_0x72_exato()
itm_len_limite_0x72_um_a_mais()
itm_offset0x1C_limite_36_um_a_menos()
itm_offset0x1C_limite_36_exato()
itm_offset0x1C_limite_36_um_a_mais()
texto_vazio()
texto_limite_1()
texto_limite_60()
texto_limite_61()
multiplas_bolsas()
print("CERTO")
