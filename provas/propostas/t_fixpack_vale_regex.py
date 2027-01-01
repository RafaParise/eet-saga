from funcao import regex

# Caso comum: palavra simples -> lookbehind
assert regex("hello").pattern == r"(?<!\w)hello"

# Caso comum: com parênteses escapados (WeiDU) -> viram literais, lookbehind
assert regex(r"\(hello\)").pattern == r"(?<!\w)(hello)"

# Caso comum: com pipe escapado -> vira literal
assert regex(r"a\|b").pattern == r"(?<!\w)a|b"

# Espaço em branco vira \s+
assert regex("hello world").pattern == r"(?<!\w)hello\s+world"

# Múltiplos espaços também viram \s+
assert regex("hello  world").pattern == r"(?<!\w)hello\s+world"

# Caracteres especiais (){}|\ são escapados
assert regex("a(b)c").pattern == r"(?<!\w)a\(b\)c"

# Chaves e pipe também
assert regex("a{b|c}d").pattern == r"(?<!\w)a\{b\|c\}d"

# Início com parênteses normais + palavra -> tem lookbehind
assert regex("(hello").pattern == r"(?<!\w)\(hello"

# Início com barra invertida + não-especial -> sem lookbehind, barra dupla
assert regex(r"\\a").pattern == r"\\a"

# String vazia
assert regex("").pattern == ""

# Apenas espaços -> \s+ sem lookbehind
assert regex("   ").pattern == r"\s+"

# Tab e newline também são espaços -> \s+ sem lookbehind
assert regex("\thello\nworld").pattern == r"\s+hello\s+world"

# Case insensitive (flag re.I = 2)
assert regex("HELLO").flags & 2

# Início com letra -> lookbehind
assert regex("x").pattern == r"(?<!\w)x"

# Parênteses aninhados
assert regex("((a))").pattern == r"(?<!\w)\(\(a\)\)"

# Início com } -> sem lookbehind, escapado
assert regex("}x").pattern == r"\}x"

# Início com | -> sem lookbehind, escapado
assert regex("|x").pattern == r"\|x"

# Dois pipes escapados
assert regex(r"a\|b\|c").pattern == r"(?<!\w)a|b|c"

print("CERTO")
