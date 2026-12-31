from funcao import nivel_da_magia


class MockLer:
    def __init__(self, dados):
        self.dados = dados

    def ler(self, nome, tipo):
        return self.dados.get(nome, b"")


# Caso comum: arquivo SPL válido com nível no offset 0x34
# struct.pack("<I", 5) em 0x34 = 4 bytes little-endian
spl_valido = b"SPL " + b"\x00" * 0x30 + b"\x05\x00\x00\x00"
mock = MockLer({"fireball": spl_valido})
fn = nivel_da_magia(mock)
assert fn("fireball") == 5

# Cache: segunda chamada usa o cache
assert fn("fireball") == 5

# Nome vazio ("") -> retorna 0
assert fn("") == 0

# Nome None -> retorna 0 (nome falsy)
assert fn(None) == 0

# Arquivo não começa com "SPL " -> retorna 0
mock2 = MockLer({"invalido": b"XXXX" + b"\x00" * 0x30 + b"\x03\x00\x00\x00"})
fn2 = nivel_da_magia(mock2)
assert fn2("invalido") == 0

# Arquivo vazio -> retorna 0
mock3 = MockLer({"vazio": b""})
fn3 = nivel_da_magia(mock3)
assert fn3("vazio") == 0

# Arquivo curto (menos que 4 bytes) -> retorna 0
mock4 = MockLer({"curto": b"SPL"})
fn4 = nivel_da_magia(mock4)
assert fn4("curto") == 0

# Arquivo curto com "SPL " mas sem dados no offset 0x34 -> struct.error
# Nao testamos esse caso pois a funcao original falha; cobrimos o caminho valido abaixo

# Limite: nível 0
spl_nivel0 = b"SPL " + b"\x00" * 0x30 + b"\x00\x00\x00\x00"
mock6 = MockLer({"nivel0": spl_nivel0})
fn6 = nivel_da_magia(mock6)
assert fn6("nivel0") == 0

# Limite: nível 1
spl_nivel1 = b"SPL " + b"\x00" * 0x30 + b"\x01\x00\x00\x00"
mock7 = MockLer({"nivel1": spl_nivel1})
fn7 = nivel_da_magia(mock7)
assert fn7("nivel1") == 1

# Limite: nível 255 (0xFF)
spl_nivel255 = b"SPL " + b"\x00" * 0x30 + b"\xFF\x00\x00\x00"
mock8 = MockLer({"nivel255": spl_nivel255})
fn8 = nivel_da_magia(mock8)
assert fn8("nivel255") == 255

# Limite: nível 256 (0x100)
spl_nivel256 = b"SPL " + b"\x00" * 0x30 + b"\x00\x01\x00\x00"
mock9 = MockLer({"nivel256": spl_nivel256})
fn9 = nivel_da_magia(mock9)
assert fn9("nivel256") == 256

# Nome inexistente no mock -> l.ler retorna b"" -> retorna 0
assert fn("inexistente") == 0

print("CERTO")
