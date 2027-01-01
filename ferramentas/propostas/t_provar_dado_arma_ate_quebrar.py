from funcao import ate_quebrar

# Caso comum: ETAPA limpa, REG com entradas normais e uma quebra (todas ficam na mesma linha)
assert ate_quebrar("UVREF ETAPA 1\nUVREF REG A: Ola//B: Arma Quebrada//C: Tchau") == "UVREF ETAPA 1\nUVREF REG A: Ola//B: Arma Quebrada//C: Tchau"

# Lista vazia: log vazio
assert ate_quebrar("") == ""

# Texto sem UVREF: passa direto
assert ate_quebrar("linha solta\noutra") == "linha solta\noutra"

# ETAPA reseta fora: nome que quebrou antes volta a aparecer
assert ate_quebrar("UVREF ETAPA 1\nUVREF REG X: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG X: De volta") == "UVREF ETAPA 1\nUVREF REG X: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG X: De volta"

# Limite exato: "Arma Quebrada" no inicio da fala
assert ate_quebrar("UVREF REG P: Arma Quebrada") == "UVREF REG P: Arma Quebrada"

# Um a menos: "Arma Quebrad" nao dispara
assert ate_quebrar("UVREF REG P: Arma Quebrad") == "UVREF REG P: Arma Quebrad"

# Um a mais: "Arma Quebrada extra" dispara (startswith)
assert ate_quebrar("UVREF REG P: Arma Quebrada extra") == "UVREF REG P: Arma Quebrada extra"

# Regex remove ^0x... e ^- antes de particionar
assert ate_quebrar("UVREF REG ^0x12345678Nome: Fala") == "UVREF REG ^0x12345678Nome: Fala"
assert ate_quebrar("UVREF REG ^-Nome: Fala") == "UVREF REG ^-Nome: Fala"

# Multiplas entradas // : so as nao-em-fora ficam (fora so afeta linhas seguintes)
assert ate_quebrar("UVREF REG A: Fala1//B: Arma Quebrada//C: Fala3") == "UVREF REG A: Fala1//B: Arma Quebrada//C: Fala3"

# Nome em fora: entradas seguintes do mesmo nome sao removidas
assert ate_quebrar("UVREF REG A: Arma Quebrada\nUVREF REG A: Outra//B: Fala") == "UVREF REG A: Arma Quebrada\nUVREF REG B: Fala"

# Cabeca antes de UVREF REG preservada
assert ate_quebrar("CABECA UVREF REG A: Fala") == "CABECA UVREF REG A: Fala"

# Varias ETAPAs: cada uma limpa fora
assert ate_quebrar("UVREF ETAPA 1\nUVREF REG A: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG A: Fala\nUVREF ETAPA 3\nUVREF REG A: Outra") == "UVREF ETAPA 1\nUVREF REG A: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG A: Fala\nUVREF ETAPA 3\nUVREF REG A: Outra"

# Entrada sem ": " (partition devolve string inteira em nome, fala vazia)
assert ate_quebrar("UVREF REG SemDoisPontos") == "UVREF REG SemDoisPontos"

# Duas linhas REG: primeira quebra A, segunda filtra A
assert ate_quebrar("UVREF REG A: Arma Quebrada\nUVREF REG A: Fala//B: Outra") == "UVREF REG A: Arma Quebrada\nUVREF REG B: Outra"

# ETAPA no meio: reseta fora e permite nome anterior
assert ate_quebrar("UVREF REG A: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG A: Fala") == "UVREF REG A: Arma Quebrada\nUVREF ETAPA 2\nUVREF REG A: Fala"

print("CERTO")
