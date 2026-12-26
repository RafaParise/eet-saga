import provar_cena_sem as p


def test_o_controle_manda():
    j = lambda vivo, morto: [ok for ok, _ in p.julgar({("x", False): vivo, ("x", True): morto})]
    assert j(["chegou", "fim"], ["chegou", "fim"]) == [True]
    assert j(["chegou", "fim"], ["chegou"]) == [False]
    assert j(["chegou"], ["chegou"]) == [None]  # preso ate com a pessoa viva: a prova e que falha
    assert j(["chegou", "fim"], []) == [None]


def test_so_a_partida_do_morto_mata():
    for k, quem in (("mordomo", "kpdomo01"), ("clerigo", "amcler01")):
        texto = lambda m: " ".join(x for _, x in p.fases(k, m))
        assert f'Kill("{quem}")' in texto(True) and f'Kill("{quem}")' not in texto(False)


def test_o_conserto_troca_so_o_bloco_certo_e_duas_vezes_da_no_mesmo():
    from pathlib import Path

    import pytest

    import fixpack_vale as f
    import provar_cenas_presas as c
    jogo = Path.home() / "Jogos/_prova-p165"
    if not (jogo / "chitin.key").is_file():
        pytest.skip("sem o jogo")
    import re
    junta = lambda b: re.sub(r"\s+", " ", re.sub(r"//.*", "", b))
    z = c.consertados(jogo, tuple(p.CASOS.values()), "consertos_cenas_sem.tph")
    assert set(z) == set(p.CASOS.values())
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:  # le o que saiu, e conserta o ja consertado
        t = Path(t)
        for d in ("override", "lang/en_US"):
            (t / d).mkdir(parents=True)
        shutil.copy(jogo / "chitin.key", t)
        shutil.copy(jogo / "lang/en_US/dialog.tlk", t / "lang/en_US")
        (t / "data").symlink_to(jogo / "data")
        for x in (jogo / "override").iterdir():
            if x.suffix.lower() == ".ids":
                shutil.copy(x, t / "override")
        for n, b in z.items():
            (t / "override" / n).write_bytes(b)
        assert c.consertados(t, tuple(z), "consertos_cenas_sem.tph") == z
        novo = f.desmontar(t, ["ar1304", "ammonk01"])
    velho = f.desmontar(jogo, ["ar1304", "ammonk01"])
    a, m = junta(novo["ar1304"]), junta(novo["ammonk01"])
    assert a.count('!Dead("kpdomo01")') == 1 and a.startswith('IF Dead("kproen01") Dead("kpdomo01")')
    assert m.count('Global("PriestMonkCutScene","AR5500",0) !Dead("amcler01") THEN') == 1
    assert m.replace(' !Dead("amcler01") THEN RESPONSE #100 SetGlobal("PriestMonk', ' THEN RESPONSE #100 SetGlobal("PriestMonk') == junta(velho["ammonk01"])
    assert a.split("END ", 1)[1].replace(' !Dead("kpdomo01")', "") == junta(velho["ar1304"])
