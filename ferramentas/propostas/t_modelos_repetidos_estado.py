from funcao import estado

# Caso comum: tipo do-motor
assert estado({"tipo": "do-motor", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": []}) == "do-motor"

# quebra True
assert estado({"tipo": "outro", "quebra": True, "formas": ["x"], "paleta_sem_arquivo": False, "falta": []}) == "quebrada"

# formas vazio
assert estado({"tipo": "outro", "quebra": False, "formas": [], "paleta_sem_arquivo": False, "falta": []}) == "quebrada"

# paleta_sem_arquivo True
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": True, "falta": []}) == "quebrada"

# falta com palavra de BASICOS (primeira palavra exata)
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["andar algo"]}) == "pela-metade"

# falta com palavra de BASICOS (outra da tupla)
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["golpe final"]}) == "pela-metade"

# falta sem palavra de BASICOS
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["voar alto"]}) == "inteira"

# falta vazio
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": []}) == "inteira"

# Múltiplos itens em falta, um bate em BASICOS
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["voar", "cair agora"]}) == "pela-metade"

# Limite: primeira palavra com espaço extra no início (split ignora)
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["  andar"]}) == "pela-metade"

# Limite: primeira palavra com maiúscula (não bate, case sensitive)
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["Andar"]}) == "inteira"

# Limite: string que contém BASICOS mas não como primeira palavra
assert estado({"tipo": "outro", "quebra": False, "formas": ["x"], "paleta_sem_arquivo": False, "falta": ["reandar"]}) == "inteira"

print("CERTO")
