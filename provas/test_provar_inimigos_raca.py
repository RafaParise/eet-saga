import provar_inimigos_raca as i

QUEM = [f"N{chr(97 + k)}" for k in range(len(i.casos()))]


def linha(n, um, dois):
    return f"UVREF CAIXA ^0xffbed7d7{n}^-: ^0xffbed7d7Roll:3 +Luck:0 +SpecialAC:0  +Right:1 (+Racial 0+Effects 0) +Special Target:{um}  +Protections:{dois} ^-\n"


def log(muda=()):
    return "".join(linha(n, *dict(muda).get(k, quer)) * i.MINIMO for k, (n, (*_, quer)) in enumerate(zip(QUEM, i.casos())))


def certos(texto):
    return [ok for ok, _ in i.julgar(i.ler(texto), QUEM)]


def test_como_a_regra():
    assert set(certos(log())) == {True}


def test_sem_o_conserto_reprova_so_quem_tem_bonus():
    com = [k for k, (*_, quer) in enumerate(i.casos()) if quer != (0, 0)]
    assert [k for k, ok in enumerate(certos(log({k: (0, 0) for k in com}))) if not ok] == com


def test_bonus_contra_quem_nao_e_da_lista_reprova():
    k = next(k for k, z in enumerate(i.casos()) if z[0].endswith("escudo ataca humano"))
    assert [j for j, ok in enumerate(certos(log({k: (1, 0)}))) if not ok] == [k]


def test_linha_de_dano_nao_conta_e_falta_e_falta():
    assert i.ler("UVREF CAIXA ^0xffbed7d7Na^-: ^0xffbed7d7Roll:2  +DamageMod:0  +Special Bonus:0 ^-") == {}
    assert set(certos("")) == {None}
