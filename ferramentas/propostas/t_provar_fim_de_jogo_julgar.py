from funcao import julgar

# Caso comum: UVREF relogio + =A7-INTERVALSAVESLOT, -> gravou
assert julgar("UVREF relogio =A7-INTERVALSAVESLOT, fim") == "gravou"

# UVREF relogio sem =A7-INTERVALSAVESLOT, mas com UVREF fim -> nao gravou
assert julgar("UVREF relogio algo UVREF fim") == "nao gravou"

# UVREF relogio sem =A7-INTERVALSAVESLOT, sem UVREF fim -> sem prova
assert julgar("UVREF relogio apenas") == "sem prova"

# UVREF morreu ausente -> sem prova
assert julgar("qualquer coisa") == "sem prova"

# UVREF morreu presente + UVREF fim -> seguiu
assert julgar("UVREF morreu UVREF fim") == "seguiu"

# UVREF morreu presente + UVREF segue N -> acabou
assert julgar("UVREF morreu UVREF segue 1") == "acabou"

# UVREF morreu presente, sem UVREF fim nem UVREF segue N -> sem prova
assert julgar("UVREF morreu apenas") == "sem prova"

# Limite: UVREF segue 0 (digito valido) -> acabou
assert julgar("UVREF morreu UVREF segue 0") == "acabou"

# Limite: UVREF segue 9 (digito valido) -> acabou
assert julgar("UVREF morreu UVREF segue 9") == "acabou"

# Um a mais: UVREF segue 10 (regex \d casa com o primeiro digito) -> acabou
assert julgar("UVREF morreu UVREF segue 10") == "acabou"

# Um a menos: UVREF segue (sem digito) -> sem prova
assert julgar("UVREF morreu UVREF segue") == "sem prova"

# Texto vazio -> sem prova
assert julgar("") == "sem prova"

# Case-insensitive do =A7-INTERVALSAVESLOT,
assert julgar("UVREF relogio =a7-intervalsaveslot, fim") == "gravou"

# UVREF relogio aparece mais de uma vez: pega o primeiro split
assert julgar("UVREF relogio =A7-INTERVALSAVESLOT, UVREF relogio UVREF fim") == "gravou"

print("CERTO")
