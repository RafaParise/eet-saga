from funcao import do_iwd2

# Caso comum: n está direto em iwd2
assert do_iwd2("ring30", {"ring30", "brac03"}) == "ring30"

# n vazio não está em iwd2, não casa z(.+)z, não casa z\d -> None
assert do_iwd2("", {"ring30"}) is None

# iwd2 vazio: n não está, z(.+)z falha, z\d falha -> None
assert do_iwd2("ring30", set()) is None

# z(.+)z com inner em copiados
assert do_iwd2("zring30z", {"brac03"}, ("ring30",)) == "ring30"

# z(.+)z com "00" + inner em iwd2
assert do_iwd2("zbrac03z", {"00brac03", "ring30"}, ()) == "brac03"

# z(.+)z mas inner não em copiados nem "00"+inner em iwd2 -> cai no z\d
assert do_iwd2("zamuletoz", {"ring30"}, ()) is None

# z\d: n = "z1abc", procura chave "1\dabc" em iwd2 ordenado -> "10abc"
assert do_iwd2("z1abc", {"10abc", "11abc", "20abc"}) == "10abc"

# z\d: limite exato - n[1] = '5', n[2:] = 'xyz', casa '50xyz'
assert do_iwd2("z5xyz", {"50xyz", "51xyz"}) == "50xyz"

# z\d: um a menos no dígito central não casa (50xyz vs 5xyz -> regex 5\dxxx)
assert do_iwd2("z5xyz", {"5xyz", "60xyz"}) is None

# z\d: um a mais no dígito central não casa (500xyz tem 2 dígitos)
assert do_iwd2("z5xyz", {"500xyz", "50xyz"}) == "50xyz"

# z\d: sem correspondência em iwd2 -> None
assert do_iwd2("z9zzz", {"10abc", "20def"}) is None

# n não casa z\d (ex.: "abc") -> None
assert do_iwd2("abc", {"ring30"}) is None

# n = "z" (só um char) -> re.match(r"z\d") falha -> None
assert do_iwd2("z", {"z0"}) is None

# copiados vazio, "00"+inner em iwd2 funciona
assert do_iwd2("zitemz", {"00item"}, ()) == "item"

# Ordem: iwd2 ordenado garante o menor primeiro
assert do_iwd2("z1aaa", {"19aaa", "10aaa", "15aaa"}) == "10aaa"

print("CERTO")
