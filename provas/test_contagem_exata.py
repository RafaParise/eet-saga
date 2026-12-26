import contagem_exata as c


def test_le_a_soma_sem_se_perder_nas_aspas():
    assert c.aumenta(b'RE\n100AC\n109OB\n0 0 0 ""OB\nOB\n0 0 ""OB\n1 0 0 0 0"GLOBALZombiesDead" "" AC\nRE') == {"zombiesdead"}
    assert c.aumenta(b'100AC\n30OB\n0 ""OB\n1 0 0 0 0"GLOBALZombiesDead" "" AC') == set()


def test_so_conta_o_que_a_conversa_exige_por_igual():
    d = b'GlobalLT("Z","GLOBAL",20) Global("Z","GLOBAL",20) !Global("Z","GLOBAL",7) Global("Romance","GLOBAL",3) GlobalGT("Z","GLOBAL",9)'
    assert c.pedidas(d) == {("z", 20)}
    assert c.pedidas(d + b' GlobalGT("Z","GLOBAL",19)') == set()


def test_fecha():
    assert c.fecha({3, 4}, 3) and not c.fecha({12}, 15)
