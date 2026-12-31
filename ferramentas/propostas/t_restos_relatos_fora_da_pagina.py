from funcao import fora_da_pagina

# Estrutura: offset 0x2a0 tem <II> (o, n)
# Cada entrada: 12 bytes em <8sHH> (nome[8], nivel, tipo)
# o = 0x2b0 (logo após o cabeçalho), n = número de entradas

def make_blob(entries, base=0x2b0):
    """Monta bytes: cabeçalho em 0x2a0 + entradas a partir de base."""
    n = len(entries)
    header = (base).to_bytes(4, "little") + n.to_bytes(4, "little")
    body = b""
    for nome, nivel, tipo in entries:
        nome_b = nome.encode("latin1")[:8].ljust(8, b"\0")
        body += nome_b + nivel.to_bytes(2, "little") + tipo.to_bytes(2, "little")
    # Header em 0x2a0 (8 bytes), entries em base (0x2b0)
    # Preenche zeros até 0x2a0, depois header, depois padding até base, depois body
    blob = b"\0" * 0x2a0 + header
    if len(blob) < base:
        blob += b"\0" * (base - len(blob))
    blob += body
    return blob

# Caso comum: tipo<2, circulo válido, c-1 != nivel -> entra na lista
b1 = make_blob([("fireball", 2, 0)])  # nivel=2, tipo=0, circulo("fireball")=4 -> 4-1=3 != 2
assert fora_da_pagina(b1, lambda m: 4 if m == "fireball" else None) == [("fireball", 4, 3)]

# Limite tipo: tipo=1 passa, tipo=2 falha
b2 = make_blob([("spell1", 0, 1)])  # c=2, c-1=1 != 0 -> entra
assert fora_da_pagina(b2, lambda m: 2) == [("spell1", 2, 1)]
b3 = make_blob([("spell2", 0, 2)])  # tipo=2 falha
assert fora_da_pagina(b3, lambda m: 1) == []

# Limite circulo: circulo=1 passa (se c-1 != nivel), circulo=None falha
b4 = make_blob([("spell3", 1, 0)])  # c=1, c-1=0, nivel=1 -> 0 != 1 -> entra
assert fora_da_pagina(b4, lambda m: 1) == [("spell3", 1, 2)]
b5 = make_blob([("spell4", 0, 0)])  # circulo=None falha
assert fora_da_pagina(b5, lambda m: None) == []

# Limite c-1 != nivel: igual não entra, diferente entra
b6 = make_blob([("spell5", 0, 0)])  # c=1, c-1=0, nivel=0 -> igual, não entra
assert fora_da_pagina(b6, lambda m: 1) == []
b7 = make_blob([("spell6", 1, 0)])  # c=2, c-1=1, nivel=1 -> igual, não entra
assert fora_da_pagina(b7, lambda m: 2) == []
b8 = make_blob([("spell7", 0, 0)])  # c=2, c-1=1, nivel=0 -> diferente, entra
assert fora_da_pagina(b8, lambda m: 2) == [("spell7", 2, 1)]

# Lista vazia (n=0)
b9 = make_blob([])
assert fora_da_pagina(b9, lambda m: 1) == []

# Múltiplas entradas: mistura de passa e falha
b10 = make_blob([
    ("a", 0, 0),   # c=1, c-1=0, nivel=0 -> igual -> falha
    ("b", 0, 0),   # c=2, c-1=1, nivel=0 -> diferente -> entra
    ("c", 1, 1),   # c=3, c-1=2, nivel=1 -> diferente -> entra
    ("d", 0, 2),   # falha: tipo=2
    ("e", 0, 0),   # falha: circulo=None
])
def circ(m):
    return {"a": 1, "b": 2, "c": 3, "d": 1, "e": None}.get(m)
assert fora_da_pagina(b10, circ) == [("b", 2, 1), ("c", 3, 2)]

# Nome com null no meio (split pega só antes do \0)
# c=2, c-1=1, nivel=0 -> 1 != 0 -> entra
b11 = make_blob([("longname", 0, 0)])
assert fora_da_pagina(b11, lambda m: 2) == [("longname", 2, 1)]

# Nível máximo (65535) e tipo máximo (65535) - só testa que não estoura
b12 = make_blob([("max", 65535, 65535)])
assert fora_da_pagina(b12, lambda m: 1) == []

print("CERTO")
