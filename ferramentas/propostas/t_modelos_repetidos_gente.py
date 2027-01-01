from funcao import gente

# Caso comum character_old
kv = {"armor_max_code": "3", "resref": "ABC"}
r = gente("character_old", kv)
assert r == {
    "andar 1": ["ABC1G1"], "golpe 1": ["ABC1A1"], "conjurar 1": ["ABC1CA"], "arco 1": ["ABC1SA"],
    "andar 2": ["ABC2G1"], "golpe 2": ["ABC2A1"], "conjurar 2": ["ABC2CA"], "arco 2": ["ABC2SA"],
    "andar 3": ["ABC3G1"], "golpe 3": ["ABC3A1"], "conjurar 3": ["ABC3CA"], "arco 3": ["ABC3SA"],
}

# Limite inferior armor_max_code = 1
kv = {"armor_max_code": "1", "resref": "X"}
r = gente("character_old", kv)
assert r == {"andar 1": ["X1G1"], "golpe 1": ["X1A1"], "conjurar 1": ["X1CA"], "arco 1": ["X1SA"]}

# armor_max_code ausente ou 0 -> default 1
kv = {"resref": "Y"}
r = gente("character_old", kv)
assert r == {"andar 1": ["Y1G1"], "golpe 1": ["Y1A1"], "conjurar 1": ["Y1CA"], "arco 1": ["Y1SA"]}

# resref vazio
kv = {"armor_max_code": "2", "resref": ""}
r = gente("character_old", kv)
assert r == {
    "andar 1": ["1G1"], "golpe 1": ["1A1"], "conjurar 1": ["1CA"], "arco 1": ["1SA"],
    "andar 2": ["2G1"], "golpe 2": ["2A1"], "conjurar 2": ["2CA"], "arco 2": ["2SA"],
}

# Caso comum não character_old, split_bams=0
kv = {"armor_max_code": "2", "resref": "CHM", "resref_armor_base": "B", "resref_armor_specific": "C", "split_bams": "0"}
r = gente("outro", kv)
# raiz = "CHM", raiz[:-1] = "CH", dono(i, s) -> ["CH" + x + i + s for x in ("C", "B") if x]
assert r == {
    "andar 1": ["CHC1G1", "CHB1G1"], "golpe 1": ["CHC1A1", "CHB1A1"], "conjurar 1": ["CHC1CA", "CHB1CA"], "arco 1": ["CHC1SA", "CHB1SA"],
    "andar 2": ["CHC2G1", "CHB2G1"], "golpe 2": ["CHC2A1", "CHB2A1"], "conjurar 2": ["CHC2CA", "CHB2CA"], "arco 2": ["CHC2SA", "CHB2SA"],
}

# split_bams=1 -> pe = "G11"
kv = {"armor_max_code": "1", "resref": "CHM", "resref_armor_base": "B", "resref_armor_specific": "C", "split_bams": "1"}
r = gente("outro", kv)
assert r == {
    "andar 1": ["CHC1G11", "CHB1G11"], "golpe 1": ["CHC1A1", "CHB1A1"], "conjurar 1": ["CHC1CA", "CHB1CA"], "arco 1": ["CHC1SA", "CHB1SA"],
}

# Apenas base (sem specific)
kv = {"armor_max_code": "1", "resref": "CHM", "resref_armor_base": "B", "resref_armor_specific": "", "split_bams": "0"}
r = gente("outro", kv)
assert r == {
    "andar 1": ["CHB1G1"], "golpe 1": ["CHB1A1"], "conjurar 1": ["CHB1CA"], "arco 1": ["CHB1SA"],
}

# Apenas specific (sem base)
kv = {"armor_max_code": "1", "resref": "CHM", "resref_armor_base": "", "resref_armor_specific": "C", "split_bams": "0"}
r = gente("outro", kv)
assert r == {
    "andar 1": ["CHC1G1"], "golpe 1": ["CHC1A1"], "conjurar 1": ["CHC1CA"], "arco 1": ["CHC1SA"],
}

# Ambos vazios -> lista vazia
kv = {"armor_max_code": "1", "resref": "CHM", "resref_armor_base": "", "resref_armor_specific": "", "split_bams": "0"}
r = gente("outro", kv)
assert r == {
    "andar 1": [], "golpe 1": [], "conjurar 1": [], "arco 1": [],
}

# Limite: armor_max_code = 4 (niveis 1..4)
kv = {"armor_max_code": "4", "resref": "Z"}
r = gente("character_old", kv)
assert len(r) == 16  # 4 niveis * 4 movimentos
assert "andar 4" in r and "golpe 4" in r and "conjurar 4" in r and "arco 4" in r

print("CERTO")
