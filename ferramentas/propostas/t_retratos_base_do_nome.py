from funcao import base_do_nome

# Caso comum: termina com L (em SML), remove último e pega até 7
assert base_do_nome("BLADEL") == "BLADE"
# Termina com S (em SML)
assert base_do_nome("TESTES") == "TESTE"
# Termina com M (em SML)
assert base_do_nome("ITEMM") == "ITEM"
# Não termina com SML, len < 8 (caso comum curto)
assert base_do_nome("SHORT") == "SHORT"
# Limite: len = 7 (< 8), não termina com SML
assert base_do_nome("ABCDEFG") == "ABCDEFG"
# Limite: len = 8 (>= 8), não termina com SML, pula índice 5 (n[:5] + n[6:])
assert base_do_nome("ABCDEFGH") == "ABCDEGH"
# Limite: len = 9 (> 8), não termina com SML
assert base_do_nome("ABCDEFGHI") == "ABCDEGHI"
# Limite exato do if n[-1] in "SML": 'S'
assert base_do_nome("TESTS") == "TEST"
# Limite exato: 'M'
assert base_do_nome("TESTM") == "TEST"
# Limite exato: 'L'
assert base_do_nome("TESTL") == "TEST"
# Um a menos que 'S' no ASCII: 'R' (não está em SML), len 5 < 8
assert base_do_nome("TESTR") == "TESTR"
# Um a mais que 'L' no ASCII: 'M' já está em SML, use 'N' (não em SML), len 8
assert base_do_nome("ABCDEFGN") == "ABCDEGN"
# Texto vazio: levanta IndexError (n[-1] falha)
try:
    base_do_nome("")
    assert False, "esperava IndexError"
except IndexError:
    pass

print("CERTO")
