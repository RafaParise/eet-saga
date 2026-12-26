from medir_peso_talentos import sem


def test_tira_so_os_blocos_dos_talentos_e_nao_deixa_marcador_solto():
    a, b, c = (f"CR\nCO\nTR\n{x}\nTR\nCO\nRS\nRE\nRE\nRS\nCR\n" for x in ('16399 "GLOBALUVQVEZ" ""', '16399 "GLOBALOUTRA" ""', '16631 "UVP00" "LOCALS"'))
    assert sem("SC\n" + a + b + c + b + "SC\n") == ("SC\n" + b + b + "SC\n", 2, 4)
