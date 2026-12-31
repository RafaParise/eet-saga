from funcao import acoes

# Caso comum: AC com número, textos entre aspas, e OB com número de spell
bcs1 = b'AC\n123OB\n"texto1"\n"texto2"\nOB\n2500 AC\n'
nomes1 = {123: "Spell Fireball"}
assert acoes(bcs1, nomes1) == [("Spell Fireball", ["texto1", "texto2", "spwi500"])]

# Spell com número exato 1000 (limite inferior) - vira sppr000
bcs2 = b'AC\n1OB\n"a"\nOB\n1000 AC\n'
nomes2 = {1: "Spell Test"}
assert acoes(bcs2, nomes2) == [("Spell Test", ["a", "sppr000"])]

# Spell com número 4999 (limite superior) - vira spcl999
bcs3 = b'AC\n2OB\n"b"\nOB\n4999 AC\n'
nomes3 = {2: "Spell Test"}
assert acoes(bcs3, nomes3) == [("Spell Test", ["b", "spcl999"])]

# Spell com 999 (um a menos do limite inferior) - não entra no if
bcs4 = b'AC\n3OB\n"c"\nOB\n999 AC\n'
nomes4 = {3: "Spell Test"}
assert acoes(bcs4, nomes4) == [("Spell Test", ["c"])]

# Spell com 5000 (um a mais do limite superior) - não entra no if
bcs5 = b'AC\n4OB\n"d"\nOB\n5000 AC\n'
nomes5 = {4: "Spell Test"}
assert acoes(bcs5, nomes5) == [("Spell Test", ["d"])]

# Nome sem "Spell" - não entra no if mesmo com número válido
bcs6 = b'AC\n5OB\n"e"\nOB\n2000 AC\n'
nomes6 = {5: "Item Sword"}
assert acoes(bcs6, nomes6) == [("Item Sword", ["e"])]

# Número negativo no OB - não entra no if (fora do range)
bcs7 = b'AC\n6OB\n"f"\nOB\n-500 AC\n'
nomes7 = {6: "Spell Test"}
assert acoes(bcs7, nomes7) == [("Spell Test", ["f"])]

# Lista de textos vazia (sem aspas no resto)
bcs8 = b'AC\n7OB\nAC\n'
nomes8 = {7: "Spell Empty"}
assert acoes(bcs8, nomes8) == [("Spell Empty", [])]

# Número não encontrado em nomes - usa o número decodificado como string
bcs9 = b'AC\n999OB\n"g"\nAC\n'
nomes9 = {}
assert acoes(bcs9, nomes9) == [("999", ["g"])]

# Múltiplos blocos AC - 1500=sppr500, 3500=spin500
bcs10 = b'AC\n10OB\n"x"\nOB\n1500 AC\nAC\n20OB\n"y"\nOB\n3500 AC\n'
nomes10 = {10: "Spell A", 20: "Spell B"}
assert acoes(bcs10, nomes10) == [("Spell A", ["x", "sppr500"]), ("Spell B", ["y", "spin500"])]

# Spin (3000-3999) - 3123 vira spin123
bcs11 = b'AC\n30OB\n"z"\nOB\n3123 AC\n'
nomes11 = {30: "Spell Test"}
assert acoes(bcs11, nomes11) == [("Spell Test", ["z", "spin123"])]

# Spcl (4000-4999) - 4456 vira spcl456
bcs12 = b'AC\n40OB\n"w"\nOB\n4456 AC\n'
nomes12 = {40: "Spell Test"}
assert acoes(bcs12, nomes12) == [("Spell Test", ["w", "spcl456"])]

# Texto vazio entre aspas - o if x filtra string vazia
bcs13 = b'AC\n50OB\n""\nAC\n'
nomes13 = {50: "Spell Test"}
assert acoes(bcs13, nomes13) == [("Spell Test", [])]

# OB sem número depois (apenas textos)
bcs14 = b'AC\n60OB\n"apenas texto"\nAC\n'
nomes14 = {60: "Spell Test"}
assert acoes(bcs14, nomes14) == [("Spell Test", ["apenas texto"])]

# bcs vazio - retorna lista vazia
bcs15 = b''
nomes15 = {}
assert acoes(bcs15, nomes15) == []

print("CERTO")
