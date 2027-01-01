from funcao import nome_da_tabela

# 1. Caso comum: mapeamento direto (k in quer)
jogo = {"humano": {"poder A": 1}}
tabela = {"tracos": {"humano": {"poder A": True}}}
troca = {}
assert nome_da_tabela(jogo, tabela, troca) == {"humano": {"poder A": 1}}

# 2. Caso comum: mapeamento via troca (k não em quer, mas v em quer)
jogo = {"tiefling": {"poder SPDM101": 1}}
tabela = {"tracos": {"tiefling": {"poder SRBLIND": True}}}
troca = {"SRBLIND": "SPDM101"}
assert nome_da_tabela(jogo, tabela, troca) == {"tiefling": {"poder SRBLIND": 1}}

# 3. Caso: não mapeia (retorna k)
jogo = {"humano": {"poder B": 1}}
tabela = {"tracos": {"humano": {"poder A": True}}}
troca = {}
assert nome_da_tabela(jogo, tabela, troca) == {"humano": {"poder B": 1}}

# 4. Caso: poder UV (k não em quer, v começa com "poder UV")
jogo = {"humano": {"poder X": 1}}
tabela = {"tracos": {"humano": {}}}
troca = {"UV_Z": "X"}
assert nome_da_tabela(jogo, tabela, troca) == {"humano": {"poder UV_Z": 1}}

# 5. Caso: vazio
assert nome_da_tabela({}, {"tracos": {}}, {}) == {}

# 6. Caso: múltiplos poderes, alguns mapeiam, outros não
jogo = {"humano": {"poder A": 1, "poder B": 2}}
tabela = {"tracos": {"humano": {"poder A": True}}}
troca = {}
assert nome_da_tabela(jogo, tabela, troca) == {"humano": {"poder A": 1, "poder B": 2}}

# 7. Caso: troca com múltiplos velhos
jogo = {"humano": {"poder X": 1}}
tabela = {"tracos": {"humano": {"poder Y": True}}}
troca = {"Y": "X", "Z": "X"}
# velhos = {"PODER X": ["PODER Y", "PODER Z"]}
# nome("poder X") -> "poder Y" (pois está em quer)
assert nome_da_tabela(jogo, tabela, troca) == {"humano": {"poder Y": 1}}

print("CERTO")
