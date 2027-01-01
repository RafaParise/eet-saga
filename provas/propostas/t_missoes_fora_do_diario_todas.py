from funcao import todas

# Caso comum: título ### e linhas válidas da tabela
texto = """### Missão Principal
| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 1] |
| Missão 2 | Secundária | Área B | NPC 2 | Pede A | Antes B | Perde C | Fonte D | [Grau 2] |"""
assert todas(texto) == [
    {"missao": "Missão 1", "tipo": "Principal", "area": "Área A", "quem": "NPC 1", "pede": "Pede X", "antes": "Antes Y", "perde": "Perde Z", "fonte": "Fonte W", "grau": "Grau 1", "lugar": "Missão Principal"},
    {"missao": "Missão 2", "tipo": "Secundária", "area": "Área B", "quem": "NPC 2", "pede": "Pede A", "antes": "Antes B", "perde": "Perde C", "fonte": "Fonte D", "grau": "Grau 2", "lugar": "Missão Principal"},
]

# Texto vazio
assert todas("") == []

# Apenas título ###, sem tabela
assert todas("### Título") == []

# Tabela sem título ### (lugar vazio)
texto_sem_titulo = """| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 1] |"""
assert todas(texto_sem_titulo) == [
    {"missao": "Missão 1", "tipo": "Principal", "area": "Área A", "quem": "NPC 1", "pede": "Pede X", "antes": "Antes Y", "perde": "Perde Z", "fonte": "Fonte W", "grau": "Grau 1", "lugar": ""},
]

# Linha separadora (primeira coluna só -, :, espaço) - deve ser ignorada
texto_sep = """### Título
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 1] |"""
assert todas(texto_sep) == [
    {"missao": "Missão 1", "tipo": "Principal", "area": "Área A", "quem": "NPC 1", "pede": "Pede X", "antes": "Antes Y", "perde": "Perde Z", "fonte": "Fonte W", "grau": "Grau 1", "lugar": "Título"},
]

# Linha de cabeçalho (segunda coluna começa com "tipo") - deve ser ignorada
texto_header = """### Título
| Missão | Tipo | Área | Quem | Pede | Antes | Perde | Fonte | Grau |
| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 1] |"""
assert todas(texto_header) == [
    {"missao": "Missão 1", "tipo": "Principal", "area": "Área A", "quem": "NPC 1", "pede": "Pede X", "antes": "Antes Y", "perde": "Perde Z", "fonte": "Fonte W", "grau": "Grau 1", "lugar": "Título"},
]

# Exatamente 9 colunas (limite inferior)
texto_9cols = """### Título
| A | B | C | D | E | F | G | H | [I] |"""
assert todas(texto_9cols) == [
    {"missao": "A", "tipo": "B", "area": "C", "quem": "D", "pede": "E", "antes": "F", "perde": "G", "fonte": "H", "grau": "I", "lugar": "Título"},
]

# Mais de 9 colunas (pega as primeiras 9)
texto_10cols = """### Título
| A | B | C | D | E | F | G | H | [I] | J |"""
assert todas(texto_10cols) == [
    {"missao": "A", "tipo": "B", "area": "C", "quem": "D", "pede": "E", "antes": "F", "perde": "G", "fonte": "H", "grau": "I", "lugar": "Título"},
]

# Menos de 9 colunas - ignorado
texto_8cols = """### Título
| A | B | C | D | E | F | G | H |"""
assert todas(texto_8cols) == []

# Primeira coluna só espaços - ignorado
texto_espacos = """### Título
|   | B | C | D | E | F | G | H | [I] |"""
assert todas(texto_espacos) == []

# Segunda coluna começa com "TIPO" (maiúsculo) - ignorado
texto_tipo_maiusc = """### Título
| Missão | TIPO Principal | Área | Quem | Pede | Antes | Perde | Fonte | [Grau] |"""
assert todas(texto_tipo_maiusc) == []

# Segunda coluna começa com "Tipo" (capitalizado) - ignorado
texto_tipo_cap = """### Título
| Missão | Tipo Principal | Área | Quem | Pede | Antes | Perde | Fonte | [Grau] |"""
assert todas(texto_tipo_cap) == []

# Grau com colchetes - deve ser removido
texto_grau = """### Título
| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 3] |"""
assert todas(texto_grau)[0]["grau"] == "Grau 3"

# Múltiplos títulos ### - cada linha usa o último título visto
texto_multi = """### Título 1
| Missão 1 | Principal | Área A | NPC 1 | Pede X | Antes Y | Perde Z | Fonte W | [Grau 1] |
### Título 2
| Missão 2 | Secundária | Área B | NPC 2 | Pede A | Antes B | Perde C | Fonte D | [Grau 2] |"""
resultado = todas(texto_multi)
assert resultado[0]["lugar"] == "Título 1"
assert resultado[1]["lugar"] == "Título 2"

print("CERTO")
