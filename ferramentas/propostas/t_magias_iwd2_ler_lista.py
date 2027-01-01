from funcao import ler_lista

# Caso comum: 3 classes, 2 magias válidas
texto = (
    "2DA V2.0\n"
    "COL1 COL2 COL3 COL4\n"
    "CLERIC DRUID FIGHTER FLAG\n"
    "1 1 2 3 MAGIC_MISSILE\n"
    "2 0 4 5 CURE_LIGHT_WOUNDS\n"
)
assert ler_lista(texto) == {
    "magic_missile": {"CLERIC": 1, "DRUID": 2, "FIGHTER": 3},
    "cure_light_wounds": {"DRUID": 4, "FIGHTER": 5},
}

# Texto vazio -> IndexError em linhas[2] (comportamento atual)
try:
    ler_lista("")
    assert False, "esperava IndexError"
except IndexError:
    pass

# Apenas cabeçalhos (sem linhas de dados) -> retorna {}
texto = "2DA V2.0\nCOL1 COL2 COL3\nCLERIC DRUID FIGHTER\n"
assert ler_lista(texto) == {}

# Linha com ** no final (desligada) -> ignorada
texto = (
    "2DA V2.0\n"
    "COL1 COL2 COL3 COL4\n"
    "CLERIC DRUID FIGHTER FLAG\n"
    "1 1 2 3 **FIREBALL\n"
)
assert ler_lista(texto) == {}

# Limite len(x) == len(cab) + 2: exato (6), um a menos (5), um a mais (7)
# cab tem 3 classes -> len(cab)=3 -> espera len(x)=5
# Exato: 5 elementos (index + 3 níveis + nome)
texto = "2DA V2.0\nCOL1 COL2 COL3 COL4\nCLERIC DRUID FIGHTER FLAG\n1 1 2 3 SPELL_OK\n"
assert ler_lista(texto) == {"spell_ok": {"CLERIC": 1, "DRUID": 2, "FIGHTER": 3}}

# Um a menos: 4 elementos -> não entra no if
texto = "2DA V2.0\nCOL1 COL2 COL3 COL4\nCLERIC DRUID FIGHTER FLAG\n1 1 2 SPELL_SHORT\n"
assert ler_lista(texto) == {}

# Um a mais: 6 elementos -> não entra no if
texto = "2DA V2.0\nCOL1 COL2 COL3 COL4\nCLERIC DRUID FIGHTER FLAG\n1 1 2 3 4 SPELL_LONG\n"
assert ler_lista(texto) == {}

# v.isdigit() True/False e v != "0"
texto = (
    "2DA V2.0\n"
    "COL1 COL2 COL3 COL4\n"
    "CLERIC DRUID FIGHTER FLAG\n"
    "1 1 X 3 SPELL_MIX\n"
    "2 0 2 0 SPELL_ZEROS\n"
)
assert ler_lista(texto) == {
    "spell_mix": {"CLERIC": 1, "FIGHTER": 3},
    "spell_zeros": {"DRUID": 2},
}

# x[-1].startswith("*") True/False (já coberto acima com ** e sem *)
# Teste extra: * no meio do nome não conta (só startswith)
texto = (
    "2DA V2.0\n"
    "COL1 COL2 COL3 COL4\n"
    "CLERIC DRUID FIGHTER FLAG\n"
    "1 1 2 3 STAR*SPELL\n"
)
assert ler_lista(texto) == {"star*spell": {"CLERIC": 1, "DRUID": 2, "FIGHTER": 3}}

print("CERTO")
