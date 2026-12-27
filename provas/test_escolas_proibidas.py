"""escolas_proibidas.tph: cada magia de mago fica proibida aos especialistas do livro, so elas mudam, e a descricao diz o mesmo"""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p198"
TPH = Path(__file__).with_name("escolas_proibidas.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
ABJ, CONJ, ADIV, ENC, ILUS, INV, NECRO, TRANS = (0x40 << i for i in range(8))
# Player's Handbook, tabela 22: especialista -> escolas proibidas (numero do jogo)
LIVRO = {ABJ: {8, 5}, CONJ: {6, 3}, ADIV: {2}, ENC: {6, 7}, ILUS: {7, 6, 1}, INV: {4, 2}, NECRO: {5, 4}, TRANS: {1, 7}}
APRENDE = re.compile(r"(spwi[1-9][0-4]\d|spwi299|idwi517)\.spl")


def textos(tlk):
    b = tlk.read_bytes()
    so, = struct.unpack_from("<I", b, 14)
    le = lambda r: (lambda o, n: b[so + o:so + o + n].decode())(*struct.unpack_from("<II", b, 18 + 26 * r + 18))  # noqa: E731
    return {r: le(r) for r in range(9560, 9576)}


@pytest.fixture(scope="module", params=["pt_BR", "en_US"])
def feito(request, tmp_path_factory):
    """(lingua, magias antes, depois, textos antes, depois, saida da 2a instalacao igual?)"""
    t, lingua = tmp_path_factory.mktemp("jogo"), request.param
    (t / "override").mkdir()
    for x in {lingua, "en_US"}:  # o instalador so reconhece o jogo com o ingles presente
        (t / "lang" / x).mkdir(parents=True)
        for p in (JOGO / "lang" / x).glob("dialog*.tlk"):
            shutil.copy(p, t / "lang" / x)
    shutil.copy(JOGO / "chitin.key", t)
    (t / "data").symlink_to((JOGO / "data").resolve())
    for p in (JOGO / "override").iterdir():
        if p.name.lower().startswith(("spwi", "idwi")) or p.suffix.lower() == ".itm":
            shutil.copy(p, t / "override" / p.name.lower())
    k, tlk = K(JOGO), t / "lang" / lingua / "dialog.tlk"
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    falas, voltas = [textos(tlk)], []
    for i in "ab":
        (t / i).mkdir()
        shutil.copy(TPH, t / i / "x.tph")
        (t / i / f"{i}.tp2").write_text(f"BACKUP ~{i}/backup~\nAUTHOR ~univo~\nBEGIN ~{i}~\nINCLUDE ~{i}/x.tph~\n")
        s = subprocess.run(["weidu", "--game", ".", "--use-lang", lingua, "--no-exit-pause", "--noautoupdate", "--skip-at-view", f"{i}/{i}.tp2", "--force-install", "0"], cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=110).stdout
        assert "SUCCESSFULLY INSTALLED" in s and "WITH WARNINGS" not in s, s[-1500:]
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir() if p.suffix.lower() in (".spl", ".itm")})
        falas.append(textos(tlk))
    for n in voltas[0]:
        antes.setdefault(n, k.pega(n[:-4].upper(), 0x3EE if n.endswith("spl") else 0x3ED))
    return lingua, antes, voltas, falas


def test_cada_especialista_com_as_escolas_do_livro(feito):
    _, _, (z, _), _ = feito
    vistas = 0
    for n, b in z.items():
        if not APRENDE.fullmatch(n) or struct.unpack_from("<H", b, 0x1C)[0] != 1:
            continue
        x, escola, circulo = struct.unpack_from("<I", b, 0x1E)[0], b[0x25], struct.unpack_from("<I", b, 0x34)[0]
        vistas += 1
        for quem, quais in LIVRO.items():
            if escola in quais and not (quem == CONJ and escola == 3 and circulo < 5):
                assert x & quem, (n, hex(quem))
        if quem_menor := escola == 3 and circulo < 5 and not x & 0x3FC0 & ~CONJ:
            assert quem_menor and not x & CONJ, n
    assert vistas > 200


def test_so_a_proibicao_muda_e_so_das_magias_de_mago(feito):
    _, a, (z, _), _ = feito
    mudou = [n for n in z if n.endswith(".spl") and z[n] != a[n]]
    assert len(mudou) > 100
    for n in mudou:
        assert APRENDE.fullmatch(n) and z[n][:0x1E] == a[n][:0x1E] and z[n][0x22:] == a[n][0x22:]
        d = struct.unpack_from("<I", z[n], 0x1E)[0] ^ struct.unpack_from("<I", a[n], 0x1E)[0]
        assert not d & ~0x3FC0, n


def ensina(b):
    """a magia que o pergaminho ensina, ou None"""
    h, hn, f = struct.unpack_from("<IHI", b, 0x64)
    for i in range(h, h + 0x38 * hn, 0x38):
        n, um = struct.unpack_from("<HH", b, i + 0x1E)
        for e in range(f + 0x30 * um, f + 0x30 * (um + n), 0x30):
            if struct.unpack_from("<H", b, e)[0] == 147:
                return b[e + 0x14:e + 0x1C].split(b"\0")[0].decode().lower() + ".spl"


def test_o_pergaminho_proibe_os_mesmos_que_a_magia(feito):
    _, a, (z, _), _ = feito
    itens = {n: b for n, b in z.items() if n.endswith(".itm") and struct.unpack_from("<H", b, 0x1C)[0] == 11}
    vistos = 0
    for n, b in itens.items():
        m = ensina(b)
        if m and APRENDE.fullmatch(m) and m in z:
            vistos += 1
            assert (b[0x2F] & 0xC0) | (b[0x2D] & 0x3F) << 8 == struct.unpack_from("<I", z[m], 0x1E)[0] & 0x3FC0, (n, m)
    assert vistos > 150
    for n in (n for n in z if n.endswith(".itm") and z[n] != a[n]):
        assert n in itens and [i for i in range(len(a[n])) if a[n][i] != z[n][i]] in ([0x2D], [0x2F], [0x2D, 0x2F]), n


def test_a_descricao_diz_as_escolas_do_livro(feito):
    lingua, _, _, (a, z, _) = feito
    pt = lingua == "pt_BR"
    nomes = {1: "Abjuração", 2: "Conjuração", 3: "Adivinhação", 4: "Encantamento", 5: "Ilusão", 6: "Invocação", 7: "Necromancia", 8: "Alteração"} if pt else {1: "Abjuration", 2: "Conjuration", 3: "Divination", 4: "Enchantment", 5: "Illusion", 6: "Invocation", 7: "Necromancy", 8: "Alteration"}
    for i, quais in enumerate(LIVRO.values()):
        linha, = [x for x in z[9564 + i].splitlines() if ("nem lançar" if pt else "learn or cast") in x]
        assert {k for k, v in nomes.items() if v in linha} == quais, linha
        assert [x for x in z[9564 + i].splitlines() if x != linha] == [x for x in a[9564 + i].splitlines() if "nem lançar" not in x and "learn or cast" not in x]
    assert all(a[r] == z[r] for r in a if not 9564 <= r <= 9571)


def test_duas_vezes_da_no_mesmo(feito):
    _, _, (z, w), (_, b, c) = feito
    assert z == w and b == c


def test_conjurador_aprende_alteracao(feito):
    """27/12/2026: o Olho do Mago vem de fabrica como Alteracao e proibido ao Conjurador; a instalacao nao o tocava, e os outros testes so olhavam o que ela grava"""
    _, _, (z, _), _ = feito
    k, vistas = K(JOGO), 0
    for c in range(1, 10):
        for i in range(50):
            n = f"spwi{c}{i:02d}"
            try:
                b = z.get(n + ".spl") or k.pega(n.upper(), 0x3EE)
            except KeyError:
                continue
            if b and struct.unpack_from("<H", b, 0x1C)[0] == 1 and b[0x25] == 8:
                vistas += 1
                assert not struct.unpack_from("<I", b, 0x1E)[0] & CONJ, n
    assert vistas > 20
