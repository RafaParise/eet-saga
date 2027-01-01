"""2290 com WeiDU de verdade, num jogo de mentira: fogo e frio, comuns e magicos, nunca passam de 100, nada mais muda e instalar de novo da no mesmo."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import conferir_magias_que_valem as c
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA") or Path.home() / "Jogos/_prova-virtude")  # so le; sem o 2290
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/magias_que_valem.tph"
COPIAS = ("uvba05bn", "uvba05a4", "uvba05dg", "dwsp306", "dwsw319", "dwsw320", "dwsw702")
FICA = ("spwi304", "uvpm04fi", "uvmg05z", "uvba05az")  # nada com isso, ou so citam as oito
TOQUE = ("spwi102", "dwsw102")  # a Armadura e a copia
VER = ("spwi203", "uvw203", "uvil03")  # a Detectar Invisibilidade, a do segredo magico e o poder nato
MAL = ("spwi202", "sppr104", "uvba051")  # a Detectar o Mal, e a do saber do bardo
SO_TEXTO = ("uvba05j", "uvba06j")  # quem escolhe a do bardo mostra o mesmo texto
OUTRO_MAL = ("spcl212", "spin120")  # o poder do paladino e o de nascenca: ficam
GRAUS = {f"uvdmal{x}.spl" for x in "1234uwp"}
INVOCA = [n for n in c.INVOCA]
INVOCA_VELHO = [f"{x}.cre" for x, _ in c.INVOCADOS.values()] + [f"{x}.eff" for _, x in c.INVOCADOS.values()] + ["b1-20m4.itm", "uvmi30.pro"]
INVOCA_NOVO = {f"{n}.{e}" for n in c.INVOCADOS for e in ("cre", "eff")} | {f"uvred{x}.spl" for x in ("ma", "mm", "dj", "dm", "dt", "ds")} | {"uvengol.spl", "uvredde.eff", "uvargol.itm", "uvaggol.itm", "uvpredm.pro", "uvpredd.pro"}
LIVRO = [m for m in c.DO_LIVRO] + [x for v, _ in c.DO_LIVRO.values() for x in v]
LIVRO_ARMAS = [f"{x}.itm" for x in c.ARMAS] + ["spwi117a.spl", "wofire.pro"]
LIVRO_NOVO = {f"uv{x}.spl" for x in ("inci2", "toqv", "toqg", "toqf", "lamg", "lamf", "espiv", "fermv")} | {"uvmurof.pro"}
LONGE = (c.LONGE, *c.RAIO_TEXTO)  # a Clarividencia, e as quatro em que so o texto muda
FURIA = ("sppr518", "sppr518a")  # a Furia Virtuosa dos Fieis
AURA = ("spwi208", "sppr209", "uvba05a6", "sppr505")  # leem o alinhamento (parte 14)
ELEMENTOS = ("spwi702", "dwsw702")  # a Protecao contra os Elementos e a dos inimigos (parte 15)
AURA_FICA = ("spwi609", "spin633")
PARTES = {"uvref30", "uvref84", "uvref28", "uvref85", "uvrrfo", "uvrrfr", "uvrmfo", "uvrmfr", "uvrpfo", "uvrpfr", "uvref29", *(f"uvrxf{x}" for x in c.KINDS)}


def instalar(t, k):
    r = subprocess.run(["weidu", "m/m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]


def falso(t):
    """jogo de mentira a partir de {arquivo: bytes}; os textos sao lidos uma vez so (reler a cada quebra custava mais de um minuto)"""
    l = Leitor(t)

    class Falso:
        def __init__(self, arq): self.arq = arq
        def ler(self, n, ext): return self.arq.get(f"{n}.{ext}", b"")
        def txt(self, r): return l.txt(r)
    return Falso


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("j"), Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    if l.ler("uvref30", "spl"):
        pytest.skip("a copia ja tem o 2290")
    for n in (*c.VALE, *COPIAS, *FICA, *TOQUE, *VER, *MAL, *SO_TEXTO, *OUTRO_MAL, *INVOCA, *c.ALIADOS, *LIVRO, *LONGE, *FURIA, *AURA, *AURA_FICA, *ELEMENTOS):
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    for n in ("scrl67", "z0ring78", "z0potn72"):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    for n, e in (("statdesc", "2da"), ("splprot", "2da"), ("projectl", "ids"), ("bignarea", "pro"), ("ohdetevl", "pro")):
        (t / f"override/{n}.{e}").write_bytes(l.ler(n, e))
    for n in INVOCA_VELHO + LIVRO_ARMAS:
        (t / "override" / n).write_bytes(l.ler(*n.split(".")))
    for x in (LIB, LIB.with_name("magias_alinhamento.tph")):
        shutil.copy(x, t / "m/lib")
    for n in ("uvdinvd", "uvdmald"):
        shutil.copy(LIB.parent / f"{n}.bam", t / "m/lib")
    inc = "INCLUDE ~m/lib/magias_que_valem.tph~\nINCLUDE ~m/lib/magias_alinhamento.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    foto = lambda: {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()}  # noqa: E731
    voltas, antes = [foto()], len(c.faltas(t))
    for k in ("0", "1"):
        instalar(t, k)
        voltas.append(foto())
    return t, voltas, antes


def test_conserta_tudo_e_o_conferidor_acusava_antes(jogo):
    t, _, antes = jogo
    assert antes > 200 and c.faltas(t) == []


def test_as_copias_entram_na_familia(jogo):
    assert set(c.familia(Leitor(jogo[0]))) == {*c.VALE, *COPIAS}


def test_instalar_de_novo_da_no_mesmo_e_so_mexe_no_que_deve(jogo):
    _, (antes, uma, duas), _ = jogo
    assert uma == duas
    assert {n for n in uma if uma[n] != antes.get(n)} == {f"{n}.spl" for n in (*c.VALE, *COPIAS, *PARTES, *TOQUE, *VER, *MAL, *SO_TEXTO, *INVOCA, *c.ALIADOS, *(set(LIVRO) - {"sppr206"}))} | {f"{n}.spl" for n in (*AURA, "uvalin", *ELEMENTOS)} | {f"uval{x}.spl" for x in c.ALINHAMENTO.values()} | GRAUS | INVOCA_NOVO | LIVRO_NOVO | {"sppr518.spl", "uvfuria.spl", "spwi301.spl", "uvclari.spl"} | {"chillt.itm", "fblade.itm"} | {"projectl.ids", "uvdmale.eff", "uvdmald.bam", "scrl67.itm", "tlk", "statdesc.2da", "uvdinvp.spl", "uvdinvs.spl", "uvdinve.eff", "uvdinvd.bam"}


def test_os_outros_efeitos_seguem_na_mesma_ordem(jogo):
    _, (antes, uma, _), _ = jogo
    limpa = lambda es: [e for e in es if c.op(e) not in (*c.KINDS, 206, 321) and not c.parte(e)]  # noqa: E731
    for n in (*c.VALE, *COPIAS):
        a, d = (c.cab(x[f"{n}.spl"]) for x in (antes, uma))
        olha = (lambda es: [e[:14] + e[18:] for e in limpa(es)]) if n in ELEMENTOS else limpa  # a parte 15 muda o prazo destas; quem o confere e o elementos()
        assert [(k, olha(es)) for k, es in a] == [(k, olha(es)) for k, es in d]
        for k, es in d:  # tirar vem antes de tudo, senao a magia levaria embora o que acabou de lancar
            ops = [c.op(e) for e in es]
            assert ops[:ops.count(321)] == [321] * ops.count(321)
            assert all(e[12] == 1 and c.vale(e) == max(k, 1) for e in es if c.parte(e)) and 326 not in ops


def test_parte_no_nivel_de_quem_usa_reprova(jogo):
    """29/12/2026: a parte saia pelo 326, no nivel de quem le o pergaminho; ou no nivel de outra forma: o prazo nao e o do icone"""
    arq = {n[:-4]: b for n, b in jogo[1][1].items() if n.endswith(".spl")}
    base = c.familia(Leitor(jogo[0]))
    for n in base:
        d = arq[n]
        f, achou = struct.unpack_from("<I", d, 0x6A)[0], 0
        for volta in ((326, 0, 0), (146, 0, 1)):
            b = bytearray(d)
            for z in range(f, len(d) - 47, 48):
                if c.parte(d[z:z + 48]):
                    struct.pack_into("<H", b, z, volta[0])
                    struct.pack_into("<ii", b, z + 4, *volta[1:])
                    achou += 1
            if achou:
                assert c.numeros(lambda x: bytes(b) if x == n else arq.get(x, b""), base), (n, volta)
        assert achou or base[n] == "sppr306", n


def test_a_armadura_so_muda_quem_recebe(jogo):
    """fora o alvo do cabecalho e o dos efeitos, nenhum byte muda; antes, a magia, a copia e o pergaminho reprovavam"""
    t, (antes, uma, _), _ = jogo
    mudou = lambda n: {i for i, (a, b) in enumerate(zip(antes[n], uma[n])) if a != b}  # noqa: E731
    for n in TOQUE:
        d = antes[f"{n}.spl"]
        o, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        assert len(d) == len(uma[f"{n}.spl"]) and mudou(f"{n}.spl") == {o + 0xC} | {z + 2 for z in range(f, len(d), 48) if d[z + 2] == 1}
    assert mudou("scrl67.itm") == {struct.unpack_from("<I", antes["scrl67.itm"], 0x64)[0] + 0xC}

    Falso = falso(t)
    assert c.armadura(Falso(uma)) == [] and len(c.armadura(Falso(antes))) >= 5
    for n in (*(f"{x}.spl" for x in TOQUE), "scrl67.itm"):
        assert c.armadura(Falso(uma | {n: antes[n]})), n


def test_detectar_invisibilidade_guarda_o_que_ja_fazia(jogo):
    """as tres so ganham um efeito no fim, o que dura e so vale para a equipe; o pulso e a revelacao de sempre, sem o brilho de quem lanca"""
    t, (antes, uma, _), _ = jogo
    for n in VER:
        a, d = antes[f"{n}.spl"], uma[f"{n}.spl"]
        assert d[:0x72 + 0x1E] == a[:0x72 + 0x1E] and d[0x72 + 0x20:0x72 + 40] == a[0x72 + 0x20:0x72 + 40]
        assert c.niveis(d)[0][:-1] == c.niveis(a)[0] and len(d) == len(a) + 48
    pulso = c.niveis(uma["uvdinvp.spl"])[0]
    limpo = lambda es: [e[:20] + (b"" if c.op(e) == 318 else e[20:28]) + e[28:] for e in es if c.op(e) != 215]  # noqa: E731
    assert limpo(pulso) == limpo(c.niveis(antes["spwi203.spl"])[0])
    a, d = (x["statdesc.2da"].decode("latin-1").split("\n") for x in (antes, uma))
    assert len([x for x in d if x.strip()]) == len([x for x in a if x.strip()]) + 2 and [x.split() for x in a if x.strip()] == [x.split() for x in d if x.strip()][:-2]


def test_detectar_invisibilidade_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo

    Falso = falso(t)
    assert c.detectar(Falso(uma)) == []
    for n in (*(f"{x}.spl" for x in VER), "uvdinvp.spl", "uvdinvs.spl", "uvdinve.eff", "statdesc.2da"):
        assert c.detectar(Falso(uma | {n: antes.get(n, b"")})), n
    for n in ("spwi203.spl", "uvdinvs.spl"):
        d = uma[n]
        f = struct.unpack_from("<I", d, 0x6A)[0]
        for z in range(f, f + 48 * len(c.niveis(d)[0]), 48):
            if c.op(d[z:]) not in (141, 61, 174, 215):  # o resto e so desenho e som
                assert c.detectar(Falso(uma | {n: d[:z] + b"\x01\x01" + d[z + 2:]})), (n, c.op(d[z:]))
    pro = bytearray(uma["bignarea.pro"])
    pro[0x200] = 0
    assert c.detectar(Falso(uma | {"bignarea.pro": bytes(pro)}))


def test_sem_uma_trava_o_conferidor_reprova(jogo):
    """tira uma trava de cada vez (321, 206 ou 146): o conferidor tem de acusar todas"""
    arq = {n[:-4]: b for n, b in jogo[1][1].items() if n.endswith(".spl")}
    base = c.familia(Leitor(jogo[0]))
    assert c.numeros(lambda n: arq.get(n, b""), base) == []
    sem, vistas = [], 0
    for n in (*c.VALE, *sorted(PARTES)):
        d = arq[n]
        o, q, f = struct.unpack_from("<IHI", d, 0x64)
        qe, ie = struct.unpack_from("<HH", d, o + 40 * (q - 1) + 0x1E)
        for z in range(f + 48 * ie, f + 48 * (ie + qe), 48):
            e = d[z:z + 48]
            if c.op(e) in (206, 321, 146) and c.res(e).startswith("uvr"):
                b = d[:z + 20] + b"uvnada\0\0" + d[z + 28:]
                vistas += 1
                if not c.numeros(lambda x: b if x == n else arq.get(x, b""), base):
                    sem.append((n, c.op(e), c.res(e)))
    assert vistas > 32 and sem == []


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_a_lista_das_que_so_dao_fogo_e_frio_sai_do_jogo():
    assert c.so_fogo_e_frio(Leitor(COPIA)) == {n: max(v) for n, v in c.VALE.items() if n not in (*c.FORTE, c.ELEMENTOS)}


def test_detectar_o_mal_guarda_o_que_ja_fazia(jogo):
    """as tres so ganham um efeito no fim; o texto do sacerdote e novo, o do paladino continua o velho"""
    t, (antes, uma, _), _ = jogo
    for n in MAL:
        a, d = antes[f"{n}.spl"], uma[f"{n}.spl"]
        assert c.niveis(d)[0][:-1] == c.niveis(a)[0] and len(d) == len(a) + 48
        assert {i for i in range(0x72 + 0x1E) if a[i] != d[i]} <= {0x50, 0x51, 0x52, 0x53}
    l, ref = Leitor(t), lambda x, n: struct.unpack_from("<i", x[f"{n}.spl"], 0x50)[0]
    assert ref(uma, "spwi202") == ref(antes, "spwi202") and len({ref(uma, n) for n in ("sppr104", "uvba051", *SO_TEXTO)}) == 1
    assert ref(uma, "sppr104") != ref(antes, "sppr104") == ref(uma, "spcl212")
    for n in ("spwi202", "sppr104"):
        assert "%" not in l.txt(ref(uma, n)) and l.txt(ref(uma, n)).startswith("Detectar o Mal")


def test_detectar_o_mal_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo

    Falso = falso(t)
    assert c.mal(Falso(uma)) == []
    for n in (*(f"{x}.spl" for x in MAL), *GRAUS, "uvdmale.eff", "statdesc.2da", "splprot.2da"):
        assert c.mal(Falso(uma | {n: antes.get(n, b"") if n != "splprot.2da" else b""})), n
    for n in ("spwi202.spl", *GRAUS):
        d = uma[n]
        f = struct.unpack_from("<I", d, 0x6A)[0]
        for z in range(f, f + 48 * len(c.niveis(d)[0]), 48):
            if (n, c.op(d[z:])) != ("spwi202.spl", 141):  # so desenho
                assert c.mal(Falso(uma | {n: d[:z] + b"\x01\x01" + d[z + 2:]})), (n, c.op(d[z:]))
    assert c.mal(Falso(uma | {"spcl212.spl": uma["sppr104.spl"]}))


def test_o_inimigo_invoca_os_de_sempre(jogo):
    """as criaturas, as armas e os .eff de sempre nao mudam; em cada forma da magia so entra a copia da equipe, e a de sempre perde a equipe"""
    _, (antes, uma, _), _ = jogo
    assert all(uma[n] == antes[n] for n in INVOCA_VELHO)
    for n in INVOCA:
        for (k, a), (j, d) in zip(c.cab(antes[f"{n}.spl"]), c.cab(uma[f"{n}.spl"]), strict=True):
            fica = [e for e in d if c.res(e) not in c.INVOCADOS]
            assert k == j and len(d) == len(a) + sum(c.op(e) == 177 for e in a)
            assert [e[:4] + e[12:] for e in fica] == [e[:4] + e[12:] for e in a]


def test_invocados_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    Falso = falso(t)
    assert c.invocados(Falso(uma)) == []
    for n in (*(f"{x}.spl" for x in INVOCA), *INVOCA_NOVO, "projectl.ids"):
        assert c.invocados(Falso(uma | {n: antes.get(n, b"")})), n
    for n in sorted(x for x in INVOCA_NOVO if x.endswith(".spl")) + ["spwi621.spl", "spwi633.spl", "spwi718.spl", "uvargol.itm", "uvaggol.itm"]:
        d = uma[n]
        h, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        q, i = struct.unpack_from("<HH", d, h + 0x1E)
        for z in range(f + 48 * i, f + 48 * (i + q), 48):
            for onde in (0, 4, 8, 18, 28):
                assert c.invocados(Falso(uma | {n: d[:z + onde] + bytes([d[z + onde] ^ 1]) + d[z + onde + 1:]})) or (c.op(d[z:]), onde) == (177, 28), (n, c.op(d[z:]), onde)


def test_aliados_so_muda_quem_vem(jogo):
    """fora os 67, cada forma das tres magias fica igual, na mesma ordem e com o mesmo prazo; o texto so troca a frase de quem vem"""
    _, (antes, uma, _), _ = jogo
    for n in c.ALIADOS:
        a, d = (c.cab(x[f"{n}.spl"]) for x in (antes, uma))
        assert [(k, [e for e in es if c.op(e) != 67]) for k, es in a] == [(k, [e for e in es if c.op(e) != 67]) for k, es in d]
        assert [{c.prazo(e) for e in es if c.op(e) == 67} for _, es in a] == [{c.prazo(e) for e in es if c.op(e) == 67} for _, es in d]
        assert antes[f"{n}.spl"][:0x64] == uma[f"{n}.spl"][:0x64]


def test_aliados_nenhuma_ganha_das_outras_em_tudo(jogo):
    """P336: menos corpos, criatura melhor. Quantas vem cai da VII para a IX; vida, acerto e armadura de cada uma sobem"""
    l, forca = Leitor(COPIA), []
    for n, (quer, _) in c.ALIADOS.items():
        fichas = [(k, v, l.ler(x, "cre")) for (x, k), v in quer.items()]
        forca.append((sum(k * v for k, v, _ in fichas), min(struct.unpack_from("<H", b, 0x24)[0] for *_, b in fichas), -max(b[0x52] for *_, b in fichas), -max(struct.unpack_from("<h", b, 0x46)[0] for *_, b in fichas)))
    q, *resto = zip(*forca)
    assert q[0] > q[1] > q[2] == 100 and all(a < b <= z for a, b, z in resto)


def test_aliados_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    Falso = falso(t)
    assert c.aliados(Falso(uma)) == []
    for n in c.ALIADOS:
        d = uma[f"{n}.spl"]
        assert c.aliados(Falso(uma | {f"{n}.spl": antes[f"{n}.spl"]})), n
        h, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        q, i = struct.unpack_from("<HH", d, h + 0x1E)
        for z in range(f + 48 * i, f + 48 * (i + q), 48):
            if c.op(d[z:]) == 67:
                for onde in (0, 2, 4, 8, 12, 14, 19, 20):
                    assert c.aliados(Falso(uma | {f"{n}.spl": d[:z + onde] + bytes([d[z + onde] ^ 1]) + d[z + onde + 1:]})), (n, z, onde)


def test_do_livro_o_inimigo_recebe_e_lanca_o_de_antes(jogo):
    """o que cai em quem nao e inimigo, e a mao de quem nao e da equipe, em todo nivel: igual ao jogo de antes (criterio nosso: o P336 e para a magia que ele lanca)"""
    t, (antes, uma, _), _ = jogo
    a, d = falso(t)(antes | {"splprot.2da": uma["splprot.2da"]}), falso(t)(uma)
    for n in (1, 7, 9, 12, 20, 40):
        for ea in (2, 4, 128):
            for m in ("spwi217", "uvw217", "sppr426", "uvba05ew", "sppr328", "uvba05cs"):
                assert c.sobra(a, m, n, {"ea": ea, "geral": 1, "fogo": 0}) == c.sobra(d, m, n, {"ea": ea, "geral": 1, "fogo": 0}) != [], (m, n, ea)
            for m in c.ARMAS:
                for geral in (1, 4):
                    assert c.sobra(a, m, n, {"ea": ea, "geral": geral, "fogo": -50}, "itm") == c.sobra(d, m, n, {"ea": ea, "geral": geral, "fogo": -50}, "itm")
        assert c.sobra(a, "spwi117", n, {"ea": 255, "geral": 1, "fogo": 0}) == c.sobra(d, "spwi117", n, {"ea": 255, "geral": 1, "fogo": 0}) != []
    assert uma["wofire.pro"] == antes["wofire.pro"] and uma["spwi117a.spl"] == antes["spwi117a.spl"]


def test_do_livro_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    Falso = falso(t)
    assert c.do_livro(Falso(uma)) == []
    for n in [f"{m}.spl" for m in LIVRO if m != "sppr206"] + ["chillt.itm", "fblade.itm"]:
        assert c.do_livro(Falso(uma | {n: antes[n]})), n
    for n in LIVRO_NOVO:
        assert c.do_livro(Falso(uma | {n: b""})), n
    # cada campo que decide: codigo, os dois parametros, tempo, prazo, chance, recurso, dados e salvaguarda
    for n in ("spwi217.spl", "sppr328.spl", "uvinci2.spl", "uvlamg.spl", "uvlamf.spl", "uvtoqg.spl", "uvfermv.spl", "uvespiv.spl"):
        d = uma[n]
        h, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        q, i = struct.unpack_from("<HH", d, h + 0x1E)
        for z in range(f + 48 * i, f + 48 * (i + q), 48):
            campos = {12: (0, 4, 8, 12, 14, 19, 28, 32, 36), 326: (0, 8, 20), 318: (0, 8, 20)}.get(c.op(d[z:]), ())
            for onde in campos:
                assert c.do_livro(Falso(uma | {n: d[:z + onde] + bytes([d[z + onde] ^ 1]) + d[z + onde + 1:]})), (n, z, onde)


def test_clarividencia_so_atrasa_o_mapa_e_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    a, d = c.niveis(antes["spwi301.spl"])[0], c.niveis(uma["spwi301.spl"])[0]
    assert [c.op(e) for e in d] == [326, *(c.op(e) for e in a)] and [e for e in d if c.op(e) not in (117, 326)] == [e for e in a if c.op(e) != 117]
    Falso = falso(t)
    assert c.de_longe(Falso(uma)) == []
    for n in ("spwi301.spl", "uvclari.spl"):
        assert c.de_longe(Falso(uma | {n: antes.get(n, b"")})), n
        b = uma[n]
        for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
            if c.op(b[z:z + 48]) in (117, 239, 326):
                assert c.de_longe(Falso(uma | {n: b[:z + 14] + b"\x63" + b[z + 15:]})), (n, z)  # prazo errado
    assert c.raios("Área de Efeito: Raio de 1,5 metro\nem um raio de 2,5 metros") == ({1.5}, {2.5})


def test_furia_virtuosa_da_o_dano_ao_sacerdote_e_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    a, d = c.niveis(antes["sppr518.spl"])[0], c.niveis(uma["sppr518.spl"])[0]
    assert d[:len(a)] == a and len(d) == len(a) + 1  # o que ja fazia, byte a byte
    Falso = falso(t)
    assert c.furia(Falso(uma)) == [] and c.furia(Falso(antes))
    for n in ("sppr518.spl", "uvfuria.spl"):
        b = uma[n]
        assert c.furia(Falso(uma | {n: antes.get(n, b"")})), n
        for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
            if c.res(b[z:z + 48]) == "uvfuria" or c.op(b[z:]) == 73:
                for onde in (0, 2, 4, 8, 12, 14, 20):
                    if c.op(b[z:]) != 321 or onde in (0, 20):
                        assert c.furia(Falso(uma | {n: b[:z + onde] + bytes([b[z + onde] ^ 1]) + b[z + onde + 1:]})), (n, z, onde)


def test_aura_quebrada_reprova(jogo):
    """30/12/2026: cada quebra da parte 14 tem de ser acusada: sem salvaguarda, texto trocado, e a Visao Verdadeira lendo quem nao e inimigo"""
    arq, falso_ = jogo[1][1], falso(jogo[0])
    assert c.aura(falso_(arq)) == []

    def com(n, muda):
        b = bytearray(arq[n])
        muda(b)
        return c.aura(falso_({**arq, n: bytes(b)}))
    ult = lambda b: len(b) - 48  # noqa: E731  o efeito novo e o ultimo
    assert com("spwi208.spl", lambda b: struct.pack_into("<I", b, ult(b) + 0x24, 0))
    assert com("sppr505.spl", lambda b: struct.pack_into("<i", b, ult(b) + 4, 0))
    assert com("uval1103.spl", lambda b: struct.pack_into("<I", b, ult(b) + 4, 1102))
    assert com("uvalin.spl", lambda b: struct.pack_into("<H", b, 0x9A + 48, 177))
    assert com("uval1106.spl", lambda b: struct.pack_into("<i", b, 0x9A + 8, 61))  # o ordeiro e neutro passaria


def test_elementos_o_prazo_e_o_conferidor_acusa_cada_quebra(jogo):
    t, (antes, uma, _), _ = jogo
    Falso = falso(t)
    assert c.elementos(Falso(uma)) == []
    for n in ELEMENTOS:
        assert c.elementos(Falso(uma | {f"{n}.spl": antes[f"{n}.spl"]}))
        b = uma[f"{n}.spl"]
        f, vistas = struct.unpack_from("<I", b, 0x6A)[0], 0
        for z in range(f, len(b) - 47, 48):
            if c.op(b[z:]) in (142, 233, 328):
                vistas += 1
                for onde in (0, 14):
                    assert c.elementos(Falso(uma | {f"{n}.spl": b[:z + onde] + bytes([b[z + onde] ^ 1]) + b[z + onde + 1:]})), (n, z, onde)
        assert vistas == 21  # as 7 formas
    z = uma["z0potn72.itm"].index(b"SPWI702") - 16  # a pocao noutro nivel
    assert c.elementos(Falso(uma | {"z0potn72.itm": uma["z0potn72.itm"][:z] + b"\x0e" + uma["z0potn72.itm"][z + 1:]}))


def test_elementos_e_barreira_nas_duas_ordens(jogo):
    """EET, 30/12/2026: juntas nunca passam de 75, a que ja corria fica inteira, e o acido da Barreira continua"""
    arq = {n[:-4]: b for n, b in jogo[1][1].items() if n.endswith(".spl")}
    ler = lambda n: arq.get(n, b"")  # noqa: E731
    for x in ELEMENTOS:
        for b in c.FORTE:
            assert any(c.op(e) == 27 and c.vale(e) == 75 for e in c.da_forma(ler(b), 20))
            for par in ((x, b), (b, x)):
                m = {n: c.abrir(ler, n, 20) for n in par}
                assert set(c.simular(m, par).values()) == {75}
                so = c.lancar({}, par[0], m[par[0]])
                assert so.items() <= c.lancar(so, par[1], m[par[1]]).items()
    # se uma tirasse a outra, a conta continuaria em 75: quem tem de acusar e a regra de nao derrubar
    b, base = bytearray(arq["sppr749"]), c.familia(Leitor(jogo[0]))
    for z in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
        if c.op(b[z:]) == 321 and c.res(b[z:z + 48]) == "uvrrfo":
            b[z + 20:z + 28] = b"uvrxf29\0"
    assert any("derruba" in x for x in c.numeros(lambda n: bytes(b) if n == "sppr749" else ler(n), base))
