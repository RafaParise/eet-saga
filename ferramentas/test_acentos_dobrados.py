"""So volta o que foi convertido duas vezes; grito e texto certo ficam"""
import acentos_dobrados as a


def test_volta():
    for certo in ("Oh céus. É a Ação — “não”", "ÁGUA à noite", "coração…"):
        try:
            errado = certo.encode("utf-8").decode("cp1252")
        except UnicodeError:
            continue
        assert a.volta(errado) == certo and a.volta(certo) == certo
    for fica in ("NÃÃÃO! Eu...", "Hunf NÃÃÃOOO! coração", "sem acento"):
        assert a.volta(fica) == fica
