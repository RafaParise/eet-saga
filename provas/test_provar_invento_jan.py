"""provar_invento_jan.py: o julgamento, com registro de mentira; a partida e a prova de verdade."""
import provar_invento_jan as m

BOM = "UVREF jan na equipe\nmenu Push WORLD_DIALOG\nUVREF responde x\nmenu Push WORLD_DIALOG\nUVREF depois da cena\nUVREF pausa\nUVREF fim\n"
JAN = b"..J#JanBol.."


def test_cena_inteira_passa():
    assert m.julgar(BOM, JAN)[0] == 0


def test_o_relato_reprova():
    s, diz = m.julgar(BOM.split("UVREF depois")[0], None)
    assert s == 1 and "prendeu depois de: a conversa" in diz


def test_sem_conversa_e_sem_prova():
    assert m.julgar("UVREF jan na equipe\nUVREF depois da cena\nUVREF fim\n", JAN)[0] == 2
    assert m.julgar(BOM + "UVREF ERRO x\n", JAN)[0] == 2


def test_pega_conta_habilidade_e_segunda_conversa():
    assert "sobrou conta" in m.julgar(BOM.replace("UVREF fim", "UVREF divida 1 x\nUVREF fim"), JAN)[1]
    assert "nao deu a habilidade" in m.julgar(BOM, b"")[1]
    assert "nao esta no save" in m.julgar(BOM, None)[1]
    assert "2a conversa" in m.julgar(BOM.replace("menu Push WORLD_DIALOG\nUVREF depois", "UVREF depois"), JAN)[1]


def test_o_jan_entra_antes_da_experiencia():
    f = " ".join(x for _, x in m.fases())
    assert f.index("CreateCreature") < f.index("JoinParty") < f.index("AddXPObject") < f.index("jan na equipe")


def test_a_inteligencia_da_equipe_fica_ligada():
    """27/12: desligada, o roteiro do Jan nao roda e a prova culparia o jogo pelo silencio"""
    f = " ".join(x for _, x in m.fases())
    assert "if not game:GetPartyAI() then game:ToggleAI()" in f and "if game:GetPartyAI()" not in f
