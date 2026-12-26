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


def test_o_veu_vem_logo_depois_de_cada_retrato_e_so_deles():
    peca = """\tbutton\n\t{\n\t\tenabled "x"\n\t\tarea %d 6 59 59\n\t\tbitmap lua "%s"\n\t\tscaleToClip\n\t}\n"""
    a, b = (peca % (n, f"uvConvL[{n}] and uvConvL[{n}].retrato or ''") for n in (1, 2))
    outro = peca % (9, "outro")
    novo = m.escurece(outro + a + b)
    assert novo.count("fill 0 0 0 150") == 2 and novo.startswith(outro + a + "\tlabel\n") and "area 2 6 59 59\n\t\tfill" in novo
    assert m.escurece(novo) == novo  # instalado, não dobra


def test_retrato_que_nao_escurece_reprova(tmp_path):
    from PIL import Image
    for nome, cor in (("vivo8", 100), ("vivo7", 100), ("morto8", 40), ("morto7", 95)):
        Image.new("RGB", (1280, 720), (cor,) * 3).save(tmp_path / f"{nome}.png")
    ruim = m.comparar_veu(tmp_path)
    assert len(ruim) == 1 and "MINSC" in ruim[0]
