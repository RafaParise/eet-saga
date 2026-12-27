"""medir_experiencia_baixa: a leitura, sem abrir o jogo"""
import medir_experiencia_baixa as m

IGUAL = {k: (223000, 8, 79, 13) for k in (2, 4, 5)}


def test_diz_quem_caiu_quem_ficou_e_o_jeito_que_nao_serve():
    baixou = {4: (73000, 8, 79, 13), 5: (73000, 7, 70, 14), 2: (223000, 8, 79, 13)}
    x = dict(m.comparar({"antes": IGUAL, "baixou": baixou, "dormiu": baixou, "subiu": baixou}))
    assert "ficam" in x["acao AddXPObject negativa"] and "mudou nivel, vida maxima, TAC0" in x["efeito 104 somando negativo"] and x["efeito 104 fixando menos"] is None


def test_cada_parada_tem_o_seu_save():
    assert sum("SaveGame" in x for _, x in m.fases()) == len(m.PARADAS) == sum(x.startswith("saves:") for x in m.passos())
