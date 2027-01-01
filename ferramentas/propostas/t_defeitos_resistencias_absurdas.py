from funcao import resistencias_absurdas

# vazio / curto / cabecalho errado
assert resistencias_absurdas(b"") == set()
assert resistencias_absurdas(b"SPL") == set()
assert resistencias_absurdas(b"XXX " + b"\x00" * 110) == set()

# cabecalho valido, contador zero -> sem entradas
d = b"SPL " + b"\x00" * 102 + (0).to_bytes(4, "little") + b"\x00" * 4
assert resistencias_absurdas(d) == set()

# uma entrada: op valido, valor=200 (limite nao dispara), tipo=2 (limite nao dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (200).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == set()

# valor=201 (limite dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (201).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == {"ácido 201 tipo 2"}

# valor=-200 (limite nao dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (-200).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == set()

# valor=-201 (limite dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (-201).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == {"ácido -201 tipo 2"}

# tipo=2 (limite nao dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True) + (2).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == set()

# tipo=3 (limite dispara)
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (27).to_bytes(2, "little") + b"\x00\x00" + (100).to_bytes(4, "little", signed=True) + (3).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == {"ácido 100 tipo 3"}

# op fora de RESISTENCIAS nao dispara mesmo com valor/tipo absurdos
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (999).to_bytes(2, "little") + b"\x00\x00" + (9999).to_bytes(4, "little", signed=True) + (99).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == set()

# duas entradas validas, so a segunda absurda
d = b"SPL " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
# entrada 1: normal
d += (27).to_bytes(2, "little") + b"\x00\x00" + (50).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little")
d += b"\x00" * 36
# entrada 2: absurda (offset 114+48=162)
d += (28).to_bytes(2, "little") + b"\x00\x00" + (300).to_bytes(4, "little", signed=True) + (0).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == {"frio 300 tipo 0"}

# cabecalho ITM tambem funciona
d = b"ITM " + b"\x00" * 102 + (114).to_bytes(4, "little") + b"\x00" * 4
d += (30).to_bytes(2, "little") + b"\x00\x00" + (250).to_bytes(4, "little", signed=True) + (1).to_bytes(4, "little")
d += b"\x00" * 36
assert resistencias_absurdas(d) == {"fogo 250 tipo 1"}

print("CERTO")
