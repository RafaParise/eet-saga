"""familiar_dos_recrutaveis.py: quem alcanca a magia pela classe, e a saida quando a escolha falta, sobra ou cita fala errada"""
import json
from pathlib import Path

import pytest
import familiar_dos_recrutaveis as f

JOGO = Path.home() / "Jogos/_prova-iwd2ui"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
R = {"proibe": 0x100, "habilidade": {"clabrn04": ""}, "abrev": {"THIEF": "th0", "FIGHTER": "fi0"}, "livres": {"th0"},
     "kits": {0x4009: ("BEAST_MASTER", "clabrn04"), 0x100: ("DIVINER", "clabma"), 0x80: ("CONJURER", "clabma"), 0x4000: ("TRUECLASS", "")}}
BOA = {"familiar": "Gato", "outros": ["Furão", "Rato"], "razao": "razão comprida o bastante para dizer alguma coisa", "aparece": "ao lado", "fontes": [[7, "tenho um gato"]]}
FALA = {7: "Eu tenho\num gato.", 271404: "Eu tenho um gato."}.get


@pytest.mark.parametrize("classe,kit,quer", [("MAGE", 0x80, "lanca"), ("MAGE", 0x100, "nao"), ("CLERIC_MAGE", 0x4000, "lanca"), ("BARD", 0x400F, "lanca"), ("MAGE", 0x80000000, "lanca"),
                                             ("RANGER", 0x4009, "habilidade"), ("RANGER", 0x4000, "animal"), ("FIGHTER_DRUID", 0x4000, "animal"), ("SHAMAN", 0x4000, "nao"), ("THIEF", 0x4000, "pergaminho"), ("FIGHTER", 0x4000, "nao")])
def test_alcance(classe, kit, quer):
    assert f.alcance(classe, kit, R)[0] == quer


def test_julgar():
    assert f.julgar({"jan": "lanca", "korgan": "nao", "yoshimo": "pergaminho"}, {"jan": BOA}, FALA) == []
    assert "falta a escolha" in f.julgar({"jan": "lanca"}, {}, FALA)[0]
    assert "não pode" in f.julgar({"yoshimo": "pergaminho"}, {"yoshimo": BOA}, FALA)[0]  # P256
    assert "sem veredito" in f.julgar({"jan": ""}, {}, FALA)[0]
    for muda in ({"outros": ["Furão"]}, {"outros": ["Gato", "Rato"]}, {"familiar": "Dragão Vermelho"}, {"familiar": "Corvo", "outros": ["Rato", "Gato"]}, {"razao": "bonito"},
                 {"fontes": []}, {"fontes": [[7, "tenho um cão"]]}, {"fontes": [[8, "tenho um gato"]]}, {"fontes": [[271404, "tenho um gato"]]}, {"aparece": ""}):
        assert len(f.julgar({"jan": "lanca"}, {"jan": {**BOA, **muda}}, FALA)) == 1, muda


def test_animal_companheiro_e_quem_fica_sem():
    bicho = {**BOA, "familiar": "Lobo", "outros": ["Falcão", "Urso-negro"]}
    sem = {"sem": "o Boo já é o companheiro dele e não cabe outro ao lado", "fontes": BOA["fontes"]}
    assert f.julgar({"kivan": "animal", "minsc": "animal"}, {"kivan": bicho, "minsc": sem}, FALA) == []
    assert "falta a escolha" in f.julgar({"kivan": "animal"}, {}, FALA)[0]
    for e in (BOA, {**bicho, "familiar": "Corvo"}, {"sem": "não"}, {**sem, "fontes": []}, {**sem, "fontes": [[7, "tenho um cão"]]}):
        assert len(f.julgar({"kivan": "animal"}, {"kivan": e}, FALA)) == 1, e


@precisa
def test_no_jogo_todos_com_veredito_e_escolha_so_para_quem_lanca():
    l = f.Leitor(JOGO)
    dlg, gente, r, fs, verd = f.levantar(l)
    esc = json.loads(f.ESCOLHAS.read_text(encoding="utf-8"))
    assert f.julgar(verd, esc, l.txt) == [] and f.sem_dono(l, dlg, gente) == []
    assert "clabrn04" in r["habilidade"] and r["proibe"] == 0x100
    assert (verd["edwin"], verd["imoen2"], verd["yoshimo"], verd["korgan"], verd["jaheira"], verd["mkhiin"]) == ("lanca", "lanca", "pergaminho", "nao", "animal", "nao")
    assert "korga25p" in f.sem_dono(l, dlg, gente - {"korgan"})  # quem falta na lista aparece
