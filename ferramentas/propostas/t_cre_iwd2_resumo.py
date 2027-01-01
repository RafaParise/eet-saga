from funcao import resumo

# Caso comum
c1 = {"nome": 0, "ca": 10, "ca_esm": 0, "ca_mis": 0, "ca_per": 0, "ca_cor": 0, "v2": True, "bba": 1, "fort": 2, "refl": 3, "vont": 4, "anim": 0x1, "nivel": 1, "vida": 10, "xp": 100, "ataques": 6, "for": 10, "des": 10, "con": 10, "int": 10, "sab": 10, "r_fogo": 50, "lugares": {"a": 1}, "scripts": ["s1"], "efeitos": "ef123456789", "geral": 1, "raca": 2, "classe": 3, "sexo": 4, "tend": 5}
assert resumo("n1", c1, ["n0"]) == "n1 'n0' anim 0x1 nv 1 vida 10 xp 100 ca 10/0/0/0/0 bba 1 salva 2/3/4 atq 0.5 F10 D10 C10 I10 S10 | fogo50 | 1/2/3/4/0x5 | a:1 | ['s1'] | ef1234567"

# Limites de nomes: nome < 0, nome == len, nome > len
c2 = c1.copy(); c2["nome"] = -1
assert resumo("n1", c2, ["n0"]) == "n1 '-1' anim 0x1 nv 1 vida 10 xp 100 ca 10/0/0/0/0 bba 1 salva 2/3/4 atq 0.5 F10 D10 C10 I10 S10 | fogo50 | 1/2/3/4/0x5 | a:1 | ['s1'] | ef1234567"
c3 = c1.copy(); c3["nome"] = 1
assert resumo("n1", c3, ["n0"]) == "n1 '1' anim 0x1 nv 1 vida 10 xp 100 ca 10/0/0/0/0 bba 1 salva 2/3/4 atq 0.5 F10 D10 C10 I10 S10 | fogo50 | 1/2/3/4/0x5 | a:1 | ['s1'] | ef1234567"

# Limites de forca (v2 False vs True)
c4 = c1.copy(); c4["v2"] = False; c4["tac0"] = 10; c4["s_morte"] = 1; c4["s_varinha"] = 2; c4["s_poli"] = 3; c4["s_sopro"] = 4; c4["s_magia"] = 5
assert resumo("n1", c4, ["n0"]) == "n1 'n0' anim 0x1 nv 1 vida 10 xp 100 ca 10/0/0/0/0 tac0 10 salva 1/2/3/4/5 atq 0.5 F10 D10 C10 I10 S10 | fogo50 | 1/2/3/4/0x5 | a:1 | ['s1'] | ef1234567"

# Limites de ataques no dict ATQ
c5 = c1.copy(); c5["ataques"] = 5
assert "atq 5 " in resumo("n1", c5, ["n0"])
c6 = c1.copy(); c6["ataques"] = 10
assert "atq 4.5 " in resumo("n1", c6, ["n0"])
c7 = c1.copy(); c7["ataques"] = 11
assert "atq 11 " in resumo("n1", c7, ["n0"])

# Limites de r_ e valor
c8 = c1.copy(); c8["r_fogo"] = 0; c8["r_gelo"] = 20; c8["x_outro"] = 10
assert "| gelo20 |" in resumo("n1", c8, ["n0"])

# Limites de scripts: filtro x e x != 'none'
c9 = c1.copy(); c9["scripts"] = ["none", "", "s1", "s2"]
assert "| ['s1', 's2'] |" in resumo("n1", c9, ["n0"])

# Limites de efeitos (fatia [:9])
c10 = c1.copy(); c10["efeitos"] = "12345678"
assert resumo("n1", c10, ["n0"]).endswith("| 12345678")
c11 = c1.copy(); c11["efeitos"] = "1234567890"
assert resumo("n1", c11, ["n0"]).endswith("| 123456789")

print("CERTO")
