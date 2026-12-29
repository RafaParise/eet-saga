import copy

import provar_cais as p


def test_julgar():
    m = p.m
    bau = {(n, q, 0, 0, 0): 1 for n, q in m.DADOS}
    z = lambda n, itens=(), ouro=900, **g: {"area": p.PARADAS[n], "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", p.PARADAS[n]), "bau": bau, "itens": set(itens)}  # noqa: E731
    boa = {n: z(n) for n in p.PARADAS} | {"antes": z("antes", ouro=93), "ficou": z("ficou", (m.NA_MAO, m.BOLSA)), "volta": z("volta", ("UVLIVR7", m.BOLSA), 10993, uvb2bag02=0)}
    fala = "UVREF OUVIU " + " ".join(p.DE_QUEM_FOI) + "\n"
    log = fala + "UVREF homem 1 UVREF cidade 1"
    assert any("nao disse" in w for w in p.julgar(boa, log[len(fala):])) and any("do outro caso" in w for w in p.julgar(boa, "UVREF OUVIU " + p.NOVO[0] + "\n" + log))
    assert p.julgar(boa, log.replace(fala, "UVREF OUVIU " + " ".join(p.NOVO) + "\n"), nunca=True) == [] and len(p.julgar(boa, log, nunca=True)) == 5
    assert p.julgar(boa, log) == [] and p.julgar({}, "")[0].startswith("SEM PROVA")
    assert any("homem" in w for w in p.julgar(boa, fala + "UVREF cidade 1")) and any("sumiu" in w for w in p.julgar(boa, fala + "UVREF homem 1"))
    for muda, diz in ((lambda x: x["navio"].update(area="AR0406"), "navio: a equipe esta"), (lambda x: x["volta"].update(ouro=10093), "voltou com 10093"), (lambda x: x["guardou"].update(bau={}), "nao esta no caixote"),
                      (lambda x: x["ficou"]["globais"].update(uvluthf2=1), "pediu a volta"), (lambda x: x["volta"]["itens"].add(m.NA_MAO), "nao tomou"), (lambda x: x["volta"]["itens"].discard("UVLIVR7"), "livro"), (lambda x: x["volta"]["cinco"].update(a="IW1000"), "para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, log)), diz


def test_a_volta_sai_do_caixote_e_a_vitoria_e_a_de_verdade():
    x = p.lua()
    assert "OUVIU" in x and x.index("uvFalaSemOuvir = uvFala") > x.index("function uvFala") and "IWTOEET" not in x and 'SetGlobal("SH_LeaveSeveredHand","GLOBAL",1)' in x and p.passos().count(f"clique:{p.CAIXOTE}") == 3
    assert p.FOI in x and p.FOI not in (y := p.lua(True)) and y.count('SetGlobal("UVTEMPO","GLOBAL",0)') == x.count(p.FOI) == 1


MISSAO = ("MISSAO_DE_TESTE", 1, 2)  # o pacote nao da variavel de missao do Icewind Dale 2: o teste usa uma qualquer


def _boa():
    m = p.m
    bau = {(n, q, 0, 0, 0): 1 for n, q in m.DADOS}
    z = lambda n, itens=(), ouro=900, **g: {"area": p.PARADAS[n], "equipe": 6, "ouro": ouro, "globais": g, "cinco": dict.fromkeys("abcde", p.PARADAS[n]), "bau": bau, "itens": set(itens)}  # noqa: E731
    return {n: z(n) for n in p.PARADAS} | {"antes": z("antes", ouro=93), "ficou": z("ficou", (m.NA_MAO, m.BOLSA)), "volta": z("volta", ("UVLIVR7", m.BOLSA), 10993, uvb2bag02=0)}


LOG = "UVREF OUVIU " + " ".join(p.DE_QUEM_FOI) + "\nUVREF homem 1 UVREF cidade 1"


def test_andar():
    """P293 --andar no Icewind Dale 2: tres areas, missao fechada, de volta ao navio; os casos falsos reprovam"""
    boa = _boa()
    var, aberta, fechada = MISSAO
    for i, a in enumerate(p.AREAS, 1):
        boa[f"area{i}"] = copy.deepcopy(boa["navio"]) | {"area": a, "cinco": dict.fromkeys("abcde", a), "globais": {var.lower(): aberta if i == 1 else fechada}}
    boa["andou"] = copy.deepcopy(boa["navio"]) | {"globais": {var.lower(): fechada}}
    boa["volta"]["globais"][var.lower()] = fechada
    assert p.julgar(boa, LOG, andar=MISSAO) == [] and p.julgar(_boa(), LOG, andar=MISSAO)[0] == "SEM PROVA: a partida nao chegou a area1"
    for muda, diz in ((lambda x: x["area1"].update(area="IW1000"), "area1: a equipe esta em IW1000, esperava IW1100"), (lambda x: x["andou"].update(area="IW6006"), "andou: a equipe esta em IW6006"),
                      (lambda x: x["volta"]["globais"].update({var.lower(): aberta}), "volta: a missao MISSAO_DE_TESTE esta em 1"), (lambda x: x["area2"]["cinco"].update(c="IW1100"), "area2: ficaram para tras")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, LOG, andar=MISSAO)), diz
    x, s = p.lua(andar=MISSAO), " ".join(p.passos(True))
    assert all(f"uvC:MoveToArea('{a}')" in x for a in p.AREAS) and x.rindex("uvC:MoveToArea('IW1000')") < x.index("uvAcha = {'Ainda não. Há o que fazer'}")
    assert s.index("saves:navio,0") < s.index("saves:area1,0") < s.index("saves:andou,0") < s.index("foto:fechado ")
    assert p.paradas(MISSAO) == ("antes", "chegada", "guardou", "navio", "area1", "area2", "area3", "andou", "ficou", "volta")


def test_andar_abre_e_fecha_a_missao_de_targos():
    x = p.lua(andar=p.MISSAO)
    abre, fecha = (x.find(f'"Garradun_Quest","GLOBAL",{n}') for n in (1, 3))
    assert -1 < abre < x.find("uvLog('area1.')") < fecha < x.find("uvLog('andou.')")


def test_nada():
    """P293 --nada no Icewind Dale 2: o caixote fechou vazio, e a mochila voltou sem o que era do Vale; os casos falsos reprovam"""
    m = p.m
    boa = {n: copy.deepcopy(z) | {"bau": {}} for n, z in _boa().items()}
    boa["ficou"]["itens"] = {n for n, _q in m.DADOS}
    boa["volta"].update(itens={"UVLIVR7"}, ouro=93 + 900 + m.PREMIO)
    assert p.julgar(boa, LOG, nada=True) == [] and p.julgar(boa, LOG) != []
    y = copy.deepcopy(boa)
    y["volta"]["bau"] = {("BAG02", 0, 0, 0, 0): 1}  # a bolsa da equipe que o caixote toma na volta nao e o que foi deixado
    assert p.julgar(y, LOG, nada=True) == []
    item = m.DADOS[0][0]
    for muda, diz in ((lambda x: x["guardou"].update(bau={(item, 1, 0, 0, 0): 1}), "nada foi deixado, e o caixote tem"), (lambda x: x["volta"]["itens"].add(item), "a mochila voltou com o que era do Vale"),
                      (lambda x: x["volta"].update(ouro=93), "voltou com 93"), (lambda x: x["volta"]["itens"].discard("UVLIVR7"), "livro"), (lambda x: x["ficou"]["globais"].update(uvluthf2=1), "pediu a volta"),
                      (lambda x: x["volta"].update(bau={(item, 1, 0, 0, 0): 1}), "volta: nada foi deixado")):
        y = copy.deepcopy(boa)
        muda(y)
        assert any(diz in w for w in p.julgar(y, LOG, nada=True)), diz
    x = p.lua(nada=True)
    assert "uvPoe()" not in x.split("uvP = {")[1] and m.NA_MAO not in x.split("uvP = {")[1] and "uvLog('caixote.')" in x and "uvLog('fecha.')" in x


def test_espera_o_caixote_e_tira_quem_ataca():
    x, a = p.lua(), p.lua(andar=p.MISSAO)
    assert p.POE in x and "UVGUARDA2" in p.POE and "UVGUARDA1" not in p.POE and "uvK < 90" in p.POE  # com fim
    assert "NearestEnemyOf" not in x and a.count("(NearestEnemyOf(Player1),DestroySelf())") == 2 * len(p.AREAS)
    assert "NearestEnemyOf" not in p.m.lua(p.m.MISSAO)


def test_morto():
    """--morto: ele fica para tras sem area, e na volta esta de pe com a equipe"""
    boa = _boa()
    boa["ficou"]["area"] = "NO_AREA"
    assert p.julgar(boa, LOG, morto=True) == [] and p.julgar(_boa(), LOG, morto=True)[0].startswith("SEM PROVA")
    caido = copy.deepcopy(boa)
    caido["volta"]["area"] = "NO_AREA"
    assert any(z.startswith("volta: a equipe esta em NO_AREA") for z in p.julgar(caido, LOG, morto=True))
    x = p.lua(morto=True)
    assert x.count("ActionOverride(Player1,Kill(Myself))") == 1 and x.index("'navio.'") < x.index("Player1,Kill(") < x.index("uvAcha = {'Ainda não. Há o que fazer'}") and "Player1,Kill(" not in p.lua()
