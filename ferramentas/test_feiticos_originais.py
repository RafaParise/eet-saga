"""feiticos_originais.tph com WeiDU de verdade num jogo de mentira: a Nevoa da Morte e o Abi-Dalzim ficam como no jogo comprado, o feitico do jogador nao muda, e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import feiticos_originais as p
import furia_animal as fu
from lojas_itens import Leitor

RAIZ = Path(__file__).resolve().parent.parent
COPIA = next((z for n in ("leva20", "tel-l20", "leva19") if ((z := Path.home() / f"Jogos/_prova-{n}") / "chitin.key").exists()), Path("sem-copia"))
pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
VEM = (*fu.FURIAS, "sppr522b", "idwi019", "idwi805", "spwi614", "spwi812")


def da_nevoa():
    """o projetil da Nevoa da Morte do jogador: o numero da serie uvprNNN muda com a montagem"""
    l = Leitor(COPIA)
    b = l.ler("spwi614", "spl")
    ids = {int(x[0], 0): x[1].lower() for y in l.ler("projectl", "ids").decode("latin-1").splitlines() if len(x := y.split()) == 2 and x[0][0].isdigit()}
    o, n = struct.unpack_from("<IH", b, 0x64)
    return sorted({ids[struct.unpack_from("<H", b, o + 40 * i + 0x26)[0] - 1] for i in range(n)})


NEVOA = da_nevoa() if (COPIA / "chitin.key").exists() else []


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
    for n in VEM:
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    for n in ("projectl", "missile", "splstate"):
        (t / f"override/{n}.ids").write_bytes(l.ler(n, "ids"))
    for n in NEVOA:
        (t / f"override/{n}.pro").write_bytes(l.ler(n, "pro"))
    for n in ("furia_animal", "feiticos_originais", "consertos_textos"):
        shutil.copy(RAIZ / f"mods/univo_eet/lib/{n}.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/feiticos_originais.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~t~\nINCLUDE ~univo_eet/lib/consertos_textos.tph~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    le = lambda: {a.name.lower(): a.read_bytes() for a in (t / "override").iterdir()}  # noqa: E731
    voltas = [le()]
    for v in ("0", "1", "2"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", v, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append(le())
    return t, voltas


def test_antes_reprova_e_depois_passa(jogo, capsys):
    assert p.main([str(jogo[0])]) == 0 and fu.main([str(jogo[0])]) == 0, capsys.readouterr().out
    if Leitor(COPIA).ler("uvnevo1", "spl"):
        pytest.skip("a copia ja tem o 2830")
    assert p.main([str(COPIA)]) == 1
    dito = capsys.readouterr().out
    assert "falta o degrau 3" in dito and "no nivel 1:" in dito and "A REGUA" not in dito


def test_de_novo_da_no_mesmo(jogo):
    assert jogo[1][2] == jogo[1][3]


def test_o_do_jogador_nao_muda(jogo):
    antes, _, um, _ = jogo[1]
    for n in ("spwi614.spl", "spwi812.spl", *(f"{x}.pro" for x in NEVOA)):
        assert antes[n] == um[n], n


def test_o_resto_do_cabecalho_fica(jogo):
    """nome, icone, escola e nivel ficam; so a descricao e a conta das formas e dos efeitos mudam"""
    antes, _, um, _ = jogo[1]
    for n in ("idwi019.spl", "idwi805.spl"):
        assert antes[n][:0x50] == um[n][:0x50] and antes[n][0x54:0x64] == um[n][0x54:0x64], n
        assert (len(um[n]) - struct.unpack_from("<I", um[n], 0x6A)[0]) % 0x30 == 0


def test_sem_o_projetil_proprio_a_regua_reprova(jogo):
    l = Leitor(jogo[0])
    b = bytearray(l.ler("idwi019", "spl"))
    struct.pack_into("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x26, 718)
    assert p.projetil(l, bytes(b)) != p.PULSO


def test_quem_sai_da_nevoa_recomeca(jogo):
    l = Leitor(jogo[0])
    assert p.pulsos(l, 7) == [4, 8, 16, 16, 16, 16, 16]
    assert p.pulsos(l, 6, sai=(3, 4)) == [4, 8, 16, 0, 0, 4]


def test_os_estados_do_acido_sao_so_nossos(jogo):
    """ACID_LEVEL_2 e 3 existem no jogo e nenhum feitico ou item os punha antes"""
    l = Leitor(COPIA)
    donos = {n for ext in ("spl", "itm") for n in l.nomes(ext) if len(b := l.ler(n, ext) or b"") >= 0x72 for op, _, p2, *_ in fu.efeitos(b) if op == 328 and p2 in (253, 254)}
    assert donos <= {"uvnevo1", "uvnevo2", "uvnevo3"}


def test_degrau_sem_nome_barra_calado(jogo):
    """01/01/2027: os degraus nao tem nome, e o 324 procura o nome de quem barra (queda da aura, 29/12); o 2250 passa antes do 2830 e nao os alcanca"""
    import barreira_muda
    ruim = [x for x in barreira_muda.achar(jogo[0])[0] if x[0].lower().startswith("uvnevo")]
    assert not ruim
