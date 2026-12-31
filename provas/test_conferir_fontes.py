import io

import conferir_fontes as f

MD = """## A
| Nível | Poder | O que diz | Ed. | Link |
|---|---|---|---|---|
| 1 | X | +10% e 3 magias | 2e | [P (T)](https://a.b/wiki/P_(T)); ver outra |
| 2 | Y | 47 de dano | 2e | idem |
"""


def test_linhas_e_idem():
    assert [(n, k) for n, _, k in f.linhas(MD)] == [(4, "https://a.b/wiki/P_(T)"), (5, "https://a.b/wiki/P_(T)")]


def test_acusa_so_o_numero_que_falta():
    r = f.conferir(MD, {"https://a.b/wiki/P_(T)": "a 10% bonus to three spells, 147 in all"})
    assert [(x[0], x[1]) for x in r] == [(5, "fora da pagina: 47")]


def test_pagina_que_nao_abriu():
    assert len(f.conferir(MD, {"https://a.b/wiki/P_(T)": "\0HTTPError 404"})) == 2


def test_link_do_fandom_que_nao_e_artigo_nao_derruba(tmp_path, monkeypatch):
    monkeypatch.setattr(f, "GUARDA", tmp_path)
    vistos = []

    def abre(pede, timeout):
        vistos.append(pede.full_url)
        raise OSError("sem rede no teste")
    monkeypatch.setattr(f.urllib.request, "urlopen", abre)
    assert f.pagina("https://x.fandom.com/api.php?action=query&list=search").startswith("\0OSError")
    f.pagina("https://x.fandom.com/wiki/Shield")
    assert "action=query" in vistos[0] and "page=Shield" in vistos[1]


def test_um_link_por_coluna():
    md = "| Item | 2e | 3.5 | 5e | Nota |\n|---|---|---|---|---|\n| Manto | CA 5. Fã. [link](https://a.b/wiki/M_(R)) | +7 na CA. [link](https://c.d/x) | Não procurei | igual |\n"
    assert [(n, k) for n, _, k in f.linhas(md)] == [(3, "https://a.b/wiki/M_(R)"), (3, "https://c.d/x")]
    r = f.conferir(md, {"https://a.b/wiki/M_(R)": "AC 5 and 7", "https://c.d/x": "a +4 bonus"})
    assert [(x[1], x[3]) for x in r] == [("fora da pagina: 7", "https://c.d/x")]


def test_citacao_entre_aspas_angulares():
    md = "| O que | A | B | Nota |\n|---|---|---|---|\n| Kit | fraco: «It's by far   the worst 9» https://a.b/x | «never said» https://c.d/y | nada |\n"
    r = f.conferir(md, {"https://a.b/x": "well, it\u2019s by far the Worst 9 kit", "https://c.d/y": "something else"})
    assert [(x[1], x[3]) for x in r] == [("citacao fora da pagina: never said", "https://c.d/y")]


def test_mesma_vale_como_idem_e_a_citacao_entre_aspas_e_que_conta():
    """31/12: 104 das 216 linhas do arquivo de resistencias eram puladas sem aviso, e nas outras so a coluna 3 era lida"""
    md = """| Ed. | Valor | A que | Frase | Link |
|---|---|---|---|---|
| 2 | 18 m | escuro | "see up to 60 feet ... in ''total'' darkness" | https://a.b/x |
| 2 | +1 | arco | "gain a bonus of +9" | mesma |
"""
    r = f.conferir(md, {"https://a.b/x": "Elves see up to 60  feet, even in total darkness. They gain a bonus of +1"})
    assert len(f.linhas(md)) == 2 and [(x[0], x[1]) for x in r] == [(4, "citacao fora da pagina: gain a bonus of +9")]


def test_copia_aberta_do_srd():
    assert f.copias("https://5e.d20srd.org/srd/races.htm") == [f.SRD5]
    assert f.copias("https://www.d20srd.org/srd/monsters/gnome.htm") == [f.SRD35 + "monsters/monsters-g.html"]
    assert len(f.copias("https://d20srd.org/srd/monsters/dwarf.htm#x")) == 3 and f.copias("https://a.b/srd/races.htm") == [] == f.copias("https://www.d20srd.org/srd/spells/mindFog.htm")
    assert f.copias("https://www.d20srd.org/srd/magicOverview/spellDescriptions.htm") == [f.SRD35 + "spells/magic-overview.html"]
    assert [c[-9:] for c in f.copias("https://www.d20srd.org/srd/classes/druid.htm")] == ["es-i.html", "s-ii.html"]
    assert f.copias("https://www.d20srd.org/srd/magicItems/magicItemBasics.htm")[0].startswith(f.SRD35 + "magic-items/")


def test_linha_que_nao_se_le_e_dita():
    """31/12: "1 de 1 linhas" num arquivo de 80, porque os links vinham abreviados"""
    assert f.puladas(MD) == [] and f.puladas(MD + "| 3 | Z | 5 de dano | 2e | `tra-bg1#L5` |\n") == [6]


def test_pagina_em_pdf_vira_texto(monkeypatch, tmp_path):
    """31/12: as notas de versao da Beamdog sao PDF e toda citacao delas caia como falsa"""
    monkeypatch.setattr(f, "GUARDA", tmp_path)
    monkeypatch.setattr(f.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"%PDF-1.4 x"))
    visto = []
    monkeypatch.setattr(f.subprocess, "run", lambda c, **k: visto.append((c[0], k["input"])) or type("R", (), {"stdout": b"no longer\nfreeze"}))
    assert f.pagina("https://a.b/r.pdf") == "no longer\nfreeze" == f.pagina("https://a.b/r.pdf") and visto == [("pdftotext", b"%PDF-1.4 x")]
