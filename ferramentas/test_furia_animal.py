"""furia_animal.tph com WeiDU de verdade num jogo de mentira: a loucura volta aos dois, com o arquivo do original; so o texto muda nos feiticos; instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import furia_animal as p
from lojas_itens import Leitor

RAIZ = Path(__file__).resolve().parent.parent
COPIA = next((z for n in ("tel-l20", "leva21", "leva20") if ((z := Path.home() / f"Jogos/_prova-{n}") / "chitin.key").exists()), Path("sem-copia"))
ORIGINAL = RAIZ / "Icewind Dale Enhanced Edition"
if not ORIGINAL.exists():  # worktree: os jogos comprados moram na pasta principal
    ORIGINAL = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/Icewind Dale Enhanced Edition"
com_jogo = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
ARQ = (*p.FURIAS, "sppr522b", "idpr517b", "iwpr517b")


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    t, l = tmp_path_factory.mktemp("jogo"), Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in (*p.FURIAS, "sppr522b"):
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    for n in ("furia_animal", "consertos_textos"):
        shutil.copy(RAIZ / f"mods/univo_eet/lib/{n}.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/furia_animal.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~t~\nINCLUDE ~univo_eet/lib/consertos_textos.tph~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    le = lambda: {n: a.read_bytes() for n in ARQ if (a := t / f"override/{n}.spl").exists()}  # noqa: E731
    voltas = [le()]
    for v in ("0", "1", "2"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", v, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append(le())
    return t, voltas


@com_jogo
def test_antes_reprova_e_depois_passa(jogo, capsys):
    assert p.main([str(jogo[0])]) == 0, capsys.readouterr().out
    if "idpr517b" in jogo[1][0] or Leitor(COPIA).ler("idpr517b", "spl"):
        pytest.skip("a copia ja tem o conserto")
    assert p.main([str(COPIA)]) == 1
    assert capsys.readouterr().out.count("nunca ha loucura") == 2


@com_jogo
def test_de_novo_da_no_mesmo_e_so_o_texto_muda(jogo):
    antes, _, um, dois = jogo[1]
    assert um == dois
    for n in p.FURIAS:
        assert antes[n][:0x50] + antes[n][0x54:] == um[n][:0x50] + um[n][0x54:], n
    assert um["sppr522b"] == um["idpr517b"] == um["iwpr517b"] == antes["sppr522b"]


@com_jogo
def test_o_numero_da_forca_escrito_pelo_2800_fica(jogo):
    l = Leitor(jogo[0])
    for n, forca in (("idpr517", 19), ("iwpr517", 21)):
        texto = l.txt(struct.unpack_from("<i", jogo[1][2][n], 0x50)[0])
        assert f"Força de {forca}" in texto and texto.count("loucura furiosa") == 1, n


@pytest.mark.skipif(not ORIGINAL.exists(), reason="precisa do jogo comprado")
def test_o_original_comprado_passa_na_mesma_regua():
    l = Leitor(ORIGINAL)
    assert not [x for x in p.julgar(l, "sppr522") if "texto" not in x]
    assert ("sppr522", "sppr522b") not in p.sem_filho(l)


def test_filho_sem_nome_e_o_do_dono_mais_b():
    assert p.filho("iwpr517", "") == "iwpr517b" and p.filho("iwwi511", "iwwi511x") == "iwwi511x"
