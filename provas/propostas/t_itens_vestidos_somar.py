from funcao import somar

# Caso comum: nenhum item
vazio = somar()
assert vazio["ca"] == 0
assert vazio["ca_tipo"] == {"esm": 0, "dist": 0, "perf": 0, "corte": 0}
assert vazio["ca_base"] == 10
assert vazio["fis"] == {"esm": 0, "dist": 0, "perf": 0, "corte": 0}
assert vazio["ele"] == {"acido": 0, "frio": 0, "raio": 0, "fogo": 0, "magia": 0}
assert vazio["salva"] == [0, 0, 0, 0, 0]
assert vazio["rm"] == 0
assert vazio["vida"] == 0
assert vazio["forca"] is None
assert vazio["forca_mais"] == 0
assert vazio["des"] is None
assert vazio["des_mais"] == 0
assert vazio["acerto"] == 0
assert vazio["dano"] == 0
assert vazio["ataques"] == 0
assert vazio["dobra"] is False
assert vazio["imune"] == set()
assert vazio["especial"] == set()

# Um item simples
item1 = {"ca": 2, "ca_tipo": {"esm": 1, "dist": 0, "perf": 0, "corte": 0}, "ca_base": 8, "fis": {"esm": 1, "dist": 0, "perf": 0, "corte": 0}, "ele": {"acido": 0, "frio": 1, "raio": 0, "fogo": 0, "magia": 0}, "salva": [1, 0, 0, 0, 0], "rm": 5, "vida": 10, "forca": 16, "forca_mais": 1, "des": 14, "des_mais": 2, "acerto": 3, "dano": 4, "ataques": 1, "dobra": True, "imune": set(), "especial": set()}
r = somar(item1)
assert r["ca"] == 2
assert r["ca_base"] == 8
assert r["dobra"] is True
assert r["salva"] == [1, 0, 0, 0, 0]
assert r["ca_tipo"]["esm"] == 1
assert r["fis"]["esm"] == 1
assert r["ele"]["frio"] == 1
assert r["forca"] == 16
assert r["des"] == 14
assert r["forca_mais"] == 1
assert r["des_mais"] == 2
assert r["acerto"] == 3
assert r["dano"] == 4
assert r["ataques"] == 1
assert r["rm"] == 5
assert r["vida"] == 10

# Dois itens: soma numerica, min ca_base, OR dobra, soma salva, soma dicts, forca/des nao-None vence
item2 = {"ca": 3, "ca_tipo": {"esm": 0, "dist": 2, "perf": 0, "corte": 0}, "ca_base": 6, "fis": {"esm": 0, "dist": 2, "perf": 0, "corte": 0}, "ele": {"acido": 0, "frio": 0, "raio": 3, "fogo": 0, "magia": 0}, "salva": [0, 1, 0, 0, 0], "rm": 2, "vida": 5, "forca": None, "forca_mais": 2, "des": None, "des_mais": 1, "acerto": 1, "dano": 2, "ataques": 1, "dobra": False, "imune": set(), "especial": set()}
r = somar(item1, item2)
assert r["ca"] == 5
assert r["ca_base"] == 6
assert r["dobra"] is True
assert r["salva"] == [1, 1, 0, 0, 0]
assert r["ca_tipo"]["esm"] == 1 and r["ca_tipo"]["dist"] == 2
assert r["fis"]["esm"] == 1 and r["fis"]["dist"] == 2
assert r["ele"]["frio"] == 1 and r["ele"]["raio"] == 3
assert r["forca"] == 16
assert r["des"] == 14
assert r["forca_mais"] == 3
assert r["des_mais"] == 3
assert r["acerto"] == 4
assert r["dano"] == 6
assert r["ataques"] == 2
assert r["rm"] == 7
assert r["vida"] == 15

# Limite ca_base: min pega o menor; testa igual, menor, maior
base_item = {"ca": 0, "ca_tipo": {"esm": 0, "dist": 0, "perf": 0, "corte": 0}, "ca_base": 10, "fis": {"esm": 0, "dist": 0, "perf": 0, "corte": 0}, "ele": {"acido": 0, "frio": 0, "raio": 0, "fogo": 0, "magia": 0}, "salva": [0, 0, 0, 0, 0], "rm": 0, "vida": 0, "forca": None, "forca_mais": 0, "des": None, "des_mais": 0, "acerto": 0, "dano": 0, "ataques": 0, "dobra": False, "imune": set(), "especial": set()}
assert somar({**base_item, "ca_base": 10})["ca_base"] == 10
assert somar({**base_item, "ca_base": 9})["ca_base"] == 9
assert somar({**base_item, "ca_base": 11})["ca_base"] == 10
# Dois itens com ca_base igual
assert somar({**base_item, "ca_base": 8}, {**base_item, "ca_base": 8})["ca_base"] == 8

# forca/des: None mantem anterior, valor substitui; ordem importa
base = {**base_item, "forca": 10, "des": 10}
assert somar(base, {**base, "forca": 18})["forca"] == 18
assert somar(base, {**base, "forca": None})["forca"] == 10
assert somar(base, {**base, "forca": 18}, {**base, "forca": None})["forca"] == 18
assert somar(base, {**base, "forca": None}, {**base, "forca": 18})["forca"] == 18
assert somar(base, {**base, "des": 18})["des"] == 18
assert somar(base, {**base, "des": None})["des"] == 10

# dobra: OR logico - False|False=False, False|True=True, True|False=True, True|True=True
assert somar(base, base)["dobra"] is False
assert somar(base, {**base, "dobra": True})["dobra"] is True
assert somar({**base, "dobra": True}, base)["dobra"] is True
assert somar({**base, "dobra": True}, {**base, "dobra": True})["dobra"] is True

# Soma de dicts: cada chave soma independentemente
item_a = {**base_item, "ca_tipo": {"esm": 1, "dist": 2, "perf": 3, "corte": 4}, "fis": {"esm": 1, "dist": 2, "perf": 3, "corte": 4}, "ele": {"acido": 5, "frio": 4, "raio": 3, "fogo": 2, "magia": 1}}
item_b = {**base_item, "ca_tipo": {"esm": 10, "dist": 20, "perf": 30, "corte": 40}, "fis": {"esm": 10, "dist": 20, "perf": 30, "corte": 40}, "ele": {"acido": 50, "frio": 40, "raio": 30, "fogo": 20, "magia": 10}}
r = somar(item_a, item_b)
assert r["ca_tipo"]["esm"] == 11
assert r["ca_tipo"]["dist"] == 22
assert r["ca_tipo"]["perf"] == 33
assert r["ca_tipo"]["corte"] == 44
assert r["fis"]["esm"] == 11
assert r["fis"]["dist"] == 22
assert r["fis"]["perf"] == 33
assert r["fis"]["corte"] == 44
assert r["ele"]["acido"] == 55
assert r["ele"]["frio"] == 44
assert r["ele"]["raio"] == 33
assert r["ele"]["fogo"] == 22
assert r["ele"]["magia"] == 11

# salva: soma elemento a elemento, lista de 5
s1 = {**base_item, "salva": [1, 2, 3, 4, 5]}
s2 = {**base_item, "salva": [10, 20, 30, 40, 50]}
r = somar(s1, s2)
assert r["salva"] == [11, 22, 33, 44, 55]

# Campos numericos somam: ca, rm, vida, forca_mais, des_mais, acerto, dano, ataques
num = {**base_item, "ca": 1, "rm": 2, "vida": 3, "forca_mais": 4, "des_mais": 5, "acerto": 6, "dano": 7, "ataques": 8}
r = somar(num, num)
assert r["ca"] == 2
assert r["rm"] == 4
assert r["vida"] == 6
assert r["forca_mais"] == 8
assert r["des_mais"] == 10
assert r["acerto"] == 12
assert r["dano"] == 14
assert r["ataques"] == 16

print("CERTO")
