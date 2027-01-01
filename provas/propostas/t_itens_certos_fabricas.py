from funcao import fabricas
# Para montar bytes, use int.to_bytes(length, byteorder)
# Exemplo: (111).to_bytes(2, 'little')



# Mock de objeto para simular 'l' (l.nomes e l.ler)
class MockL:
    def __init__(self, dados):
        self.dados = dados
    def nomes(self, tipo):
        return [k for k, t in self.dados.keys() if t == tipo]
    def ler(self, nome, tipo):
        return self.dados.get((nome, tipo))

# Caso comum: spl e itm, itens encontrados
# len(d) deve ser > start + 0x2F = 0x72 + 0x2F = 0xA1 (161)
# Fazemos 200 bytes
dados1 = {
    ("SPELL1", "spl"): b"\x00" * 0x6A + (0x72).to_bytes(4, 'little') + b"\x00" * (0x72 - 0x6A - 4) + (111).to_bytes(2, 'little') + b"\x00" * 0x12 + b"ITEMA\x00\x00\x00" + b"\x00" * 60,
    ("ITEM1", "itm"): b"\x00" * 0x6A + (0x72).to_bytes(4, 'little') + b"\x00" * (0x72 - 0x6A - 4) + (122).to_bytes(2, 'little') + b"\x00" * 0x12 + b"ITEMB\x00\x00\x00" + b"\x00" * 60
}
l1 = MockL(dados1)
assert fabricas(l1, {"ITEMA", "ITEMB"}) == {("SPELL1", "spl"): {"ITEMA"}, ("ITEM1", "itm"): {"ITEMB"}}

# Lista vazia
l_vazia = MockL({})
assert fabricas(l_vazia, {"ITEMA"}) == {}

# Alvo vazio
assert fabricas(l1, set()) == {}

# Limite: len(d) < 0x72 (0x71)
dados_curto = {("S1", "spl"): b"\x00" * 0x71}
assert fabricas(MockL(dados_curto), {"ITEMA"}) == {}

# Limite: len(d) == 0x72 (passa o check mas range vazio)
# Se len(d) = 0x72 e start = 0x72, range(0x72, 0x72-0x2F, 0x30) = range(0x72, 0x43, 0x30) vazio
# Mas aqui len(d) = 190, start = 114, len-0x2F = 143, range = [114] nao vazio
dados_limite = {("S1", "spl"): b"\x00" * 0x6A + (0x72).to_bytes(4, 'little') + b"\x00" * (0x72 - 0x6A - 4) + (111).to_bytes(2, 'little') + b"\x00" * 0x12 + b"ITEMA\x00\x00\x00" + b"\x00" * 0x30}
assert fabricas(MockL(dados_limite), {"ITEMA"}) == {("S1", "spl"): {"ITEMA"}}

# Limite: tipo == "spl" ou i != s.upper()
# spl: i pode ser igual a s.upper()
dados_spl_igual = {("ITEMA", "spl"): b"\x00" * 0x6A + (0x72).to_bytes(4, 'little') + b"\x00" * (0x72 - 0x6A - 4) + (111).to_bytes(2, 'little') + b"\x00" * 0x12 + b"ITEMA\x00\x00\x00" + b"\x00" * 0x30}
assert fabricas(MockL(dados_spl_igual), {"ITEMA"}) == {("ITEMA", "spl"): {"ITEMA"}}

# itm: i nao pode ser igual a s.upper()
dados_itm_igual = {("ITEMA", "itm"): b"\x00" * 0x6A + (0x72).to_bytes(4, 'little') + b"\x00" * (0x72 - 0x6A - 4) + (111).to_bytes(2, 'little') + b"\x00" * 0x12 + b"ITEMA\x00\x00\x00" + b"\x00" * 0x30}
assert fabricas(MockL(dados_itm_igual), {"ITEMA"}) == {}

print("CERTO")
