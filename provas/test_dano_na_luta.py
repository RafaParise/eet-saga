import dano_na_luta as d

D = "INFO: LUA: UVREF DIARIO "


def test_conta_as_duas_formas_e_para_no_fim():
    r = d.luta([D + "Chefe: Abdel causou 38 de dano em Chefe", D + "Servo: Sofre 10 de dano corte de Abdel (9 de dano resistido)", D + "Servo: Sofre 7 de dano fogo de Abdel",
                D + "Abdel: Sofreu 54 de dano corte de Chefe (23 de dano bônus)", D + "Abdel: Roll:8 +Luck:0 +HitMod:3", D + "Abdel: Roll:8 +DamageMod:3", D + "Abdel: Arma Sem Efeito", D + "Abdel: *Bebe.*",
                "INFO: LUA: UVREF DERROTA: o protagonista morreu", D + "Chefe: Abdel causou 99 de dano em Chefe"])
    assert r == {"fim": "DERROTA", "causou": 55, "levou": 54, "maior": 54, "ataques": 1, "sem_efeito": 1, "goles": 1, "acertos": 1, "feridas": 2}


def test_o_dos_outros_nao_conta():
    r = d.luta([D + "Chefe: Clerigo causou 38 de dano em Chefe", D + "Chefe: Sofre 5 de dano corte de Abdel Segundo", D + "Clerigo: Sofreu 9 de dano corte de Chefe", D + "Clerigo: *Bebe.*"])
    assert not any(v for v in r.values()) and r["fim"] is None


def test_luta_sem_fim_ou_sem_registro_sai_2(tmp_path):
    assert d.main([str(tmp_path)]) == 2
    (tmp_path / "jogo.log").write_text(D + "Abdel: *Bebe.*\n")
    assert d.main([str(tmp_path)]) == 2
    (tmp_path / "jogo.log").write_text("UVREF VENCEU em 9 s\n")
    assert d.main([str(tmp_path)]) == 0


def test_acerto_que_a_pele_de_pedra_come_nao_e_ferida_e_fogo_nao_conta():
    r = d.luta([D + "Abdel: Roll:8 +DamageMod:0"] * 3 + [D + "Ashatiel: Sofre 15 de dano esmagamento de Abdel (4 de dano resistido)", D + "Ashatiel: Sofre 4 de dano fogo de Abdel"])
    assert (r["acertos"], r["feridas"], r["causou"]) == (3, 1, 19)
