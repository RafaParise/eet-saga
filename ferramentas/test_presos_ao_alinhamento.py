import presos_ao_alinhamento as p


class L:
    def ler(self, n, e):
        return b"2DA V1.0\n0\n      L_G L_N L_E N_G N_N N_E C_G C_N C_E\nMAGE   1 1 1 1 1 1 1 1 1\nPALADIN 1 0 0 0 0 0 0 0 0\nRANGER 1 0 0 1 0 0 1 0 0\nTHIEF 0 1 1 1 1 1 1 1 1\n"


def test_quem_nao_usa():
    assert p.vedado(1 << 1) == {"mau"} and p.vedado(1 << 1 | 1 << 3) == {"mau", "neutro"}
    assert p.vedado(0b1110) == frozenset() and p.vedado(1 << 4 | 1 << 0) == frozenset(), "de ninguem, e so ordem e caos"


def test_classe_que_recusa_um_lado():
    assert p.classes(L()) == {"PALADIN": {"bom"}, "RANGER": {"bom"}}
