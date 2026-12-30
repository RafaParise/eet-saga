import copy

import provar_luth_1281 as p


def test_julgar():
    bau = {(n, q, 0, 0, 0): 1 for n, q in p.DADOS}
    z = lambda a, ouro=55, **g: {"itens": {p.NA_MAO, p.BOLSA} if ouro == 55 else {"UVLIVR6", p.BOLSA}, "area": a, "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", a), "bau": bau}  # noqa: E731
    boa = {"antes": z("BG1001", 93), "chegada": z("ID1006", 129), "ficou": z("ID1006", uvouro1=906), "volta": z(p.ROTA["de"], 10999, uvouro1=0, uvb1bag02=0)}
    assert p.julgar(boa, "") == [] and p.julgar({}, "")[0].startswith("SEM PROVA")
    for muda, diz in ((lambda x: x["ficou"].update(area="BG1001"), "ficou: a equipe esta"), (lambda x: x["volta"].update(ouro=10055), "voltou com 10055"), (lambda x: x["volta"].update(bau={}), "nao esta no bau"), (lambda x: x["ficou"]["globais"].update(uvouro1=0), "o ouro com Luth"),
                      (lambda x: x["ficou"].update(ouro=58), "sobrou com a equipe"), (lambda x: x["volta"].update(itens={p.NA_MAO}), "nao tomou"), (lambda x: x["volta"]["globais"].update(uvb1bag02=1), "nao devolveu a bolsa"), (lambda x: x["volta"]["cinco"].update(a="ID1006"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, "")), diz


def test_a_volta_sai_da_conversa_e_nao_da_cena():
    x = p.lua()
    assert "IDTOEET" not in x and x.count('ActionOverride("uvluth1",StartDialogNoSet(Player1))') == 3 and "uvPoe()" in x
    assert p.POE in x and "uvK < 90" in p.POE and p.POE.index("return end") < p.POE.index("uvPoe()")  # espera a tela do bau, com fim
    assert p.OURO_CONTADO + "uvAcha = {'só isso" in x and "uvW < 40" in p.OURO_CONTADO  # e o ouro contado, com fim
    assert "uvAcha = {'Guarde também o ouro', 'só isso" in x  # sem a segunda, acabado o ouro ele apertaria a 1a opcao e reabriria o bau
    assert "saves:ficou,0" in p.passos() and "saves:volta,0" in p.passos()


def test_o_vigia_poupa_o_bau_e_o_save_espera_a_devolucao():
    x = p.lua()
    assert "~= storeScreen then uvForaDoMundo = 0 uvLog('fecha o menu')" in x and "or Infinity_GetScriptVarInt('UVLUTHR') ~= 0 then" in x and x.count("OnSellItemButtonClick") == 1


def test_a_venda_espera_a_eet_fechar_a_conta():
    x = p.lua(venda=True)
    assert x.count(p.CONTA_FECHADA + " then uvN = uvN - 1") == 1 and "uvE = (uvE or 0) + 1" in x and "< 60" in p.CONTA_FECHADA  # com fim
    assert "UVNORTE1" not in p.lua() and "UVNORTE1" not in p.lua(nada=True)
    assert p.passos(venda=True).count("log:UVREF.fim") == 4 and p.passos().count("log:UVREF.fim") == 1  # cada um espera so 40 s


def boa_andar():
    """o caso de sempre, com as gravacoes do --andar: tres areas, a missao aberta na primeira e fechada dali em diante"""
    y = copy.deepcopy(_boa())
    var, aberta, fechada = p.MISSAO
    for i, a in enumerate(p.AREAS, 1):
        y[f"area{i}"] = copy.deepcopy(y["chegada"]) | {"area": a, "cinco": dict.fromkeys("abcde", a), "globais": {var.lower(): aberta if i == 1 else fechada}}
    y["andou"] = copy.deepcopy(y["chegada"]) | {"globais": {var.lower(): fechada}}
    y["volta"]["globais"][var.lower()] = fechada
    return y


def _boa():
    bau = {(n, q, 0, 0, 0): 1 for n, q in p.DADOS}
    z = lambda a, ouro=55, **g: {"itens": {p.NA_MAO, p.BOLSA} if ouro == 55 else {"UVLIVR6", p.BOLSA}, "area": a, "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", a), "bau": bau}  # noqa: E731
    return {"antes": z("BG1001", 93), "chegada": z("ID1006", 129), "ficou": z("ID1006", uvouro1=906), "volta": z(p.ROTA["de"], 10999, uvouro1=0, uvb1bag02=0)}


def test_andar():
    """P293 --andar: passa com as tres areas e a missao fechada; os casos falsos reprovam"""
    boa = boa_andar()
    assert p.julgar(boa, "", andar=p.MISSAO) == [] and p.julgar(_boa(), "", andar=p.MISSAO)[0] == "SEM PROVA: a partida nao chegou a area1"
    var = p.MISSAO[0].lower()
    for muda, diz in ((lambda x: x["area2"].update(area="ID1006"), "area2: a equipe esta em ID1006, esperava ID2100"), (lambda x: x["area3"]["cinco"].update(b="ID2100"), "area3: ficaram para tras"),
                      (lambda x: x["andou"]["globais"].update({var: 3}), "andou: a missao BEORN_QUEST esta em 3"), (lambda x: x["volta"]["globais"].update({var: 0}), "volta: a missao BEORN_QUEST esta em 0"),
                      (lambda x: x["area1"]["globais"].update({var: 6}), "nao estava aberta"), (lambda x: x["andou"].update(area="ID2109"), "andou: a equipe esta em ID2109"),
                      (lambda x: x["area1"].update(equipe=5), "area1: 5 na equipe")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, "", andar=p.MISSAO)), diz


def test_andar_no_lua_e_nos_passos():
    x, s = p.lua(p.MISSAO), " ".join(p.passos(True))
    assert all(f"uvC:MoveToArea('{a}')" in x for a in p.AREAS) and x.count('SetGlobal(\\"BEORN_QUEST\\",\\"GLOBAL\\",6)') + x.count('SetGlobal("BEORN_QUEST","GLOBAL",6)') == 1
    assert x.index("MoveToArea('ID1000')") < x.index("MoveToArea('ID1006')") < x.index("uvAcha = {'Para casa'")
    assert s.index("saves:area1,0") < s.index("saves:area3,0") < s.index("saves:andou,0") < s.index("log:UVREF.luth") and "saves:andou,0" not in " ".join(p.passos())
    assert p.paradas(("antes", "chegada", "ficou", "volta"), p.MISSAO) == ("antes", "chegada", "area1", "area2", "area3", "andou", "ficou", "volta")


def boa_nada():
    z = lambda a, ouro, itens=(), **g: {"itens": set(itens), "area": a, "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", a), "bau": {}}  # noqa: E731
    return {"antes": z("BG1001", 93), "chegada": z("ID1006", 129), "ficou": z("ID1006", 906, [n for n, _q in p.DADOS], uvluthv=1), "volta": z(p.ROTA["de"], 10093, ["UVLIVR6"], uvluthf=0)}


def test_nada():
    """P293 --nada: nada no bau, nada do Vale na mochila, o ouro de antes e a recompensa; os casos falsos reprovam"""
    boa = boa_nada()
    assert p.julgar(boa, "", nada=True) == [] and p.julgar(boa, "") != []
    item = p.DADOS[0][0]
    for muda, diz in ((lambda x: x["ficou"].update(bau={(item, 1, 0, 0, 0): 1}), "nada foi deixado, e o bau tem"), (lambda x: x["volta"]["itens"].add(item), "a mochila voltou com o que era do Vale"),
                      (lambda x: x["volta"].update(ouro=10999), "voltou com 10999"), (lambda x: x["ficou"]["globais"].update(uvluthb=1), "o bau foi aberto"),
                      (lambda x: x["ficou"]["globais"].update(uvluthf=1), "pediu a volta"), (lambda x: x["ficou"]["globais"].update(uvluthv=0), "Para casa"),
                      (lambda x: x["volta"]["itens"].discard("UVLIVR6"), "livro"), (lambda x: x["volta"]["cinco"].update(a="ID1006"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, "", nada=True)), diz
    y = copy.deepcopy(boa)
    y["ficou"]["itens"].clear()
    assert p.julgar(y, "", nada=True)[-1].startswith("SEM PROVA")


def test_nada_nao_abre_o_bau():
    x, s = p.lua(nada=True), p.passos(nada=True)
    assert "uvPoe()" not in x.split("uvP = {")[1] and "Não temos nada" in x and x.count('ActionOverride("uvluth1",StartDialogNoSet(Player1))') == 2
    assert "log:UVREF.deposita" not in s and "saves:ficou,0" in s and "saves:volta,0" in s


def test_quem_nao_foi_convidado_fica_na_casa_dele():
    """28/12: sem convidados, Dynaheir e Minsc seguem nas areas deles; so reprova se sairem de la, e com convidados a falta deles continua reprovando"""
    casa = {"DYNAHEIR": "BG5100", "MINSC": "BG4800"}
    boa = {n: z | {"cinco": dict(casa)} for n, z in _boa().items()}
    assert p.julgar(boa, "", 0) == [] and any("0 convidados" in w for w in p.julgar(boa, "", 2))
    for muda in (lambda c: c.update(MINSC="ID1006"), lambda c: c.pop("MINSC")):
        y = copy.deepcopy(boa)
        muda(y["volta"]["cinco"])
        assert any("volta: MINSC nao foi convidado e saiu de BG4800" in w for w in p.julgar(y, "", 0))


def test_andar_ja_passou_por_kuldahar():
    """sem isto a ID2100 abre a tela do capitulo e a partida para (28/12)"""
    x = p.lua(p.MISSAO)
    assert "'Para lugar nenhum'" in x and "'Para lugar nenhum'" not in p.lua()
    grava = 'SetGlobal("IWD_CHAPTER"'
    assert x.index(grava) < x.index("MoveToArea('ID2109')") and grava not in p.lua()


def test_uma_ordem_por_fase_depois_do_bau():
    for venda, n in ((False, 3), (True, 4)):
        g = p.ganhos(venda)
        assert len(g) == n and [ms for ms, _ in g] == [12000] + [600] * (n - 1)
        assert all(x.count("GiveItemCreate") + x.count("GiveGoldForce") == 1 for _, x in g)
        assert [k for k, (_, x) in enumerate(g) if "uvLog('ficou')" in x] == [0]
        e = p.etapas(venda=venda)
        i = e.index(g[0])
        assert e[i:i + n] == g and "uvLog('ficou.')" in e[i + n][1]  # so grava depois da ultima ordem


def test_venda():
    (g, gu), (m, tu) = p.GUARDADO, p.TOMADO
    boa = {"ficou": {"bau": {(g, 0, 0, 0, 0): 1}, "itens": {m}}, "volta": {"itens": set(), "globais": {"uvnorte1": 1, gu.lower(): 99, "uvguarda1": 8}}}
    assert p.a_venda(boa) == []
    for muda, diz in ((lambda x: x["volta"]["globais"].pop(gu.lower()), "iria a venda"), (lambda x: x["volta"]["globais"].update({tu.lower(): 99}), "nao iria a venda"), (lambda x: x["volta"]["globais"].update(uvguarda1=6), "parou no passo 6"),
                      (lambda x: x["volta"]["globais"].update(uvnorte1=5), "SEM PROVA"), (lambda x: x["ficou"].update(bau={}), "SEM PROVA")):
        x = copy.deepcopy(boa)
        muda(x)
        assert any(diz in z for z in p.a_venda(x)), diz
    com, sem = (p.lua(venda=v, convidados=True, familiares=True) for v in (True, False))
    assert com.count(g) == 1 == com.count(m) and g not in sem and com.index("uvLog('fecha.')") < com.index(m)
