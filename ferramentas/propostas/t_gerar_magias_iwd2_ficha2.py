from funcao import ficha2, mod3

strmod = {
    "1": {"TO_HIT": -5, "DAMAGE": -4}, "2": {"TO_HIT": -4, "DAMAGE": -3}, "3": {"TO_HIT": -4, "DAMAGE": -3},
    "4": {"TO_HIT": -3, "DAMAGE": -2}, "5": {"TO_HIT": -3, "DAMAGE": -2}, "6": {"TO_HIT": -2, "DAMAGE": -1},
    "7": {"TO_HIT": -2, "DAMAGE": -1}, "8": {"TO_HIT": -1, "DAMAGE": 0}, "9": {"TO_HIT": -1, "DAMAGE": 0},
    "10": {"TO_HIT": 0, "DAMAGE": 0}, "11": {"TO_HIT": 0, "DAMAGE": 0}, "12": {"TO_HIT": 0, "DAMAGE": 0},
    "13": {"TO_HIT": 0, "DAMAGE": 0}, "14": {"TO_HIT": 0, "DAMAGE": 0}, "15": {"TO_HIT": 0, "DAMAGE": 0},
    "16": {"TO_HIT": 1, "DAMAGE": 1}, "17": {"TO_HIT": 1, "DAMAGE": 1}, "18": {"TO_HIT": 1, "DAMAGE": 1},
    "19": {"TO_HIT": 2, "DAMAGE": 2}, "20": {"TO_HIT": 2, "DAMAGE": 2}, "21": {"TO_HIT": 2, "DAMAGE": 2},
    "22": {"TO_HIT": 3, "DAMAGE": 3}, "23": {"TO_HIT": 3, "DAMAGE": 3}, "24": {"TO_HIT": 3, "DAMAGE": 3},
    "25": {"TO_HIT": 4, "DAMAGE": 4},
}
dexmod = {str(i): {"AC": i - 10} for i in range(1, 26)}
savewar = {k: {str(i): 20 - i for i in range(1, 51)} for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")}

o_base = {"for": 10, "des": 10, "nivel": 5, "classe": 1, "bba": None, "ca": 0, "ataques": 1,
          "r_fogo": 0, "r_frio": 0, "r_elet": 0, "r_acid": 0, "r_corte": 0, "r_esmaga": 0, "r_perfura": 0, "r_missil": 0,
          "r_magia": 0}

r = ficha2(o_base, strmod, dexmod, savewar)
assert r["ca"] == 20
assert r["tac0"] == 15
assert r["dano"] == 0
assert r["ataques"] == 1
assert r["nivel"] == 5
assert r["salva"] == [15, 15, 15, 15, 15]
assert all(v == 0 for v in r["r"].values())
assert r["r_magia"] == 0

o = {**o_base, "for": 18, "des": 18, "nivel": 10, "classe": 5, "ca": 2, "ataques": 2}
r = ficha2(o, strmod, dexmod, savewar)
assert r["ca"] == 20 - (2 + mod3(18)) - int(dexmod["18"]["AC"])
assert r["tac0"] == 20 - (int(10 * 1) + mod3(18)) + int(strmod["18"]["TO_HIT"])
assert r["dano"] == mod3(18) - int(strmod["18"]["DAMAGE"])
assert r["ataques"] == max(2, 1 + (int(10 * 1) - 1) // 5, 1)
assert r["nivel"] == 10
assert r["salva"] == [10, 10, 10, 10, 10]

o = {**o_base, "for": 25, "des": 25, "nivel": 50}
r = ficha2(o, strmod, dexmod, savewar)
assert r["nivel"] == 50
assert r["salva"] == [int(savewar[k]["50"]) for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")]

o = {**o_base, "for": 26, "des": 26, "nivel": 51}
r = ficha2(o, strmod, dexmod, savewar)
assert r["nivel"] == 51
assert r["salva"] == [int(savewar[k]["50"]) for k in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")]

o = {**o_base, "nivel": 0}
r = ficha2(o, strmod, dexmod, savewar)
assert r["nivel"] == 1

o = {**o_base, "bba": 7}
r = ficha2(o, strmod, dexmod, savewar)
assert r["tac0"] == 20 - (7 + mod3(10)) + int(strmod["10"]["TO_HIT"])
assert r["ataques"] == max(1, 1 + (7 - 1) // 5, 1)

for k, val in [("r_fogo", 20), ("r_frio", -20), ("r_elet", 21), ("r_acid", -21)]:
    o = {**o_base, k: val}
    r = ficha2(o, strmod, dexmod, savewar)
    expected = max(-100, min(100, 5 * val))
    assert r["r"][k.replace("r_", "")] == expected

o = {**o_base, "r_magia": 25, "nivel": 5}
r = ficha2(o, strmod, dexmod, savewar)
assert r["r_magia"] == max(0, min(100, 5 * (25 - 5 - 1)))

o = {**o_base, "r_magia": 0}
r = ficha2(o, strmod, dexmod, savewar)
assert r["r_magia"] == 0

o = {**o_base, "r_magia": 5, "nivel": 10}
r = ficha2(o, strmod, dexmod, savewar)
assert r["r_magia"] == 0

o = {**o_base, "ataques": 0}
r = ficha2(o, strmod, dexmod, savewar)
assert r["ataques"] == 1

print("CERTO")
