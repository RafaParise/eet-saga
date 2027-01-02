"""P89, P289 e P401: o 2920 com WeiDU de verdade num jogo de mentira. A montagem velha sai do mod como ele era no git, entre blocos de outros; conserta, da no mesmo duas vezes, nao toca na certa, desfaz inteiro e para no que nao conhece"""
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import equipe_padrao as q
import por_cima as c
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-leva21"))
RAIZ, LIB = c.LIB.parents[2], c.LIB
VELHOS = {"itens_do_norte.tph": "c033029", "virtude.tph": "b1e5766", "livros.lua": "40a63b4", "virtude_troca.lua": "b1e5766"}  # o que a _prova-zero instalou (01/01/2027)
POUCAS = "bg3202", "bd0121", "uvnorte", "uvnortc"
ALHEIO = 'IF Global("DE_OUTRO","GLOBAL",{0}) THEN RESPONSE #100 SetGlobal("DE_OUTRO","GLOBAL",{1}) Continue() END\n'
VALE = "IF CombatCounter(0) OR(6) " + " ".join(f"!Specifics(Player{i},NONE)" for i in range(1, 7)) + " THEN RESPONSE #100 Continue() END\n"  # o que o 2900 troca
SOMA = 'IF Global("DE_OUTRO","GLOBAL",77) THEN RESPONSE #100 ReputationInc(1) IncrementGlobal("UVVIRT","GLOBAL",1) END\n'


def antes(nome):
    r = subprocess.run(["git", "show", f"{VELHOS[nome]}:mods/univo_eet/lib/{nome}"], cwd=RAIZ, capture_output=True)
    if r.returncode:
        pytest.skip("sem o historico do git")
    return r.stdout


def weidu(t, tp, *args, bom=True):
    r = subprocess.run(["weidu", tp, *args, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=300)
    limpo = r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout)
    assert limpo == bom, "\n".join(x for x in r.stdout.splitlines() if re.search("ERROR|WARNING|por_cima:|line [0-9]", x))[:3000] + r.stdout[-600:]
    return r.stdout


def foto(t):
    return {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir() if p.name.lower() != "add_spell.ids"}


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    """o jogo com a montagem velha"""
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("cima"), Leitor(COPIA)
    o = t / "override"
    for d in (o, t / "lang/pt_BR", t / "univo_eet/lib", t / "velho"):
        d.mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:2000])
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "WeiDU.log").touch()
    for n in l.nomes("ids"):
        (o / f"{n.lower()}.ids").write_bytes(l.ler(n.lower(), "ids"))
    (o / "xplevel.2da").write_bytes(l.ler("xplevel", "2da"))
    virtude, areas = antes("virtude.tph").decode(), antes("itens_do_norte.tph").decode()
    (t / "velho/conta.tph").write_text(re.search(r"(?ms)^// 5\. .*?(?=^// 5b\. )", virtude)[0])
    for n, x in re.findall(r"(?ms)^<<<<<<<< \.\.\./uvn-(\w+)\.baf\n(.*?)^>>>>>>>>\n", areas):
        (t / f"velho/{n}.baf").write_text(x)
    for i, x in {"vale": VALE, "baixo": "".join(ALHEIO.format(i, i + 1) for i in range(5)) + SOMA, "cima": "".join(ALHEIO.format(i, i + 1) for i in range(20, 23))}.items():
        (t / f"velho/{i}.baf").write_text(x)
    linha = re.search(r"\{'Queda do Paladino e do Patrulheiro'[^\n]*'Queda do Titulo', 0\},", virtude)[0]
    (o / "ui.menu").write_text("ui2Todas = {\n\t{'De outro', 1},\n\t" + linha + "\n\t{'Mais outro', 2},\n}\nmenu { name 'UV_LIVRO' }\n")
    (o / "m_uvlivr.lua").write_bytes(antes("livros.lua"))
    (o / "m_uvtroc.lua").write_bytes(antes("virtude_troca.lua"))
    mundo, norte = " ".join(c.CAMPANHAS), " ".join(c.AREAS)
    (t / "v.tp2").write_text("BACKUP ~velho/backup~\nAUTHOR ~u~\nBEGIN ~velho~\n"
                             f"ACTION_FOR_EACH r IN {mundo} BEGIN EXTEND_TOP ~%r%.bcs~ ~velho/vale.baf~ END\n"
                             f"ACTION_FOR_EACH r IN {mundo} {norte} BEGIN EXTEND_TOP ~%r%.bcs~ ~velho/baixo.baf~ END\n"
                             "INCLUDE ~velho/conta.tph~\n"
                             f"ACTION_FOR_EACH r IN {norte} {' '.join(c.CRIATURAS)} BEGIN EXTEND_TOP ~%r%.bcs~ ~velho/%r%.baf~ END\n"
                             f"ACTION_FOR_EACH r IN {mundo} BEGIN EXTEND_TOP ~%r%.bcs~ ~velho/cima.baf~ END\n")
    weidu(t, "v.tp2", "--force-install", "0")
    (t / "WeiDU.log").write_text((t / "WeiDU.log").read_text() + "".join(f"~UNIVO_EET/UNIVO_EET.TP2~ #0 #{n} // x\n" for n in (1760, 1970, 2200)))
    for n in ("por_cima.tph", "livros.lua", "virtude_troca.lua", "livrosescuro.menu", "vale_levanta.tph", "vale_levanta.baf"):
        shutil.copy(LIB / n, t / "univo_eet/lib")
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\n" + "".join(f"BEGIN ~{x}~\nINCLUDE ~univo_eet/lib/por_cima.tph~\n" for x in "abc") + "BEGIN ~2900~\nINCLUDE ~univo_eet/lib/vale_levanta.tph~\n")
    return t


@pytest.fixture
def jogo(base, tmp_path):
    shutil.copytree(base, tmp_path / "j", symlinks=True)
    # o log das tres linhas de mentira faz o WeiDU procurar o tp2 delas: a lista se monta com ele, e a instalacao corre sem
    return tmp_path / "j"


def montar(t):
    return c.main(["montar", str(t), str(t / "univo_eet/por_cima")])


def por(t, qual, bom=True):
    log = (t / "WeiDU.log").read_text()
    de_mentira = [x for x in log.splitlines() if "UNIVO_EET.TP2" in x]
    (t / "WeiDU.log").write_text("".join(x + "\n" for x in log.splitlines() if x not in de_mentira))
    s = weidu(t, "m.tp2", *(("--force-uninstall", "0") if qual == "tirar" else ("--force-install", qual)), bom=bom)
    (t / "WeiDU.log").write_text((t / "WeiDU.log").read_text() + "".join(x + "\n" for x in de_mentira))
    return s


def alheios(b):
    return [x for x in c.blocos(b, "x") if b"DE_OUTRO" in x]


def test_conserta_da_no_mesmo_e_desfaz(jogo):
    velho = foto(jogo)
    assert c.main([str(jogo)]) == 1
    assert montar(jogo) == 0
    lista = (jogo / "univo_eet/por_cima/lista.tph").read_text()
    por(jogo, "0")
    novo = foto(jogo)
    assert c.main([str(jogo)]) == 0
    roteiros = {f"{n}.bcs" for n in (*c.CAMPANHAS, *c.AREAS, *c.CRIATURAS)}
    assert {n for n in novo if novo[n] != velho.get(n)} == roteiros | {"ui.menu", *c.LUAS} and novo.keys() == velho.keys()
    for n in roteiros:  # os dos outros, byte a byte e na mesma ordem
        assert alheios(novo[n]) == alheios(velho[n])
    for n in c.CAMPANHAS:
        v, d = (c.blocos(x[f"{n}.bcs"], n) for x in (velho, novo))
        i = next(i for i, x in enumerate(v) if b'UVVIRT0"' in x)
        assert i == 3 and v[:i] == d[:i] and v[i + 23:] == d[i + 27:]  # no mesmo lugar
        assert not any(b"DE_OUTRO" in x for x in d[i:i + 27]) and b'"GLOBALUVVIRT0"' in d[i] and b'"GLOBALUVVIRTQ"' in d[i + 26]
    for n in c.AREAS:
        assert len(c.blocos(novo[f"{n}.bcs"], n)) == c.quantos(c.norte()[n]) + 6
    a, b = (x["ui.menu"].decode() for x in (velho, novo))
    assert c.queda() in b and b.split(c.queda())[0] == a.split("{'Queda do Pal")[0] and b.split(c.queda())[1].startswith(a.split("'Queda do Titulo', 0},")[1])
    por(jogo, "1")  # a MESMA lista outra vez, sem montar de novo: e o que o WeiDU faz ao repor quem estava por cima
    assert foto(jogo) == novo and lista == (jogo / "univo_eet/por_cima/lista.tph").read_text()
    assert montar(jogo) == 0 and "uv_cima" not in (jogo / "univo_eet/por_cima/lista.tph").read_text()
    por(jogo, "2")  # a montagem que ja nasce certa: lista vazia, nada muda
    assert foto(jogo) == novo


def test_com_o_2900_nas_duas_ordens(jogo, tmp_path):
    """o 2900 poe blocos no alto dos tres roteiros: o 2920 acha os dele pelo conteudo, e o resultado e o mesmo com ele antes ou depois"""
    outro = tmp_path / "k"
    shutil.copytree(jogo, outro, symlinks=True)
    por(jogo, "3")
    meio = foto(jogo)
    assert montar(jogo) == 0
    por(jogo, "0")
    assert montar(outro) == 0
    por(outro, "0")
    assert c.main([str(outro)]) == 0  # sem o 2900 tambem esta certo
    por(outro, "3")
    a, b = foto(jogo), foto(outro)
    assert c.main([str(jogo)]) == c.main([str(outro)]) == 0
    for n in c.CAMPANHAS:
        x, y, m = (c.blocos(f[f"{n}.bcs"], n) for f in (a, b, meio))
        assert x == y, n
        vale = [i for i in x if b"LEVANTA" in i or b"SPECIFIC" in i or i in m[:3]]
        assert vale and [i for i in x if i in m] == [i for i in m if i in x] and len([i for i in m if i not in x]) <= 23  # so sairam blocos da conta velha
        assert sum(b"UV_VALE_LEVANTA" in i for i in x) == sum(b"UV_VALE_LEVANTA" in i for i in m) > 0
    assert a["ui.menu"] == b["ui.menu"]


def test_desfazer_volta_tudo(jogo):
    velho = foto(jogo)
    assert montar(jogo) == 0
    por(jogo, "0")
    assert foto(jogo) != velho
    por(jogo, "tirar")
    assert foto(jogo) == velho


@pytest.mark.parametrize("arq,estrago", [
    ("baldur.bcs", lambda r, i: r[:i + 9] + [r[0]] + r[i + 9:]),  # o de outro no meio da conta
    ("baldur.bcs", lambda r, i: r[:i + 9] + r[i + 10:]),  # falta um da conta
    ("bg3202.bcs", lambda r, i: r[:4] + [r[-1]] + r[4:]),
    ("bg3202.bcs", lambda r, i: r[1:]),
    ("uvnorte.bcs", lambda r, i: r + [r[0]]),
])
def test_para_no_que_nao_conhece(jogo, arq, estrago):
    assert montar(jogo) == 0  # a lista de antes do estrago: o WeiDU tambem tem de parar sozinho
    p = jogo / "override" / arq
    r = c.blocos(p.read_bytes(), arq)
    i = next((i for i, x in enumerate(r) if b'UVVIRT0"' in x), 0)
    p.write_bytes(b"SC\n" + b"".join(estrago(r, i)) + b"SC\n")
    ruim = foto(jogo)
    assert montar(jogo) == 2 and c.main([str(jogo)]) == 2
    assert "por_cima: " in por(jogo, "0", bom=False)
    assert foto(jogo) == ruim


def test_blocos_das_armas_a_venda_nao_contam():
    """o 2930 entra depois e poe os blocos dele no alto dos mesmos roteiros: com ou sem eles o veredito e o mesmo"""
    bloco = lambda *v: b"CR\nCO\n" + b"".join(b'16399 98 0 0 0 "GLOBAL%s" "" OB\n' % x for x in v) + b"RS\nCR\n"  # noqa: E731
    baf = 'IF\n  Global("UVJ001","GLOBAL",98)\nTHEN\n'
    nosso, venda = bloco(b"UVJ001", b"UVNORTE1"), bloco(b"UVJ002", b"UVNORTE1", b"UVP309_2")
    assert c.ver_area("bd3000", b"SC\n" + nosso + b"SC\n", 9, baf) is False
    assert c.ver_area("bd3000", b"SC\n" + venda + nosso + b"SC\n", 9, baf) is False
    with pytest.raises(c.Fora):
        c.ver_area("bd3000", b"SC\n" + bloco(b"UVJ002", b"UVNORTE1") + nosso + b"SC\n", 9, baf)
