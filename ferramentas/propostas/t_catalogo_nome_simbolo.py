from funcao import nome_simbolo

pt = {
    "racas": {"HUMAN": "Humano", "ELF": "Elfo"},
    "classes": {"FIGHTER": "Guerreiro", "MAGE": "Mago", "CLERIC": "Clerigo"},
    "animacoes": {"WALK": "Andar", "ATTACK": "Atacar"},
    "itens": {"SWORD": "Espada"},
}

# Caso comum: símbolo em pt[onde]
assert nome_simbolo("human", pt, "racas") == "Humano"
assert nome_simbolo("elf", pt, "racas") == "Elfo"
assert nome_simbolo("fighter", pt, "classes") == "Guerreiro"
assert nome_simbolo("mage", pt, "classes") == "Mago"
assert nome_simbolo("walk", pt, "animacoes") == "Andar"

# Símbolo não está em pt[onde], mas está em outro mapa (ordem: onde, racas, classes, animacoes)
assert nome_simbolo("elf", pt, "itens") == "Elfo"
assert nome_simbolo("fighter", pt, "itens") == "Guerreiro"

# Lista vazia / texto vazio
assert nome_simbolo("", pt, "racas") == ""
assert nome_simbolo("INEXISTENTE", pt, "racas") == ""

# Limite: partes[-1] == "ALL" e partes[0] em classes
assert nome_simbolo("FIGHTER_ALL", pt, "itens") == "Guerreiro (qualquer)"
assert nome_simbolo("MAGE_ALL", pt, "itens") == "Mago (qualquer)"
# Um a menos: sem _ALL
assert nome_simbolo("FIGHTER", pt, "itens") == "Guerreiro"
# Um a mais: _ALL mas classe inexistente
assert nome_simbolo("INEXISTENTE_ALL", pt, "itens") == ""

# Múltiplas partes todas em classes
assert nome_simbolo("FIGHTER_MAGE", pt, "itens") == "Guerreiro / Mago"
assert nome_simbolo("FIGHTER_MAGE_CLERIC", pt, "itens") == "Guerreiro / Mago / Clerigo"
# Uma parte não está em classes
assert nome_simbolo("FIGHTER_INEXISTENTE", pt, "itens") == ""
# Uma parte só (já coberto acima, mas testa o len > 1)
assert nome_simbolo("FIGHTER", pt, "itens") == "Guerreiro"

print("CERTO")
