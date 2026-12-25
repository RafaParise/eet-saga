import fichas_iwd2 as F


def test_magia_do_item():
    assert F.regra("- Spell Power: Can cast the spell Shield 2/day") == "- Poder Mágico: lança Escudo 2 vezes por dia"


def test_tendencia_e_negacao():
    assert F.regra("- Alignment restricted to lawful neutral, true neutral, and chaotic neutral.") == "- Tendência restrita a Neutro e Ordeiro, Neutro Legítimo e Neutro e Caótico."
    assert F.regra("- May not turn undead.") is None  # fica com a traducao a mao


def test_rotulo_com_numero_e_modo():
    assert F.regra("THAC0: +2 vs. Goblins") == "PACA0: +2 contra goblins"
    assert F.regra("Speed Factor (Melee): 4") == "Fator de Velocidade (corpo a corpo): 4"


def test_desconhecido_nao_sai_pela_metade():
    assert F.regra("Damage: something nobody wrote a rule for") is None
    assert F.regra("I have 3 apples and you have none.") is None
