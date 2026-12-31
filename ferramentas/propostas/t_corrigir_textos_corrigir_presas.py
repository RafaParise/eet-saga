from funcao import corrigir_presas

# Caso comum: título casa, a está no bruto, b não está
entradas = [(b"cab1", b"Titulo\nCorpo com 4,5 m aqui")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\nCorpo com 5,0 m aqui"
assert feitas == [(0, "Titulo: 4,5 m", "5,0 m")]

# Título não casa: não troca
entradas = [(b"cab1", b"Outro\nCorpo com 4,5 m")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Outro\nCorpo com 4,5 m"
assert feitas == []

# a não está no bruto: não troca
entradas = [(b"cab1", b"Titulo\nCorpo sem o termo")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\nCorpo sem o termo"
assert feitas == []

# b já está no bruto: não troca (evita duplicar)
entradas = [(b"cab1", b"Titulo\nCorpo com 5,0 m e 4,5 m")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\nCorpo com 5,0 m e 4,5 m"
assert feitas == []

# Lista vazia de entradas
entradas = []
regras = [("Titulo", "a", "b")]
out, feitas = corrigir_presas(entradas, regras)
assert out == []
assert feitas == []

# Bruto vazio (só título)
entradas = [(b"cab1", b"Titulo\n")]
regras = [("Titulo", "a", "b")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n"
assert feitas == []

# Múltiplas entradas: só a que casa troca
entradas = [(b"c1", b"Titulo\n4,5 m"), (b"c2", b"Titulo\n4,5 m"), (b"c3", b"Outro\n4,5 m")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n5,0 m"
assert out[1][1] == b"Titulo\n5,0 m"
assert out[2][1] == b"Outro\n4,5 m"
assert len(feitas) == 2

# Múltiplas regras: aplica todas que casam
entradas = [(b"c1", b"Titulo\n4,5 m e 10 kg")]
regras = [("Titulo", "4,5 m", "5,0 m"), ("Titulo", "10 kg", "12 kg")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n5,0 m e 12 kg"
assert len(feitas) == 2

# Título exato (string na regra, função faz encode)
entradas = [(b"c1", b"Titulo\nvalor 42")]
regras = [("Titulo", "42", "43")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\nvalor 43"
assert feitas == [(0, "Titulo: 42", "43")]

# Limite: título com um char a mais não casa
entradas = [(b"c1", b"TituloX\n4,5 m")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"TituloX\n4,5 m"
assert feitas == []

# Limite: a com um char a mais não está no bruto
entradas = [(b"c1", b"Titulo\n4,5 m")]
regras = [("Titulo", "4,5 mm", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n4,5 m"
assert feitas == []

# Limite: b já presente com um char a mais não bloqueia (b.encode() not in bruto)
entradas = [(b"c1", b"Titulo\n5,0 m extra")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n5,0 m extra"
assert feitas == []

# Substituição múltipla no mesmo bruto (replace troca todas ocorrências)
entradas = [(b"c1", b"Titulo\n4,5 m e 4,5 m")]
regras = [("Titulo", "4,5 m", "5,0 m")]
out, feitas = corrigir_presas(entradas, regras)
assert out[0][1] == b"Titulo\n5,0 m e 5,0 m"
assert feitas == [(0, "Titulo: 4,5 m", "5,0 m")]

print("CERTO")
