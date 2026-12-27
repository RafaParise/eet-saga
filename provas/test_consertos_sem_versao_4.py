"""instala a 4a leva e a vida do familiar duas vezes num jogo minimo de rascunho (BIFs so de leitura): o medidor acusa antes, da zero depois, repetir nao muda byte e desinstalar devolve tudo"""
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

import pytest

import sem_versao as s

JOGO = Path.home() / "Jogos/_prova-p165"
AQUI = Path(__file__).parent
MODS = {"leva": "consertos_sem_versao_4.tph", "vida": "vida_do_familiar.tph"}


def ciclos(d):
    """[[(largura, altura, x, y, bytes do quadro)]] de cada ciclo: o que o motor desenha, sem depender de onde cada coisa mora no arquivo"""
    d = zlib.decompress(d[12:]) if d[:4] == b"BAMC" else d
    nq, nc = struct.unpack_from("<HB", d, 8)
    oq, _, ob = struct.unpack_from("<III", d, 0xC)
    quadros = [struct.unpack_from("<HHhhI", d, oq + 12 * i) for i in range(nq)]
    fins = sorted({q[4] & 0x7FFFFFFF for q in quadros} | {len(d)})
    dado = {a: d[a:b] for a, b in zip(fins, fins[1:])}
    r = []
    for c in range(nc):
        n, i = struct.unpack_from("<HH", d, oq + 12 * nq + 4 * c)
        r.append([(*quadros[q][:4], dado[quadros[q][4] & 0x7FFFFFFF][:quadros[q][0] * quadros[q][1]]) if q < nq else None for q in struct.unpack_from(f"<{n}H", d, ob + 2 * i)])
    return r


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (JOGO / "chitin.key").exists() or not shutil.which("weidu"):
        pytest.skip("precisa do jogo e do WeiDU")
    import chave_jogo
    k, m = chave_jogo.K(JOGO), tmp_path_factory.mktemp("leva4")
    tipos = {e: n for n, e in k.EXT.items()}
    (m / "override").mkdir()
    (m / "lang/en_US").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", m)
    shutil.copy(JOGO / "lang/en_US/dialog.tlk", m / "lang/en_US")
    (m / "data").symlink_to(JOGO / "data")
    (m / "WeiDU.log").touch()
    for n in ("itemtype.2da", "itemanim.2da", *(f"{b}{x}.bam" for b in s.ATIRA for x in ("g2", "g2e")), *(f"{f}.cre" for f in s.VIDA_FAMILIAR)):
        a, e = n.split(".")
        (m / "override" / n).write_bytes(k.pega(a, tipos[e]))
    for nome, tph in MODS.items():
        (m / nome).mkdir()
        shutil.copy(AQUI / tph, m / nome)
        (m / nome / f"{nome}.tp2").write_text(f"BACKUP ~{nome}/backup~\nAUTHOR ~univo~\nBEGIN ~{nome}~\nINCLUDE ~{nome}/{tph}~\n")
    foto = lambda: {p.name.lower(): p.read_bytes() for p in (m / "override").iterdir()}  # noqa: E731

    def weidu(nome, modo):
        r = subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", f"{nome}/{nome}.tp2", modo, "0"], cwd=m, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=110)
        assert ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        return foto()
    antes = foto()
    uma = [weidu(n, "--force-install") for n in MODS][-1]
    # a segunda vez vem de outra pasta: com o mesmo nome o WeiDU desinstalaria antes, e repetir nao provaria nada
    for n in MODS:
        shutil.copytree(m / n, m / (n + "b"), ignore=shutil.ignore_patterns("backup"))
        t = (m / (n + "b") / f"{n}.tp2")
        t.rename(t.with_name(n + "b.tp2")).write_text(t.with_name(n + "b.tp2").read_text().replace(f"~{n}/", f"~{n}b/"))
    duas = [weidu(n + "b", "--force-install") for n in MODS][-1]
    for n in ("vidab", "levab", "vida"):
        weidu(n, "--force-uninstall")
    return antes, uma, duas, weidu("leva", "--force-uninstall")


def ler(foto):
    return lambda n, e: foto.get(f"{n}.{e}")


def test_acusa_antes_e_da_zero_depois(jogo):
    antes, uma, _, _ = jogo
    assert len(list(s.medir4(ler(antes)))) == 22 and len(list(s.familiares(ler(antes)))) == 15
    assert not list(s.medir4(ler(uma))) and not list(s.familiares(ler(uma)))


def test_repetir_e_desinstalar(jogo):
    antes, uma, duas, fim = jogo
    assert duas == uma and fim == antes


def test_a_animacao_nova_e_copia_do_golpe_e_a_velha_fica(jogo):
    antes, uma, _, _ = jogo
    for b in s.ATIRA:
        for x in ("g2", "g2e"):
            a, d = ciclos(antes[f"{b}{x}.bam"]), ciclos(uma[f"{b}{x}.bam"])
            assert d[:len(a)] == a, b
            assert len(d) == 24 and (len(a) == 24 or d[16:] == a[:8]), b


def test_so_a_vida_do_familiar_muda(jogo):
    antes, uma, _, _ = jogo
    for f, v in s.VIDA_FAMILIAR.items():
        a, d = antes[f + ".cre"], uma[f + ".cre"]
        assert struct.unpack_from("<HH", d, 0x24) == (v, v) and a[:0x24] + a[0x28:] == d[:0x24] + d[0x28:]
