from funcao import regua

# Caso comum: várias classes com >= 20 itens
originais = {
    "a": {f"i{i}": {"classe": "A", "distância": i} for i in range(25)},
    "b": {f"i{i}": {"classe": "B", "distância": i * 2} for i in range(30)},
}
resultado = regua(originais)
assert resultado["A"] == 23  # 95% de 25 = 23.75 -> ceil = 24 -> índice 23
assert resultado["B"] == 56  # 95% de 30 = 28.5 -> ceil = 29 -> índice 28 -> 28*2=56

# Classe com exatamente 20 itens (limite inferior)
originais_20 = {"x": {f"i{i}": {"classe": "C", "distância": i * 10} for i in range(20)}}
assert regua(originais_20)["C"] == 180  # 95% de 20 = 19 -> ceil = 19 -> índice 18 -> 18*10=180

# Classe com 19 itens (abaixo do limite) -> não aparece no resultado
originais_19 = {"x": {f"i{i}": {"classe": "D", "distância": i} for i in range(19)}}
assert regua(originais_19) == {}

# originais vazio -> resultado vazio
assert regua({}) == {}

# valor(f) retorna None -> item ignorado
originais_none = {
    "a": {
        "i0": {"classe": "E", "distância": 100},
        "i1": {"classe": "E", "distância": None},
    }
}
# Só 1 item válido (< 20) -> vazio
assert regua(originais_none) == {}

# valor personalizado
originais_custom = {
    "a": {f"i{i}": {"classe": "F", "outro": i * 5} for i in range(25)},
}
resultado_custom = regua(originais_custom, valor=lambda f: f["outro"])
# 95% de 25 = 23.75 -> ceil = 24 -> índice 23 -> 23*5=115
assert resultado_custom["F"] == 115

# Teste de limite: 21 itens -> índice 19 (ceil(19.95)=20-1=19)
originais_21 = {"x": {f"i{i}": {"classe": "G", "distância": i} for i in range(21)}}
assert regua(originais_21)["G"] == 19

# Teste de limite: 22 itens -> índice 20 (ceil(20.9)=21-1=20)
originais_22 = {"x": {f"i{i}": {"classe": "H", "distância": i} for i in range(22)}}
assert regua(originais_22)["H"] == 20

# Teste de limite: 100 itens -> índice 94 (ceil(95)=95-1=94)
originais_100 = {"x": {f"i{i}": {"classe": "I", "distância": i} for i in range(100)}}
assert regua(originais_100)["I"] == 94

# Múltiplas classes, algumas com < 20, outras com >= 20
originais_misto = {
    "a": {f"i{i}": {"classe": "J", "distância": i} for i in range(15)},  # < 20
    "b": {f"i{i}": {"classe": "K", "distância": i} for i in range(25)},  # >= 20
}
resultado_misto = regua(originais_misto)
assert "J" not in resultado_misto
assert resultado_misto["K"] == 23

# valor(f) levanta KeyError (chave inexistente) -> propaga
try:
    regua({"a": {"i0": {"classe": "L"}}})  # sem "distância"
    assert False, "Deveria ter levantado KeyError"
except KeyError:
    pass

print("CERTO")
