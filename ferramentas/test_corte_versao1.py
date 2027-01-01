import corte_versao1 as c

LOG = """~UNIVO_EET/UNIVO_EET.TP2~ #0 #2380 // Armas guardadas: v0.1
~UNIVO_BOLSA/UNIVO_BOLSA.TP2~ #0 #0 // Bolsas: v0.1
~IWD2_UI/IWD2_UI.TP2~ #0 #0 // Interface
"""


def test_instalados_separa_componente_de_mod():
    assert c.instalados(LOG) == ({"2380"}, {"bolsa", "iwd2_ui"})


def test_pedido_nao_pronto_sem_lugar_reprova():
    itens = [{"id": "P1", "estado": "fazendo"}, {"id": "P2", "estado": "pronto"}, {"id": "P3", "estado": "fora"}]
    assert c.sem_grupo({}, itens) == ["P1: nao pronto e fora do corte"]
    assert c.sem_grupo({"P1": {"grupo": "fica", "onde": ["2380"]}}, itens) == []


def test_regra_sem_fim_cobra_os_dois_textos():
    itens = [{"id": "P1", "estado": "fazendo"}]
    assert c.sem_grupo({"P1": {"grupo": "regra", "onde": ["2190"], "v1": "x"}}, itens)
    assert not c.sem_grupo({"P1": {"grupo": "regra", "onde": ["2190"], "v1": "x", "depois": "y"}}, itens)


def test_componente_que_falta_na_copia_aparece():
    p = {"P1": {"grupo": "fica", "onde": ["2380", "2870", "bolsa", "gestos", "conferencia"]}}
    assert c.fora_da_copia(p, {"2380"}, {"bolsa"}, {"gestos"}) == ["P1: 2870 nao esta na copia"]


def test_ramo_apagado_so_reprova_se_o_commit_sumiu():
    antes = {"a": "1" * 40, "b": "2" * 40}
    assert c.perdidos(antes, {"a": "1" * 40}, lambda x: True) == []
    assert c.perdidos(antes, {"a": "1" * 40}, lambda x: False) == ["ramo b: o commit 222222222 sumiu"]


def test_ramo_fora_do_pacote():
    assert c.fora_do_pacote({"a": "1", "b": "2"}, ["1 refs/heads/a", "9 refs/heads/b"]) == ["b"]
