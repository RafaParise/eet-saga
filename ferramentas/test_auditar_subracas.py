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
