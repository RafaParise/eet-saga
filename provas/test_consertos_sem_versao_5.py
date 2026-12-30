"""instala a 5a leva duas vezes num jogo minimo de rascunho: o medidor acusa antes, da zero depois, repetir nao muda byte, desinstalar devolve tudo, e so mudam o alvo do raio e a variavel do Matador"""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import sem_versao as s

JOGO = Path.home() / "Jogos/_prova-p165"
AQUI = Path(__file__).parent


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (JOGO / "chitin.key").exists() or not shutil.which("weidu"):
        pytest.skip("precisa do jogo e do WeiDU")
    import chave_jogo
    k, m = chave_jogo.K(JOGO), tmp_path_factory.mktemp("leva5")
    k.EXT.update({0x3F8: "eff", 0x3EF: "bcs"})
    tipos = {e: n for n, e in k.EXT.items()}
    (m / "override").mkdir()
    (m / "lang/en_US").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", m)
    shutil.copy(JOGO / "lang/en_US/dialog.tlk", m / "lang/en_US")
    (m / "data").symlink_to(JOGO / "data")
    (m / "WeiDU.log").touch()
    for x in (JOGO / "override").iterdir():
        if x.suffix.lower() == ".ids" and x.name.lower() != "add_spell.ids":  # o WeiDU consome este ao abrir, ate num componente vazio
            shutil.copy(x, m / "override" / x.name.lower())
    for n in ("gtlb.bcs", "spinhumr.spl", "spinhums.spl", "spinhums.eff"):
        a, e = n.split(".")
        (m / "override" / n).write_bytes(k.pega(a, tipos[e]))
    for nome in ("leva", "levab"):  # a segunda vez vem de outra pasta: com o mesmo nome o WeiDU desinstalaria antes
        (m / nome).mkdir()
        shutil.copy(AQUI / "consertos_sem_versao_5.tph", m / nome)
        (m / nome / f"{nome}.tp2").write_text(f"BACKUP ~{nome}/backup~\nAUTHOR ~univo~\nBEGIN ~{nome}~\nINCLUDE ~{nome}/consertos_sem_versao_5.tph~\n")
    foto = lambda: {p.name.lower(): p.read_bytes() for p in (m / "override").iterdir()}  # noqa: E731

    def weidu(nome, modo):
        r = subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", f"{nome}/{nome}.tp2", modo, "0"], cwd=m, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=110)
        assert ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        return foto()
    antes = foto()
    uma, duas = weidu("leva", "--force-install"), weidu("levab", "--force-install")
    weidu("levab", "--force-uninstall")
    return antes, uma, duas, weidu("leva", "--force-uninstall")


def medir(foto):
    return [n for n, _ in s.medir5(lambda n, e: foto.get(f"{n}.{e}"))]


def test_acusa_antes_e_da_zero_depois(jogo):
    antes, uma, _, _ = jogo
    assert medir(antes) == ["gtlb.bcs", "spinhumr.spl"] and medir(uma) == []


def test_repetir_e_desinstalar(jogo):
    antes, uma, duas, fim = jogo
    assert duas == uma and fim == antes


def test_so_muda_o_que_devia(jogo):
    antes, uma, _, _ = jogo
    assert {n for n in uma if uma[n] != antes.get(n)} == {"gtlb.bcs", "spinhumr.spl", "spinhumv.eff"}
    a, d = antes["gtlb.bcs"].splitlines(), uma["gtlb.bcs"].splitlines()
    assert len(a) == len(d) and [x for x, y in zip(a, d) if x != y] == [b'0 0 0 0 0 0 0 17 0 0 0 0 ""OB']


def test_o_matador_volta_com_a_variavel_em_zero(jogo):
    antes, uma, _, _ = jogo
    e, d, b = uma["spinhumv.eff"], uma["spinhumr.spl"], antes["spinhumr.spl"]
    assert struct.unpack_from("<I", e, 0x10)[0] == 265 and struct.unpack_from("<ii", e, 0x1C) == (0, 0)
    assert e[0x30:0x38] == b"SLAYER10" and e[0x94:0x9C] == antes["spinhums.eff"][0x94:0x9C] == b"*PINHUMS"  # o mesmo pai que a transformacao voluntaria barra
    novos = [x for x in s.efeitos(d, "spl") if x not in s.efeitos(b, "spl")]
    assert [(op, m) for _, op, _, m in novos] == [(177, "spinhumv")] and len(d) == len(b) + 48
