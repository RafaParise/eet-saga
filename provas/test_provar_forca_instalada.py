"""o 2280 com os itens da copia (P342), sem jogo"""
import provar_forca_instalada as p


def certos():
    return [[{"Roll": 3, "Missile": c[5], "Strength": c[6], "Proficiency": 1}] * 5 for c in p.CASOS]


def test_tudo_certo_e_a_forca_antiga_reprova():
    assert p.relata(certos())[1:] == (0, 0)
    v = certos()
    v[0] = [{"Roll": 3, "Strength": 14}] * 5  # sem o 2280: a adaga arremessada soma a Forca toda
    assert p.relata(v)[1:] == (0, 1)


def test_bonus_de_longe_no_golpe_de_mao_reprova_e_golpe_de_menos_nao_conta():
    v = certos()
    v[1] = [{"Roll": 3, "Strength": 14, "Missile": 4}] * 5
    v[2] = v[2][:2]
    assert p.relata(v)[1:] == (1, 1)


def test_um_golpe_diferente_no_meio_reprova():
    v = certos()
    v[7] = [*v[7], {"Roll": 1, "Missile": 0, "Strength": 0}]
    assert p.relata(v)[2] == 1


def test_a_cena_usa_a_habilidade_certa():
    x = " ".join(y for _, y in p.fases(lambda y: y, [("uvza00", (1, 1))]))
    assert 'ActionOverride("uvza01",SelectWeaponAbility(SLOT_WEAPON0,1))' in x and 'ActionOverride("uvza00",SelectWeaponAbility(SLOT_WEAPON0,0))' in x
    assert len(p.CASOS) <= min(len(p.m.LUGARES), len(p.w.NOMES))
