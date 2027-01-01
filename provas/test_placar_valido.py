import placar_valido as p

NOVO = "UVREF dificuldade 5 legado 1 semdobro {}\nUVREF {}"
VELHO = "UVREF dificuldade 5 legado 1\nUVREF {}"
LUA = "SetPrivateProfileString('Game Options','Suppress Extra Difficulty Damage','{}')"


def test_o_dano_extra_decide_se_a_luta_vale():
    assert p.vale(NOVO.format(0, "x"), None) and not p.vale(NOVO.format(1, "x"), LUA.format(0))
    assert p.vale(VELHO, LUA.format(0)) and not p.vale(VELHO, LUA.format(1)) and not p.vale(VELHO, None)
    assert p.vale(VELHO, "outra coisa") and not p.vale("UVREF dificuldade 5 legado 0 semdobro 0", LUA.format(0))


def test_malavon_que_se_desliga_nao_vale():
    log = NOVO.format(0, "VENCEU em 3 s")
    assert not p.vale(log, None, "iwd1-meio") and p.vale(log, None, "sod-meio") and p.vale(log + '\nSetGlobal("FirstIwIHidden","LOCALS",1)', None, "iwd1-meio")


def test_soma_pastas_e_conta_as_de_fora(tmp_path, capsys):
    def luta(onde, log, lua=None):
        d = tmp_path / onde
        d.mkdir(parents=True)
        (d / "jogo.log").write_text(log)
        if lua:
            (d / "Baldur.lua").write_text(lua)
    luta("a/tob-meio-monk-0", VELHO.format("VENCEU em 3 s"), LUA.format(1))
    luta("a/tob-meio-monk-1", VELHO.format("DERROTA: x"), LUA.format(0))
    luta("b/tob-meio-monk-0", NOVO.format(0, "VENCEU em 3 s"))
    luta("b/tob-meio-fighter-0", NOVO.format(0, "TEMPO"))
    luta("b/outra-coisa", NOVO.format(0, "VENCEU"))
    t, fora = p.juntar([tmp_path / "a", tmp_path / "b"])
    assert fora == 1 and t["tob-meio"]["monk"] == {"V": 1, "D": 1} and t["tob-meio"]["fighter"] == {"T": 1}
    assert p.main([str(tmp_path / "b")]) == 0 and "0 de 1 (1T)" in capsys.readouterr().out
    assert p.main([str(tmp_path / "nada")]) == 2
