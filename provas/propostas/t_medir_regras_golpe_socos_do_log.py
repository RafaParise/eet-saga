from funcao import socos_do_log

# Caso comum: etapa soco, REG com DamageMod, dano e status
log1 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 10 de dano // : Morreu\n"
)
assert socos_do_log(log1, ["Fulano"]) == [(10, False, "Morreu")]

# Fist bonus + Proficiency 0 -> True no segundo elemento
log2 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod Fist bonus Proficiency 0 // ataque causou 5 de dano\n"
)
assert socos_do_log(log2, ["Fulano"]) == [(5, True, "")]

# Fist bonus sem Proficiency 0 -> False
log3 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod Fist bonus // ataque causou 7 de dano\n"
)
assert socos_do_log(log3, ["Fulano"]) == [(7, False, "")]

# Proficiency 0 sem Fist bonus -> False
log4 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod Proficiency 0 // ataque causou 3 de dano\n"
)
assert socos_do_log(log4, ["Fulano"]) == [(3, False, "")]

# Limite: dano 0 (valor exato)
log5 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 0 de dano\n"
)
assert socos_do_log(log5, ["Fulano"]) == [(0, False, "")]

# Limite: dano 1 (um a mais que 0)
log6 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 1 de dano\n"
)
assert socos_do_log(log6, ["Fulano"]) == [(1, False, "")]

# Limite: dano 999999 (valor alto)
log7 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 999999 de dano\n"
)
assert socos_do_log(log7, ["Fulano"]) == [(999999, False, "")]

# Lista vazia de quem -> nada casa
log8 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 10 de dano\n"
)
assert socos_do_log(log8, []) == []

# Texto vazio -> lista vazia
assert socos_do_log("", ["Fulano"]) == []

# Log sem etapa soco -> lista vazia
log9 = (
    "UVREF ETAPA arma\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 10 de dano\n"
)
assert socos_do_log(log9, ["Fulano"]) == []

# Etapa soco mas sem REG -> lista vazia
log10 = "UVREF ETAPA soco\n"
assert socos_do_log(log10, ["Fulano"]) == []

# REG sem +DamageMod -> nao entra no if, nao conta
log11 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: OutraCoisa // ataque causou 10 de dano\n"
)
assert socos_do_log(log11, ["Fulano"]) == []

# Multiplos golpes na mesma etapa
log12 = (
    "UVREF ETAPA soco\n"
    "UVREF REG A: +DamageMod // ataque causou 1 de dano // : Inconsciente\n"
    "UVREF REG B: +DamageMod // ataque causou 2 de dano // : Morreu\n"
)
assert socos_do_log(log12, ["A", "B"]) == [(1, False, "Inconsciente"), (2, False, "Morreu")]

# Status so atualiza se out nao vazio (linha 20)
log13 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Fulano: +DamageMod // ataque causou 5 de dano\n"
    "UVREF REG Fulano: +DamageMod // : Morreu\n"
)
assert socos_do_log(log13, ["Fulano"]) == [(5, False, "Morreu")]

# Limpeza de ^0x... e ^- antes do split
log14 = (
    "UVREF ETAPA soco\n"
    "UVREF REG ^0x12345678 Fulano: +DamageMod ^- // ataque causou 8 de dano\n"
)
assert socos_do_log(log14, ["Fulano"]) == [(8, False, "")]

# Quem nao esta na lista -> ignorado
log15 = (
    "UVREF ETAPA soco\n"
    "UVREF REG Outro: +DamageMod // ataque causou 9 de dano\n"
)
assert socos_do_log(log15, ["Fulano"]) == []

print("CERTO")
