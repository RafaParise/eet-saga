from funcao import classificar

# Caso comum: votos com 1 valor, outros resolvidos por missao e vizinho
voto = {1: {10}, 2: {20}, 3: {30}, 4: {40, 50}, 5: {60, 70}}
de = {1: 'a', 2: 'a', 3: 'b', 4: 'a', 5: 'b'}
jogo, como, dois = classificar(voto, de)
assert jogo[1] == 10 and como[1] == 'lugar'
assert jogo[2] == 20 and como[2] == 'lugar'
assert jogo[3] == 30 and como[3] == 'lugar'
# de[4]='a', certos com 'a' sao 10 e 20 (empate) -> cai no vizinho; 4 mais perto de 3 -> 30
assert jogo[4] == 30 and como[4] == 'vizinho'
# de[5]='b', certos com 'b' so 30 -> missao
assert jogo[5] == 30 and como[5] == 'missao'
assert dois == [4, 5]

# Lista vazia em voto
voto = {}
de = {}
jogo, como, dois = classificar(voto, de)
assert jogo == {} and como == {} and dois == []

# Voto com chave sem valor (len 0) - cai no vizinho se houver chaves
voto = {1: {10}, 2: set()}
de = {1: 'a', 2: 'b'}
jogo, como, dois = classificar(voto, de)
assert jogo[1] == 10 and como[1] == 'lugar'
assert jogo[2] == 10 and como[2] == 'vizinho'
assert dois == []

# Voto com chave com 2+ valores - entra em dois
voto = {1: {10}, 2: {20, 30}}
de = {1: 'a', 2: 'a'}
jogo, como, dois = classificar(voto, de)
assert jogo[1] == 10 and como[1] == 'lugar'
assert jogo[2] == 10 and como[2] == 'missao'
assert dois == [2]

# Limite: vizinho com chaves adjacentes - valor exato (7 sem de correspondente em certos)
voto = {5: {100}, 7: set(), 10: {200}}
de = {5: 'x', 7: 'z', 10: 'y'}  # 'z' nao esta em certos
jogo, como, dois = classificar(voto, de)
# 7 tem len 0 -> nao entra em certos, vai para o loop de vizinho
# chaves = [5, 10], certos = {5:100, 10:200}, vizinho([5,10], {5:100,10:200}, 7) -> 5 (dist 2 vs 3)
assert jogo[7] == 100 and como[7] == 'vizinho'

# Limite: vizinho - um a menos que a chave
voto = {10: {100}, 9: set()}
de = {9: 'x', 10: 'y'}
jogo, como, dois = classificar(voto, de)
assert jogo[9] == 100 and como[9] == 'vizinho'

# Limite: vizinho - um a mais que a chave
voto = {10: {100}, 11: set()}
de = {10: 'x', 11: 'y'}
jogo, como, dois = classificar(voto, de)
assert jogo[11] == 100 and como[11] == 'vizinho'

# Sem chaves para vizinho (certos vazio) - jogo fica sem a chave
voto = {1: {10, 20}}
de = {1: 'a'}
jogo, como, dois = classificar(voto, de)
assert 1 not in jogo
assert 1 not in como
assert dois == [1]

# Missao com Counter vazio (de nao tem a chave) - cai no vizinho
voto = {1: {10}, 2: {20, 30}}
de = {1: 'a', 2: 'b'}
jogo, como, dois = classificar(voto, de)
assert jogo[2] == 10 and como[2] == 'vizinho'

# Dois jogos com mesmo de - missao pega o mais comum
voto = {1: {10}, 2: {10}, 3: {20, 30}, 4: {40, 50}}
de = {1: 'x', 2: 'x', 3: 'x', 4: 'x'}
jogo, como, dois = classificar(voto, de)
assert jogo[3] == 10 and como[3] == 'missao'
assert jogo[4] == 10 and como[4] == 'missao'
assert dois == [3, 4]

# Empate no Counter da missao (len(c) > 1) - cai no vizinho
voto = {1: {10}, 2: {20}, 3: {30, 40}}
de = {1: 'x', 2: 'y', 3: 'x'}
jogo, como, dois = classificar(voto, de)
# da_missao['x'] = Counter({10:1}) -> len 1 -> missao 10
assert jogo[3] == 10 and como[3] == 'missao'

print("CERTO")
