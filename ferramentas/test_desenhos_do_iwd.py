"""2340 (P344): sobre o jogo de verdade, em memoria: so o clarao muda, o resto da magia fica byte a byte, repetir da no mesmo; e cada regra de troca num caso pequeno."""
import re
import struct
from pathlib import Path

import pytest

import desenhos_do_iwd as g
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-congelada"


class Mudado:
    """o jogo com os arquivos novos por cima"""
    def __init__(self, l, muda):
        self.l, self.muda = l, muda

    def ler(self, n, x):
        return self.muda.get((n.lower(), x)) or self.l.ler(n, x)

    def nomes(self, x):
        return sorted(set(self.l.nomes(x)) | {n for n, y in self.muda if y == x})

    def __getattr__(self, k):
        return getattr(self.l, k)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_so_o_clarao_muda_e_repetir_da_no_mesmo():
    a, i = Leitor(COPIA), Leitor(g.dm.IWD)
    muda, artes, fica = g.plano(a, i)
    assert artes and (muda or g.plano(a, i)[0] == {})
    for (n, x), d in muda.items():
        hab = 56 if x == "itm" else 40
        v = a.ler(n, x)
        (ca, ha, ia, ea), (cd, hd, id_, ed) = g.ler(v, hab), g.ler(d, hab)
        assert (ca[:0x64], ca[0x72:]) == (cd[:0x64], cd[0x72:]) and ia == id_, n
        assert [(h[:0x1E], h[0x22:]) for h in ha] == [(h[:0x1E], h[0x22:]) for h in hd], n
        fora = lambda efs: [[e for e in y if not g.clarao(e)] for y in efs]  # noqa: E731
        assert fora(ea) == fora(ed), n  # dano, estado, som e desenho que dura: iguais e na mesma ordem
        assert len(d) == len(cd) + hab * len(hd) + 48 * (len(id_) + sum(map(len, ed))), n
        for y, z in zip(ea, ed):
            assert not any(map(g.clarao, y)) or any(map(g.clarao, z)), n  # ninguem perde o desenho
    depois = Mudado(a, muda | {k: v for k, v in g.arquivos(a, i, artes).items()})
    de_novo, artes2, _ = g.plano(depois, i)
    assert de_novo == {} and artes2 == artes
    assert all(depois.ler(*k) == v for k, v in g.arquivos(depois, i, artes).items())


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_projetil_novo_tem_a_conta_do_nosso_e_a_figura_dele():
    a, i = Leitor(COPIA), Leitor(g.dm.IWD)
    muda, pros, artes, fica = g.plano_projeteis(a, i, {})
    if not pros:
        assert any(x.startswith("uvpr") for x in g.numeros(a).values())
        return
    na, presos = g.numeros(a), g.citados(a)
    nums = {k: n for n, (k, _) in pros.items()}
    assert min(nums) > max(na) and len(nums) == len(pros)
    no_lugar = {n: d for (n, x), d in muda.items() if x == "pro"}
    assert set(no_lugar) <= g.NO_LUGAR and (no_lugar or all(a.ler(n, "pro") for n in g.NO_LUGAR))
    conta = lambda d: (g.campo(d, "<I", 8), len(d) < 0x300 or (g.campo(d, "<H", 0x200) & ~0x430, d[0x202:0x208], d[0x210:0x212], d[0x216], d[0x224:0x226]))  # noqa: E731
    assert all(conta(a.ler(n, "pro")) == conta(d) and a.ler(n, "pro") != d for n, d in no_lugar.items())
    for (n, x), d in muda.items():
        if x != "spl":
            continue
        v = a.ler(n, "spl")
        assert len(v) == len(d) and g.ler(v, 40)[2:] == g.ler(d, 40)[2:], n
        for h, k in zip(g.ler(v, 40)[1], g.ler(d, 40)[1]):
            assert h[:0x1E] == k[:0x1E] and h[0x22:0x26] == k[0x22:0x26], n  # so o numero do projetil muda (e o indice, que aqui e o mesmo)
            de, para = g.campo(h, "<H", 0x26) - 1, g.campo(k, "<H", 0x26) - 1
            if de != para:
                assert de not in presos and conta(a.ler(na[de], "pro")) == conta(pros[nums[para]][1]), n  # tipo, velocidade, raio, alvos, repeticoes
    linhas = a.ler("projectl", "ids") + "".join(f"\r\n{k} {n}" for n, (k, _) in pros.items()).encode()
    depois = Mudado(a, muda | {(n, "pro"): d for n, (_, d) in pros.items()} | {("projectl", "ids"): linhas})
    outra, pros2, _, _ = g.plano_projeteis(depois, i, {})
    assert pros2 == {} and outra == {}


def ef(op=215, alvo=2, p2=0, tempo=1, dura=0, nome="", chance=100, salva=0):
    return struct.pack("<HBBiiBBIBB8sIIII", op, alvo, 1, 0, p2, tempo, 3, dura, chance, 0, nome.encode(), 0, 0, salva, 0) + bytes(4)


def nomes(efs):
    return [g.recurso(e) or g.campo(e, "<H", 0) for e in efs]


def test_nuvem_de_pecas_mantem_o_raio_e_o_tempo_do_nosso():
    def area(raio, repete, fx, peca=b"", figura=b"", epro=79, marcas=0x51):
        d = bytearray(0x300)
        struct.pack_into("<HH", d, 8, 3, 30)
        struct.pack_into("<HHHH", d, 0x200, marcas, 0, raio, raio)
        struct.pack_into("<H", d, 0x210, 100)
        d[0x216], d[0x217] = repete, fx
        struct.pack_into("<H", d, 0x21A, epro)
        d[0x21C:0x224], d[0x228:0x230] = figura.ljust(8, b"\0"), peca.ljust(8, b"\0")
        return bytes(d)

    p, porque = g.projetil(area(256, 10, 5), area(150, 15, 254, b"WEBA", b"WEBX", 1, 0))
    assert not porque and (g.campo(p, "<H", 0x204), g.campo(p, "<H", 0x206), p[0x216], g.campo(p, "<H", 0x210)) == (256, 256, 10, 100)
    assert (p[0x217], g.texto(p, 0x228), g.texto(p, 0x21C), g.campo(p, "<H", 0x200)) == (254, "weba", "webx", 0x41)  # alvos nossos; o anel de faiscas sai
    assert g.projetil(p, area(150, 15, 254, b"WEBA", b"WEBX", 1, 0))[1] == "igual"
    anel = lambda raio, repete=1, epro=79, marcas=0x400: area(raio, repete, 255, figura=b"#GRNRING", epro=epro, marcas=marcas)  # noqa: E731
    p, porque = g.projetil(area(256, 1, 255, epro=53), anel(180))
    assert not porque and (g.texto(p, 0x21C), g.campo(p, "<H", 0x206), g.campo(p, "<H", 0x214), g.campo(p, "<H", 0x21A), g.campo(p, "<H", 0x200)) == ("#grnring", 256, 0, 79, 0x441)
    assert g.projetil(area(2000, 1, 255), anel(256))[0] is None  # alem do dobro
    assert g.projetil(area(256, 1, 255), anel(256, 4))[0] and g.projetil(area(256, 10, 255), anel(256, 10))[0]
    assert g.projetil(area(256, 10, 255), anel(256))[0] is None  # a figura de uma vez so se repetiria
    assert g.projetil(area(256, 1, 255), anel(256, marcas=0xC00))[0] is None  # cone por circulo
    assert g.projetil(area(256, 1, 255), anel(256, epro=479), {}, {478: "raio"})[0] is None
    assert g.projetil(area(256, 1, 255, epro=448), anel(256, epro=513), {447: "onda"}, {512: "onda"})[0]  # o mesmo, com outro numero
    p = g.projetil(area(256, 1, 255), area(256, 1, 254, b"X", b"Y", 1, 0)[:0x214] + b"\xb2\1" + area(256, 1, 254, b"X", b"Y", 1, 0)[0x216:])[0]
    assert g.texto(p, 0x228) == "x" and g.campo(p, "<H", 0x214) == 0  # o segundo projetil dele nao vem


def test_a_figura_em_outro_tamanho():
    import numpy as np
    pal = bytes(4) + b"".join(bytes((k, k, k, 0)) for k in range(1, 256))
    um, dois = np.full((40, 60), 200, np.uint8), np.zeros((20, 20), np.uint8)
    dois[:, 10:] = 100
    corpo = struct.pack("<HBBIII", 2, 1, 0, 24, 24 + 24 + 4, 24 + 24 + 4 + 1024)
    onde = 24 + 28 + 1024 + 6
    b = (b"BAM V1  " + corpo + struct.pack("<HHhhI", 60, 40, 30, 20, onde | 1 << 31) + struct.pack("<HHhhI", 20, 20, 10, -4, onde + 2400 | 1 << 31)
         + struct.pack("<HH", 3, 0) + pal + struct.pack("<3H", 0, 1, 0) + um.tobytes() + dois.tobytes())
    m = g.redimensionar(b, 0.5)
    assert [q[:4] for q in g.quadros(m)] == [(30, 20, 15, 10), (10, 10, 5, -2)]
    assert set(g.cru(m, 0)[1]) == {200} and g.cru(m, 1)[1][:10] == bytes(5) + bytes([100] * 5)
    from bam_foto import ciclos
    assert ciclos(m) == ciclos(b) == [[0, 1, 0]]
    assert [q[:2] for q in g.quadros(g.redimensionar(b, 1.5))] == [(90, 60), (30, 30)]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_na_medida_do_jogo():
    a, i = Leitor(COPIA), Leitor(g.dm.IWD)
    for x, y, menor in (("hold", "hold", 0.35), ("dispel", "idpro246", 0.5), ("spklarch", "hold", 1.3), ("inareanp", "idpro274", 1)):
        o, t = a.ler(x, "pro"), i.ler(y, "pro")
        p, porque = g.projetil(o, t, g.numeros(a), g.numeros(i))
        assert not porque, (x, porque)
        p, fig = g.na_medida(a, i, o, t, p)
        n = g.texto(p, 0x21C)
        assert set(fig) == {(n, "bam"), (n, "vvc")} and g.texto(fig[n, "vvc"], 8) == n and not a.ler(n, "vvc") or a.ler(n, "vvc") == fig[n, "vvc"]
        dele = g.quadros(i.ler(g.texto(i.ler(g.texto(t, 0x21C), "vvc"), 8), "bam"))
        razao = max(w for w, *_ in g.quadros(fig[n, "bam"])) / max(w for w, *_ in dele)
        assert menor <= razao <= menor + 0.15, (x, razao)
    o = a.ler("iceglyp", "pro")
    assert g.projetil(o, i.ler("iceglyp", "pro"), g.numeros(a), g.numeros(i))[1] == "igual"  # ja e o mesmo desenho, com o raio da saga


def test_cada_regra_de_troca():
    dano = ef(12)
    assert nomes(g.trocar([dano, ef(141, p2=14)], [ef(nome="abjurh")], True)) == [12, "abjurh"]  # generico toma o lugar do brilho por numero
    olho = ef(nome="sptrusee", p2=1, tempo=0, dura=3)
    assert nomes(g.trocar([ef(141), olho, dano], [ef(nome="divinh")], True)) == ["divinh", "sptrusee", 12]  # a figura propria fica
    assert nomes(g.trocar([olho], [ef(nome="divinh")], True)) == ["divinh", "sptrusee"]
    assert nomes(g.trocar([ef(nome="sphealin")], [ef(nome="cmwounh")], True)) == ["cmwounh"]  # o especifico toma o lugar
    preso = ef(nome="spmindat", tempo=0, dura=60, salva=1)
    assert nomes(g.trocar([preso], [ef(nome="paralh", salva=1)], True)) == ["spmindat", "paralh"]  # o que dura com a magia fica
    assert g.trocar([dano], [ef(nome="abjurh")], False) == [dano]  # peca interna sem desenho nao ganha
    assert g.trocar([ef(141)], [], True) == [ef(141)] and g.trocar([ef(141)], [ef(nome="confush", chance=20)], True) == [ef(141)]
    com, sem = ef(141, p2=39, salva=1), ef(141, p2=25)
    assert nomes(g.trocar([sem, com], [ef(nome="invoch")], True)) == ["invoch", 141]  # brilho com outra condicao fica
    z = g.trocar([ef(141, alvo=1, salva=4, chance=50)], [ef(nome="harmh")], True)[0]
    assert g.condicao(z) == g.condicao(ef(alvo=1, salva=4, chance=50)) and z[12] == 1  # condicoes do nosso, modo do dele
    assert len(z) == 48


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert max(o.index(x) for x in ("975", "2190", "2290", "2230", "2250", "2330")) < o.index("2340") < o.index("2320") < o.index("1690")
