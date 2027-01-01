from funcao import abrir

def build_spell(abilities, effects):
    """Constrói dados de feitico: abilities = [(nivel_min, [(opcode, valor, timing, duracao, recurso), ...]), ...]"""
    header = b"\0" * 0x64
    o = 0x64 + 10
    n = len(abilities)
    total_effects = sum(len(eff_list) for _, eff_list in abilities)
    f = o + 40 * n
    header = header[:0x64] + (o).to_bytes(4, "little") + (n).to_bytes(2, "little") + (f).to_bytes(4, "little") + header[0x64+10:]
    
    eff_data = b""
    ability_data = b""
    eff_index = 0
    for nivel_min, eff_list in abilities:
        q = len(eff_list)
        i = eff_index
        ability_data += b"\0" * 0x10 + (nivel_min).to_bytes(2, "little") + b"\0" * (0x1E - 0x12) + (q).to_bytes(2, "little") + (i).to_bytes(2, "little") + b"\0" * (40 - 0x22)
        for opcode, valor, timing, duracao, recurso in eff_list:
            # Effect: 48 bytes
            # offset 0: opcode (H)
            # offset 2: padding (2 bytes)
            # offset 4: valor (i) - for vale()
            # offset 8: valor2 (i) - for parte() check (must be 2 for opcode 146)
            # offset 12: timing (B)
            # offset 13: padding (1 byte)
            # offset 14: duracao (I)
            # offset 18: padding (2 bytes)
            # offset 20: recurso (8 bytes, null-terminated)
            # offset 28: padding (20 bytes)
            valor2 = 2 if opcode == 146 else 0
            e = (opcode).to_bytes(2, "little") + b"\0\0" + (valor).to_bytes(4, "little", signed=True) + (valor2).to_bytes(4, "little", signed=True) + bytes([timing]) + b"\0" + (duracao).to_bytes(4, "little") + b"\0\0" + recurso.ljust(8, "\0").encode("latin-1")[:8] + b"\0" * 20
            eff_data += e
            eff_index += 1
    return header + ability_data + eff_data

def ler_simples(nome):
    if nome == "spell1":
        return build_spell([
            (1, [(321, 0, 0, 0, "tira1"), (206, 0, 0, 100, "barra1"), (30, 5, 0, 200, "part1")]),
            (5, [(321, 0, 0, 0, "tira2"), (206, 0, 0, 300, "barra2"), (84, 10, 0, 400, "part2")]),
        ], [])
    if nome == "uvsub1":
        return build_spell([(1, [(28, 7, 0, 50, "subpart")])], [])
    return b""

def ler_vazio(nome):
    return b""

def ler_sem_habilidades(nome):
    return build_spell([], [])

def ler_parte(nome):
    if nome == "main":
        return build_spell([(1, [(146, 0, 0, 0, "uvsub1"), (30, 1, 0, 10, "mainpart")])], [])
    if nome == "uvsub1":
        return build_spell([(1, [(85, 99, 0, 20, "subpart")])], [])
    return b""

def ler_parte_sem_dados(nome):
    if nome == "main":
        return build_spell([(1, [(146, 0, 0, 0, "uvsub1")])], [])
    return b""

def ler_duplicado(nome):
    if nome == "spell":
        return build_spell([(1, [(30, 1, 0, 10, "a"), (30, 2, 0, 20, "b")])], [])
    return b""

def ler_prazo_none(nome):
    if nome == "spell":
        return build_spell([(1, [(206, 0, 5, 0, "noprazo"), (30, 1, 10, 100, "comprazo")])], [])
    return b""

def ler_limite_nivel(nome):
    if nome == "spell":
        return build_spell([
            (1, [(30, 10, 0, 100, "nv1")]),
            (3, [(30, 20, 0, 200, "nv3")]),
            (5, [(30, 30, 0, 300, "nv5")]),
        ], [])
    return b""

# Caso comum: nivel 3 pega habilidade de nivel 3
r = abrir(ler_limite_nivel, "spell", 3)
esperado = {30: (20, 200)}
assert r["partes"]["spell"] == esperado, f"DEFEITO: devolve {r['partes']['spell']}; certo seria {esperado}, porque nivel 3 deve pegar a habilidade de nivel 3"

# Limite exato: nivel 1 pega habilidade de nivel 1
r = abrir(ler_limite_nivel, "spell", 1)
esperado = {30: (10, 100)}
assert r["partes"]["spell"] == esperado, f"DEFEITO: devolve {r['partes']['spell']}; certo seria {esperado}, porque nivel 1 pega habilidade de nivel 1"

# Um a menos: nivel 0 pega a primeira habilidade (fallback)
r = abrir(ler_limite_nivel, "spell", 0)
esperado = {30: (10, 100)}
assert r["partes"]["spell"] == esperado, f"DEFEITO: devolve {r['partes']['spell']}; certo seria {esperado}, porque nivel 0 cai no fallback hs[0]"

# Um a mais: nivel 10 pega a ultima habilidade (nivel 5)
r = abrir(ler_limite_nivel, "spell", 10)
esperado = {30: (30, 300)}
assert r["partes"]["spell"] == esperado, f"DEFEITO: devolve {r['partes']['spell']}; certo seria {esperado}, porque nivel 10 pega a ultima habilidade"

# Lista vazia de habilidades: o loop cria entradas vazias para o nome do feitico
r = abrir(ler_sem_habilidades, "spell", 1)
esperado = {"tira": set(), "barra": {"spell": {}}, "partes": {"spell": {}}, "sobra": []}
assert r == esperado, f"DEFEITO: devolve {r}; certo seria {esperado}, porque loop cria chaves vazias para o nome"

# Opcode 321 vai para tira
r = abrir(ler_simples, "spell1", 1)
assert "tira1" in r["tira"], f"DEFEITO: tira={r['tira']}; certo seria tira1, porque opcode 321 vai para tira"

# Opcode 206 vai para barra com prazo
esperado = {"barra1": 100}
assert r["barra"]["spell1"] == esperado, f"DEFEITO: barra={r['barra']['spell1']}; certo seria {esperado}, porque opcode 206 com timing 0 tem prazo"

# Opcode em KINDS vai para partes com valor e prazo
esperado = {30: (5, 200)}
assert r["partes"]["spell1"] == esperado, f"DEFEITO: partes={r['partes']['spell1']}; certo seria {esperado}, porque opcode 30 em KINDS"

# Duplicado em KINDS vai para sobra
r = abrir(ler_duplicado, "spell", 1)
esperado_sobra = [("spell", 30)]
assert r["sobra"] == esperado_sobra, f"DEFEITO: sobra={r['sobra']}; certo seria {esperado_sobra}, porque opcode 30 duplicado"
esperado_partes = {30: (2, 20)}
assert r["partes"]["spell"][30] == esperado_partes[30], f"DEFEITO: partes={r['partes']['spell']}; certo seria {esperado_partes}, porque o segundo sobrescreve"

# Parte (subfeitico) processa recursivamente - recurso deve comecar com "uv" e valor2=2 no offset 8
r = abrir(ler_parte, "main", 1)
assert "uvsub1" in r["partes"], f"DEFEITO: partes={r['partes']}; certo seria uvsub1, porque parte lança subfeitico"
esperado_sub = {85: (99, 20)}
assert r["partes"]["uvsub1"] == esperado_sub, f"DEFEITO: partes uvsub1={r['partes']['uvsub1']}; certo seria {esperado_sub}, porque subfeitico tem opcode 85"

# Parte sem dados do subfeitico nao quebra
r = abrir(ler_parte_sem_dados, "main", 1)
esperado = {}
assert r["partes"]["main"] == esperado, f"DEFEITO: partes main={r['partes']['main']}; certo seria {esperado}, porque subfeitico sem dados vira lista vazia"

# Prazo None quando timing nao e 0 nem 10
r = abrir(ler_prazo_none, "spell", 1)
assert r["barra"]["spell"]["noprazo"] is None, f"DEFEITO: barra noprazo={r['barra']['spell']['noprazo']}; certo seria None, porque timing 5 nao tem prazo"
esperado = (1, 100)
assert r["partes"]["spell"][30] == esperado, f"DEFEITO: partes comprazo={r['partes']['spell'][30]}; certo seria {esperado}, porque timing 10 tem prazo"

# Nivel alto pega ultima habilidade (reversed)
r = abrir(ler_limite_nivel, "spell", 100)
esperado = {30: (30, 300)}
assert r["partes"]["spell"] == esperado, f"DEFEITO: devolve {r['partes']['spell']}; certo seria {esperado}, porque nivel alto pega a ultima"

print("CERTO")
