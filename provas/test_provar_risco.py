"""provar_risco.py e provar_sequencia.py sem abrir o jogo: a regua que diz quem veio, quem ficou, e o livro de magias escrito na ficha."""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_risco as r
import provar_sequencia as s


def bicho(fim=None, nome=b"x", lado=4, op=68):
    """ficha minima com um efeito que manda a criatura embora em `fim` segundos do relogio do jogo"""
    b = bytearray(0x2D4)
    b[0x270], b[0x280:0x280 + len(nome)] = lado, nome
    if fim is not None:
        struct.pack_into("<II", b, 0x2C4, len(b), 1)
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<I", e, 0x20, int(fim * 15))
        b += e
    return bytes(b)


def test_some_em():
    assert r.some_em(bicho(220), 100) == 120
    assert r.some_em(bicho(220, op=12), 100) is None and r.some_em(bicho(), 100) is None


def test_clone_novo_nao_passa_pelo_velho():
    """25/12: o clone de uma magia tem o mesmo arquivo do clone da anterior; so o fim do prazo os separa"""
    velho, novo = ("H09KENS", bicho(220)), ("H09KENS", bicho(9200))
    assert r.novas((100, [velho]), (9100, [novo])) == [novo]
    assert r.novas((100, [velho]), (110, [velho])) == []


def test_quem_mora_na_area_nao_conta_e_repetida_conta():
    mora, urso = ("GUARDA", bicho()), ("EARBRSU", bicho(280))
    assert r.novas((100, [mora]), (110, [mora, urso, urso])) == [urso, urso]


class Falso:
    """so o que o conferir usa do leitor de magias"""
    class k:
        r, ov = [], {}

        @staticmethod
        def pega(n, t):
            return bytes(0x72)

    def texto(self, i):
        return "Magia"


@pytest.mark.parametrize("com,fim,estado", [
    ([("RSO", bicho(220))], [], "ok"),
    ([("RSO", bicho(220))], [("RSO", bicho(220))], "ERRO"),           # passou o prazo e continua la
    ([("RSO", bicho(160))], [], "OLHAR"),                             # prazo menor que o dos dados
    ([("RSO", bicho(220)), ("INTRUSO", bicho(220))], [], "OLHAR"),    # veio mais gente que a prevista
    ([], [], "OLHAR"),                                                # ninguem veio
])
def test_conferir_invocacao(monkeypatch, com, fim, estado):
    monkeypatch.setattr(r, "chama", lambda x, n: {"URSO": {120}})
    monkeypatch.setattr(r, "se_apaga", lambda x, c: False)
    monkeypatch.setattr(r, "chance", lambda x, n: 100)
    monkeypatch.setattr(r, "lidos", lambda d: [(90, {}, []), (103, {}, com), (9200, {}, fim)])
    assert r.conferir(Falso(), Path("/nada"), "chama0", ["SPWI999"])[0][1] == estado


def test_save_que_falta_e_sem_prova(monkeypatch):
    monkeypatch.setattr(r, "lidos", lambda d: [(90, {}, [])])
    assert r.conferir(Falso(), Path("/nada"), "chama0", ["SPWI999"])[0][1] == "SEM PROVA"


def test_livro_escrito_na_ficha():
    f = s.com_livro(bytes(0x2D4), {1: [("SPWI112", 3)], 4: [("SPWI408", 1)]})
    assert s.memorizadas(f, "SPWI112") == 3 and s.memorizadas(f, "SPWI408") == 1 and s.memorizadas(f, "SPWI212") == 0
    o, n = struct.unpack_from("<II", f, 0x2A8)
    linhas = [struct.unpack_from("<HHHHII", f, o + 16 * i) for i in range(n)]
    assert n == 17 and linhas[7] == (0, 3, 3, 1, 0, 3) and linhas[10] == (3, 1, 1, 1, 3, 1)


def test_magia_gasta_nao_conta_como_memorizada():
    f = bytearray(s.com_livro(bytes(0x2D4), {1: [("SPWI112", 2)]}))
    struct.pack_into("<I", f, struct.unpack_from("<I", f, 0x2B0)[0] + 8, 0)
    assert s.memorizadas(bytes(f), "SPWI112") == 1


def test_todo_caso_tem_as_tres_marcas_que_os_passos_esperam():
    for c in s.CASOS:
        lua = " ".join(x for _, x in s.fases(c))
        assert all(f"uvLog('{m}')" in lua for m in ("tela", "solta", "fim")), c
        assert lua.count("SaveGame(1)") == (4 if c in s.TEMPO else 2 if c in s.FALA or c in s.ALMAS else 3) and lua.count("SaveGame(1)") <= 4


def test_cada_nome_do_devorador_de_almas_e_lancado_no_seu_caso():
    for caso, magia in {"almas": "SPWI628", "almas-norte": "UVW628"}.items():
        lua = " ".join(x for _, x in s.fases(caso))
        assert f'ReallyForceSpellRES("{magia}","uvalvoa")' in lua and lua.count("ReallyForceSpellRES") == 1, caso


@pytest.mark.parametrize("caso", ["almas", "almas-norte"])
@pytest.mark.parametrize("lado,prazo,certo", [(2, 1000, "ok"), (255, 1000, "OLHAR"), (2, 300, "OLHAR")])
def test_a_caveira_tem_de_vir_do_nosso_lado_e_com_prazo(monkeypatch, tmp_path, caso, lado, prazo, certo):
    (tmp_path / caso).mkdir()
    (tmp_path / caso / "jogo.log").write_text("")
    caveira = bytearray(0x300)
    caveira[0x270] = lado
    monkeypatch.setattr(s, "lidos", lambda d: [(1, {}, None), (2, {}, None)])
    monkeypatch.setattr(Path, "glob", lambda self, q: [Path("x")])
    monkeypatch.setattr(s.v, "gam_de", lambda q: type("G", (), {"read_bytes": lambda self: b"\0" * 16})())
    monkeypatch.setattr(r, "vivos", lambda q: [("D3SKLM", bytes(caveira))])
    monkeypatch.setattr(r, "some_em", lambda f, agora: prazo)
    assert s.conferir(tmp_path, caso)[0] == certo


def test_chance_pequena_nao_e_defeito_nem_prova(monkeypatch):
    monkeypatch.setattr(r, "chama", lambda x, n: {"URSO": {120}})
    monkeypatch.setattr(r, "chance", lambda x, n: 2)
    monkeypatch.setattr(r, "lidos", lambda d: [(90, {}, []), (103, {}, []), (9200, {}, [])])
    assert r.conferir(Falso(), Path("/nada"), "chama0", ["SPPR999"])[0][1] == "NAO VISTA"
