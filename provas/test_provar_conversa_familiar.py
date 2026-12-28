import provar_conversa_familiar as p


def test_so_vale_na_mochila_de_quem_falou():
    s = {"solto": (True, []), "falou": (False, [1]), "falou2": (False, [1])}
    assert p.comparar(s, ['sim']) == [] and "trocar de área, guarda" in p.comparar(s | {"falou": (True, [])}, ['sim'])[0]
    assert p.comparar(s | {"falou": (False, [0])}, ['sim']) and p.comparar(s | {"falou": (False, [])}, ['sim'])
    assert "nem depois" in p.comparar({"solto": (True, []), "falou": (True, []), "falou2": (True, [])}, ['sim'])[0]
    assert p.comparar(s, [])[0].startswith("SEM PROVA")  # voltou à mochila sem resposta nenhuma
    assert p.comparar(s | {"solto": (False, [])}, ['sim'])[0].startswith("SEM PROVA")


def test_cada_parada_vem_depois_do_save():
    f = [a for _, a in p.fases()]
    assert all("SaveGame" in f[i - 2] for i in (4, 7, 11)) and "AR0800" in f[6]


def test_a_miniatura_tem_tudo_o_que_o_conserto_abre():
    quais, tph = p.CONSERTOS[0]
    texto = (p.Path(p.__file__).parent / tph).read_text(encoding="utf-8")
    assert {f"{b}.bcs" for b in ("k#famsum", "k#famrem") if b in texto} | {f"uvfd{i:02d}.dlg" for i in range(1, 25)} == set(quais)
