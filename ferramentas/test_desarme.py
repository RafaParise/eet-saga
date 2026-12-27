import shutil
import struct
import subprocess
from pathlib import Path

import convidados
import desarme
import pytest
from eet_ptbr import ler_tlk

COPIA, MOD = Path.home() / "Jogos/_prova-pccand", Path(__file__).resolve().parent.parent / "mods/univo_eet"


class Jogo:
    """leitor de mentira: magia = circulo"""
    def __init__(self, **m):
        self.m = m

    def ler(self, n, _):
        return b"" if n not in self.m else bytes(0x34) + struct.pack("<I", self.m[n]) + bytes(8)


def arma(nome, classe, desarmar=30, magias=(), area="AR0001"):
    return {"area": area, "nome": nome, "classe": classe, "desarmar": desarmar, "magias": list(magias)}


def test_so_entra_o_que_alguem_pode_desarmar():
    v = [arma("Dardo", "mecanica"), arma("Teia", "magica", magias=["teia", "raio"]), arma("Cena", "duvidosa"), arma("Alarme", "nenhuma"), arma("Selada", "magica", 100)]
    assert desarme.linhas(Jogo(teia=2, raio=6), v) == (["ar0001\tdardo\tm\t1", "ar0001\tteia\tg\t12"], [])


def test_nome_repetido_com_tipo_diferente_fica_fora():
    v = [arma("Trap", "mecanica"), arma("trap", "magica"), arma("Bis", "mecanica"), arma("bis", "mecanica"), arma("Meia", "mecanica"), arma("Meia", "nenhuma")]
    assert desarme.linhas(Jogo(), v) == (["ar0001\tbis\tm\t1"], [("ar0001", "meia"), ("ar0001", "trap")])


def test_o_nivel_vem_do_circulo():
    assert [desarme.nivel(Jogo(a=c), ["a"]) for c in (0, 1, 3, 9)] == [1, 1, 5, 18]
    assert desarme.nivel(Jogo(), None) == 1


def test_a_biblioteca_e_do_mesmo_executavel_e_compila(tmp_path):
    assert convidados.build_id(desarme.FONTE.read_text(encoding="utf-8")) == convidados.build_id()
    assert desarme.compilar(tmp_path / "x.so").is_file()


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_magia_e_pergaminho_ganham_a_mesma_frase(tmp_path):
    """o 1800 inteiro, no WeiDU de verdade, num rascunho so com o que ele mexe"""
    import re
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/desarme", "univo_eet/lib"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", tmp_path)
    for i in ("en_US", "pt_BR"):  # sem a en_US o WeiDU nao reconhece a edicao
        shutil.copy(COPIA / f"lang/{i}/dialog.tlk", tmp_path / "lang" / i)
    quer = {"sppr205.spl", "ohoord2.spl", "sppr303.spl", "spwi326.spl", "wandtrp.itm", "sppr205c.itm", "scrl1e.itm"}
    for q in (COPIA / "override").iterdir():
        if q.name.lower() in quer:
            shutil.copy(q, tmp_path / "override" / q.name.lower())
    for n, b in desarme.magias("").items():
        (tmp_path / "univo_eet/desarme" / n).write_bytes(b)
    (tmp_path / "univo_eet/desarme/uvarmad.txt").write_text("ar0001\tdardo\tm\t1\n")
    shutil.copy(MOD / "lib/desarme.tph", tmp_path / "univo_eet/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", tmp_path / "univo_eet")
    (tmp_path / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nLANGUAGE ~pt~ ~pt_br~ ~univo_eet/setup.tra~\nBEGIN ~x~\nINCLUDE ~univo_eet/lib/desarme.tph~\n", encoding="utf-8")
    (tmp_path / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--force-install", "0"],
                       cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100).stdout
    assert "SUCCESSFULLY INSTALLED" in r and "WARN" not in r, [x for x in r.splitlines() if re.search("WARN|ERROR|FAIL", x)] or r[-800:]
    tlk, tra = ler_tlk(tmp_path / "lang/pt_BR/dialog.tlk"), (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8")
    for n, onde, fala in (("sppr205.spl", 0x50, 1537), ("sppr205c.itm", 0x54, 1537), ("spwi326.spl", 0x50, 1538), ("scrl1e.itm", 0x54, 1538)):
        frase = re.search(rf"^@{fala} = ~([^~]*)~", tra, re.M)[1]
        texto = tlk[struct.unpack_from("<i", (tmp_path / "override" / n).read_bytes(), onde)[0]]
        assert texto.endswith(frase) and texto.count(frase) == 1, n
