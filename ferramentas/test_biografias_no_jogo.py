"""2690 com WeiDU de verdade num jogo de mentira: os seis lugares entregam o texto do .bio de cada ficha, nos tres roteiros do mundo, sem tocar no resto deles."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import biografias_no_jogo as f
import equipe_padrao as q
import gerar_biografias as g
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-l18t"))
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
VELHO = b"SC\nCR\nCO\nTR\n16399 1 0 0 0 \"LOCALSOUTRA\" \"\" OB\n0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\nTR\nCO\nRS\nRE\n100AC\n36OB\n0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\nOB\n0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\nOB\n0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\n0 0 0 0 0\"\" \"\" AC\nRE\nRS\nCR\nSC\n"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_entrega_a_cada_um_a_sua(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "characters"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:1000])  # as biografias ja estao no fim do texto da copia: aqui tem de nascer
    (t / "lang/en_US").symlink_to("pt_BR")
    for p in (COPIA / "characters").iterdir():
        if p.stem.upper() in f.FICHAS:
            shutil.copy(p, t / "characters")
    for n, x in (("campaign", "2da"), ("trigger", "ids"), ("action", "ids"), ("object", "ids"), ("sndslot", "ids"), ("svtriobj", "ids"), ("instants", "ids")):
        if d := l.ler(n, x):
            (t / f"override/{n}.{x}").write_bytes(d)
    for m in ("baldur", "baldur25", "bdbaldur"):
        (t / f"override/{m}.bcs").write_bytes(VELHO)
    assert len(list(f.faltas(t))) == 18  # sem o componente, nenhuma das seis em nenhum dos tres
    for a in ("biografias.tph", "biografias.baf"):
        shutil.copy(LIB / a, t / "univo_eet/lib")
    shutil.copytree(LIB.parent / "biografias", t / "univo_eet/biografias")
    velhos = {p.name: p.read_bytes() for p in (t / "characters").iterdir()}
    (t / "override/m_uvpron.lua").write_text('uvProntos = {\n  ["%s"] = { M = 1 },\n}\n' % q.txt(next(b for x, b in velhos.items() if x.upper() == "OGBERSER.CHR")[8:0x28]))
    (t / "override/ui.menu").write_text("function ui2EquipePrimeiro()\nipairs({%s})\n" % ", ".join(f"'{q.txt(b[8:0x28])}'" for x, b in velhos.items() if x.lower().endswith('.chr')))
    assert sum("topo da lista" in x for x in f.faltas(t, g.certos())) == 4
    inc = "INCLUDE ~univo_eet/lib/biografias.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        assert list(f.faltas(t, g.certos())) == []  # o texto que o Rafael leu e o sobrenome novo, nao o que ja estava no jogo
        assert '["Bodil Hornraven"] = { M = 1 }' in (t / "override/m_uvpron.lua").read_text()
        d = (t / "override/baldur.bcs").read_bytes()
        assert d.count(b"LOCALSUVBIO") == 72 * (int(k) + 1) and b"LOCALSOUTRA" in d
    assert {p.name for p in (t / "characters").iterdir()} == {p.name for p in (COPIA / "characters").iterdir() if p.stem.upper() in f.FICHAS}
    for k in ("1", "0"):
        subprocess.run(["weidu", "m.tp2", "--force-uninstall", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
    assert {p.name: p.read_bytes() for p in (t / "characters").iterdir()} == velhos  # tirar devolve a ficha e o texto de antes


def test_as_fontes_do_mod_sao_as_que_ele_leu():
    assert g.main(["--conferir"]) == 0


def test_o_primeiro_bloco_e_o_que_vale():
    um = b'CR\nCO\nTR\n16608 0 0 0 0 "" "" OB\n0 0 0 0 0 0 0 21 0 0 0 0 ""OB\nTR\nTR\n16399 1 0 0 0 "LOCALSUVBIO" "" OB\n0 0 ""OB\nTR\nCO\nRS\nRE\n100AC\n320OB\n0 ""OB\n%d 0 0 74 0"" "" AC\n'
    assert f.entregas(um % 5 + um % 9) == {(1, 1): 5}
