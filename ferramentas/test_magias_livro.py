"""magias_livro.py: leitura do quadro e das unidades, sem jogo nem internet"""
import magias_livro as m

PAGINA = "{{Infobox Spells\n| name = Bless{{br}}(Reversible)\n| source = [[Player's Handbook]] page 252\n| level = 1\n| school = Conjuration/Summoning\n| castingTime = 1 rd.\n| duration = 6 rds.\n| save = None\n}}\nUpon"


def test_quadro_e_livro():
    q = m.quadro(PAGINA)
    assert q["level"] == "1" and q["source"] == "Player's Handbook page 252"
    v = m.do_livro(q)
    assert v == {"círculo": 1, "escola": {"conjuration"}, "tempo": None, "duração": (6, 0), "salvamento": "nenhum"}


def test_duracao_nas_duas_linguas():
    assert m.duracao("1 turno/nível") == m.duracao("1 turn/level") == (0, 10)
    assert m.duracao("3 rodadas + 1 rodada/nível") == m.duracao("3 rds. + 1 rd./level") == (3, 1)
    assert m.duracao("4 rds. + 1 rd./2 levels") == (4, 0.5)
    assert m.duracao("Instantâneo") == m.duracao("Instantaneous") == "instante"
    assert m.duracao("Especial") is None and m.duracao("1d4 rds.") is None
    assert m.duracao("1 rodada por nível") == (0, 1)


def test_salvamento_e_escola():
    assert m.salva("Neg.") == m.salva("Anula") == "anula"
    assert m.salva("½") == m.salva("1/2") == "metade"
    assert m.salva("Especial") is None
    assert "evocation" in m.escolas("Invocation/Evocation (Fire)")


def test_sem_numero_nao_acusa():
    livro = {"círculo": 3, "escola": {"evocation"}, "tempo": 3, "duração": None, "salvamento": "metade"}
    jogo = {"círculo": 3, "escola": "alteration", "tempo": 5, "duração": (1, 0), "salvamento": None}
    assert m.comparar(jogo, livro) == ["escola", "tempo"]


def test_casar_prefere_a_mesma_classe():
    p = {"Wizard": {"haste": "Haste (Wizard Spell)"}, "Priest": {"bless": "Bless (Priest Spell)"}}
    assert m.casar("Haste", 1, p) == ("Haste (Wizard Spell)", True)
    assert m.casar("Bless", 1, p) == ("Bless (Priest Spell)", False)
    assert m.casar("Nada", 2, p) == (None, False)


def test_nome_da_magia_de_mod_vem_do_simbolo():
    assert m.nomes_ids("2323 WIZARD_ICE_LANCE\n1419 CLERIC_STATIC_CHARGE\n3001 INNATE_X\n") == {"spwi323": "Ice Lance", "sppr419": "Static Charge"}


def test_o_raio_faz_parte_do_nome():
    assert m.norm("Protection From Evil, 10' Radius") == m.norm("Protection from Evil, 10-Foot Radius (Priest Spell)") != m.norm("Protection from Evil")
    assert m.norm("Silence, 15' Radius") == m.norm("Silence, 15 foot radius")


def test_mesmo_nome_outra_magia():
    assert m.homonima({"círculo": 1}, {"círculo": 5}, "Dragon Magazine 200")
    assert not m.homonima({"círculo": 2}, {"círculo": 1}, "Player's Handbook page 142")
    assert not m.homonima({"círculo": 5}, {"círculo": 5}, "Dragon Magazine 200")
    assert m.norm("Spell Shield") != m.norm("Shield (Wizard Spell)")
