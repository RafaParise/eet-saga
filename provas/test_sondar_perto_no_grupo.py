import sondar_perto_no_grupo as z

COD = {v: k + 50 for k, v in z.m.ATAQUES.items()}
CERTOS = [[c[4][0], 3 if c[4][1] == z.FORA else c[4][1], c[4][2]] if c[4][0] else [3, 3, 3] for c in z.CASOS] + [[1, 2, 1]]


def linhas(troca={}):
    """as duas partidas inteiras; troca = {(pessoa, parada): ataques}, parada 0 a 3"""
    v = lambda p: " ".join(f"{COD[troca.get((i, p), c[(0, 1, 1, 2)[p]])]}.0" for i, c in enumerate(CERTOS)) + " " + "1.0 " * (z.N + 1)
    junta = [f"le 1 {v(0)}"] + [f"le {z.IDA + k} {v(0 if k < 3 else 1)}" for k in range(z.LIDAS)]
    return z.leituras(junta), z.leituras([f"le {z.ABRIU + k} {v(2)}" for k in range(z.LIDAS)] + [f"le {z.VOLTA + k} {v(3)}" for k in range(z.LIDAS)])


GOLPES = [[c[0] for c in CERTOS[:z.N]], [c[1] for c in CERTOS[:z.N]]]


def test_tudo_certo():
    out, falta, erro = z.julgar(*linhas(), GOLPES)
    assert (falta, erro) == (0, 0) and sum(x.startswith("so medido") for x in out) == 2


def test_save_que_perde_a_conta_reprova():
    assert z.julgar(*linhas({(3, 2): 2}), GOLPES)[1:] == (0, 1)


def test_ficha_certa_com_golpes_errados_reprova():
    assert z.julgar(*linhas(), [[3, *GOLPES[0][1:]], GOLPES[1]])[1:] == (0, 1)


def test_quem_se_compara_com_fora_do_bloco():
    assert z.julgar(*linhas({(1, 1): 2, (1, 2): 2}), GOLPES)[1:] == (0, 1)


def test_recarga_que_nao_abriu_e_falta():
    assert z.julgar(linhas()[0], {}, [GOLPES[0], [None] * z.N])[1] == z.N + 1


def test_bloco_so_para_a_equipe():
    t = z.global_()
    assert t.count("ApplySpellRES(\"UVPERTO\"") == 6 and 'UVPERTO","uvza' not in t


def test_instalado_nao_leva_bloco_nosso():
    assert "UVPERTO" not in z.global_(True) and z.global_(True).count("NUMBEROFATTACKS") == z.global_().count("NUMBEROFATTACKS")
