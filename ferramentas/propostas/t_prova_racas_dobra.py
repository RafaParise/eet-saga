from funcao import dobra

# Caso comum 2x2: cada pixel vira bloco 2x2 do mesmo valor
px = bytes([1, 2, 3, 4])
out, w2, h2 = dobra(px, 2, 2)
assert out == bytes([1, 1, 2, 2, 1, 1, 2, 2, 3, 3, 4, 4, 3, 3, 4, 4])
assert w2 == 4 and h2 == 4

# 1x1: vira 2x2 do mesmo pixel
px = bytes([10])
out, w2, h2 = dobra(px, 1, 1)
assert out == bytes([10, 10, 10, 10])
assert w2 == 2 and h2 == 2

# Largura zero
px = bytes()
out, w2, h2 = dobra(px, 0, 5)
assert out == bytes()
assert w2 == 0 and h2 == 10

# Altura zero
px = bytes()
out, w2, h2 = dobra(px, 5, 0)
assert out == bytes()
assert w2 == 10 and h2 == 0

# Condicao 1 (out[o] = a): c == a and c != d and a != b
# (0,0) em 2x2: a=p, b=px[1], c=p, d=px[2]
# Precisa: p != px[1] e p != px[2]
px = bytes([5, 6, 7, 8])
out, _, _ = dobra(px, 2, 2)
# (0,0): o=0, cond1 verdadeira -> out[0]=a=5
assert out[0] == 5

# Condicao 1 falsa por a == b
px = bytes([5, 5, 7, 8])
out, _, _ = dobra(px, 2, 2)
# (0,0): a=b=5 -> cond1 falsa -> out[0]=p=5
assert out[0] == 5

# Condicao 1 falsa por c == d
px = bytes([5, 6, 5, 8])
out, _, _ = dobra(px, 2, 2)
# (0,0): c=d=5 -> cond1 falsa -> out[0]=p=5
assert out[0] == 5

# Condicao 2 (out[o+1] = b): a == b and a != c and b != d
# (1,0) em 2x2: a=p, b=p, c=px[0], d=px[3]
# Precisa: p != px[0] e p != px[3]
px = bytes([5, 6, 5, 8])
out, _, _ = dobra(px, 2, 2)
# (1,0): o=2, cond2 verdadeira -> out[3]=b=6
assert out[3] == 6

# Condicao 2 falsa por a == c
px = bytes([6, 6, 6, 8])
out, _, _ = dobra(px, 2, 2)
# (1,0): a=c=6 -> cond2 falsa -> out[3]=p=6
assert out[3] == 6

# Condicao 2 falsa por b == d
px = bytes([5, 6, 5, 6])
out, _, _ = dobra(px, 2, 2)
# (1,0): b=d=6 -> cond2 falsa -> out[3]=p=6
assert out[3] == 6

# Condicao 3 (out[o+2*w] = c): d == c and d != b and c != a
# (0,1) em 2x2: a=px[0], b=px[3], c=p, d=p
# Precisa: px[0] != px[3] e p != px[0]
px = bytes([1, 2, 3, 4])
out, _, _ = dobra(px, 2, 2)
# (0,1): o=8, cond3 verdadeira -> out[12]=c=3
assert out[12] == 3

# Condicao 3 falsa por d == b
px = bytes([1, 2, 3, 3])
out, _, _ = dobra(px, 2, 2)
# (0,1): d=b=3 -> cond3 falsa -> out[12]=p=3
assert out[12] == 3

# Condicao 3 falsa por c == a
px = bytes([3, 2, 3, 4])
out, _, _ = dobra(px, 2, 2)
# (0,1): c=a=3 -> cond3 falsa -> out[12]=p=3
assert out[12] == 3

# Condicao 4 (out[o+2*w+1] = d): b == d and b != a and d != c
# (1,1) em 2x2: a=px[1], b=p, c=px[2], d=p
# Precisa: px[1] != px[2] e p != px[1]
px = bytes([5, 6, 7, 8])
out, _, _ = dobra(px, 2, 2)
# (1,1): o=10, cond4 verdadeira -> out[15]=d=8
assert out[15] == 8

# Condicao 4 falsa por b == a
px = bytes([8, 8, 7, 8])
out, _, _ = dobra(px, 2, 2)
# (1,1): b=a=8 -> cond4 falsa -> out[15]=p=8
assert out[15] == 8

# Condicao 4 falsa por d == c
px = bytes([5, 8, 8, 8])
out, _, _ = dobra(px, 2, 2)
# (1,1): d=c=8 -> cond4 falsa -> out[15]=p=8
assert out[15] == 8

# Limites de byte: 0 e 255
px = bytes([0, 255, 128, 64])
out, w2, h2 = dobra(px, 2, 2)
assert len(out) == 16
assert all(0 <= b <= 255 for b in out)

# 3x3: interior tem vizinhos reais (nao borda)
px = bytes(range(9))
out, w2, h2 = dobra(px, 3, 3)
assert w2 == 6 and h2 == 6
assert len(out) == 36

print("CERTO")
