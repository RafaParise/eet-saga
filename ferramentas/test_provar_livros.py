import provar_livros as t
from matriz_mods import JOGOS, jogo_da_area

FX = [(100 * n, j) for n, j in enumerate(JOGOS, 1)]
DIARIO = {**{100 * n + 1: 0 for n in range(1, 8)}, 3000001: 0}
UM = dict.fromkeys(range(1, 8), 1)


def linhas(refs=None):
    refs = refs or {n: [100 * n + 1] + ([3000001] if n == 4 else []) for n in range(1, 8)}
    return [*(f"ganhou {n} 1" for n in range(1, 8)), *(f"fechado livro {n} refs {','.join(map(str, v))}" for n, v in refs.items() if v), "botao true [Abrir o diário]",
            f"aberto 4 com {len(refs[4])}", *(f"tela {n} com {len(refs[n])} [x] y" for n in range(1, 8)), "fim"]


def test_tudo_certo():
    assert t.julgar(linhas(), DIARIO, UM, FX) == []


def test_pega_livro_que_falta_repetido_e_anotacao_trocada():
    assert any("nenhuma area" in x for x in t.julgar([x for x in linhas() if x != "ganhou 3 1"], DIARIO, UM, FX))
    assert any("2 livros" in x for x in t.julgar(linhas(), DIARIO, {**UM, 2: 2}, FX))
    trocada = {n: [100 * n + 1] for n in range(1, 8)} | {4: [401, 3000001, 501], 5: [502]}
    assert any("de outro jogo [501]" in x for x in t.julgar(linhas(trocada), DIARIO, UM, FX))
    assert any("faltam [3000001]" in x for x in t.julgar(linhas({n: [100 * n + 1] for n in range(1, 8)}), DIARIO, UM, FX))


def test_o_clique_e_o_botao_contam():
    assert len(t.julgar([x for x in linhas() if not x.startswith(("botao", "aberto"))], DIARIO, UM, FX)) == 2


def test_uma_area_de_cada_jogo_e_nenhuma_das_que_mexem_na_mochila():
    assert {jogo_da_area(a.lower()) for a in t.AREAS} == set(JOGOS)
    assert not {a.lower() for a in t.AREAS} & {"ar0602", "bd0103", "id0000", "iw0000"}
    assert not {a.lower() for a in t.AREAS} & {"oh8000", "oh9310"}  # cena na chegada para o relogio da prova


def test_escolhe_missoes_diferentes_de_lugar_provado():
    jogo = {1: "BG1", 2: "BG1", 3: "BG1", 4: "BG1"}
    assert t.escolher(jogo, {1: "lugar", 2: "lugar", 3: "vizinho", 4: "lugar"}, {1: 9, 2: 9, 3: 8, 4: 7})["BG1"] == [1, 4]


def test_o_livro_e_lido_antes_de_o_diario_abrir():
    assert "reinitQuests" not in t.LUA and "DIARIO" not in t.passos()


MAGO = {900: ("abre", None), 901: ("abre", None), 902: ("fecha", "IWD1"), 903: ("fecha", "IWD2")}


def test_o_mago_abre_e_fecha_os_dois_vales():
    certo = {n: [100 * n + 1] + ([3000001] if n == 4 else []) for n in range(1, 8)} | {6: [900, 601, 902], 7: [901, 701, 903]}
    diario = DIARIO | dict.fromkeys(MAGO, 0)
    assert t.julgar(linhas(certo), diario, UM, FX, MAGO) == []
    sem = certo | {2: [201, 900], 6: [601, 902]}
    assert [x.split(":")[0] for x in t.julgar(linhas(sem), diario, UM, FX, MAGO)] == ["IWD1", "pagina do mago fora dos livros dos Vales"]


def test_a_ordem_da_viagem():
    refs = {j: [n] for n, j in enumerate(JOGOS, 1)}
    assert t.roteiro_do_mago(refs, MAGO) == [[1, 2, 3, 4, 5], [900], [6], [902], [901], [7], [903]]
    assert t.roteiro_do_mago(refs, {}) == [[1, 2, 3, 4, 5, 6, 7]]
