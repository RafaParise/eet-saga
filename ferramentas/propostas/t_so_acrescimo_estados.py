from funcao import estados

# Caso 1: header invalido (nao comeca com "DLG ")
assert estados(b"XXXX" + b"\x00" * 20) == []

# Caso 2: header valido, n=0 (lista vazia de estados)
d = b"DLG " + b"\x00" * 4
d += (0).to_bytes(4, "little")   # n=0
d += (24).to_bytes(4, "little")  # o=24
d += (0).to_bytes(4, "little")   # nt=0
d += (24).to_bytes(4, "little")  # ot=24
assert estados(d) == []

# Caso 3: n=1, q=0 (estado sem respostas)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")   # n=1
d += (24).to_bytes(4, "little")  # o=24
d += (0).to_bytes(4, "little")   # nt=0
d += (24).to_bytes(4, "little")  # ot=24
# estado: fala=5, t0=0, q=0
d += (5).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")
d += (0).to_bytes(4, "little")
d += b"\x00" * 4
assert estados(d) == [(5, [])]

# Caso 4: n=1, q=1, nt=1, flag bit 0 set (resposta valida)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")   # n=1
d += (24).to_bytes(4, "little")  # o=24
d += (1).to_bytes(4, "little")   # nt=1
d += (40).to_bytes(4, "little")  # ot=40
# estado: fala=10, t0=0, q=1
d += (10).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
# resposta: flags=1 (bit 0 set), text_num=100
d += (1).to_bytes(4, "little")
d += (100).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(10, [100])]

# Caso 5: n=1, q=1, nt=1, flag bit 0 NAO set (resposta invalida -> -1)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (24).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += (40).to_bytes(4, "little")
d += (10).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
# resposta: flags=0 (bit 0 nao set), text_num=100 (ignorado)
d += (0).to_bytes(4, "little")
d += (100).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(10, [-1])]

# Caso 6: limite exato t0+q == nt (min nao corta)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (24).to_bytes(4, "little")
d += (2).to_bytes(4, "little")   # nt=2
d += (40).to_bytes(4, "little")
d += (10).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")   # t0=0
d += (2).to_bytes(4, "little")   # q=2, t0+q=2 == nt
d += b"\x00" * 4
# resposta 0: flags=1, text=100
d += (1).to_bytes(4, "little")
d += (100).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
# resposta 1: flags=1, text=200
d += (1).to_bytes(4, "little")
d += (200).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(10, [100, 200])]

# Caso 7: t0+q > nt (min corta para nt)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (24).to_bytes(4, "little")
d += (2).to_bytes(4, "little")   # nt=2
d += (40).to_bytes(4, "little")
d += (10).to_bytes(4, "little", signed=True)
d += (1).to_bytes(4, "little")   # t0=1
d += (2).to_bytes(4, "little")   # q=2, t0+q=3 > nt=2 -> min=2
d += b"\x00" * 4
# resposta 0 (nao usada, t0=1)
d += (1).to_bytes(4, "little")
d += (100).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
# resposta 1: flags=1, text=200
d += (1).to_bytes(4, "little")
d += (200).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
# resposta 2: nao deve ser lida (min corta)
d += (1).to_bytes(4, "little")
d += (300).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(10, [200])]

# Caso 8: multiplos estados (n=2)
d = b"DLG " + b"\x00" * 4
d += (2).to_bytes(4, "little")   # n=2
d += (24).to_bytes(4, "little")  # o=24
d += (2).to_bytes(4, "little")   # nt=2
d += (56).to_bytes(4, "little")  # ot=56 (24 + 2*16 = 56)
# estado 0: fala=1, t0=0, q=1
d += (1).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
# estado 1: fala=2, t0=1, q=1
d += (2).to_bytes(4, "little", signed=True)
d += (1).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
# resposta 0: flags=1, text=10
d += (1).to_bytes(4, "little")
d += (10).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
# resposta 1: flags=1, text=20
d += (1).to_bytes(4, "little")
d += (20).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(1, [10]), (2, [20])]

# Caso 9: fala negativo (int32 signed)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (24).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += (40).to_bytes(4, "little")
d += (-5).to_bytes(4, "little", signed=True)  # fala negativo
d += (0).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (100).to_bytes(4, "little", signed=True)
d += b"\x00" * 24
assert estados(d) == [(-5, [100])]

# Caso 10: text_num negativo (int32 signed)
d = b"DLG " + b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (24).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += (40).to_bytes(4, "little")
d += (10).to_bytes(4, "little", signed=True)
d += (0).to_bytes(4, "little")
d += (1).to_bytes(4, "little")
d += b"\x00" * 4
d += (1).to_bytes(4, "little")
d += (-99).to_bytes(4, "little", signed=True)  # text_num negativo
d += b"\x00" * 24
assert estados(d) == [(10, [-99])]

print("CERTO")
