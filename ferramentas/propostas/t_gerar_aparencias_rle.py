from funcao import rle

# caso comum: misto de zeros e nao-zeros
assert rle(b"\x01\x00\x00\x02") == b"\x01\x00\x01\x02"
# lista vazia
assert rle(b"") == b""
# unico byte nao-zero
assert rle(b"\x42") == b"\x42"
# unico byte zero
assert rle(b"\x00") == b"\x00\x00"
# dois zeros seguidos
assert rle(b"\x00\x00") == b"\x00\x01"
# 255 zeros (limite n=255 -> n-1=254)
assert rle(b"\x00" * 255) == b"\x00\xfe"
# 256 zeros (limite n=256 -> n-1=255)
assert rle(b"\x00" * 256) == b"\x00\xff"
# 257 zeros (deve dividir em dois blocos: 256 + 1)
assert rle(b"\x00" * 257) == b"\x00\xff\x00\x00"
# nao-zero entre zeros
assert rle(b"\x00\x01\x00") == b"\x00\x00\x01\x00\x00"
# sequencia de nao-zeros
assert rle(b"\x01\x02\x03") == b"\x01\x02\x03"
# zero, nao-zero, zero
assert rle(b"\x00\xff\x00") == b"\x00\x00\xff\x00\x00"
# limite n=2 (dois zeros) -> n-1=1
assert rle(b"\x00\x00\x01") == b"\x00\x01\x01"
# limite n=3 (tres zeros) -> n-1=2
assert rle(b"\x00\x00\x00") == b"\x00\x02"

print("CERTO")
