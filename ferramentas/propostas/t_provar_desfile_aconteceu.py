from funcao import aconteceu

# cre com quem=True
assert aconteceu(["vai 1", "nasceu 1 1"], [(1, ("cre", "x", True))], None) == {1: True}
# cre com quem=False
assert aconteceu(["vai 1", "nasceu 1 1"], [(1, ("cre", "x", False))], None) == {1: None}
# cre com quem truthy nao-booleano
assert aconteceu(["vai 1", "nasceu 1 1"], [(1, ("cre", "x", "sim"))], None) == {1: True}
assert aconteceu(["vai 1", "nasceu 1 1"], [(1, ("cre", "x", 0))], None) == {1: None}
# cre limite: nasceu 1 1 vs 1.0 vs 2
assert aconteceu(["vai 1", "nasceu 1 1"], [(1, ("cre", "x", True))], None) == {1: True}
assert aconteceu(["vai 1", "nasceu 1 1.0"], [(1, ("cre", "x", True))], None) == {1: True}
assert aconteceu(["vai 1", "nasceu 1 2"], [(1, ("cre", "x", True))], None) == {1: False}
# cre vez inexistente: z=[], quem=True -> any([]) = False
assert aconteceu(["vai 1"], [(2, ("cre", "x", True))], None) == {2: False}
# cre vez inexistente com quem=False -> None
assert aconteceu(["vai 1"], [(2, ("cre", "x", False))], None) == {2: None}

# sto: f"loja {i}" in z (match exato na lista)
assert aconteceu(["vai 1", "loja 1"], [(1, ("sto", "x", True))], None) == {1: True}
assert aconteceu(["vai 1", "loja 1 extra"], [(1, ("sto", "x", True))], None) == {1: False}  # nao e match exato
assert aconteceu(["vai 1"], [(1, ("sto", "x", True))], None) == {1: False}
assert aconteceu(["vai 2", "loja 2"], [(1, ("sto", "x", True))], None) == {1: False}

# dlg: fala com len > 6
assert aconteceu(["vai 1", "fala oi"], [(1, ("dlg", "x", True))], None) == {1: True}  # len=7
assert aconteceu(["vai 1", "fala x"], [(1, ("dlg", "x", True))], None) == {1: False}  # len=6
assert aconteceu(["vai 1", "fala  "], [(1, ("dlg", "x", True))], None) == {1: False}  # len=6
assert aconteceu(["vai 1", "fala   "], [(1, ("dlg", "x", True))], None) == {1: True}  # len=7
assert aconteceu(["vai 1", "outro"], [(1, ("dlg", "x", True))], None) == {1: False}

# are
assert aconteceu(["vai 1"], [(1, ("are", "casa", True))], None) == {1: None}  # onde=None
assert aconteceu(["vai 1"], [(1, ("are", "casa", True))], {}) == {1: False}  # onde vazio
assert aconteceu(["vai 1"], [(1, ("are", "casa", True))], {1: ()}) == {1: False}  # onde[1] vazio
assert aconteceu(["vai 1"], [(1, ("are", "casa", True))], {1: ("casa",)}) == {1: True}  # match
assert aconteceu(["vai 1"], [(1, ("are", "CASA", True))], {1: ("casa",)}) == {1: True}  # lower()
assert aconteceu(["vai 1"], [(1, ("are", "rua", True))], {1: ("casa",)}) == {1: False}  # no match

# tipo desconhecido
assert aconteceu(["vai 1"], [(1, ("xyz", "x", True))], None) == {1: None}

# lista vazia
assert aconteceu([], [], None) == {}

# texto vazio nas linhas (linhas vazias sao ignoradas pelo regex)
assert aconteceu(["", "vai 1", "", "nasceu 1 1", ""], [(1, ("cre", "x", True))], None) == {1: True}

print("CERTO")
