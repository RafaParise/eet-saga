"""consertos_textos.tph com WeiDU de verdade num jogo de mentira: so o numero do texto muda, a diferenca some em cada feitico, e instalar de novo da no mesmo."""
import json
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import consertos_textos as c
from lojas_itens import Leitor

# a conta vale para a leva de que o conserto saiu, ou a seguinte; numa copia velha o arquivo e outro
COPIA = next((p for n in ("leva20", "leva19") if ((p := Path.home() / f"Jogos/_prova-{n}") / "chitin.key").exists()), Path("sem-copia"))
CASOS = json.loads(c.CASOS.read_text("utf-8"))


@pytest.mark.parametrize("v,certo", [({1: 60, 20: 60}, "1 turno"), ({n: 6 * n for n in range(1, 21)}, "1 rodada/nível"), ({n: 6 * (3 + n) for n in range(5, 21)}, "3 rodadas + 1 rodada/nível"),
                                     ({n: 6 * min(6 + n, 24) for n in range(7, 21)}, "6 rodadas + 1 rodada/nível (máximo de 24 rodadas)"), ({11: 60, 12: 90, 20: 90}, "1 turno; 15 rodadas a partir do nível 12"),
                                     ({1: float("inf")}, "Permanente"), ({1: 0}, "Instantânea"), ({1: 45}, "45 segundos")])
def test_prazo(v, certo):
    assert c.prazo(v) == certo


def test_toda_diferenca_tem_decisao():
    assert CASOS and all(x["destino"] in ("texto", "motivo") and len(x["por"]) > 15 for x in CASOS)
    assert {"spin974", "spin788"} <= {n for x in CASOS if x["destino"] == "texto" for n in x["feiticos"]}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_texto_passa_a_dizer_o_que_o_arquivo_faz(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    campos = {}
    for x in CASOS:
        if x["destino"] == "texto":
            campos.setdefault(x["feiticos"][0], set()).add(x["campo"])
    for n in campos:
        if (d := l.ler(n, "spl")):
            (t / f"override/{n}.spl").write_bytes(d)
    antes = {p.stem: p.read_bytes() for p in (t / "override").iterdir()}
    assert len(antes) > 0.9 * len(campos)
    shutil.copy(c.TPH, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/consertos_textos.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for v in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", v, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.stem: p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1] and voltas[0].keys() == antes.keys()
    novo, ids, erros = Leitor(t), c.t.f.projeteis(l), []
    for n, a in antes.items():
        b = voltas[0][n]
        assert len(a) == len(b) and {i for i, (x, y) in enumerate(zip(a, b)) if x != y} <= set(range(0x50, 0x54)), n
        texto = novo.txt(struct.unpack_from("<i", b, 0x50)[0])
        resta = set(c.t.comparar(l, ids, n, texto) or {}) & campos[n]
        erros += [(n, resta)] if resta or "%uv" in texto else []
    assert not erros, erros
    escrito = json.loads(c.DECIDE.read_text("utf-8"))["escrito"]
    le = lambda n: novo.txt(struct.unpack_from("<i", voltas[0][n], 0x50)[0]).replace("\r", "")  # noqa: E731
    assert len(escrito) >= 10 and not [n for n, x in escrito.items() if le(n) != x.strip()]
    dec = json.loads(c.DECIDE.read_text("utf-8"))
    for n, y in dec["montado"].items():  # o nome certo em cima, o intervalo no fim, e nenhum campo em desacordo no texto instalado
        nome = l.txt(struct.unpack_from("<i", l.ler(n, "spl"), 8)[0])
        assert le(n).startswith(nome) and (not (y == "intervalo" or y != 1 and y.get("intervalo")) or le(n).endswith(c.intervalo(l.txt(struct.unpack_from("<i", antes[n], 0x50)[0])))), n
        assert not {k for k in c.t.comparar(l, ids, n, le(n)) or {} if k in c.t.DE_TODOS + c.t.LUTA and n + "|" + k not in dec["motivo"]}, n
    vistos, calados = 0, []
    for n in l.nomes("spl"):  # TODO texto com invocacao (efeito 67, direto ou por 177): a linha repetida e mais uma criatura, e o texto diz quantas
        b = l.ler(n, "spl")
        if len(b) > 0x72 and (vem := c.quantas(l, b)) and len(texto := le(n) if n in voltas[0] else c.t.g.descricao(l, n)) > 20:
            vistos += 1
            calados += [n] if vem - c.diz_quantas(texto) and n + "|quantidade" not in dec["motivo"] else []
    assert vistos > 30 and not calados, calados
    for a, b in (("uvbk01", "spcl321"), ("uvbb01", "spcl152"), ("spcl612", "spwi499")):  # o texto era dividido: o outro dono fica como estava
        velho = struct.unpack_from("<i", l.ler(b, "spl"), 0x50)[0]
        assert struct.unpack_from("<i", antes[a], 0x50)[0] == velho and novo.txt(velho) == l.txt(velho)


def test_a_frase_do_intervalo_fica_no_fim_uma_vez_so():
    f = "Esta criatura pode usar este poder uma vez a cada 8 segundos."
    assert c.intervalo("Raio\n\n" + f) == f
    novo = c.aplicar("Raio\n\nO alvo sofre 10d6.", [], c.intervalo(f))
    assert novo.endswith("10d6.\n\n" + f) and c.intervalo(novo) == f
    with pytest.raises(StopIteration):
        c.intervalo("Raio\n\nO alvo sofre 10d6.")


@pytest.mark.parametrize("texto,certo", [("O lançador invoca 4 Aranhas Vórtice para lutar ao seu lado.", {4}), ("O lançador invoca Aranha para lutar por 4 rodadas.", set()), ("Invoca 1d4 ratos", {1, 2, 3, 4}),
                                         ("Convoca, ao acaso, de dois a cinco animais.", {2, 3, 4, 5}), ("Sofre 12 pontos de dano. Invoca Rato.", set()), ("Invoca um Troll. Em metade das vezes, vem mais um.", {1, 2}),
                                         ("é capaz de compelir dois espíritos", {2})])
def test_diz_quantas(texto, certo):
    assert c.diz_quantas(texto) == certo


def test_quantas_soma_repetida_e_separa_filtro_e_faixa():
    """linhas de 177 com filtro diferente (alinhamento 16 ou 32) se excluem; faixa de chance diferente tambem"""
    def linha(op, r, p1=0, p2=0, a=0, z=100):
        return struct.pack("<HBBiiBBIBB8s", op, 1, 0, p1, p2, 0, 0, 0, z, a, r.encode()).ljust(48, b"\0")

    def spl(*ls):
        b = bytearray(0x72 + 40)
        struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 40)
        struct.pack_into("<HH", b, 0x72 + 0x1E, len(ls), 0)
        return bytes(b) + b"".join(ls)

    class Falso:
        def ler(self, n, ext):
            return (struct.pack("<I", 67).rjust(0x14, b"\0").ljust(0x30, b"\0") + b"BALOR".ljust(16, b"\0")) if ext == "eff" else b""

    l = Falso()
    assert c.quantas(l, spl(*[linha(67, "RATO")] * 12)) == {12}
    assert c.quantas(l, spl(linha(177, "X", 16, 8), linha(177, "X", 32, 8))) == set() and c.quantas(l, spl(linha(177, "X"), linha(177, "X"))) == {2}
    assert c.quantas(l, spl(linha(67, "A", z=49), linha(67, "A", a=50))) == set() and c.quantas(l, spl(linha(67, "A"), linha(67, "A", a=50))) == {2}


def test_luta_so_solta_o_que_nao_tem_conserto_nem_motivo(monkeypatch, tmp_path):
    """o texto novo que ainda erra, e o feitico sem conserto, ficam soltos; consertado, com motivo nosso ou da triagem, nao"""
    import consertos_textos as c
    bloco = "  COPY_EXISTING ~{0}.spl~ ~override~\n    READ_STRREF 0x50 uv_antes\n    TEXT_SPRINT uv_novo ~{1}~\n"
    for nome, x in (("TPH", bloco.format("certo", "novo certo") + bloco.format("errado", "novo errado")), ("DECIDE", json.dumps({"motivo": {"nosso|bônus": "x"}})),
                    ("TRIAGEM", json.dumps([{"campo": "bônus", "feiticos": ["triado"], "texto": "a", "arquivo": "b", "grupo": "motivo"}, {"campo": "bônus", "feiticos": ["nu"], "texto": "a", "arquivo": "b", "grupo": "numero"}]))):
        (tmp_path / nome).write_text(x, "utf-8")
        monkeypatch.setattr(c, nome, tmp_path / nome)
    monkeypatch.setattr(c.t.f, "carregar", lambda j: (None,))
    monkeypatch.setattr(c.t.f, "projeteis", lambda l: {})
    monkeypatch.setattr(c.t, "levantar", lambda *a: ([("bônus", "N", "a", "b", [n], None) for n in ("certo", "errado", "nosso", "triado", "nu")], 5))
    monkeypatch.setattr(c.t, "comparar", lambda l, i, n, tx: {"bônus": 1} if "errado" in tx else {})
    assert [x[1] for x in c.luta(tmp_path)] == ["errado", "nu"]


def test_trecho_que_sumiu_do_montado_so_passa_com_a_troca_no_jogo():
    import consertos_textos as c
    assert c.pronto("a velho b", [("velho", "novo")], "", "x") == "a novo b"
    assert c.pronto("outro", [("velho", "novo")], "", "tem novo aqui") == "tem novo aqui"
    with pytest.raises(ValueError):
        c.pronto("outro", [("velho", "novo")], "", "nada")
