#!/usr/bin/env python3
"""Decisao so vale para o achado que ela decidiu; achado novo reprova."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_de_usar_decididos as d  # noqa: E402


def test_abertos():
    itens = [("a", "CERTO", "A"), ("b", "IGUAL", "B"), ("c", "SEM EFEITO", "C"), ("d", "SO VISTA", "D")]
    assert d.abertos(itens, {"b": "IGUAL|x"}) == ([("c", "SEM EFEITO", "C")], [])
    assert d.abertos(itens, {"b": "DOMINADO|x", "c": "SEM EFEITO|x", "a": "IGUAL|x"}) == ([("b", "IGUAL", "B")], ["a"])


def test_motivos_escritos():
    for n, m in json.loads(d.MOTIVOS.read_text(encoding="utf-8")).items():
        a, motivo = m.split("|", 1)
        assert n == n.lower() and a in ("IGUAL", "LOGRO", "DOMINADO") and len(motivo) > 40
