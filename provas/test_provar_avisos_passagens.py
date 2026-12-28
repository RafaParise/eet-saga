import provar_avisos_passagens as P


def bom():
    return "".join(f"UVREF antes {m}=1\nUVREF depois {m}=1\n" for _, m in P.LIVRES) + "".join(f"UVREF antes {m}=0\nUVREF depois {m}=1\n" for _, m in P.PRESOS)


def test_comparar():
    assert P.comparar(bom()) == []
    assert len(P.comparar(bom().replace("antes UVPASS2=0", "antes UVPASS2=1"))) == 1
    assert len(P.comparar(bom().replace("depois UVPASS4=1", "depois UVPASS4=0"))) == 1
    assert len(P.comparar(bom() + "m_sGlobalName=UVPASS1,m_nValue=1\n" * 2)) == 1
    assert len(P.comparar("")) == 12


def test_sem_partida_sai_2(tmp_path):
    assert P.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2


def test_uma_foto_por_visita():
    assert len([x for x in P.passos() if x.startswith("foto:")]) == 2 * len(P.ROTA) + len([x for x in P.v.ABRE.split() if x.startswith("foto:")])
