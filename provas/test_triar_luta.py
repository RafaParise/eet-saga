"""triar_luta.py: cada linha cai no grupo certo (sem jogo)"""
import pytest

import triar_luta as m

MUDO = "Raio\n\nEsta criatura pode usar este poder uma vez a cada 8 segundos."


@pytest.mark.parametrize("campo,diz,fei,texto,certo", [
    ("dano e cura", "não diz", "spin695", "Não Detecção\n...", "outro"), ("outro feitiço", "o texto é o de Armar Armadilhas", "spcl412", "Armar Armadilhas\n...", "motivo"),
    ("dano e cura", "não diz", "spin989", MUDO, "mudo"), ("dano e cura", "8d6", "iwpr717", "Destruição\n\nCausa 8d6.", "numero"), ("estado", "não fala em cura", "spcl612", "Lobo\n\nDano: 1d8", "calado"),
    ("dano e cura", "1d8", "uvss05a", "CURA LUNAR\nRecupera 1d8", "motivo")])
def test_grupo(campo, diz, fei, texto, certo):
    assert m.grupo(campo, diz, fei, texto, {"spin695": "Não Detecção", "spcl412": "Armar Armadilhas"})[0] == certo


def test_o_prefixo_mais_longo_vale():
    assert m.prefixo("uvss05a", {"uv": 1, "uvss05": 2}) == "uvss05" and m.prefixo("spin1", {"uv": 1}) is None


def test_nenhum_feitico_em_dois_lugares():
    assert not [n for n in m.NUMERO if m.prefixo(n, m.MOTIVO)]
