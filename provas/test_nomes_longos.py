import nomes_longos as n

V33, V32 = "O#UBHaerDalisDestroyedGuardAR0506", "O#UBHaerDalisDestroyedGuardAR050"


def tr(i, s):
    return f'TR\n{i} 0 0 0 0 "{s}" "" OB\n'


def test_limite_da_variavel():
    assert (len(V33), len(V32)) == (33, 32)
    assert n.longos(*n.do_roteiro(tr(16399, "LOCALS" + V33) + tr(16399, "GLOBAL" + V32))) == [V33]
    assert n.longos(*n.do_roteiro(f'1 0 0 0 0"AR0506{V33}" "" AC')) == [V33]


def test_limite_do_morto():
    assert n.longos(*n.do_roteiro(tr(16465, "a" * 18) + tr(81, "b" * 19) + tr(16399, "c" * 19))) == ["b" * 19]


def test_conversa():
    assert n.longos(*n.da_conversa(f'Global("{V33}","GLOBAL",1) Dead("{"x" * 18}") !Dead("{"y" * 19}") SetGlobal("{V32}","LOCALS",2)')) == [V33, "y" * 19]


def test_espaco_nao_conta():
    assert n.longos(*n.do_roteiro(tr(81, "Angry Flaming Fist 1") + tr(16399, "GLOBAL" + "a b " * 16))) == []
    assert n.longos(*n.do_roteiro(tr(81, "Angry Flaming Fist 100"))) == ["Angry Flaming Fist 100"]


def test_texto_sem_area_nao_e_variavel():
    assert n.do_roteiro('"uma frase bem comprida que nao e variavel nenhuma do jogo"')[0] == []
