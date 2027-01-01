from funcao import julgar

# Caso comum: lista com itens que caem em "nunca" e "janela"
assert julgar(10, 5, [("pocao", 8), ("cura", 12), ("outro", 15)]) == ("nunca", ["pocao<8", "cura<12", "outro<15"])

# Lista vazia -> "sem"
assert julgar(10, 5, []) == ("sem", [])

# Texto vazio (string vazia é falsy) -> "sem"
assert julgar(10, 5, "") == ("sem", [])

# Limite exato do "nunca": v == minimo (entra em nunca porque v <= minimo)
assert julgar(10, 5, [("limite", 10)]) == ("nunca", ["limite<10"])

# Um a menos que minimo: v = minimo - 1 (entra em nunca)
assert julgar(10, 5, [("abaixo", 9)]) == ("nunca", ["abaixo<9"])

# Um a mais que minimo: v = minimo + 1 (pode ir para janela se cura permitir)
assert julgar(10, 5, [("acima", 11)]) == ("janela", ["acima<11"])

# Limite do "nunca": v == 1 (NÃO entra porque v > 1 é falso)
assert julgar(10, 5, [("um", 1)]) == ("certo", [])

# v == 2 com minimo >= 2: entra em nunca
assert julgar(2, 5, [("dois", 2)]) == ("nunca", ["dois<2"])

# cura falsy (0) -> janela não popula, só nunca ou certo
assert julgar(10, 0, [("acima", 12)]) == ("certo", [])

# cura None -> janela não popula
assert julgar(10, None, [("acima", 12)]) == ("certo", [])

# Janela exata: (v - minimo) / cura == JANELA (1.0) -> entra em janela
assert julgar(10, 5, [("janela_exata", 15)]) == ("janela", ["janela_exata<15"])

# Um a mais que o limite da janela: (v - minimo) / cura > 1.0 -> não entra em janela
assert julgar(10, 5, [("fora_janela", 16)]) == ("certo", [])

# Múltiplos gatilhos: nunca vem antes de janela na concatenação
assert julgar(10, 5, [("z", 8), ("a", 12)]) == ("nunca", ["z<8", "a<12"])

# Apenas "janela" (sem "nunca")
assert julgar(10, 5, [("so_janela", 13)]) == ("janela", ["so_janela<13"])

# Apenas "certo" (nada em nunca nem janela)
assert julgar(10, 5, [("certo", 20)]) == ("certo", [])

print("CERTO")
