"""O velho Luth: texto aprovado palavra por palavra, toda conversa tem saida, e as variaveis de que a saga depende continuam as mesmas"""
import re
from pathlib import Path

import pytest
from instalar import AQUI, weidu
from test_luth1281 import FALAS, arq

D = re.sub(r"(?m)^//.*|//(?= ).*", "", (AQUI / "dlg/fciwdelm.d").read_text(encoding="utf-8"))
TRA = {int(n): t for n, t in re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "tra/luth.tra").read_text(encoding="utf-8"))}
ESTADOS = {m[1]: m[2] for m in re.finditer(r"BEGIN (\w+) (SAY.*?)\bEND\b", D, re.S)}
JOGO = Path.home() / "Jogos/_teste-limpo"


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*]", " ", x).split())  # noqa: E731
    tudo = junto(FALAS.read_text(encoding="utf-8"))
    # quem encontra Luth em Athkatla sem ter ido a 1281: aprovado depois, em outro documento. A 4c de la e a de sempre com uma frase trocada
    novo = junto((AQUI.parent / "VOLTA-PELO-LUTH.md").read_text(encoding="utf-8").split("## Falas de 27/12/2026, 11h (APROVADAS")[1].split("\n## ")[0])
    troca = re.search(r'por nada: "([^"]*)"', novo)[1]
    assert junto(TRA[414]) == junto(TRA[409]).replace("Vamos para lá, quase trinta anos depois daquele inverno, com goblins e orcs em marcha sobre a cidade.", troca) and troca in junto(TRA[414])
    de_la = {380, 381, 382, 383, 384, 412, 413} | set(range(385, 399))  # 385 a 398: a cena da Bodil, conferida letra por letra no test_sobrinha.py
    assert not [n for n in de_la if not 385 <= n < 399 and junto(TRA[n]) not in novo]
    assert not [n for n, t in TRA.items() if n not in de_la | {414} and junto(t) not in tudo]
    assert set(TRA) == {int(n) for n in re.findall(r"@(\d+)", D)}


def test_toda_conversa_tem_saida():
    vai = {n: set(re.findall(r"GOTO (\w+)", b)) for n, b in ESTADOS.items()}
    assert set().union(*vai.values()) <= set(ESTADOS)
    sai = {n for n, b in ESTADOS.items() if "EXIT" in b}
    for _ in ESTADOS:
        sai |= {n for n in ESTADOS if vai[n] & sai}
    assert sai == set(ESTADOS)


def test_quem_nao_foi_a_1281_nao_ouve_que_foi():
    """cada resposta de Athkatla tem as duas versoes, e a de quem nao foi nunca leva as paginas nem a lei que citam 1281"""
    foi, nao = 'GlobalGT("UVTEMPO","GLOBAL",0)', '!GlobalGT("UVTEMPO","GLOBAL",0)'
    linhas = [x for n in ("ida2_pergunta", "ida2_guerra") for x in ESTADOS[n].splitlines() if "UVTEMPO" in x]
    de = lambda q: [set(re.findall(r"JOURNAL @(\d+)|GOTO (\w+)", x)) for x in linhas if f"IF ~{q}" in x]  # noqa: E731
    paginas = lambda q: {a for x in de(q) for a, _ in x if a}  # noqa: E731
    vai = lambda q: {b for x in de(q) for _, b in x if b}  # noqa: E731
    assert len(linhas) == 11 and paginas(foi) == {"407", "408", "409"} and paginas(nao) == {"412", "413", "414"}
    assert vai(foi) == {"ida2_lei"} and vai(nao) == {"ida2_lei_novo"}
    assert set(re.findall(r"GOTO (\w+)", ESTADOS["ida2_novo"])) == {"ida2_novo_rosto"} and "ida1_aceita" not in ESTADOS["ida2_novo_rosto"]


def saidas(estado, **v):
    """as linhas do estado cujo gatilho vale com estas variaveis (as que faltam valem 0)"""
    def vale(gatilho):
        for nao, qual, var, n in re.findall(r'(!?)(Global|GlobalGT)\("(\w+)","GLOBAL",(\d+)\)', gatilho):
            tem = v.get(var, 0)
            if (tem == int(n) if qual == "Global" else tem > int(n)) == bool(nao):
                return False
        return True
    return [x for x in re.findall(r"IF ~[^\n]*", ESTADOS[estado]) if vale(re.match(r"IF ~([^~]*)~", x)[1])]


@pytest.mark.parametrize("um", (0, 1))
@pytest.mark.parametrize("dois", (0, 1))
def test_nenhum_bau_fica_sem_porta(um, dois):
    """28/12/2026: fora de Barba de Ulgoth ninguem abria o de 1281, e quem deixou algo la perdia"""
    vistos, vez = [], 0
    for _ in range(4):  # quatro conversas seguidas depois das duas viagens
        x, = saidas("guarda2", UVLUTHB=um, UVLUTHB2=dois, UVBAUV=vez)
        vistos += re.findall(r'StartStore\("(\w+)"', x)
        vez = int((re.findall(r'SetGlobal\("UVBAUV","GLOBAL",(\d)\)', x) or [vez])[0])
    assert vistos == {(0, 0): [], (1, 0): ["uvbau1"] * 4, (0, 1): ["uvbau2"] * 4, (1, 1): ["uvbau2", "uvbau1"] * 2}[um, dois]
    for estado in ("ida2_pergunta", "ida2_guerra"):  # em Athkatla, antes da segunda viagem: quem adia ve o bau
        for foi in ((1,) if um else (0, 1)):
            x, = [x for x in saidas(estado, UVLUTHB=um, UVTEMPO=foi) if "@362" in x]
            assert re.findall(r'StartStore\("(\w+)"', x) == ["uvbau1"] * um


def poe(var, valor):
    return [n for n, b in ESTADOS.items() if f'SetGlobal("{var}","GLOBAL",{valor})' in b]


def test_os_numeros_de_que_a_saga_depende():
    F = "FC_GLOBAL_IWD_VARIABLE"
    assert poe(F, 4) == ["ida1_aceita"] == poe("UVTEMPO", 1) and poe(F, 10) == ["ida2_bau"] == poe("UVTEMPO", 2) and poe(F, 6) == ["volta1_fim"] and poe(F, 12) == ["volta2_fim"]
    assert 'StartCutSceneEx("IDSHCUT1",TRUE)' in ESTADOS["ida1_aceita"] and 'StartCutSceneEx("IWSHCUT1",TRUE)' in ESTADOS["ida2_bau"]
    for n, premio in (("volta1_fim", ("BLOOD", "24000", "10000", "uvbau1")), ("volta2_fim", ("Z6SWDCSS", "120000", "10000", "uvbau2"))):
        assert all(p in ESTADOS[n] for p in premio)
    assert "DestroySelf" not in D
    # uma pagina so por caso, e o fecho sempre com uma
    for n, k in (("volta1_hjollder", 3), ("volta2", 2)):
        assert ESTADOS[n].count("JOURNAL") == k == ESTADOS[n].count("GOTO")


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_instalado(uma_vez):
    assert arq(uma_vez, "fciwdelm.dlg")
    weidu(uma_vez, "--out", "univo_vidente", "fciwdelm.bcs")
    r = next(p for p in (uma_vez / "univo_vidente").iterdir() if p.name.lower() == "fciwdelm.baf").read_text()
    da = set(re.findall(r'GlobalGT\("UVB1(\w[^"]*)","GLOBAL",0\)', r))
    assert len(da) > 100 and r.count('GiveGoldForce(') == 36 and r.count('SetGlobal("UVLUTHR","GLOBAL",0)') == 1 and {n for n in re.findall(r'GlobalGT\("UVB2(\w[^"]*)","GLOBAL",0\)', r)} == da
    assert all(f'GiveItemCreate("{n}",Player1,1,0,0)' in r for n in da) and "StartDialogNoSet(LastSeenBy(Myself))" in r
