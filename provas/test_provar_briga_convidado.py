"""o julgamento e o roteiro do provar_briga_convidado.py, sem abrir o jogo"""
import copy
from pathlib import Path

import provar_briga_convidado as b

EQUIPE = dict.fromkeys("A B C D E EDWIN".split())
BOM = {"antes": {"equipe": EQUIPE, "daqui": {}}, "boo": {"equipe": EQUIPE, "daqui": {"MINSC": {"ea": 255}, "VICONIA": {"ea": 3}}},
       "fim": {"equipe": EQUIPE, "daqui": {"VALYGAR": {"ea": 128}, "VICONIA": {"ea": 128}}}}
LOG = """UVREF estado dois modo ffffffff [1 classe 0 retrato MINSCM nome Minsc] [2 classe 0 retrato NVICONM nome Viconia]
UVREF estado boo modo ffffffff [2 classe 3 retrato NVICONM nome Viconia]
UVREF estado tres modo ffffffff [2 classe 3 retrato NVICONM nome Viconia] [3 classe 0 retrato NVALYGAM nome Valygar]
UVREF estado drow modo ffffffff saiu 1
UVREF voltou ao mundo
"""


def test_tudo_certo():
    assert b.comparar(BOM, LOG) == []


def test_inimigo_que_continua_convidado_reprova():
    s = copy.deepcopy(BOM)
    s["boo"]["daqui"]["MINSC"]["ea"] = 3
    assert len(b.comparar(s, LOG)) == 1
    assert len(b.comparar(BOM, LOG.replace("estado boo modo ffffffff", "estado boo modo ffffffff [1 classe 0 retrato MINSCM nome Minsc]"))) == 1


def test_equipe_que_perde_gente_e_tela_presa_reprovam():
    s = copy.deepcopy(BOM)
    s["fim"]["equipe"] = {"A": None}
    assert len(b.comparar(s, LOG)) == 1
    assert len(b.comparar(BOM, LOG.replace("voltou ao mundo", ""))) == 1


def test_fases_com_nome_unico_e_acoes_de_verdade():
    nomes = [n for n, *_ in b.fases()]
    assert len(nomes) == len(set(nomes))
    assert all(f"saves:{x}," in " ".join(b.passos()) for x in b.PARADAS)
    jogo = Path.home() / "Jogos/_prova-congelada"
    if jogo.is_dir():
        from lojas_itens import Leitor
        for _q, dlg, n in b.BRIGAS.values():
            assert "leaveparty" in b.sd.saida_de(Leitor(jogo), dlg, n)[1].lower()
