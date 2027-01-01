from funcao import arcos_de

def pilha_mock(flecha):
    return {"flecha_comum": 20, "flecha_boa": 15, "flecha_melhor": 10}.get(flecha, 5)

# 1) lista vazia
assert arcos_de([], 5, {"arco1"}, 3, pilha_mock) == []

# 2) linhas que não passam no filtro (nível errado)
assert arcos_de([{"nivel": 4, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 3) pontos != 5
assert arcos_de([{"nivel": 5, "pontos": 4, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 4) tipo errado
assert arcos_de([{"nivel": 5, "pontos": 5, "tipo": "arco curto", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 5) marca com * (lancador com efeito próprio)
assert arcos_de([{"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "*", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 6) marca com +
assert arcos_de([{"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "+", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 7) arma não está em alcanca
assert arcos_de([{"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco2", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"}], 5, {"arco1"}, 3, pilha_mock) == []

# 8) caso comum: uma pessoa, dura=True, uma arma
# a = max de TODAS as entradas (z) por rodada -> a segunda (rodada 12, flecha_boa)
# b = max das duráveis com mesma arma que a -> também a segunda
linhas_comuns = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 12, "chance": 60, "municao": "flecha_boa"},
]
res = arcos_de(linhas_comuns, 5, {"arco1"}, 3, pilha_mock)
assert len(res) == 1
assert res[0]["nome"] == "A"
assert res[0]["arq"] == "arco1"
assert res[0]["enc"] == 0
assert res[0]["duas"] is True
assert res[0]["rodada"] == 12
assert res[0]["chance"] == 60
# a["municao"] = "flecha_boa", b["municao"] = "flecha_boa"
assert res[0]["aljava"] == (("flecha_boa", 15), ("flecha_boa", 15), ("flecha_boa", 15))

# 9) duas pessoas, ordenação por rodada decrescente e limite quantos
linhas_duas = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 12, "chance": 60, "municao": "flecha_boa"},
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "B", "dura": True, "rodada": 15, "chance": 70, "municao": "flecha_melhor"},
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "B", "dura": True, "rodada": 18, "chance": 80, "municao": "flecha_melhor"},
]
res = arcos_de(linhas_duas, 5, {"arco1"}, 1, pilha_mock)  # quantos=1 -> só o melhor
assert len(res) == 1
assert res[0]["nome"] == "B"
assert res[0]["rodada"] == 18

# 10) dura=False -> não entra no if dura:, não sai no out
linhas_sem_dura = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": False, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
]
assert arcos_de(linhas_sem_dura, 5, {"arco1"}, 3, pilha_mock) == []

# 11) default no max: a tem arma Y (maior rodada), mas duráveis com arma Y existem -> b pega o de arma Y
# Para testar o default, preciso que a tenha arma X (maior rodada geral) mas NENHUM durável tenha arma X
linhas_default = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arcoX", "nome": "A", "dura": False, "rodada": 20, "chance": 50, "municao": "flecha_comum"},  # a = este (maior rodada), mas dura=False
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arcoY", "nome": "A", "dura": True, "rodada": 12, "chance": 60, "municao": "flecha_boa"},  # durável, arma Y
]
res = arcos_de(linhas_default, 5, {"arcoX", "arcoY"}, 3, pilha_mock)
assert len(res) == 1
# a = arcoX (rodada 20, não durável), b = max durável com arma arcoX -> nenhum -> default=b (arcoY rodada 12)
assert res[0]["arq"] == "arcoX"
assert res[0]["rodada"] == 12
assert res[0]["chance"] == 60
assert res[0]["aljava"] == (("flecha_comum", 20), ("flecha_boa", 15), ("flecha_boa", 15))

# 12) limite quantos=0 -> retorna lista vazia
assert arcos_de(linhas_comuns, 5, {"arco1"}, 0, pilha_mock) == []

# 13) alcanca vazio -> nada passa no filtro
assert arcos_de(linhas_comuns, 5, set(), 3, pilha_mock) == []

# 14) momento limite: momento exato passa, momento+1 não passa
linhas_momento = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
]
assert len(arcos_de(linhas_momento, 5, {"arco1"}, 3, pilha_mock)) == 1
assert arcos_de(linhas_momento, 6, {"arco1"}, 3, pilha_mock) == []

# 15) pontos limite: 5 passa, 4 e 6 não passam
linhas_pontos5 = [
    {"nivel": 5, "pontos": 5, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
]
linhas_pontos4 = [
    {"nivel": 5, "pontos": 4, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
]
linhas_pontos6 = [
    {"nivel": 5, "pontos": 6, "tipo": "arco longo", "marca": "", "arma": "arco1", "nome": "A", "dura": True, "rodada": 10, "chance": 50, "municao": "flecha_comum"},
]
assert len(arcos_de(linhas_pontos5, 5, {"arco1"}, 3, pilha_mock)) == 1
assert arcos_de(linhas_pontos4, 5, {"arco1"}, 3, pilha_mock) == []
assert arcos_de(linhas_pontos6, 5, {"arco1"}, 3, pilha_mock) == []

print("CERTO")
