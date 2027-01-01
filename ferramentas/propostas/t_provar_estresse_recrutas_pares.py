from funcao import pares


class MockL:
    def __init__(self, nomes_dict, ler_dict):
        self._nomes = nomes_dict
        self._ler = ler_dict

    def nomes(self, tipo):
        return self._nomes.get(tipo, [])

    def ler(self, nome, tipo):
        return self._ler.get((nome, tipo), b"")


# Caso comum: diálogo de despedida com ActionOverride válido
l1 = MockL(
    {"dlg": ["jaheirp", "viconip"]},
    {
        ("jaheirp", "dlg"): b'ActionOverride("Viconia", LeaveParty())',
        ("viconip", "dlg"): b'ActionOverride("Jaheira", LeaveParty())',
    },
)
assert pares(l1, ["Jaheira", "Viconia"]) == {"viconia": {"jaheira"}, "jaheira": {"viconia"}}

# Lista de gente vazia
l2 = MockL({"dlg": ["jaheirp"]}, {("jaheirp", "dlg"): b'ActionOverride("Viconia", LeaveParty())'})
assert pares(l2, []) == {}

# Texto vazio (ler retorna vazio)
l3 = MockL({"dlg": ["jaheirp"]}, {("jaheirp", "dlg"): b""})
assert pares(l3, ["Jaheira", "Viconia"]) == {}

# Diálogo não corresponde ao padrão (nome curto demais)
l4 = MockL({"dlg": ["jahp"]}, {("jahp", "dlg"): b'ActionOverride("Viconia", LeaveParty())'})
assert pares(l4, ["Jaheira", "Viconia"]) == {}

# Diálogo não corresponde ao padrão (não termina com p)
l5 = MockL({"dlg": ["jaheira"]}, {("jaheira", "dlg"): b'ActionOverride("Viconia", LeaveParty())'})
assert pares(l5, ["Jaheira", "Viconia"]) == {}

# ActionOverride com pessoa fora da lista gente
l6 = MockL(
    {"dlg": ["jaheirp"]}, {("jaheirp", "dlg"): b'ActionOverride("Korgan", LeaveParty())'}
)
assert pares(l6, ["Jaheira", "Viconia"]) == {}

# ActionOverride com a mesma pessoa (x == q)
l7 = MockL(
    {"dlg": ["jaheirp"]}, {("jaheirp", "dlg"): b'ActionOverride("Jaheira", LeaveParty())'}
)
assert pares(l7, ["Jaheira", "Viconia"]) == {}

# Múltiplos ActionOverride no mesmo diálogo
l8 = MockL(
    {"dlg": ["jaheirp"]},
    {("jaheirp", "dlg"): b'ActionOverride("Viconia", LeaveParty()) ActionOverride("Korgan", LeaveParty())'},
)
assert pares(l8, ["Jaheira", "Viconia", "Korgan"]) == {
    "viconia": {"jaheira"},
    "korgan": {"jaheira"},
}

# Múltiplos diálogos correspondentes para a mesma pessoa
l9 = MockL(
    {"dlg": ["jaheirp", "jaheirxp"]},
    {
        ("jaheirp", "dlg"): b'ActionOverride("Viconia", LeaveParty())',
        ("jaheirxp", "dlg"): b'ActionOverride("Korgan", LeaveParty())',
    },
)
assert pares(l9, ["Jaheira", "Viconia", "Korgan"]) == {
    "viconia": {"jaheira"},
    "korgan": {"jaheira"},
}

# Case insensitive: nomes em maiúsculas/minúsculas misturadas
l10 = MockL(
    {"dlg": ["JAHEIRP"]}, {("JAHEIRP", "dlg"): b'ActionOverride("VICONIA", LeaveParty())'}
)
assert pares(l10, ["Jaheira", "Viconia"]) == {"viconia": {"jaheira"}}

# Limite: nome com exatamente 5 chars + 0 chars + p (exato)
l11 = MockL({"dlg": ["abcdep"]}, {("abcdep", "dlg"): b'ActionOverride("Xyz", LeaveParty())'})
assert pares(l11, ["Abcde", "Xyz"]) == {"xyz": {"abcde"}}

# Limite: nome com 5 chars + 1 char + p (um a mais no \w{0,2})
l12 = MockL({"dlg": ["abcde1p"]}, {("abcde1p", "dlg"): b'ActionOverride("Xyz", LeaveParty())'})
assert pares(l12, ["Abcde", "Xyz"]) == {"xyz": {"abcde"}}

# Limite: nome com 5 chars + 2 chars + p (limite superior do \w{0,2})
l13 = MockL({"dlg": ["abcde12p"]}, {("abcde12p", "dlg"): b'ActionOverride("Xyz", LeaveParty())'})
assert pares(l13, ["Abcde", "Xyz"]) == {"xyz": {"abcde"}}

# Limite: nome com 5 chars + 3 chars + p (um a mais que o limite - não deve casar)
l14 = MockL({"dlg": ["abcde123p"]}, {("abcde123p", "dlg"): b'ActionOverride("Xyz", LeaveParty())'})
assert pares(l14, ["Abcde", "Xyz"]) == {}

# ActionOverride com espaços extras (o regex aceita \s* depois da vírgula)
l15 = MockL(
    {"dlg": ["jaheirp"]},
    {("jaheirp", "dlg"): b'ActionOverride("Viconia",  LeaveParty())'},
)
assert pares(l15, ["Jaheira", "Viconia"]) == {"viconia": {"jaheira"}}

print("CERTO")
