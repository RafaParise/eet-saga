from funcao import tintas_do_objeto

# caso comum: arma (else -> 16-31)
assert tintas_do_objeto({"tipo": "espada", "tinta propria": {"16": "vermelho", "20": "azul", "31": "verde", "32": "fora"}}) == ["vermelho", "azul", "verde"]

# limite inferior arma: 15 (fora), 16 (dentro), 17 (dentro)
assert tintas_do_objeto({"tipo": "espada", "tinta propria": {"15": "fora", "16": "dentro", "17": "dentro"}}) == ["dentro", "dentro"]

# limite superior arma: 31 (dentro), 32 (fora)
assert tintas_do_objeto({"tipo": "espada", "tinta propria": {"31": "dentro", "32": "fora"}}) == ["dentro"]

# armadura (tipo em ARMADURA -> 0-6)
assert tintas_do_objeto({"tipo": "armadura", "tinta propria": {"0": "zero", "6": "seis", "7": "fora"}}) == ["zero", "seis"]

# capa (tipo em ARMADURA -> 0-6)
assert tintas_do_objeto({"tipo": "capa", "tinta propria": {"0": "zero", "6": "seis"}}) == ["zero", "seis"]

# "armadura" no tipo (ex.: "armadura de placas" -> 0-6)
assert tintas_do_objeto({"tipo": "armadura de placas", "tinta propria": {"0": "zero", "6": "seis", "7": "fora"}}) == ["zero", "seis"]

# limite inferior armadura: -1 (fora), 0 (dentro), 1 (dentro)
assert tintas_do_objeto({"tipo": "armadura", "tinta propria": {"-1": "fora", "0": "dentro", "1": "dentro"}}) == ["dentro", "dentro"]

# limite superior armadura: 6 (dentro), 7 (fora)
assert tintas_do_objeto({"tipo": "armadura", "tinta propria": {"6": "dentro", "7": "fora"}}) == ["dentro"]

# escudo ("escudo" no tipo -> 32-47)
assert tintas_do_objeto({"tipo": "escudo grande", "tinta propria": {"32": "inicio", "47": "fim", "48": "fora"}}) == ["inicio", "fim"]

# broquel (tipo == "broquel" -> 32-47)
assert tintas_do_objeto({"tipo": "broquel", "tinta propria": {"32": "inicio", "47": "fim"}}) == ["inicio", "fim"]

# limite inferior escudo: 31 (fora), 32 (dentro), 33 (dentro)
assert tintas_do_objeto({"tipo": "escudo", "tinta propria": {"31": "fora", "32": "dentro", "33": "dentro"}}) == ["dentro", "dentro"]

# limite superior escudo: 47 (dentro), 48 (fora)
assert tintas_do_objeto({"tipo": "escudo", "tinta propria": {"47": "dentro", "48": "fora"}}) == ["dentro"]

# elmo (tipo == "elmo" -> 48-63)
assert tintas_do_objeto({"tipo": "elmo", "tinta propria": {"48": "inicio", "63": "fim", "64": "fora"}}) == ["inicio", "fim"]

# limite inferior elmo: 47 (fora), 48 (dentro), 49 (dentro)
assert tintas_do_objeto({"tipo": "elmo", "tinta propria": {"47": "fora", "48": "dentro", "49": "dentro"}}) == ["dentro", "dentro"]

# limite superior elmo: 63 (dentro), 64 (fora)
assert tintas_do_objeto({"tipo": "elmo", "tinta propria": {"63": "dentro", "64": "fora"}}) == ["dentro"]

# tinta propria vazia -> lista vazia
assert tintas_do_objeto({"tipo": "espada", "tinta propria": {}}) == []

# chaves nao numericas na tinta propria -> ValueError
try:
    tintas_do_objeto({"tipo": "espada", "tinta propria": {"abc": "cor"}})
    assert False, "deveria ter levantado ValueError"
except ValueError:
    pass

print("CERTO")
