import provar_bosque as b


def test_julga_a_saida():
    assert b.julgar(("IW5015", 0), ("IW5004", 2)) == []
    assert "não leva" in b.julgar(("IW5015", 0), ("IW5015", 2))[0]
    assert all(b.julgar(*x)[0].startswith("SEM PROVA") for x in ((("IW5004", 0), ("IW5004", 2)), (("IW5015", 0), ("IW5004", 0))))


def test_as_oito_arvores_e_os_passos_na_ordem():
    f = "\n".join(x for _, x in b.fases())
    assert all(q in f for q in b.ARVORES) and len(b.ARVORES) == 8
    for m in ("cena", "um", "mortas", "clica", "dois", "fim"):
        assert f.count(f"uvLog('{m}')") == 1 and f"log:UVREF.{m}" in b.passos()


def test_o_save_vem_depois_dos_cliques():
    f = b.fases()
    for m, n in (("cena", 1), ("clica", 2)):
        i = next(k for k, (_, x) in enumerate(f) if f"uvLog('{m}')" in x)
        assert f[i][0] >= 30000 and "SaveGame" in f[i + 1][1] and f",{n})" in f[i + 1][1]
