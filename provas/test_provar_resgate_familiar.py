import provar_resgate_familiar as p

BOM = {"juntos": ("AR0700", {"uvfam1": ["AR0700"], "fampsd": ["AR0700"]}), "longe": ("AR0800", {"uvfam1": ["AR0700"], "fampsd": ["AR0700"]}),
       "depois": ("AR0800", {"uvfam1": ["AR0800"], "fampsd": ["AR0800"]}), "viagem": ("AR1000", {"uvfam1": ["AR1000"], "fampsd": ["AR1000"]}), "mochila": ("AR1000", {"uvfam1": [""], "fampsd": ["AR1000"]})}


def test_os_dois_tem_de_voltar_e_so_uma_vez():
    assert p.comparar(BOM) == []
    assert len(p.comparar(BOM | {"depois": BOM["longe"]})) == 2
    assert len(p.comparar(BOM | {"depois": ("AR0800", {"uvfam1": ["AR0800", "AR0800"], "fampsd": ["AR0800"]})})) == 1  # em dobro
    assert len(p.comparar(BOM | {"mochila": BOM["viagem"]})) == 1  # puxado para fora da mochila
    assert p.comparar(BOM | {"longe": BOM["juntos"]})[0].startswith("SEM PROVA")


def test_cada_parada_vem_depois_do_save():
    f = [a for _, a in p.fases()]
    assert all("SaveGame" in f[i - 2] for i in p.SALVA_EM) and p.NOMES.match("famcat25") and not p.NOMES.match("familia")
