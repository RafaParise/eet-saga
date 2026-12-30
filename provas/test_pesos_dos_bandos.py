from pesos_dos_bandos import parte


def test_com_o_bit_vale_o_peso_e_sem_ele_e_por_igual():
    assert parte(0xA3, [30, 120, 0], ["lobi", "lobo"]) == [("lobo", 80.0), ("lobi", 20.0)]
    assert parte(0x03, [30, 120, 0], ["lobi", "lobo"]) == [("lobi", 50.0), ("lobo", 50.0)]


def test_repetido_soma_e_tudo_zero_da_o_ultimo():
    assert parte(0x20, [10, 10, 20], ["a", "b", "a"]) == [("a", 75.0), ("b", 25.0)]
    assert parte(0x20, [0, 0], ["a", "b"])[0] == ("b", 100.0)
