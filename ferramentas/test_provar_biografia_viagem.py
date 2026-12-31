"""P384 nas viagens: a prova marca uma vez, abre a lista antes de cada save, nao muda a conta das fases e reprova texto trocado"""
import provar_biografia_viagem as q
from test_biografias_do_save import save

MINUTO = [(1, "a"), (2, "se falta return end " + q.SALVA), (3, q.SALVA)]


def test_marca_uma_vez_e_abre_a_lista_antes_de_cada_save():
    novas = q.com_marca(MINUTO)
    assert len(novas) == 3 and [ms for ms, _ in novas] == [1, 2, 3]
    assert sum(q.MARCA in x for _, x in novas) == 1 and novas[0][1].startswith(q.MARCA)
    assert all(x.endswith(q.LISTA + q.SALVA) for _, x in novas[1:])
    assert novas[1][1].index("return end") < novas[1][1].index(q.LISTA)  # a fase que repete nao abre a lista a toda hora


def test_as_viagens_de_verdade_recebem_a_lista_em_todo_save():
    for fases, saves in ((q.pas.fases(), q.pas.PARADAS), (q.vi.fases(q.vi.ROTAS[False]), q.vi.PARADAS), (q.vi.fases(q.vi.ROTAS[True]), q.vi.PARADAS),
                         (q.tr.fases(), q.PARADAS["trono"]), (q.fo.fases(), q.PARADAS["fossos"])):
        assert sum(q.LISTA in x for _, x in q.com_marca(fases)) == len(saves)


def test_prova_que_nao_salva_e_recusada():
    try:
        q.com_marca([(1, "a")])
    except ValueError:
        return
    raise AssertionError("aceitou prova sem save")


def test_esperado_so_conta_quem_usa_numero_por_lugar(tmp_path):
    s = save(tmp_path / "s", {}, [("Ana", 0xF0000D), ("Bia", 0xF0000F), ("Imoen", 10171), ("Cora", 0xF4BC5A)])
    assert q.esperado(s) == {"Ana": "BIOGRAFIA 0", "Bia": "BIOGRAFIA 2"}


def test_julgar():
    quer = {"Ana": "BIOGRAFIA 0", "Bia": "BIOGRAFIA 1"}
    assert q.julgar(quer, [("Bia", 1, "BIOGRAFIA 1"), ("Ana", 9, "BIOGRAFIA 0"), ("Kivan", 5, None)]) == []
    assert len(q.julgar(quer, [("Bia", 1, "BIOGRAFIA 1"), ("Ana", 9, "a do ultimo arquivo")])) == 1
    assert "NAO ESTA NA EQUIPE" in q.julgar(quer, [("Ana", 9, "BIOGRAFIA 0")])[0]


def test_protagonista_vai_ao_lugar_0_e_o_original_nao_muda(tmp_path):
    s = save(tmp_path / "s", {}, [("Ana", 0xF003B0), ("Bia", 0xF0000E)])
    antes = (s / "BALDUR.gam").read_bytes()
    n = q.com_lugar0(s, tmp_path / "n")
    assert q.b.equipe((n / "BALDUR.gam").read_bytes()) == [("Ana", 0xF0000D), ("Bia", 0xF0000E)]
    assert (s / "BALDUR.gam").read_bytes() == antes
