"""P109: o conferidor dos itens inacabados e os componentes 1180 e 1190 no WeiDU, num jogo em miniatura: repetir nao muda nada e desinstalar devolve tudo."""
import shutil
import struct
import subprocess
from pathlib import Path

import itens_inacabados as ii
import provar_inacabados as pi
import pytest
from lojas_itens import TIPOS, Leitor, ler_sto, ler_tlk

RAIZ = Path(__file__).resolve().parent.parent
MOD = RAIZ / "mods/univo_eet"
JOGO = next((p for p in (Path.home() / "Jogos/_prova-iwd2ui", Path.home() / "Jogos/_prova-e") if (p / "weidu").is_file()), None)
com_jogo = pytest.mark.skipif(not JOGO, reason="sem a copia do jogo")
POCOES = {"ption2k": set(), "ption2l": set(), "ption2m": pi.LADRAO, "ption2n": {pi.ACERTO}}


def test_acusa_sem_motivo_e_terminado_pela_metade():
    d = {"motivos": {"teste": ["poo", "velho*"]}, "terminados": {"a": "x", "b": "x", "c": "x"}}
    itens = {"a": ("A", "texto", "IA"), "b": ("B", "(Provisório)", "SEMICONE")}
    orf = [("OCULTO", "poo", "Poo", False, []), ("OCULTO", "z", "Zê", False, []), ("PRESO", "garra", "Garra", False, []), ("OCULTO", "b", "B", True, [])]
    ruim, avisos = ii.conferir(orf, d, itens, {"IA"})
    assert ruim == ["sem decisao: z (Zê)", "b (B): falta descricao, desenho SEMICONE, quem o entregue", "nao existe no jogo: c"]
    assert avisos == ["motivo sem item: velho*"]


def test_prova_em_jogo_acusa_o_que_falta_e_o_que_sobra():
    assert set(pi.USOS) == {*POCOES, "hgstone"} and all(POCOES[i] | {pi.VIDA} == pi.USOS[i][1] for i in POCOES)
    vazia = bytes(0x2D4)
    assert len(pi.conferir(({"AERIE": vazia, "HAERDALIS": vazia}, vazia), ({"AERIE": vazia}, vazia))) == 5


def miniatura(t, tph, arquivos=()):
    """pasta de jogo minima com o override so com `arquivos`; devolve weidu(modo, certo) -> {arquivo: bytes}, com os dois dialog.tlk junto"""
    for x in ("override", "univo_eet/lib", "univo_eet/tra", "lang/pt_BR", "lang/en_US"):
        (t / x).mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (t / x).symlink_to(JOGO / x)
    for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "engine.lua", "weidu.conf"):
        shutil.copyfile(JOGO / x, t / x)
    shutil.copyfile(JOGO / "dialog.tlk", t / "lang/en_US/dialog.tlk")
    for n, b in arquivos:
        (t / "override" / n).write_bytes(b)
    for x in (tph, "vender.tpa"):
        shutil.copyfile(MOD / "lib" / x, t / "univo_eet/lib" / x)
    shutil.copyfile(MOD / "tra/pt_br/setup.tra", t / "univo_eet/tra/setup.tra")
    (t / "univo_eet/univo_eet.tp2").write_text(f"BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nLANGUAGE ~pt~ ~pt~ ~univo_eet/tra/setup.tra~\nBEGIN ~m~\nINCLUDE ~univo_eet/lib/{tph}~\n", encoding="utf-8")

    def weidu(modo, certo):
        r = subprocess.run([str(JOGO / "weidu"), "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=t, capture_output=True, text=True, errors="replace", timeout=90, stdin=subprocess.DEVNULL)
        assert certo in r.stdout, r.stdout[-1500:]  # ele devolve 0 ate em erro fatal
        return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}
    return weidu


@com_jogo
def test_1180_instala_repete_e_desinstala(tmp_path):
    l = Leitor(JOGO)
    guardado = {p.name.lower(): p for p in (JOGO / "univo_eet/backup/1180").glob("*")} if "ption2ki.bam" in l.over else {}  # copia que ja tem o 1180: os itens de antes

    def de_antes(n):
        nome, ext = n.split(".")
        if n in guardado:
            return guardado[n].read_bytes()
        so_lido = nome in ("potn41", "ohnnote5", "bdscrl03")  # o 1180 nao muda estes tres
        return l.jogo.conteudo(nome, TIPOS[ext]) if guardado and not so_lido else l.ler(nome, ext)
    nomes = [*(f"{i}.itm" for i in (*POCOES, "potn41", "hgstone", "ohnnote5", "bdscrl03")), "trrak01.sto", "hgkar01.sto", "ohnvicro.cre", "bddssen.cre"]
    antes = {n: de_antes(n) for n in nomes}
    weidu = miniatura(tmp_path, "inacabados.tph", antes.items())
    um = weidu("--force-install", "SUCCESSFULLY INSTALLED")
    for i, quer in POCOES.items():
        b, velho = um[f"{i}.itm"], antes[f"{i}.itm"]
        o, n = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x1E)[0]
        tem = {(op, p1, p2) for op, _, _, p1, p2 in (struct.unpack_from("<HBBiI", b, o + 48 * k) for k in range(n))}
        assert tem & pi.NOSSOS == quer | {pi.VIDA}, i
        assert b[8:16] == velho[8:16] and b[0x34:0x38] == velho[0x34:0x38] and b[0x3A:0x42] == velho[0x3A:0x42], "nome, preco e desenho sao os do original"
        assert struct.unpack_from("<I", b, 0x1E)[0] & ~0x20000000 == struct.unpack_from("<I", velho, 0x1E)[0], "quem pode beber: so o monge a mais"
        for letra in "ig":
            d = um[f"{i}{letra}.bam"]
            assert d[:8] == b"BAM V1  " and d[struct.unpack_from("<I", d, 0x10)[0]:][:3] == b"\0\xff\0", "o verde do transparente fica"
    assert len({um[f"{i}i.bam"] for i in POCOES}) == 4
    assert struct.unpack_from("<H", um["hgstone.itm"], 0x1C)[0] == 0 and um["hgstone.itm"][-240:] == antes["hgstone.itm"][-240:], "a Pedra Fria nao muda de efeito"
    preco = lambda b: struct.unpack_from("<I", b, 0x34)[0]  # noqa: E731
    assert preco(um["hgstone.itm"]) == preco(l.jogo.conteudo("ring02", TIPOS["itm"])), "o preco e o do anel de resistencia ao fogo do original"
    for loja, itens in (("trrak01.sto", set(POCOES)), ("hgkar01.sto", {"hgstone"})):
        v, n = ler_sto(antes[loja])[2], ler_sto(um[loja])[2]
        assert n[:len(v)] == v and {x[0] for x in n[len(v):]} == itens
    for ficha, item in (("ohnvicro.cre", "ohnnote5"), ("bddssen.cre", "bdscrl03")):
        a, b = pi.mochila(antes[ficha]), pi.mochila(um[ficha])
        assert set(b) == set(a) | {item}
    assert um["potn41.itm"] == antes["potn41.itm"]
    assert weidu("--force-install", "SUCCESSFULLY INSTALLED") == um
    assert weidu("--force-uninstall", "SUCCESSFULLY REMOVED") == antes


@com_jogo
def test_1190_troca_uma_vez_so_e_desinstala(tmp_path):
    ler = lambda: [ler_tlk(tmp_path / f"lang/pt_BR/{x}.tlk") for x in ("dialog", "dialogf")]  # noqa: E731
    weidu = miniatura(tmp_path, "falas_trocadas.tph")
    ele, ela = ler()
    if "herói" in ele[239476]:
        pytest.skip("a copia ja tem o 1190")
    weidu("--force-install", "SUCCESSFULLY INSTALLED")
    ele2, ela2 = ler()
    mudou = [i for i, (a, b) in enumerate(zip(ele, ele2)) if a != b]
    assert len(mudou) == 14 and all(ele2[i] == ela[i] and ela2[i] == ele[i] for i in mudou)
    assert [i for i, (a, b) in enumerate(zip(ela, ela2)) if a != b and i not in mudou] == [230595] and ela2[230595] == ele[230595]
    weidu("--force-uninstall", "SUCCESSFULLY REMOVED")
    assert ler() == [ele, ela]
