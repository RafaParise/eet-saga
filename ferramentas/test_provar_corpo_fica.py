import foto_jogo as f
import provar_corpo_fica as p


def test_passos_validos_e_um_save_por_caso():
    lidos = [f.ler_passo(x) for x in p.passos()]
    assert [x[1] for x in lidos if x[0] == "saves"] == [f"{n},0" for n, _, _ in p.CASOS]
    assert len(p.fases()) == 2 * len(p.CASOS) + 1


def test_comparar_diz_quem_e_quando():
    a = {"inicio": [(1, 0x6100), (143, 0x60C1)], "x": [(1, 0x6100), (143, 0x60C1)], "campanha": [(1, 0x6100), (143, 0x6010)]}
    assert p.comparar(a) == ["campanha: pessoa 2 (raca 143) corpo 0x60c1 -> 0x6010"]
    assert p.comparar({k: a[k] for k in ("inicio", "x")}) == []
    assert p.comparar({"a": [(1, 1)], "b": []}) == ["b: 1 -> 0 na equipe"]


def test_so_vale_se_morreu_e_voltou():
    assert p.mortes({"morrer": {2, 3}, "reviver": set()}) == []
    assert len(p.mortes({"morrer": set(), "reviver": set()})) == 1
    assert len(p.mortes({"morrer": {2, 3}, "reviver": {3}})) == 1
