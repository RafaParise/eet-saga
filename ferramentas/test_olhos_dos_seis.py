"""P369: os olhos acesos dos seis. A cor em olhos.c e a mesma do gerador, cada quadro de frente tem olho, quem caiu nao tem, e nada do corpo muda alem dos olhos"""
import os
import re
from pathlib import Path

import gerar_corpos as gc
import numpy as np
import olhos
import olhos_dos_seis as o
import pytest

JOGO = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-l18t"))
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def l():
    return o.Leitor(JOGO)


def test_a_biblioteca_e_o_gerador_dizem_a_mesma_cor_e_o_mesmo_numero():
    c = olhos.FONTE.read_text(encoding="utf-8")
    cores = re.search(r"CORES\[\d+\]\[3\] = \{.*?\n(.*?)\};", c, re.S)[1]
    assert [tuple(map(int, x)) for x in re.findall(r"\{(\d+), (\d+), (\d+)\}", cores)] == [x[6] for x in o.TODOS.values()] + [x[2] for x in o.OUTROS.values()]
    assert [int(x, 16) for x in re.findall(r"0x\w+", re.search(r"CORPO\[\d+\] = \{(.*?)\}", c)[1])] == [*o.NUMERO.values(), *o.OUTROS]
    assert int(olhos.MARCA[:4], 16) in o.NUMERO.values()
    assert {int(x, 16) for x in re.findall(r"n == (0x\w+) \?", c)} == o.PURO <= {*o.OUTROS}
    tph = (Path(o.__file__).parents[1] / "mods/univo_eet/lib/olhos_dos_seis.tph").read_text(encoding="utf-8")
    assert {f: int(n, 16) for n, f in re.findall(r"numero = ~(0x\w+)~ ficha = ~([A-Z]+)~", tph)} == {f: o.NUMERO[f] for f in o.SEIS}
    assert {(c, int(n, 16)) for n, c in re.findall(r"uv_od_criatura STR_VAR numero = ~(0x\w+)~ ficha = ~(\w+)~", tph)} == {(c, o.NUMERO[f]) for f, x in o.CRIATURAS.items() for c in x} | {(c, n) for n, x in o.OUTROS.items() for c in x[4]}
    assert {int(n, 16): int(m, 16) for n, m in re.findall(r"numero = ~(0x\w+)~.*?molde = ~(0x\w+)~", tph)} == {o.NUMERO[f]: o.MOLDE[f] for f in o.TODOS} | {n: x[1] for n, x in o.OUTROS.items()}


def test_o_numero_diz_a_mesma_classe_sexo_e_raca_do_corpo_de_antes():
    assert all((o.NUMERO[f] ^ o.MOLDE[f]) & 0xFF1F == 0 for f in o.TODOS)
    assert all((n ^ x[1]) & 0xFF1F == 0 for n, x in o.OUTROS.items())
    assert len({*o.NUMERO.values(), *o.OUTROS}) == len(o.TODOS) + len(o.OUTROS)
    assert len({o.novo_nome(f) for f in o.DESENHOS}) == len(o.DESENHOS) and [o.dono(0x6110), o.dono(0x6100), o.dono(0x6200)] == ["UO7", "UO8", "UO9"]


def test_em_corpo_que_ja_e_luz_o_meio_do_olho_fica_na_cor_pura():
    """02/01/2027: o Guarda Fenix brilha inteiro, e o meio quase branco sumia no rosto dele"""
    cor = o.OUTROS[0x60E0][2]
    assert o.na_paleta(bytes(1024), cor, puro=True)[8:16] == bytes((*cor[::-1], 0)) * 2
    assert o.na_paleta(bytes(1024), cor)[8:11] == bytes((c + 255) // 2 for c in cor[::-1])


def test_o_retrato_perde_a_letra_do_tamanho():
    d = bytes(0x34) + b"CAELARS\0None\0\0\0\0"
    assert o.retrato(d, 0x34) == "caelar" in o.RETRATOS and o.retrato(d, 0x3C) == "none" not in o.RETRATOS and "s9wizm4" in o.RETRATOS


def test_a_biblioteca_compila_sem_aviso(tmp_path):
    assert olhos.compilar(tmp_path / "olhos.so")


@precisa
@pytest.mark.parametrize("ficha", o.DESENHOS)
def test_so_os_olhos_mudam(l, ficha):
    velho = gc.le_quadros(l.ler(f"{o.DESENHOS[ficha][1]}2A1", "bam"))[0]
    novo, _, pal, n, dirs = o.corpo(l, ficha, 2, "A1")
    assert tuple(pal[12:15]) == o.DESENHOS[ficha][6][::-1] and all(a >= 127 and a >= b for a, b in zip(pal[8:11], pal[12:15]))
    for (a, ax, ay), (b, bx, by), k in zip(velho, novo, n, strict=True):
        assert a.shape == b.shape and (ax, ay) == (bx, by)
        if a.size > 4:
            assert int((b == o.ACESO).sum()) == k <= 2
            halo = int((b == o.HALO).sum())
            assert int((o.limpa(a) != b).sum()) == k + halo and (k == 0) == (halo == 0)
    assert all(n[q] == 0 for q, d in dirs.items() if d >= 6), "de costas nao se ve olho"


@precisa
@pytest.mark.parametrize("ficha", o.TODOS)
def test_a_figura_da_mochila_tem_quatro_pontos_no_rosto(l, ficha):
    for nivel in (1, 2, 3, 4):
        qs, _, _ = o.figura(l, ficha, nivel)
        n = [int((m == o.ACESO).sum()) for m, _, _ in qs]
        assert n[0] == sum(n) == 4 or max(n) == sum(n) == 4


def test_o_halo_e_uma_cruz_sobre_o_corpo_e_nao_une_dois_olhos_juntos():
    m = np.full((5, 9), 9, np.uint8)
    m[0] = 0
    m[1, 1] = 0
    r = o.com_halo(m, [(1, 2), (4, 2)])  # dois olhos do mapa: dois pontos entre eles
    assert r[1, 1] == 0 and [r[3, 1], r[2, 0], r[1, 4], r[3, 4], r[2, 5]] == [3] * 5 and list(r[2, 2:4]) == [9, 9]
    assert list(o.com_halo(m, [(1, 2), (5, 2)])[2, 2:5]) == [3, 9, 3]  # afastados: sobra pele no meio
    assert o.limpa(np.array([[9, 9, 9], [9, 3, 2]], np.uint8)).tolist() == [[9, 9, 9], [9, 9, 9]]


def test_quadro_vazio_do_original_nao_acende():
    assert o.limpa(np.array([[2]], np.uint8))[0, 0] == 0


@precisa
def test_o_conferente_reprova_jogo_sem_o_componente():
    assert len(o.conferir(JOGO)) >= 11


def test_a_copia_muda_perde_roteiro_e_conversa_e_o_console_aceita_os_comandos():
    import provar_olhos as v
    b = v.muda(b"\1" * 0x2D4, "uvolh00")
    assert len(b) == 0x2D4 and not any(b[0x248:0x270]) and not any(b[0x2CC:0x2D4]) and b[0x280:0x2A0].rstrip(b"\0") == b"uvolh00" and b[:0x248] == b"\1" * 0x248
    assert all(len(c) < 450 for c in v.CONSOLE) and len(v.MUDOS) == 2 + len(o.OUTROS)


def test_a_prova_devolve_o_arquivo_com_a_data(tmp_path):
    import os
    import provar_olhos as v
    velho, novo = tmp_path / "dplayer2.bcs", tmp_path / "uvolh00.cre"
    velho.write_bytes(b"roteiro")
    os.utime(velho, ns=(10**18, 10**18))
    with v.postos({velho: b"SC\nSC\n", novo: b"x"}):
        assert velho.read_bytes() == b"SC\nSC\n" and novo.exists()
    assert velho.read_bytes() == b"roteiro" and velho.stat().st_mtime_ns == 10**18 and not novo.exists()


def test_mochila_que_nao_abriu_e_sem_prova(tmp_path):
    import provar_olhos as v
    from PIL import Image
    a, b, c = (tmp_path / f"{x}.png" for x in "abc")
    Image.new("RGB", (100, 100)).save(a)
    im = Image.new("RGB", (100, 100))
    im.putpixel((3, 3), (255, 255, 255))
    im.save(b)
    Image.new("RGB", (100, 100), (90, 90, 90)).save(c)
    assert v.igual(a, b) and not v.igual(a, c)


def test_cada_comando_acha_a_sua_linha_e_entrar_vem_depois_de_nascer():
    """joga o historico do console como o jogo faz: 10 linhas, e o usado vira copia no topo"""
    import provar_olhos as v
    h, feito = (v.CONSOLE + [""] * 10)[:10], []
    usados = 0
    for x in v.passos():
        if x.startswith("console:"):
            c = h[int(x[8:]) - 1 + usados]
            h, usados = [c, *h][:10], usados + 1
            feito.append(c)
    assert feito == v.USOS
    for q in ("uvolh00", "uvolh01"):
        nasce, entra = (next(i for i, c in enumerate(feito) if q in c and w in c) for w in ("CreateCreature", "JoinParty"))
        assert nasce < entra and "JoinParty" not in feito[nasce]


def test_outra_pessoa_no_lugar_da_caelar_e_sem_prova(tmp_path, capsys):
    import provar_olhos as v
    from PIL import Image
    for lado in ("com", "sem"):
        (tmp_path / lado).mkdir()
        for k in range(1, 9):
            im = Image.new("RGB", (1280, 720), (20 * (2 if k == 8 else k), 0, 0))
            if k == 8:
                im.putpixel((600, 120), (255, 255, 255))  # a mesma pessoa, com um ponto diferente
            im.save(tmp_path / lado / f"rosto{k}.png")
            Image.new("RGB", (1280, 720), (0, 200, 0)).save(tmp_path / lado / f"entrou{k}.png")
    assert v.contar(tmp_path) == 2 and "Elowen" in capsys.readouterr().out
