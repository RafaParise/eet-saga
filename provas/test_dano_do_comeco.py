import dano_do_comeco as d

L = "INFO: LUA: UVREF "
LUTA = [L + "luta", L + "DIARIO Chefe: Guerreiro causou 30 de dano em Chefe", L + "DIARIO Chefe: Sofre 1 de dano fogo de Patrulheiro (4 de dano resistido)",
        L + "DIARIO Guerreiro: Chefe causou 99 de dano em Guerreiro", L + "DIARIO Chefe: Sofre 5 de dano fogo de Mago", L + "luta", L + "DIARIO Chefe: Espada Mágica causou 7 de dano em Chefe"]


def test_soma_golpe_e_elemento_e_nao_conta_o_que_o_chefe_bateu():
    assert d.dano(LUTA, "Chefe", 4) == (43, 4)


def test_para_no_segundo_pedido():
    assert d.dano(LUTA, "Chefe", 2) == (36, 4)


def test_junta_lutas_de_varias_pastas_e_arma_com_traco(tmp_path):
    for p in "ab":
        x = tmp_path / p / "chefe-arma-unica-0"
        x.mkdir(parents=True)
        (x / "jogo.log").write_text("\n".join(LUTA), encoding="utf-8")
    assert d.ler([tmp_path / "a", tmp_path / "b"], "chefe", "Chefe", 4) == {"arma-unica": [(43, 4)] * 2}


def test_julga():
    f = [(100, 0)] * 6
    assert d.julgar({"forte": f, "lanca": [(80, 0)] * 6})[0] == 0
    assert d.julgar({"forte": f, "lanca": [(79, 0)] * 6})[0] == 1
    assert d.julgar({"forte": f, "lanca": [(200, 0)] * 5})[0] == 2
    assert d.julgar({"lanca": f})[0] == 2
