"""ler_roteiro.py le sem escrever no jogo: um WeiDU de mentira grava no dialogf.tlk, como o de verdade fez em 01/01/2027"""
import ler_roteiro as m

WEIDU = '''#!/bin/bash
printf MAIS >> lang/pt_BR/dialogf.tlk; printf MAIS >> dialogf.tlk; echo lang_dir = pt_BR > weidu.conf
while [ $# -gt 1 ]; do [ "$1" = --out ] && D=$2; shift; done
n=$1; [ -e override/$n ] || { echo "nao ha $n"; exit 1; }
case $n in *.dlg) echo ok > "$D/${n%.*}.d";; *) echo ok > "$D/${n%.*}.baf";; esac
'''


def jogo(t):
    j = t / "jogo"
    for d in ("override", "lang/pt_BR", "lang/en_US"):
        (j / d).mkdir(parents=True)
    for f in ("weidu.conf", "dialogf.tlk", "chitin.key", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "lang/pt_BR/setup.tra", "override/A.bcs", "override/B.dlg"):
        (j / f).write_text(f)
    w = t / "weidu"
    w.write_text(WEIDU)
    w.chmod(0o755)
    return j, str(w)


def test_grava_na_copia_e_nunca_no_jogo(tmp_path):
    j, w = jogo(tmp_path)
    assert m.ler(j, tmp_path / "sai", ["A.bcs", "B.dlg"], w) == ([], [])
    assert (j / "lang/pt_BR/dialogf.tlk").read_text() == "lang/pt_BR/dialogf.tlk" and (j / "dialogf.tlk").read_text() == "dialogf.tlk" and (j / "weidu.conf").read_text() == "weidu.conf"
    assert sorted(x.name for x in (tmp_path / "sai").iterdir()) == ["A.baf", "B.d"]


def test_so_o_texto_e_copiado(tmp_path):
    j, _ = jogo(tmp_path)
    v = m.vista(j, tmp_path / "v")
    assert not (v / "lang/pt_BR/dialogf.tlk").is_symlink() and not (v / "dialogf.tlk").is_symlink()
    assert (v / "override").is_symlink() and (v / "lang/pt_BR/setup.tra").is_symlink() and (v / "lang/en_US").is_symlink()


def test_acusa_o_que_nao_saiu_e_o_resto_velho_nao_engana(tmp_path):
    j, w = jogo(tmp_path)
    (tmp_path / "sai").mkdir()
    (tmp_path / "sai/C.baf").write_text("de ontem")
    falta, mudou = m.ler(j, tmp_path / "sai", ["C.bcs"], w)
    assert len(falta) == 1 and "nao ha C.bcs" in falta[0] and not mudou


def test_jogo_que_mudou_e_dito(tmp_path, monkeypatch):
    j, w = jogo(tmp_path)
    monkeypatch.setattr(m, "copia", lambda de, para: para.symlink_to(de.resolve()))  # o erro de 01/01, de proposito
    assert len(m.ler(j, tmp_path / "sai", ["A.bcs"], w)[1]) == 3
