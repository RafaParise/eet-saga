"""cada pagina do diario que as conversas escrevem tem um papel no livro, e so uma vez"""
import re
from pathlib import Path

import pytest
from instalar import AQUI
from test_luth1281 import arq, tra
from test_cais import TRA as CAIS
from test_velho import TRA

JOGO = Path.home() / "Jogos/_teste-limpo"


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_toda_pagina_tem_papel(uma_vez, duas_vezes):
    l = arq(uma_vez, "m_uvlivp.lua").decode()
    papel = {int(a): b for a, b in re.findall(r"uvLivroPaginas\[(\d+)\] = \{([^}]*)\}", l)}
    escritas = {int(n) for f in ("dlg/fciwdelm.d", "dlg/uvluth1.d", "dlg/uvcais.d") for n in re.findall(r"JOURNAL @(\d+)", (AQUI / f).read_text(encoding="utf-8"))} | {241}
    t = (AQUI / "lib/paginas.tph").read_text()
    com = dict(re.findall(r"(\d{3}) => ~('[^~]*)~", t))
    assert {int(k) for k in com} == escritas == {n for n in (*TRA, *tra(), *CAIS) if n >= 504 or 400 <= n < 500 or 240 <= n < 250}
    assert len(papel) == len(escritas) and sorted(papel.values()) == sorted(com.values())
    assert arq(duas_vezes, "m_uvlivp.lua").decode().count("univo_vidente") == 1
