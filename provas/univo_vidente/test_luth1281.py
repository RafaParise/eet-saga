"""Luth de 1281: o texto e o aprovado, palavra por palavra; a conversa fecha todos os caminhos; instalar duas vezes da no mesmo"""
import re
import struct
from pathlib import Path

import pytest
from instalar import AQUI, instalado, weidu

JOGO = Path.home() / "Jogos/_prova-pccand"
FALAS = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/docs/FALAS-LUTH.md"


def arq(t, n):
    """o arquivo do override, sem olhar maiusculas (o WeiDU grava a conversa como UVLUTH1.dlg)"""
    return next(p for p in (t / "override").iterdir() if p.name.lower() == n).read_bytes()


def tra():
    return {int(n): t for n, t in re.findall(r"@(\d+)\s*=\s*~([^~]*)~", (AQUI / "tra/luth1281.tra").read_text(encoding="utf-8"))}


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*]", " ", x).split())  # noqa: E731
    tudo = junto(FALAS.read_text(encoding="utf-8"))
    for n, t in tra().items():
        assert junto(t) in tudo, (n, t)


def test_a_conversa_nao_prende_e_nao_promete_o_que_nao_houve():
    d = re.sub(r"//.*", "", (AQUI / "dlg/uvluth1.d").read_text(encoding="utf-8"))
    estados = {m[1]: m[2] for m in re.finditer(r"BEGIN (\w+) SAY @\d+(.*?)\nEND", d, re.S)}
    vai = {n: set(re.findall(r"GOTO (\w+)", b)) for n, b in estados.items()}
    assert set().union(*vai.values()) <= set(estados)
    sai = {n for n, b in estados.items() if "EXIT" in b}
    for _ in estados:
        sai |= {n for n in estados if vai[n] & sai}
    assert sai == set(estados)
    # "Nao temos nada para deixar" so depois de "Para casa"
    assert all("UVLUTHV" in b or n == "de_novo" for n, b in estados.items() if "@225" in b)
    # o pedido da volta sai de um lugar so, sempre com uma pagina e com a saida "ainda nao"
    assert [n for n, b in estados.items() if "UVLUTHF" in b] == ["ultima_noite"] and "@230 EXIT" in estados["ultima_noite"]
    assert estados["ultima_noite"].count("UNSOLVED_JOURNAL") == 2 == estados["ultima_noite"].count("UVLUTHF")
    usados = {int(n) for n in re.findall(r"@(\d+)", d + (AQUI / "lib/luth1281.tph").read_text())}
    assert set(tra()) - usados == {241}  # a pagina 2b e do id2000, noutra fatia


def test_o_ouro_e_contado_inteiro():
    blocos = [(int(a), int(b), int(c)) for a, b, c in re.findall(r"PartyGoldGT\((\d+)\)\nTHEN\n  RESPONSE #100\n    TakePartyGold\((\d+)\)\n    IncrementGlobal\(\"UVOURO1\",\"GLOBAL\",(\d+)\)", (AQUI / "lib/uvluth1.baf").read_text())]
    for ouro in (1, 2, 9, 10, 129, 99999, 1234567):
        resta = conta = 0
        resta = ouro
        while p := next((b for b in blocos if resta > b[0]), None):
            resta, conta = resta - p[1], conta + p[2]
        assert (resta, conta) == (0, ouro)


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_e_repete_igual(tmp_path):
    with instalado(JOGO, tmp_path / "a") as t, instalado(JOGO, tmp_path / "b", vezes=2) as u:
        for n in ("id1006.bcs", "uvluth1.bcs", "uvluth1.cre", "uvluth1.dlg", "uvbau1.sto"):
            a, b = arq(t, n), arq(u, n)
            assert a and (a == b or n in ("uvluth1.cre", "uvluth1.dlg", "uvbau1.sto") and len(a) == len(b)), n
        c = arq(t, "uvluth1.cre")
        assert c[0x270] == 128 and c[0x2CC:0x2D4].rstrip(b"\0").lower() == b"uvluth1" and struct.unpack_from("<I", c, 0x14)[0] == 0
        assert struct.unpack_from("<I", c, 0x2C0)[0] == 0  # nenhum item da ficha de onde veio
        weidu(t, "--out", "univo_vidente", "id1006.bcs")
        r = next(p for p in (t / "univo_vidente").iterdir() if p.name.lower() == "id1006.baf").read_text()
        assert r.count('CreateCreature("uvluth1"') == 1 and r.count('StartCutSceneEx("idtoEET",FALSE)') == 1
