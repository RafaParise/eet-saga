"""provar_prisao_candlekeep.py: o julgamento, com registro de mentira; a partida e a prova de verdade."""
import provar_prisao_candlekeep as m

BOM = "UVREF diante do guarda\nUVREF acusada\nmenu Push WORLD_DIALOG\nUVREF responde Tudo bem, eu me rendo.\nUVREF depois da cena\nUVREF fim\n"


def test_presa_e_na_cela_passa():
    assert m.julgar(BOM, "bg2631")[0] == 0


def test_o_relato_reprova():
    s, diz = m.julgar("UVREF acusada\nnao veio no log: x (o jogo morreu)\n", None)
    assert s == 1 and "antes de a conversa" in diz
    assert "durante a prisao" in m.julgar(BOM.split("UVREF depois")[0] + "(o jogo morreu)", None)[1]
    assert m.julgar("(o jogo morreu)", None)[0] == 2  # caiu antes da acusacao: nao e este defeito


def test_prende_conta_e_lugar():
    assert m.julgar(BOM.split("UVREF depois")[0], None)[0] == 1
    assert "sobrou conta" in m.julgar(BOM.replace("UVREF fim", "UVREF divida 1 x\nUVREF fim"), "BG2631")[1]
    assert "nao na cela" in m.julgar(BOM, "BG2626")[1]


def test_sem_conversa_ou_sem_rendicao_e_sem_prova():
    assert m.julgar("UVREF acusada\nUVREF fim\n", "BG2631")[0] == 2
    assert m.julgar(BOM.replace("Tudo bem, eu me rendo.", "Morra!"), "BG2631")[0] == 2


def test_a_acusacao_vem_depois_de_a_equipe_chegar():
    f = " ".join(x for _, x in m.fases())
    assert f.index("LeaveAreaLUA") < f.index("JumpToPoint") < f.index("Criminal")


def test_viagem_cortada_e_dita():
    calado = "UVREF acusada\nUVREF fim\n"
    assert "a viagem falhou" in m.julgar(calado, "BG2600")[1] and "a viagem falhou" not in m.julgar(calado, "BG2626")[1]
    assert next(ms for ms, x in m.fases() if "LeaveAreaLUA" in x) >= 12000


def test_cada_um_viaja_pelo_nome_e_antes_do_capitulo_6():
    """27/12: o capitulo 6 dispara a emboscada do ogro onde a equipe esta; quem luta nao viaja e a prova saia 'sem prova'"""
    viagem = next(x for _, x in m.fases() if "LeaveAreaLUA" in x)
    assert all(f'ActionOverride(Player{i},LeaveAreaLUA("{m.AREA}"' in viagem for i in range(1, 7))
    assert viagem.rindex("LeaveAreaLUA") < viagem.index('SetGlobal("Chapter"')
    assert not any("MoveToArea" in x for _, x in m.fases())


def test_a_equipe_espera_onde_nasce_quem_prende():
    """27/12: a area cria os WATCH6 em pontos fixos; o WATCH de ronda nao prende ninguem"""
    assert abs(m.PONTO[0] - 4031) < 60 and abs(m.PONTO[1] - 1308) < 60


def test_libertada_pelo_tethtoril_tambem_passa():
    s, diz = m.julgar(BOM, "BG2613")
    assert s == 0 and "libertou" in diz
