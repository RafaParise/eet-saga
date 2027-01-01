"""2230: so escreve o que falta em cada poder, o conferidor ve o que ficou diferente, e entra na ordem certa. O WeiDU de verdade roda na montagem da copia."""
import re
import struct
from pathlib import Path

import pytest

import poderes_com_texto as p

T = {"a": dict(classe="poder", quem=["X"], muda=["nome", "texto", "icone"], nome="Golpe", icone="spwi112c", texto="Golpe\n\nTipo: poder"),
     "b": dict(classe="poder", quem=["X"], muda=["texto"], nome="Outro", icone="x", texto="Outro\n\nfaz"), "c": dict(classe="peca", parte_de=["a"])}
FALAS = {1: "Golpe", 2: "Golpe\r\n\r\nTipo: poder", 3: "Outro\n\nfaz", 9: "Velho"}


def spl(nome, desc, icone):
    b = bytearray(0x72)
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<i", b, 0x50, desc)
    b[0x3A:0x42] = icone.encode().ljust(8, b"\0")
    return bytes(b)


def test_so_escreve_o_que_falta():
    t = p.tph(T)
    assert t.count("COPY_EXISTING") == 2 and t.count("SAY NAME1") == 1 and t.count("SAY UNIDENTIFIED_DESC") == 2 and t.count("WRITE_ASCIIE 0x3a ~SPWI112C~ #8") == 1
    with pytest.raises(ValueError):
        p.tph({"a": {**T["a"], "nome": "til ~"}})


def test_o_conferidor_ve_cada_falta():
    certo = {"a": spl(1, 2, "SPWI112C"), "b": spl(9, 3, "")}
    assert p.diferencas(T, certo.get, FALAS.get) == []  # o nome do b nao era do componente
    assert len(p.diferencas(T, {**certo, "a": spl(9, 3, "")}.get, FALAS.get)) == 3 and len(p.diferencas(T, {"b": certo["b"]}.get, FALAS.get)) == 1


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', (Path(__file__).with_name("instalar_na_prova.sh")).read_text(encoding="utf-8"))[1].split()
    assert o.index("2190") < o.index("2230") < o.index("2250")  # o 2250 olha quem ficou sem nome


def test_poder_que_o_2260_consertou_tem_nome(monkeypatch):
    """a 6c parou em 'iwin996: sem nome' (29/12): a aura passou a queimar e a lista do nucleo nao a conhecia; o que o nucleo escrever vale mais"""
    import poderes_textos as pt
    vistos = []
    monkeypatch.setattr(pt, "ler", lambda j: {})
    monkeypatch.setattr(pt, "base", lambda j: {})
    monkeypatch.setattr(pt, "montar", lambda J, f, N: (vistos.append(N), ({}, []))[1])
    p.levantar("x")
    assert vistos[0]["iwin996"]["nome"] == vistos[0]["idin996"]["nome"]
    monkeypatch.setitem(p.NOSSOS, "idin996", {"nome": "errado"})
    p.levantar("x")
    assert vistos[1]["idin996"]["nome"] == "Aura de Fogo"


def test_o_2500_escreve_por_cima():
    t = 'ACTION_FOR_EACH p IN a b BEGIN\n  LAF uv_dura INT_VAR de = 9 para = 12 STR_VAR poder = EVAL ~%p%~ velho = ~9 segundos~ novo = ~2 rodadas~ END\nEND\nLAF uv_dura INT_VAR de = 2 para = 1 STR_VAR poder = c END\n' \
        'ACTION_IF x THEN BEGIN\n  COPY_EXISTING ~d.spl~ ~override~\n    SAY 0x08 @1\n    SAY 0x50 @2\n  BUT_ONLY\nEND\n'
    r = p.depois({"a": {"texto": "Dura 9 segundos"}, "c": {"texto": "Dura 9 segundos"}, "d": {"nome": "x", "texto": "y"}}, t, {1: "Sopro", 2: "frio"}.get)
    assert (r["a"]["texto"], r["c"]["texto"], r["d"]) == ("Dura 2 rodadas", "Dura 9 segundos", {"nome": "Sopro", "texto": "frio"})


def test_descricao_reescrita_pelo_2800_sai_desta_regua_e_o_nome_fica():
    casos = [{"destino": "texto", "feiticos": ["A"]}, {"destino": "motivo", "feiticos": ["b"]}]
    r = p.sem_os_do_2800(T, casos)
    assert (r["a"]["muda"], r["b"]["muda"], r["c"]) == (["nome", "icone"], ["texto"], T["c"]) and T["a"]["muda"] == ["nome", "texto", "icone"]
