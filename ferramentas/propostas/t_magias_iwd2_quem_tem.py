from funcao import quem_tem

# Caso comum: tipo == 1 (arcana)
m1 = {"a": (1, 0, "x", 0)}
assert quem_tem(m1, ["a"]) == {"arcana"}

# Caso comum: tipo != 1, sem bits proibidos (clérigo e druida)
m2 = {"b": (2, 0, "y", 0)}
assert quem_tem(m2, ["b"]) == {"clérigo", "druida"}

# Caso comum: tipo != 1, bit 30 setado (proibido clérigo), bit 31 não
m3 = {"c": (2, 0, "z", 1 << 30)}
assert quem_tem(m3, ["c"]) == {"druida"}

# Caso comum: tipo != 1, bit 31 setado (proibido druida), bit 30 não
m4 = {"d": (2, 0, "w", 1 << 31)}
assert quem_tem(m4, ["d"]) == {"clérigo"}

# Caso comum: tipo != 1, ambos bits setados (proibido ambos)
m5 = {"e": (2, 0, "v", (1 << 30) | (1 << 31))}
assert quem_tem(m5, ["e"]) == set()

# Lista vazia
m6 = {}
assert quem_tem(m6, []) == set()

# Limite bit 30: valor exato (1<<30), um a menos (bit 30=0), um a mais (bit 30=1)
assert quem_tem({"exato30": (2, 0, "x", 1 << 30)}, ["exato30"]) == {"druida"}
assert quem_tem({"menos30": (2, 0, "x", (1 << 30) - 1)}, ["menos30"]) == {"clérigo", "druida"}
assert quem_tem({"mais30": (2, 0, "x", (1 << 30) + 1)}, ["mais30"]) == {"druida"}

# Limite bit 31: valor exato (1<<31), um a menos (bit 31=0, bit 30=0), um a mais (bit 31=1)
# (1<<31)-1 tem bit 30=1, então use (1<<30)-1 que tem bit 30=0 e bit 31=0
assert quem_tem({"exato31": (2, 0, "x", 1 << 31)}, ["exato31"]) == {"clérigo"}
assert quem_tem({"menos31": (2, 0, "x", (1 << 30) - 1)}, ["menos31"]) == {"clérigo", "druida"}
assert quem_tem({"mais31": (2, 0, "x", (1 << 31) + 1)}, ["mais31"]) == {"clérigo"}

# Múltiplos arquivos: união dos grupos
m_multi = {
    "f1": (1, 0, "x", 0),
    "f2": (2, 0, "y", 1 << 30),
    "f3": (2, 0, "z", 1 << 31),
}
assert quem_tem(m_multi, ["f1", "f2", "f3"]) == {"arcana", "clérigo", "druida"}

print("CERTO")
