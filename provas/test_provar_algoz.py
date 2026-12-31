"""provar_algoz.py: o leitor do registro separa o bonus do dono do ataque de quem apanha, e o defeito do conversor reprova (sem abrir o jogo)"""
import provar_algoz as a

NOMES = [f"N{i:02}" for i in range(12)]
COR = "^0xffbed7d7"


def golpe(nome, dado, hit=0, tipo=0, oport=0, em="X", fere=0):
    return (f"INFO: LUA: UVREF REG  // {COR}{nome}^-: {COR}Roll:{dado} +Luck:0 +SpecialAC:0  +HitMod:{hit}  +Attack of Opportunity:{oport}  +Berserk:0  +Right:3 (+Weapon Bonus 0+Proficiency 3+Effects 0) "
            f"+Invisible:0  +Range:0  +Special Target:{tipo}  +Protections:0 ^- // {COR}{nome}^-: {COR}Roll:4  +DamageMod:0  +Hand bonus:0 (+Proficiency 0) +Strength:0 ^- // {COR}X^-: {COR}{nome} causou {fere} de dano em {em}^-")


def luta(tipos=(2, 0, 2, 2, 2, 0), ganha=(), n=8, fere=(7, 0, 7, 7, 7, 0)):
    """ganha = as duplas em que quem apanha passa a +2 depois do segundo golpe"""
    return "\n".join(golpe(NOMES[2 * i], 5 + k, tipo=tipos[i], em=NOMES[2 * i + 1], fere=fere[i]) + "\n" + golpe(NOMES[2 * i + 1], 3 + k, hit=2 if i in ganha and k > 1 else 0, oport=4 * (k % 2)) for k in range(n) for i in range(6))


def nota(log):
    linhas, falta, erro = a.relata(*a.jogadas(log, set(NOMES)), NOMES)
    return falta, erro, linhas


def test_tudo_certo():
    assert nota(luta())[:2] == (0, 0)


def test_o_defeito_do_conversor_reprova():
    falta, erro, linhas = nota(luta(tipos=(0,) * 6, ganha=(0, 2, 4, 5)))
    assert (falta, erro) == (0, 5) and linhas[1].startswith("certo")


def test_bonus_contra_quem_nao_devia_reprova():
    assert nota(luta(tipos=(2, 2, 2, 2, 2, 0)))[:2] == (0, 1)


def test_dano_da_magia_calado_fora_da_conta_ou_em_quem_nao_devia_reprova():
    assert nota(luta(fere=(7, 0, 7, 7, 0, 0)))[:2] == nota(luta(fere=(3, 0, 7, 7, 7, 0)))[:2] == nota(luta(fere=(7, 0, 7, 7, 7, 5)))[:2] == (0, 1)


def test_golpe_de_menos_nao_e_prova():
    assert nota(luta(n=3))[0] == 6 and nota("")[0] == 6


def test_o_dano_nao_conta_como_jogada():
    joga, dano, acerto = a.jogadas(luta(n=1), set(NOMES))
    assert joga["N00"] == [(5, 2)] and dano[("N00", "N01")] == [7] and acerto["N00"] == 1
