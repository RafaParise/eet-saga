import sondar_perto_ao_sair as z

COD = {v: k + 50 for k, v in z.m.ATAQUES.items()}


def por(troca={}):
    """a partida inteira certa; troca = {(pessoa, etapa): (ataques, de longe, na equipe)}"""
    out = []
    for e in range(len(z.ETAPAS)):
        v = [troca.get((i, e), (z.CERTO[z.CASOS[i % z.ENTRAM][1][e]], z.CASOS[i % z.ENTRAM][1][e] == z.LONGE, z.DENTRO[e] and i < z.ENTRAM)) for i in range(z.N)]
        linha = " ".join(f"{x}.0" for x in [*(COD[a] for a, _, _ in v), *(1 if b else 2 for _, b, _ in v), *(1 if c else 2 for _, _, c in v)])
        out += [f"le {100 * e + k} {linha} " for k in range(z.LIDAS[e])]
    return z.leituras(out)


def test_tudo_certo():
    assert z.julgar(por())[1:] == (0, 0)


def test_um_a_menos_no_arremesso_la_fora_reprova():
    assert z.julgar(por({(0, 2): (1, True, False)}))[1:] == (0, 1)


def test_nenhum_ataque_com_outra_arma_reprova():
    assert z.julgar(por({(2, 2): (0, False, False)}))[1:] == (0, 1)


def test_dois_de_perto_so_valem_fora():
    assert z.julgar(por({(1, 2): (2, False, False)}))[1:] == (0, 0)
    assert z.julgar(por({(0, 4): (2, False, True)}))[1:] == (0, 1)


def test_quem_nao_saiu_ou_nao_trocou_e_falta():
    assert z.julgar(por({(0, 1): (1, False, True)}))[1:] == (1, 0)
    assert z.julgar(por({(0, 2): (1, False, False)}))[1:] == (1, 0)


def test_etapa_incompleta_e_falta():
    p = por()
    del p[503]
    assert z.julgar(p)[1] == z.N


def test_bloco_so_quando_nao_instalado():
    assert z.global_().count('ApplySpellRES("UVPERTO"') == 6 and "UVPERTO" not in z.global_(True)


def test_piscada_na_renovacao_reprova():
    p = por()
    p[50][0] = (2, False, True)
    assert z.julgar(p)[1:] == (0, 1)


def test_vence_muda_so_o_tempo():
    import provar_talentos_dados as d
    velho, novo = z.s.feiticos(d.pr.magia), z.vence(d.pr.magia)
    a, b = velho["uvperto.spl"], novo["uvperto.spl"]
    n = len(a)
    assert novo["uvlonge.spl"] == velho["uvlonge.spl"] and len(b) == n and a[:n - 96] == b[:n - 96]
    assert [(z.struct.unpack_from("<H", b, o)[0], b[o + 0xC], z.struct.unpack_from("<I", b, o + 0xE)[0]) for o in (n - 96, n - 48)] == [(1, 0, 14), (328, 0, 12)]


def test_acha_o_2330_com_qualquer_caixa(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/UVPERTO.spl").touch()
    assert not z.s.tem_2330(tmp_path)
    (tmp_path / "override/uvlonge.SPL").touch()
    assert z.s.tem_2330(tmp_path)
