from funcao import fases

# Caso comum: listas com varios elementos
cria = ["c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12", "c13"]
da = ["d1", "d2", "d3", "d4", "d5", "d6", "d7", "d8", "d9", "d10", "d11", "d12", "d13", "d14"]
bate = ["b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8", "b9", "b10", "b11", "b12", "b13", "b14", "b15"]
res = fases(cria, da, bate)
assert res[0] == (800, "uvLog('comeca')")
assert res[1] == (250, "c1 c2 c3 c4 c5 c6 c7 c8 c9 c10 c11 c12")
assert res[2] == (250, "c13")
assert res[3] == (2500, "uvLog('criados')")
assert res[4] == (300, "d1 d2 d3 d4 d5 d6 d7 d8 d9 d10 d11 d12")
assert res[5] == (300, "d13 d14")
assert res[6] == (1500, "uvLog('dados')")
assert res[7] == (250, "b1 b2 b3 b4 b5 b6 b7 b8 b9 b10 b11 b12")
assert res[8] == (250, "b13 b14 b15")

# Listas vazias
res = fases([], [], [])
assert res[0] == (800, "uvLog('comeca')")
assert res[1] == (2500, "uvLog('criados')")
assert res[2] == (1500, "uvLog('dados')")
# 3 repeticoes de (4000, uvCaixa) + junto(bate, 250) -> so uvCaixa pois bate vazio
# + 2 uvCaixa finais + fim
assert res[-1] == (500, "uvLog('fim')")

# Limite: exatamente 12 elementos (um chunk)
cria12 = [f"c{i}" for i in range(1, 13)]
res = fases(cria12, [], [])
assert res[1] == (250, " ".join(cria12))
assert res[2] == (2500, "uvLog('criados')")

# Limite: 13 elementos (dois chunks)
cria13 = [f"c{i}" for i in range(1, 14)]
res = fases(cria13, [], [])
assert res[1] == (250, " ".join(cria12))
assert res[2] == (250, "c13")
assert res[3] == (2500, "uvLog('criados')")

# Limite: 11 elementos (um a menos que 12)
cria11 = [f"c{i}" for i in range(1, 12)]
res = fases(cria11, [], [])
assert res[1] == (250, " ".join(cria11))
assert res[2] == (2500, "uvLog('criados')")

# da com 12 e 13 elementos
da12 = [f"d{i}" for i in range(1, 13)]
res = fases([], da12, [])
idx = res.index((2500, "uvLog('criados')"))
assert res[idx + 1] == (300, " ".join(da12))
assert res[idx + 2] == (1500, "uvLog('dados')")

da13 = [f"d{i}" for i in range(1, 14)]
res = fases([], da13, [])
idx = res.index((2500, "uvLog('criados')"))
assert res[idx + 1] == (300, " ".join(da12))
assert res[idx + 2] == (300, "d13")
assert res[idx + 3] == (1500, "uvLog('dados')")

# bate com 12 e 13 elementos (aparece em duas partes: inicial e no loop)
bate12 = [f"b{i}" for i in range(1, 13)]
res = fases([], [], bate12)
idx = res.index((1500, "uvLog('dados')"))
assert res[idx + 1] == (250, " ".join(bate12))
# Verifica as 3 repeticoes do loop
caixas = [i for i, v in enumerate(res) if v[1] == "uvCaixa()"]
assert len(caixas) == 5  # 3 no loop + 2 finais

bate13 = [f"b{i}" for i in range(1, 14)]
res = fases([], [], bate13)
idx = res.index((1500, "uvLog('dados')"))
assert res[idx + 1] == (250, " ".join(bate12))
assert res[idx + 2] == (250, "b13")
# Cada repeticao do loop tem uvCaixa + chunks de bate
# 3 loops * (1 uvCaixa + 2 chunks) + 2 uvCaixa finais = 5 uvCaixa + 6 chunks de bate no loop
caixas = [i for i, v in enumerate(res) if v[1] == "uvCaixa()"]
assert len(caixas) == 5

# Testa que a ordem dos parametros importa
res1 = fases(["a"], ["b"], ["c"])
res2 = fases(["b"], ["a"], ["c"])
assert res1 != res2

print("CERTO")
