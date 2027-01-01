"""os dois sentidos: efeito calado no texto e promessa sem efeito"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_subracas as a

TEXTO = "Conversa.\n\nVantagens:\n +1 Carisma\n Indetectabilidade; +1 bônus racial em todas as jogadas de salvamento\n\nDesvantagens:\n nenhuma\n"
CERTO = [(6, 1, 0, "", 0), (69, 0, 0, "", 0), (325, 1, 0, "", 0)]


def test_certo():
    assert a.comparar(CERTO, TEXTO) == []


def test_promessa_sem_efeito():
    assert a.comparar([CERTO[0], CERTO[2]], TEXTO) == ["o texto diz e o arquivo nao faz: Indetectabilidade"]


def test_efeito_calado():
    assert len(a.comparar([*CERTO, (108, -2, 0, "", 0)], TEXTO)) == 1


def test_opcode_desconhecido_acusa():
    assert "SEM REGRA opcode 999" in a.comparar([*CERTO, (999, 1, 1, "", 0)], TEXTO)[0]


def test_cada_raca_inimiga_tem_de_estar_no_texto():
    efeitos = [(178, 143, 4, "", 1), (178, 112, 4, "", 1), (219, 5, 3, "", 2)]
    texto = "Vantagens:\n +1 nas jogadas de ataque contra orcs e kobolds\n +2 na Classe de Armadura contra gigantes\n\nDesvantagens:\n nenhuma\n"
    assert a.comparar(efeitos, texto) == []
    assert "orcs" in a.comparar(efeitos, texto.replace("orcs e ", ""))[0]


def test_contra_gigantes_vale_2_seja_qual_for_o_numero_escrito():
    texto = "Vantagens:\n +2 na Classe de Armadura contra gigantes\n"
    assert a.comparar([(219, 5, 3, "", 4)], texto) == [] and a.comparar([(219, 5, 3, "", 4)], texto.replace("+2", "+4"))


def test_resistencia_por_nivel_e_passo():
    texto = "Vantagens:\n 20% Resistência à Magia, mais 5% por nível acima do 3º, até 50%\n Passo mais rápido: +1\n"
    efeitos = [(272, 6, 3, "UVSVRM", 0), (166, 20, 0, "", 0), (176, 1, 0, "", 0)]
    assert a.comparar(efeitos, texto) == []
    assert a.comparar(efeitos[1:], texto) == [] and len(a.comparar(efeitos, texto.replace(", mais 5% por nível acima do 3º, até 50%", ""))) == 1


def test_passo_ligeiro_do_meio_elfo_do_bosque():
    texto = "Vantagens:\n Passo Ligeiro 1/dia\n +5 Mover-se em Silêncio\n"
    efeitos = [(171, 0, 0, "UVPASSO", 0), (59, 5, 0, "", 0)]
    assert a.comparar(efeitos, texto) == [] and len(a.comparar(efeitos[1:], texto)) == 1


def test_linha_repetida():
    import auditar_subracas as a
    assert a.repetidas("Vantagens:\n- x\n\n\n- y") == []
    assert a.repetidas("- Reputação: -2\n- y\n  - Reputação: -2\n") == ["linha repetida: - Reputação: -2"]


def test_poder_com_codigo_novo_vale_pelo_nome():
    """leva 21: a juncao das magias iguais trocou SRSVMIM por OHBWI212"""
    import auditar_subracas as a
    poder, texto = [(171, 0, 0, "OHBWI212", 0)], "Vantagens:\n- Imagem de Espelho 1/dia"
    assert a.comparar(poder, texto, {"OHBWI212": "Imagem de Espelho"}) == []
    assert a.comparar(poder, texto, {"OHBWI212": "Desfoque"}) and "SEM REGRA" in a.comparar(poder, texto)[0]
