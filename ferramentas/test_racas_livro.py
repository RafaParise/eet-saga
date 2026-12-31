"""racas_livro.tph (componente 2460, P191 e P304) no WeiDU de verdade, em miniatura: defesa pela raca, infravisao do coracao-forte, Humano a 110%, textos e tracos dos recrutaveis. Repetir nao soma; desinstalar devolve."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import auditar_subracas as aud
import gerar_racas as gr
from lojas_itens import Leitor
from test_racas_elfos import MAGIAS, _falas
from test_racas_numeros import EET, JOGO

# de preferencia uma copia de antes do conserto: na que ja o tem, o teste so provaria que repetir nao soma
JOGO = next((p for p in (Path.home() / "Jogos" / n for n in ("_prova-l18t", "_prova-congelada", "_prova-2660")) if (p / "weidu").exists() and not any((p / "override" / n).exists() for n in ("uvhumano.spl", "UVHUMANO.spl", "UVHUMANO.SPL"))), JOGO)

ANAO, GNOMO = {113, 129, 142, 192, 199}, {113, 129, 142, 192, 199, 110, 165}
GENTE = {"kagain": 15, "jan8": 17, "xan_": 11, "khalid": 18, "neera": 19, "aerie": 14, "minsc": 23, "mazzy8": 16}
ROTEIROS = ("baldur", "baldur25", "bdbaldur")


def da_ficha(b):
    """[(codigo, p1, p2, special)] e os poderes conhecidos de uma CRE com efeitos V2"""
    o, n = struct.unpack_from("<II", b, 0x2C4)
    ef = [(*struct.unpack_from("<I", b, o + 264 * i + 8), *struct.unpack_from("<ii", b, o + 264 * i + 20), *struct.unpack_from("<i", b, o + 264 * i + 0x40)) for i in range(n)]
    ko, kn = struct.unpack_from("<II", b, 0x2A0)
    return ef, [b[ko + 12 * i:ko + 12 * i + 8].split(b"\0")[0].decode().upper() for i in range(kn)]


@pytest.mark.skipif(not JOGO or not (JOGO / "weidu").exists(), reason="sem copia de prova")
def test_livro(tmp_path):
    l = Leitor(JOGO)
    for x in ("override", "pr", "lang/pt_BR", "lang/en_US"):
        (tmp_path / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (tmp_path / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
        if (JOGO / x).exists():
            shutil.copy(JOGO / x, tmp_path / x)
    shutil.copy(JOGO / "lang/pt_BR/dialog.tlk", tmp_path / "lang/en_US/dialog.tlk")
    ids = [p.name.lower() for p in (JOGO / "override").iterdir() if p.suffix.lower() == ".ids" and p.name.lower() != "add_spell.ids"]  # essa e do WeiDU, que a apaga e recria
    for n in {*(m + ".spl" for m in (*MAGIAS, "sr_dwgld", "sr_duerg", "uvs_escu", "uvs_roch", "sr_hlstr")), "srsvshd.eff", "splprot.2da", "m_zzsubr.lua", "m_uvracd.lua", "uvrkob.spl", *(g + ".cre" for g in GENTE), *ids}:
        b = l.ler(*n.split("."))
        assert b, n
        (tmp_path / "override" / n).write_bytes(b)
    for n in ROTEIROS:  # os de verdade tem 38 mil linhas; aqui importa so o que entra
        (tmp_path / f"override/{n}.bcs").write_text("SC\nSC\n")
    tph = "\n".join((EET / f"mods/univo_eet/lib/{x}.tph").read_text(encoding="utf-8") for x in ("racas_sem_dominada", "racas_livro"))
    (tmp_path / "pr/pr.tp2").write_text(f"BACKUP ~pr/backup~\nAUTHOR ~univo~\nBEGIN ~um~\n{tph}\nBEGIN ~dois~\n{tph}", encoding="utf-8")

    def weidu(modo, n, certo):
        r = subprocess.run([str(JOGO / "weidu"), "pr/pr.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, n],
                           cwd=tmp_path, capture_output=True, text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
        assert certo in r.stdout, r.stdout[-2500:]
        return {p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()}
    antes = {p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()}
    um = weidu("--force-install", "0", "SUCCESSFULLY INSTALLED")
    fala = _falas(tmp_path)

    # 1 e 2: a magia e o texto dizem a mesma coisa
    tabela = {int(a): int(b) for a, b in re.findall(r"'\] = \{(\d+), (\d+)\}", um["m_zzsubr.lua"].decode("utf-8", "replace"))}
    for n, quer in {5: ANAO, 6: ANAO, 15: ANAO, 17: GNOMO, 7: set(), 8: set()}.items():
        efs = list(aud.efeitos(um[("sr_" if n < 12 else "uvs_") + aud.ARQ[n] + ".spl"]))
        contra = [e for e in efs if e[0] == 219]
        assert {e[1] for e in contra} == quer and len(contra) == len(quer) and all(e[2] == 4 for e in contra), (n, contra)
        assert aud.comparar(efs, fala(tabela[n])) == [], (n, fala(tabela[n]))
    assert 63 in [e[0] for e in aud.efeitos(um["sr_hlstr.spl"])] and 91 not in [e[0] for e in aud.efeitos(um["sr_hlgho.spl"])]

    # 3: a magia do Humano e quem a da
    assert [e[:4] for e in aud.efeitos(um["uvhumano.spl"])] == [(321, 0, 0, "UVHUMANO"), (104, 110, 2, "")]
    assert [e[:4] for e in aud.efeitos(um["uvhumfim.spl"])] == [(321, 0, 0, "UVHUMANO")]
    for n in ROTEIROS:
        assert um[n + ".bcs"].count(b'"UVHUMANO"') == 6 and um[n + ".bcs"].count(b'"UVHUMFIM"') == 18

    # 4: nenhuma fala ainda diz que so humano duplica classe ou que so semi-humano e multiclasse
    for r in (9550, 209550, 10811, 210811, 17244, 217244):
        t = fala(r)
        assert not re.search(r"[Aa]penas (semi-)?humanos|única raça|Os \.", t), (r, t)
        assert "110% da experiência" in t or r not in (9550, 209550)
    assert "ladrões/ilusionistas" in fala(102502) and "clérigos/ilusionistas" in fala(102503)

    # 5: os recrutaveis
    ficha = {n: da_ficha(um[n + ".cre"]) for n in GENTE}
    for n, quer, inimigos in (("kagain", ANAO, {165, 111, 161, 143}), ("jan8", GNOMO, {165, 111, 161, 112})):
        assert {(p1, p2, s) for op, p1, p2, s in ficha[n][0] if op == 219} == {(r, 4, 2) for r in quer}
        assert {(p1, p2, s) for op, p1, p2, s in ficha[n][0] if op == 178} >= {(r, 4, 1) for r in inimigos}
    assert "UVDLUZ" in ficha["xan_"][1] and "UVDLUZ" in ficha["khalid"][1] and "UVPASSO" in ficha["neera"][1]
    assert not [e for e in ficha["xan_"][0] if e[0] in (59, 275) and e[1] == 10]
    assert [e[1:3] for e in ficha["aerie"][0] if e[0] == 104] == [(85, 2)]
    assert um["minsc.cre"] == antes["minsc.cre"] and um["mazzy8.cre"] == antes["mazzy8.cre"]

    # 6: o kobold sai igual ao que o gerador faz do zero
    # (a copia de onde vem a magia pode ser de antes do Grito draconico, P374: entao falta so o botao dele)
    inteira = gr.da_raca("kobold", gr.dados()["kobold"])
    assert um["uvrkob.spl"] in (gr.magia(inteira), gr.magia([x for x in inteira if b"UVRPKOB" not in x]))
    assert "+1 na classe de armadura.\n- Classes:" in fala(int(re.search(r"desc = (\d+), magia = 'UVRKOB'", um["m_uvracd.lua"].decode())[1]))

    dois = weidu("--force-install", "1", "SUCCESSFULLY INSTALLED")
    assert [n for n in um if um[n] != dois[n]] == []
    weidu("--force-uninstall", "1", "SUCCESSFULLY REMOVED")
    assert weidu("--force-uninstall", "0", "SUCCESSFULLY REMOVED") == antes


def test_todos_os_recrutaveis_dessas_sub_racas_entram():
    """a lista do 600 e a do racas_livro.tph sao escritas em dois lugares: nome novo la tem de caber aqui"""
    tpa, tph = ((EET / f"mods/univo_eet/lib/{x}").read_text(encoding="utf-8") for x in ("subracas.tpa", "racas_livro.tph"))
    bloco = tpa[tpa.index("uv_quem BEGIN"):]
    nomes = {n for sub, lista in re.findall(r"(\d+) => ~([^~]*)~", bloco[:bloco.index("END")]) if int(sub) in (11, 14, 15, 17, 18, 19) for n in lista.split()}
    glob = re.search(r"REGEXP GLOB ~(\S+)~", tph)[1].replace("\\(", "(").replace("\\)", ")").replace("\\|", "|")
    assert len(nomes) > 50 and [n for n in nomes if not re.match(glob, n + ".cre")] == []
