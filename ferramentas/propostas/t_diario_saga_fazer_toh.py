from funcao import fazer_toh

# Caso comum: múltiplas entradas
cab = b"0123456789ABCDEF"  # 16 bytes, usa os primeiros 12
textos = {1: "ola", 2: "mundo"}
resultado = fazer_toh(cab, textos)
assert resultado[:12] == b"0123456789AB"
assert resultado[12:16] == (2).to_bytes(4, "little")  # len(textos)
assert resultado[16:20] == (20).to_bytes(4, "little")  # CABE
# Índice: 2 entradas * 8 bytes = 16 bytes a partir do byte 20
# Entrada 1: ref=1, offset=onde(16) + len(dados antes)=0 = 16
# Entrada 2: ref=2, offset=16 + len("ola")+1 = 20
assert resultado[20:28] == (1).to_bytes(4, "little") + (16).to_bytes(4, "little")
assert resultado[28:36] == (2).to_bytes(4, "little") + (20).to_bytes(4, "little")
# Dados: "ola\0mundo\0"
assert resultado[36:] == b"ola\0mundo\0"

# Lista vazia
cab2 = b"0123456789ABCDEF"
resultado_vazio = fazer_toh(cab2, {})
assert resultado_vazio[:12] == b"0123456789AB"
assert resultado_vazio[12:16] == (0).to_bytes(4, "little")
assert resultado_vazio[16:20] == (20).to_bytes(4, "little")
assert resultado_vazio[20:] == b""

# Texto vazio
cab3 = b"0123456789ABCDEF"
resultado_vazio_texto = fazer_toh(cab3, {5: ""})
assert resultado_vazio_texto[20:28] == (5).to_bytes(4, "little") + (8).to_bytes(4, "little")
assert resultado_vazio_texto[28:] == b"\0"

# Limite: ref no máximo (2^32-1)
cab4 = b"0123456789ABCDEF"
resultado_max_ref = fazer_toh(cab4, {0xFFFFFFFF: "x"})
assert resultado_max_ref[20:24] == (0xFFFFFFFF).to_bytes(4, "little")

# Limite: cab com exatamente 12 bytes
cab_exato = b"0123456789AB"
resultado_exato = fazer_toh(cab_exato, {1: "a"})
assert resultado_exato[:12] == b"0123456789AB"

# Limite: cab maior que 12 bytes (só usa os primeiros 12)
cab_grande = b"0123456789ABCDEF"
resultado_grande = fazer_toh(cab_grande, {1: "a"})
assert resultado_grande[:12] == b"0123456789AB"

# Uma entrada só
cab5 = b"0123456789ABCDEF"
resultado_um = fazer_toh(cab5, {42: "unico"})
assert resultado_um[12:16] == (1).to_bytes(4, "little")
assert resultado_um[20:28] == (42).to_bytes(4, "little") + (8).to_bytes(4, "little")
assert resultado_um[28:] == b"unico\0"

# Texto com caracteres não-ASCII (UTF-8 multibyte)
cab6 = b"0123456789ABCDEF"
resultado_utf8 = fazer_toh(cab6, {1: "café"})
assert resultado_utf8[28:] == "café".encode("utf-8") + b"\0"

# Muitas entradas (testa onde = 8 * len)
cab7 = b"0123456789ABCDEF"
muitos = {i: f"t{i}" for i in range(10)}
resultado_muitos = fazer_toh(cab7, muitos)
assert resultado_muitos[12:16] == (10).to_bytes(4, "little")
assert len(resultado_muitos[20:20+80]) == 80  # 10 * 8 bytes de índice

print("CERTO")
