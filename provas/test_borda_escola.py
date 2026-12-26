import pytest

import borda_escola as b

Q = "chargen.choose_spell[ui2NaGrade(rowNumber, {0})] and chargen.choose_spell[ui2NaGrade(rowNumber, {0})].count > 0 and 2 or 0"
LISTA = "\n".join(Q.format(i) for i in range(1, 7))
MENU = "function ui2QuadroMagia(i)\n\tlocal m = chargen.choose_spell[i]\n" + b.ESCOLHER_ANTES + "menu\n{\n\tname 'CHARGEN_MEMORIZE_MAGE'\n" + LISTA + "\n}\nmenu\n{\n\tname 'CHARGEN_MEMORIZE_PRIEST'\n" + LISTA + "\n}\n"


def test_so_a_tela_do_mago_muda_e_repetir_nao_muda():
    t = b.tela(MENU)
    assert t.count("ui2QuadroMemoriza(ui2NaGrade(rowNumber") == 6
    assert t.split("name 'CHARGEN_MEMORIZE_PRIEST'")[1] == MENU.split("name 'CHARGEN_MEMORIZE_PRIEST'")[1]
    assert b.tela(t) == t


def test_tela_diferente_e_recusada():
    with pytest.raises(ValueError):
        b.tela(MENU.replace("rowNumber, 6", "rowNumber, 7", 1))
