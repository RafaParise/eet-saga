import provar_tamanho_retrato as P

BOTAO = "\tbutton\n\t{\n\t\tarea %s\n\t\tportrait %d\n\t}\n"
OUTRO = "\tlabel\n\t{\n\t\tarea 819 67 57 5\n\t\tbam UI2VIDA\n\t}\n\tbutton\n\t{\n\t\tarea 1 2 59 59\n\t\tbam X\n\t}\n"


def test_so_a_caixa_dos_retratos_muda_e_fica_no_centro():
    menu = "menu\n{\n" + "".join(BOTAO % (f"{800 + 63 * i} 5 59 59", i) + OUTRO for i in range(6)) + "}\n"
    novo, n = P.estreitar(menu)
    assert n == 6
    assert novo == "menu\n{\n" + "".join(BOTAO % (f"{810 + 63 * i} 5 38 59", i) + OUTRO for i in range(6)) + "}\n"


def test_sem_barra_nao_muda():
    assert P.estreitar(OUTRO) == (OUTRO, 0)
