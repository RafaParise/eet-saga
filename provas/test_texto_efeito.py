import json
import re
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texto_efeito as t

JOGO = Path.home() / "Jogos/_prova-iwd2ui"
com_jogo = pytest.mark.skipif(not JOGO.is_dir(), reason="sem o jogo neste aparelho")
CASOS = json.loads(t.MOTIVOS.read_text(encoding="utf-8"))
FICHA = "Raio\n(Evocação)\n\nNível: 3\nAlcance: 21 metros\nDuração: Instantânea\nÁrea de Efeito: Especial\n\nCausa dano."


@pytest.mark.parametrize("s,nv,certo", [("3 turnos", 5, 180), ("1 rodada/nível", 9, 54), ("6 rodadas + 1 rodada/nível (máximo de 24 rodadas)", 20, 144), ("6 rodadas + 1 rodada/nível (máximo de 24 rodadas)", 7, 78),
                                        ("5 rodadas/nível (máximo de 9 turnos)", 20, 540), ("Permanente", 1, float("inf")), ("Instantânea", 1, 0), ("Especial", 1, None)])
def test_duracao(s, nv, certo):
    assert t.duracao(s, nv) == certo


def test_requer_no_fim_nao_apaga_a_explicacao():
    assert "10 por 1 rodada" in t.corpo("Furacão\n\nAtaques mudam para 10 por 1 rodada.\n\nRequer: Ataque")


def test_destino_so_vale_para_os_mesmos_numeros():
    c = {"campo": "alcance", "feiticos": ["spwi308"], "texto": "21 metros", "arquivo": "30 metros", "destino": "motivo", "por": "x"}
    la = lambda arq: ("alcance", "Raio", "21 metros", arq, ["spcl722", "spwi308"], None)  # noqa: E731
    assert t.com_destino([la("30 metros")], [c])[0][1] is c
    assert t.com_destino([la("12 metros")], [c])[0][1] is None


def test_corrigido():
    c = {"campo": "alcance", "novo": "30 metros", "troca": [["Causa dano", "Causa muito dano"]], "junta": "Só atinge os inimigos do lançador."}
    x = t.corrigido(FICHA, c)
    assert "Alcance: 30 metros\n" in x and "muito dano" in x and x.endswith("do lançador.") and t.corrigido(x, c) == x
    with pytest.raises(ValueError):
        t.corrigido(FICHA, {"campo": "teste", "novo": "Nenhuma"})
    with pytest.raises(ValueError):
        t.corrigido(FICHA, {"campo": "teste", "troca": [["não existe", "nada"]]})


def test_todo_caso_tem_destino_motivo_e_correcao():
    for c in CASOS:
        assert c["destino"] in t.DESTINOS and len(c["por"]) > 15, c
        assert (c["destino"] == "texto") == bool(c.get("novo") or c.get("troca") or c.get("junta")), c


def test_os_buracos_de_31_12():
    """a Rajada Psionica e o Prender a Alma passaram: o teste sem a palavra contra, o ajuste achado em outro numero, a resistencia a magia e o botao de escolha"""
    m = {"resiste": {"contra morte"}, "metade": False}
    assert t.ve_teste({"jogada de salvamento": "Sopro anula"}, "x", m) and not t.ve_teste({"jogada de salvamento": "Morte com -5 anula"}, "x", m)
    fx = [{"op": 45, "sv": 1, "sb": -4}]
    assert t.ve_ajuste("Fica atordoado por 4 rodadas.", fx) and not t.ve_ajuste("Jogada de Salvamento: Feitiço com -4 anula", fx)
    d = bytearray(0x72 + 40 + 48)
    struct.pack_into("<I", d, 0x6A, 0x72 + 40)
    struct.pack_into("<HH", d, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<HB", d, 0x72 + 40, 45, 2)
    diz = "A resistência à magia não afeta este feitiço."
    assert t.ve_rm(diz, d, 0x72) is None
    d[0x72 + 40 + 13] = 1
    assert t.ve_rm(diz, d, 0x72) and t.ve_rm("A resistência à magia pode deter o feitiço.", d, 0x72) is None and t.ve_rm("Causa dano.", d, 0x72) is None
    assert t.so_entrega([{"op": 171}, {"op": 214}, {"op": 50}]) and not t.so_entrega([{"op": 171}, {"op": 12}])


@com_jogo
def test_a_correcao_do_texto_fecha_a_diferenca():
    """aplica na memoria todas as correcoes de cada feitico e compara de novo: a linha tem de sumir"""
    from lojas_itens import Leitor
    l = Leitor(JOGO)
    ids, porf, erros = t.f.projeteis(l), {}, []
    for c in CASOS:
        if c["destino"] == "texto":
            for n in c["feiticos"]:
                porf.setdefault(n, []).append(c)
    for n, cs in porf.items():
        x = t.g.descricao(l, n)
        try:
            for c in cs:
                x = t.corrigido(x, c)
        except ValueError as e:
            erros.append((n, str(e)))
            continue
        resta = t.comparar(l, ids, n, x)
        erros += [(n, c["campo"], resta[c["campo"]]) for c in cs if c["campo"] in resta]
    assert not erros, "\n".join(map(str, erros))


@com_jogo
def test_nenhuma_linha_sem_destino():
    linhas, total = t.levantar(JOGO)
    assert total > 700 and not [k[:5] for k, c in t.com_destino(linhas, CASOS) if c is None]
