"""provar_morte_convidado: o que a comparação cobra"""
import provar_morte_convidado as m


def caso():
    seis = {q: {"area": m.OUTRA} for q in ("Player1", "UVT0", "UVT1", "UVT2", "UVT3", "UVT4")}
    lidas = {n: {"equipe": dict(seis), "dobrados": [], "daqui": {q: {"ea": m.CONVIDADO} for q in m.QUEM}} for n in m.PARADAS}
    return lidas, {k: v for k, v in m.DEVE.items()}


def log(dito):
    return "\n".join(f"INFO: LUA: UVREF {k} : {v}" for k, v in dito.items())


def test_tudo_certo():
    lidas, dito = caso()
    assert m.comparar(lidas, log(dito)) == []


def test_quem_some_ao_morrer_reprova():
    lidas, dito = caso()
    dito["morto8"] = "MINS=vivo"
    assert len(m.comparar(lidas, log(dito))) == 1


def test_neutro_no_fim_dobrado_e_troca_dos_seis_reprovam():
    lidas, dito = caso()
    lidas["fim"]["daqui"]["XZAR"] = {"ea": 128}
    assert any("XZAR" in x for x in m.comparar(lidas, log(dito)))
    lidas, dito = caso()
    lidas["morto7"]["dobrados"] = ["MINSC"]
    assert any("dobro" in x for x in m.comparar(lidas, log(dito)))
    lidas, dito = caso()
    lidas["fim"]["equipe"].pop("UVT0")
    assert any("seis" in x for x in m.comparar(lidas, log(dito)))


def test_sem_os_dois_e_sem_prova():
    lidas, dito = caso()
    dito["dois"] = ""
    assert m.comparar(lidas, log(dito))[0].startswith("SEM PROVA")


def test_sem_corpo_o_destino_e_o_do_controle():
    lidas, _ = caso()
    lidas["sumiu"] = lidas["morto8"]
    fica = {"dois": m.DEVE["dois"]} | dict.fromkeys(("sumiu", "carregou", "viajou"), "MINS=vivo XZAR=morto")
    assert m.comparar_sem_corpo(lidas, log(fica)) == []
    for n in ("sumiu", "fim"):
        lidas[n]["equipe"].pop(m.CONTROLE)
    assert len(m.comparar_sem_corpo(lidas, log(fica))) == 4
    lidas["fim"]["daqui"].pop("XZAR")
    assert m.comparar_sem_corpo(lidas, log(fica | dict.fromkeys(("sumiu", "carregou", "viajou"), "MINS=vivo"))) == []


def test_cinza_entra_nos_dois_retratos_e_so_neles():
    menu = "".join(f"""\tbitmap lua "uvConvL[{n}] and uvConvL[{n}].retrato or ''"\n\tscaleToClip\n""" for n in (1, 2)) + '\tbitmap lua "outro"\n'
    novo = m.cinza(menu)
    assert novo.count("greyscale lua") == 2 and 'greyscale lua "uvConvL[2] and uvConvL[2].vida <= 0"' in novo and novo.replace("greyscale", "") != menu
