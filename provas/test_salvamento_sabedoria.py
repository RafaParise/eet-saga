"""instala o salvamento_sabedoria.tph duas vezes num jogo minimo de rascunho e confere, faixa por faixa, o que cada Sabedoria de 1 a 25 recebe"""
import copy
import shutil
import struct
from pathlib import Path

import pytest

import provar_salvamento_sabedoria as m

JOGO = Path.home() / "Jogos/_prova-final-q"
LIB = m.MOD / "feitico.tpa"
LIVRO = m.LIVRO
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not LIB.exists() or not shutil.which("weidu"), reason="precisa do jogo, do mod e do WeiDU")


def efeitos(p):
    """[(op, p1, p2, tempo, duracao, recurso, especial)] da unica habilidade da magia"""
    b = p.read_bytes()
    n = struct.unpack_from("<H", b, 0x72 + 0x1E)[0]
    out = []
    for o in range(0x9A, 0x9A + 0x30 * n, 0x30):
        out.append((struct.unpack_from("<H", b, o)[0], *struct.unpack_from("<ii", b, o + 4), b[o + 12], struct.unpack_from("<I", b, o + 14)[0], b[o + 20:o + 28].split(b"\0")[0].decode().lower(), struct.unpack_from("<I", b, o + 0x2C)[0]))
    return out


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    d = tmp_path_factory.mktemp("jogo")
    return d, m.montar(JOGO, d, vezes=2)


def condicao(d, linha, sab, n):
    """a linha do splprot com o valor vindo do efeito: 4 = maior ou igual, 2 = menor; so vale se for de Sabedoria (39)"""
    c = (d / "override/splprot.2da").read_text(encoding="latin-1").splitlines()[3 + linha].split()
    assert c[1:3] == ["39", "-1"], c
    return {"4": sab >= n, "2": sab < n}[c[3]]


@precisa
def test_cada_sabedoria_recebe_o_do_livro(jogo):
    d, _ = jogo
    aplica = efeitos(d / "override/uvsaba.spl")
    assert [e[0] for e in aplica] == [326] * 10
    faixas = {e[5] for e in aplica}
    for sab, livro in LIVRO.items():
        ganhos = []
        for _, n, linha, _, _, magia, _ in aplica:
            if not condicao(d, linha, sab, n):
                continue
            trava, *tira = efeitos(d / f"override/{magia}.spl")
            bonus = tira.pop() if len(tira) == 10 else None
            assert [e[0] for e in tira] == [321] * 9 and {e[5] for e in tira} == faixas - {"uvsab0"}  # a propria faixa tira as antigas: nenhum instante sem bonus
            if trava[0] == 324 and condicao(d, trava[2], sab, trava[1]):
                assert trava[5] == magia
                continue
            if not bonus:
                assert magia == "uvsab0"
                ganhos.append(0)
                continue
            assert bonus[0] == 346 and (bonus[2], bonus[6]) == (0, m.ENCANTO) and bonus[3:5] == (0, 7), bonus  # o motor le a escola no especial; o parametro 2 e o modo (0 = soma)
            ganhos.append(bonus[1])
        assert ganhos == [livro], (sab, ganhos)


@precisa
def test_se_renova_sem_somar(jogo):
    d, _ = jogo
    assert [(e[0], e[1], e[2], e[5]) for e in efeitos(d / "override/uvsabr.spl")] == [(321, 0, 0, "uvsabr"), (272, 6, 3, "uvsabr")]
    b = (d / "override/uvsabr.eff").read_bytes()
    assert struct.unpack_from("<I", b, 0x10)[0] == 146 and b[0x30:0x38].rstrip(b"\0") == b"UVSABA"


@precisa
def test_toda_classe_e_kit_uma_vez_e_repetir_nao_muda(jogo):
    d, (um, dois) = jogo
    assert um == dois
    kits = {x.split()[5].lower() for x in um["kitlist.2da"].decode("latin-1").splitlines()[3:] if len(x.split()) > 5} - {"*"}
    com = {n[:-4]: b.decode("latin-1") for n, b in um.items() if b"AP_UVSABR" in b}
    assert kits <= set(com) and {"clabfi01", "clabma01", "clabpr01", "clabth01", "clabso01", "clabmo01", "clabsh01"} <= set(com)
    for n, t in com.items():
        linhas = [x.split() for x in t.splitlines() if "AP_UVSABR" in x]
        assert len(linhas) == 1 and set(linhas[0][1:]) == {"AP_UVSABR"} and len(linhas[0]) - 1 == len(t.splitlines()[2].split()), n


@precisa
def test_a_ficha_fora_da_media_nasce_com_o_efeito(jogo):
    d, (um, _) = jogo
    fichas = {n: b for n, b in um.items() if n.endswith(".cre")}
    assert len(fichas) > 500  # so as dos BIFs: o ensaio nao copia as do override
    for n, b in fichas.items():
        o, q = struct.unpack_from("<II", b, 0x2C4)
        tam, op, p1, tempo, rec = (264, 8, 0x14, 0x1C, 0x28) if b[0x33] else (48, 0, 4, 12, 20)
        nossos = [i for i in range(o, o + q * tam, tam) if b[i + rec:i + rec + 8].rstrip(b"\0") == b"UVSABR"]
        assert (0 < b[0x23B] < 8 or b[0x23B] > 14) and len(nossos) == 1, n
        assert struct.unpack_from("<H", b, nossos[0] + op)[0] == 146 and struct.unpack_from("<ii", b, nossos[0] + p1) == (1, 1) and b[nossos[0] + tempo] == 1, n


def test_a_ficha_do_save_diz_o_modo_e_a_escola():
    """28/12/2026: com a escola no parametro 2 o efeito fica na ficha e o motor nao faz nada; o juiz tem de ver a diferenca"""
    for v2 in (0, 1):
        f = bytearray(0x2D4 + 80 + 264)
        f[0x33] = v2
        struct.pack_into("<I", f, 0x2B8, 0x2D4)
        struct.pack_into("<IIII", f, 0x2BC, 0x2D4, 0, 0x2D4 + 80, 1)
        e, (op, p1, esp) = 0x2D4 + 80, (8, 0x14, 0x40) if v2 else (0, 4, 0x2C)
        struct.pack_into("<H", f, e + op, 346)
        struct.pack_into("<ii", f, e + p1, 3, 0)
        struct.pack_into("<I", f, e + esp, 4)
        assert m.ficha(bytes(f))["bonus"] == [(3, 0, 4)]


def certa():
    def x(sab, marcas=None):
        return {"sab": sab, "bonus": [(LIVRO[sab], 0, 4)] if LIVRO[sab] else [], "marcas": marcas or {}, "amuleto": False}
    s = {k: {**{q: x(n) for q, n in (m.SAB if k in ("s1", "s2") else {**m.MUDA, "UVT4": 3} if k == "s5" else m.MUDA).items()}, **{q: x(n) for q, n in m.BICHOS.items()}} for k in m.PARADAS}
    s["s2"]["UVT0"]["marcas"], s["s2"]["UVT1"]["marcas"] = {"UVRENCA": 6, "UVREVOC": 5}, {"UVREVOC": 7}
    s["s5"]["UVT4"]["amuleto"] = True
    s["s1"][m.LONGE]["bonus"] = s["s2"][m.LONGE]["bonus"] = []  # longe, ainda sem disparar
    return s


def test_o_juiz():
    assert m.comparar(certa())[0] == 0
    for muda, saida in ((lambda s: s["s1"]["UVT1"].update(bonus=[]), 1), (lambda s: s["s3"]["UVT0"].update(bonus=[(3, 0, 4), (3, 0, 4)]), 1), (lambda s: s["s4"]["UVT4"].update(bonus=[(2, 0, 4)] * 2), 1),
                        (lambda s: s["s1"]["UVRSAB18"].update(bonus=[]), 1), (lambda s: s["s1"]["UVT1"].update(bonus=[(4, 4, 0)]), 1), (lambda s: s["s2"]["UVT1"]["marcas"].update(UVRENCA=1), 1), (lambda s: s["s2"]["UVT1"].update(marcas={}), 2),
                        (lambda s: s["s2"]["UVT0"]["marcas"].pop("UVRENCA"), 2), (lambda s: s["s4"]["UVT0"]["marcas"].update(UVRSUJO=1), 2),
                        (lambda s: s["s5"]["UVT4"].update(bonus=[(2, 0, 4)]), 1), (lambda s: s["s6"]["UVT4"].update(bonus=[(-3, 0, 4)]), 1), (lambda s: s["s3"].pop("UVT2"), 2), (lambda s: s["s3"][m.LONGE].update(bonus=[]), 1),
                        (lambda s: s["s5"]["UVT4"].update(amuleto=False), 2), (lambda s: s["s6"]["UVT4"].update(amuleto=True), 2), (lambda s: s.update(s4={}), 2)):
        s = copy.deepcopy(certa())
        muda(s)
        assert m.comparar(s)[0] == saida, m.comparar(s)


def test_uma_magia_por_vez_em_cada_um():
    assert not any(x.count("UVRENCA") for _, x in m.fases()) and sum(x == f"uvGota = {m.GOTAS}" for _, x in m.fases()) == 1 and m.lua().count("uvTickGota = uvTick") == 1


def test_o_lua_compila_e_os_passos_batem(tmp_path):
    if shutil.which("luac"):
        import subprocess
        (tmp_path / "x.lua").write_text(m.lua(), encoding="utf-8")
        assert subprocess.run(["luac", "-p", str(tmp_path / "x.lua")]).returncode == 0
    assert sum("SaveGame" in x for _, x in m.fases()) == len(m.PARADAS) and all(len(n) <= 8 for n in (*m.magias(), *m.BICHOS))


@precisa
def test_o_amuleto_poe_sabedoria_3():
    b = m.amuleto(m.K(JOGO).pega("AMUL25", 0x3ED))
    o = struct.unpack_from("<I", b, 0x6A)[0]
    assert struct.unpack_from("<HBBiiB", b, o) == (49, 1, 0, 3, 1, 2) and b[o + 0x12] == 100 and len(b) == o + 48
