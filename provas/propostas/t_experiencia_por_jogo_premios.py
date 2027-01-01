from funcao import premios

# bcs=False: caso comum com os dois padrões
assert premios(b'AddexperienceParty(100) AddXP2DA("linha1")', False, {}) == {("party", 100), ("2da", "LINHA1")}

# bcs=False: apenas party
assert premios(b'AddexperienceParty(42)', False, {}) == {("party", 42)}

# bcs=False: apenas 2da
assert premios(b'AddXP2DA("teste")', False, {}) == {("2da", "TESTE")}

# bcs=False: texto vazio
assert premios(b"", False, {}) == set()

# bcs=False: case insensitive
assert premios(b'addexperienceparty(7) addxp2da("abc")', False, {}) == {("party", 7), ("2da", "ABC")}

# bcs=True: caso comum party (valor após o último OB)
assert premios(b"AC\n1 OB\nx\nOB\n-50\nAC\n", True, {1: "party"}) == {("party", -50)}

# bcs=True: caso comum 2da (string após o último OB)
assert premios(b'AC\n2 OB\nx\nOB\n"linhaX"\nAC\n', True, {2: "2da"}) == {("2da", "LINHAX")}

# bcs=True: bloco sem número no início (continua)
assert premios(b"AC\nsem_numero OB\nAC\n", True, {1: "party"}) == set()

# bcs=True: número não está em acoes (continua)
assert premios(b"AC\n99 OB\nAC\n100OB\nAC\n", True, {1: "party"}) == set()

# bcs=True: party com zero
assert premios(b"AC\n3 OB\nx\nOB\n0\nAC\n", True, {3: "party"}) == {("party", 0)}

# bcs=True: party com número positivo
assert premios(b"AC\n4 OB\nx\nOB\n123\nAC\n", True, {4: "party"}) == {("party", 123)}

# bcs=True: 2da com string vazia (a funcao usa +, nao captura vazio)
assert premios(b'AC\n5 OB\nx\nOB\n""\nAC\n', True, {5: "2da"}) == set()

# bcs=True: múltiplos blocos (AC extra entre blocos para o findall nao consumir o AC do segundo)
assert premios(b"AC\n1 OB\nx\nOB\n10\nAC\nAC\n2 OB\nx\nOB\n\"x\"\nAC\n", True, {1: "party", 2: "2da"}) == {("party", 10), ("2da", "X")}

# bcs=True: bloco vazio entre AC
assert premios(b"AC\n\nAC\n", True, {1: "party"}) == set()

# bcs=True: acoes vazio
assert premios(b"AC\n1 OB\nx\nOB\n10\nAC\n", True, {}) == set()

print("CERTO")
