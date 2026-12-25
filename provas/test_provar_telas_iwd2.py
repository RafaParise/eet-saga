import provar_telas_iwd2 as t


def test_cada_jogo_tem_as_sete_fotos():
    ns = t.fotos("jogos-a") + t.fotos("jogos-b")
    assert len(ns) == 42 == len(set(ns))


def test_conferir_acusa_foto_que_falta_e_erro(tmp_path):
    (tmp_path / "jogo.log").write_text("UVREF chegou bg1 x\nattempt to call nil\nattempt to index field '?'\n")
    erros, falta = t.conferir(tmp_path, "jogos-a")
    assert erros == ["attempt to call nil"] and "chegar a sod" in falta and "chegar a bg1" not in falta and "foto bg1-mapa" in falta


def test_tela_igual_a_vista_do_jogo_reprova(tmp_path):
    """25/12: em Dragonspear uma conversa aberta segurou as seis telas, todas as fotos sairam e a prova passaria"""
    from PIL import Image
    (tmp_path / "jogo.log").write_text("UVREF chegou bg1 x\n")
    for n, cor in (("jogo", 10), ("mapa", 11), ("ficha", 90)):
        Image.new("RGB", (64, 36), (cor,) * 3).save(tmp_path / f"bg1-{n}.png")
    falta = t.conferir(tmp_path, "jogos-a")[1]
    assert "abrir bg1-mapa (igual a vista do jogo)" in falta and not any("bg1-ficha" in x for x in falta)


def test_chave_que_falta_acusa_e_texto_direto_nao():
    import provar_telas_iwd2 as m
    assert m.ERRO.search("INFO: LUA: UI string not found: GUIA_TITLE")
    assert not m.ERRO.search("INFO: LUA: UI string not found: Guia") and not m.ERRO.search("INFO: LUA: UI string not found: O que falta")
    assert m.ERRO.search("ERROR: attempt to call a nil value")
