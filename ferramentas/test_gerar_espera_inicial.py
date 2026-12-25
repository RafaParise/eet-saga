import gerar_espera as g


def test_ninguem_em_cima_de_ninguem():
    onde = [(a, x, y) for _q, a, x, y, _f in g.lugares()] + list(g.SO_INICIAL.values())
    assert len(set(onde)) == len(onde)


def test_o_que_esta_gravado_e_o_que_o_gerador_faz():
    assert g.SAIDA.with_name("espera_inicial.d").read_text() == g.gerar_inicial()
    assert g.SAIDA.with_name("espera_inicial.tpa").read_text() == g.gerar_roteiro()


def _pasta(tmp_path, xan):
    onde = {q: (a, x, y) for q, a, x, y, _ in g.lugares()} | g.SO_INICIAL
    falas = {d: [(e, g.acao(*onde[q])) for e in es] for d, (q, es) in g.INICIAL.items()} | {d: [(e, g.espera_aqui()) for e in es] for d, es in g.RESIDENTES.items()}
    falas["BRANWE"] = [(1, g.acao(*onde["Branwen"]))]
    if xan:
        falas["XAN"][0] = (3, xan)
    for d, es in falas.items():
        (tmp_path / f"{d}.d").write_text("\n".join(f"IF ~~ THEN BEGIN {e} // from:\n  SAY #1\n  IF ~~ THEN DO ~{a}~ EXIT\nEND\n" for e, a in es))
    (tmp_path / "bg2700.baf").write_text(g.gerar_roteiro().split("DestroySelf())~ ~", 1)[1].replace('ActionOverride("Xzar",DestroySelf())', ""))
    return tmp_path


def test_conferidor_acusa_quem_ainda_some(tmp_path):
    assert g.conferir_inicial(_pasta(tmp_path, "")) == []
    assert g.conferir_inicial(_pasta(tmp_path, "EscapeArea()")) == ["XAN:3 ainda some"]
