import re
from pathlib import Path

import provar_alma as a

LIB = Path(__file__).resolve().parent.parent / "mods" / "univo_eet" / "lib"


def lidas(**muda):
    return {"antes": [*a.TINHA], "brynnlaw": [*a.TINHA], "roubo": [], "volta": [*a.TINHA], **muda}


def test_compara():
    assert a.comparar(lidas()) == []
    assert "voltou" in a.comparar(lidas(volta=sorted(set(a.TINHA))))[0]  # perdeu a repeticao
    assert "voltou" in a.comparar(lidas(volta=[*a.TINHA, "SPIN105"]))[0]  # ganhou o que nao tinha
    assert "historia" in a.comparar(lidas(roubo=["SPIN101"]))[0]
    assert a.comparar(lidas(antes=[]))[0].startswith("sem prova")


def test_a_devolucao_zera_a_conta_no_mesmo_bloco():
    """a area pode reler o roteiro durante o Wait da cena: sem zerar, devolveria em dobro"""
    blocos = [x for x in (LIB / "alma_volta.baf").read_text().split("END\n") if x.strip()]
    assert len(blocos) == 12
    for x in blocos:
        n, vezes = int(re.search(r'"UVBH\d+","GLOBAL",([12])\)', x)[1]), x.count("ApplySpellRES")
        assert n == vezes and re.search(r'SetGlobal\("UVBH\d+","GLOBAL",0\)', x)
