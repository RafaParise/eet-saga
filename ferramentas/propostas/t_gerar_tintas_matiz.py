from funcao import matiz

# Caso comum: vermelho puro (R max, G=B=0) -> h = 0
assert matiz(0x0000FF) == 0.0

# Caso comum: verde puro (G max) -> h = 120
assert matiz(0x00FF00) == 120.0

# Caso comum: azul puro (B max) -> h = 240
assert matiz(0xFF0000) == 240.0

# Cinza puro (d=0) -> NaN (NaN != NaN)
assert matiz(0x808080) != matiz(0x808080)
assert matiz(0x000000) != matiz(0x000000)
assert matiz(0xFFFFFF) != matiz(0xFFFFFF)

# R max, G > B (h positivo): R=255, G=128, B=0 -> h = 60 * 128/255
assert abs(matiz(0x0080FF) - 60 * 128 / 255) < 1e-9

# R max, B > G (h negativo -> +360): R=255, G=0, B=128 -> h = 60 * (-128/255) = -30.1176 -> 329.8824
assert abs(matiz(0x8000FF) - (360 - 60 * 128 / 255)) < 1e-9

# Limite R==maior exato com G==B (R=G=255, B=0) -> primeiro if pega R, h = 60
assert matiz(0x00FFFF) == 60.0

# Limite V==maior exato com R==B (R=0, G=B=255) -> segundo if pega V, h = 180
assert matiz(0xFFFF00) == 180.0

# Limite A==maior exato com R==G (R=G=0, B=255) -> else pega A, h = 240
assert matiz(0xFF0000) == 240.0

# V max, B > R (h > 120): R=0, G=255, B=128 -> h = 60 * (2 + 128/255)
assert abs(matiz(0x80FF00) - 60 * (2 + 128 / 255)) < 1e-9

# V max, R > B (h < 120): R=128, G=255, B=0 -> h = 60 * (2 - 128/255)
assert abs(matiz(0x00FF80) - 60 * (2 - 128 / 255)) < 1e-9

# A max, R > G (h > 240): R=128, G=0, B=255 -> h = 60 * (4 + 128/255)
assert abs(matiz(0xFF0080) - 60 * (4 + 128 / 255)) < 1e-9

# A max, G > R (h < 240): R=0, G=128, B=255 -> h = 60 * (4 - 128/255)
assert abs(matiz(0xFF8000) - 60 * (4 - 128 / 255)) < 1e-9

# Um a menos/um a mais nos limites de comparacao: R=254, G=255, B=0 -> V max
assert abs(matiz(0x00FFFE) - 60 * (2 + (0 - 254) / (255 - 0))) < 1e-9

# R=255, G=254, B=0 -> R max
assert abs(matiz(0x00FEFF) - 60 * (254 - 0) / (255 - 0)) < 1e-9

print("CERTO")
