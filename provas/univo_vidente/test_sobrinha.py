"""P410: a cena do velho Luth com a Bodil. Texto letra por letra, as respostas assinadas por ela, uma vez so, e nada mais do Luth muda"""
import re
import sys
from pathlib import Path

import pytest
from instalar import AQUI, instalado, weidu
from test_luth1281 import arq
from test_velho import ESTADOS, JOGO, TRA, D

CENA = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/docs/CENA-LUTH-BODIL.md"
BAF = (AQUI / "lib/sobrinha.baf").read_text(encoding="utf-8")
NOSSOS = [n for n in ESTADOS if n.startswith("sobrinha")]


def aprovado():
    """[(quem, texto)] na ordem do documento"""
    doc = CENA.read_text(encoding="utf-8").split("\n## A cena\n")[1].split("\n## ")[0]
    return [("bodil" if m[1] else "luth", m[1] or m[2]) for m in re.finditer(r"(?m)^(?: +- \(Bodil\) (.+)|\d+\. (.+))$", doc)]


def na_conversa():
    """[(quem, texto)] como o jogador ve, seguindo os estados do primeiro ao ultimo; a narracao e a fala 1 sao duas caixas"""
    out, n = [], "sobrinha1"
    while n:
        b = ESTADOS[n]
        out += [("luth", TRA[int(x)]) for x in re.findall(r"(?:SAY|=) @(\d+)", b)]
        out += [("bodil", TRA[int(x)]) for x in re.findall(r"REPLY @(\d+)", b)]
        vai = re.findall(r"GOTO (\w+)", b)
        assert len(vai) <= 1
        n = vai[0] if vai else ("sobrinha2" if n == "sobrinha1" else None)
    return out


@pytest.mark.skipif(not CENA.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado_letra_por_letra():
    tem, quer = na_conversa(), aprovado()
    assert len(quer) == 13 and sum(q == "bodil" for q, _ in quer) == 5
    assert [("luth", f"{tem[0][1]} {tem[1][1]}"), *tem[2:]] == quer


def condicao(estado):
    return re.search(rf"IF ~([^~]*)~ THEN BEGIN {estado}\b", D)[1]


def test_vem_antes_da_despedida_de_sempre_e_so_em_barba_de_ulgoth():
    ordem = list(ESTADOS)
    assert ordem.index("sobrinha1") < ordem.index("sobrinha2") < ordem.index("guarda1")
    for n in ("sobrinha1", "sobrinha2"):
        assert 'Global("FC_GLOBAL_IWD_VARIABLE","GLOBAL",6)' in condicao(n) and 'AreaCheck("BG1001")' in condicao(n)


def test_a_condicao_e_a_medida_em_partida():
    """a mesma que provar_bodil_na_conversa.py mediu: seis momentos de seis"""
    sys.path.insert(0, str(AQUI.parent))
    from provar_bodil_na_conversa import CONDICOES
    assert " ".join(CONDICOES["a"].split()) in " ".join(condicao("sobrinha1").split())


def test_quem_responde_e_a_bodil():
    """o jogo assina a resposta com o nome de quem conversa: so a conversa aberta com ela pode ter as respostas"""
    assert "REPLY" not in ESTADOS["sobrinha1"] and "Specifics(LastTalkedToBy(Myself),236)" in condicao("sobrinha2")
    blocos = re.findall(r"IF\n(.*?)THEN\n(.*?)END", BAF, re.S)
    limpeza = blocos.pop(0)
    assert "UVSEMPREC" in limpeza[0] and 'ChangeAIScript("",GENERAL)' in limpeza[1] and len(blocos) == 6
    for i, (se, faz) in enumerate(blocos, 1):
        assert set(re.findall(r"Player\d", se + faz)) == {f"Player{i}"}
        assert f"Specifics(Player{i},236)" in se and f"IsValidForPartyDialogue(Player{i})" in se and 'Global("UVSOBR","GLOBAL",1)' in se
        assert 'Global("UVLUTHX","GLOBAL",0)' in se and f"StartDialogNoSet(Player{i})" in faz


def test_uma_vez_so():
    """0 nunca; 1 ele ja olhou para ela e vai chama-la; 2 acabou. Ninguem volta atras"""
    poe = {n: re.findall(r'SetGlobal\("UVSOBR","GLOBAL",(\d)\)', ESTADOS[n]) for n in ESTADOS}
    assert {n: v for n, v in poe.items() if v} == {"sobrinha1": ["1"], "sobrinha2": ["2"]}
    assert 'Global("UVSOBR","GLOBAL",0)' in condicao("sobrinha1") and 'Global("UVSOBR","GLOBAL",1)' in condicao("sobrinha2") and "SetGlobal" not in BAF.replace('SetGlobal("UVSEMPREC"', "")


def test_nada_alem_da_conversa():
    """nem premio, nem item, nem pagina do diario, nem bau"""
    assert len(NOSSOS) > 2
    for n in NOSSOS:
        assert set(re.findall(r"(\w+)\(", re.sub(r"(?s)IF ~.*?~", "", "".join(re.findall(r"DO ~[^~]*~", ESTADOS[n]))))) <= {"SetGlobal"} and "JOURNAL" not in ESTADOS[n]


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_instalado(uma_vez):
    weidu(uma_vez, "--out", "univo_vidente", "fciwdelm.bcs", "fciwdelm.dlg")
    sai = {p.name.lower(): p.read_text(errors="replace") for p in (uma_vez / "univo_vidente").iterdir() if p.name.lower() in ("fciwdelm.baf", "fciwdelm.d")}
    assert sai["fciwdelm.baf"].count('Global("UVSOBR","GLOBAL",1)') == 6 and sai["fciwdelm.baf"].count("Specifics(Player") == 6
    d = sai["fciwdelm.d"]
    assert d.count("Specifics(Player") == 12 and d.count("Specifics(LastTalkedToBy(Myself),236)") == 1


LUGARES = range(0x248, 0x270, 8)  # os cinco lugares de roteiro da ficha


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_luth_nao_estranha_a_raca_de_ninguem(uma_vez, tmp_path):
    """numa ficha que ja tem o UVPREC da EET, so ele sai; os outros roteiros ficam"""
    c = bytearray(arq(uma_vez, "fciwdelm.cre"))
    assert b"UVPREC" not in c.upper()
    antes = [bytes(c[o:o + 8]) for o in LUGARES]
    livre = next(o for o in LUGARES if bytes(c[o:o + 8]).split(b"\0")[0] in (b"", b"None", b"NONE"))
    c[livre:livre + 8] = b"uvprec\0\0"  # em minusculas, como nas copias montadas
    de = tmp_path / "fciwdelm.cre"
    de.write_bytes(c)
    from conftest import NORTE
    with instalado(JOGO, tmp_path / "j", mais=[*NORTE, de]) as t:
        d = arq(t, "fciwdelm.cre")
    assert b"UVPREC" not in d.upper() and [bytes(d[o:o + 8]) for o in LUGARES if o != livre] == [a for o, a in zip(LUGARES, antes) if o != livre]
