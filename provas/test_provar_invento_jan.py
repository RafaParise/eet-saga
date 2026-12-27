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
    assert f.index("CreateCreature") < f.index("JoinParty") < f.index("JumpToObject(Player1)") < f.index("AddXPObject") < f.index("jan na equipe")


def test_a_inteligencia_da_equipe_fica_ligada():
    """27/12: desligada, o roteiro do Jan nao roda e a prova culparia o jogo pelo silencio"""
    f = " ".join(x for _, x in m.fases())
    assert "if not game:GetPartyAI() then game:ToggleAI()" in f and "if game:GetPartyAI()" not in f


def test_a_espera_longa_vem_antes_do_depois_da_cena():
    f = m.fases()
    i = next(i for i, (_, x) in enumerate(f) if "jan na equipe" in x)
    assert f[i][0] == 70000 and "depois da cena" in f[i + 1][1]  # o tempo e o que se espera DEPOIS da linha


def test_distancia_sai_do_save():
    import struct
    g = bytearray(0x1000)
    struct.pack_into("<II", g, 0x20, 0x100, 2)
    for i, (x, nome) in enumerate(((10, b"HEROI"), (3010, b"Jan"))):
        o, c = 0x100 + 0x160 * i, 0x500 + 0x400 * i
        struct.pack_into("<H", g, o + 2, i)
        struct.pack_into("<II", g, o + 4, c, 0x400)
        struct.pack_into("<HH", g, o + 0x20, x, 50)
        g[c + 0x280:c + 0x280 + len(nome)] = nome
    assert m.distancia(bytes(g)) == 3000
    assert [x[1] for x in m.equipe(bytes(g))] == [b"HEROI", b"JAN"]


def test_conversa_antes_da_marca_conta():
    fala = "menu Push WORLD_DIALOG\nUVREF responde x\n"
    assert m.julgar("UVREF ia true\n" + fala * 2 + "UVREF jan na equipe\nUVREF depois da cena\nUVREF fim\n", JAN)[0] == 0
    assert m.julgar(fala + "UVREF ia true\nUVREF jan na equipe\nUVREF depois da cena\nUVREF fim\n", JAN)[0] == 2  # conversa de antes da prova nao conta
