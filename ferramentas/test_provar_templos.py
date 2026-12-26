import provar_templos as p

L = "UVREF servico|edtemple|Curar Doença|1000|Este feitiço cura o personagem de doença|\nUVREF compra|Curar Ferimentos Moderados|500|100|\n"


def test_julgar():
    assert p.julgar(L, {"edtemple": {"Curar Doença"}}) == ([], [])
    assert p.julgar(L.replace("Este feitiço cura o personagem de doença", "Ah, a recompensa."), {"edtemple": {"Curar Doença"}})[0]
    assert len(p.julgar(L.replace("Curar Doença", "Utilizar Poder Sagrado"), {"edtemple": {"Curar Doença"}})[0]) == 2
    assert p.julgar(L.replace("|100|", "|500|"), {"edtemple": {"Curar Doença"}})[0]
    assert p.julgar("", {"edtemple": {"x"}}) == ([], ["edtemple: a tela da cura nao abriu", "a compra nao rodou"])


def test_fases_batem_com_o_roteiro():
    f = p.fases()
    assert len(f) == 5 * len(p.LOJAS) + 2 and "uvLista('ldd_beor')" in f[1 + 5 + 2][1]
