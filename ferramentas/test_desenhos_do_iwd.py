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
    conta = lambda d: (g.campo(d, "<I", 8), len(d) < 0x300 or (g.campo(d, "<H", 0x200) & ~0x430, d[0x202:0x208], d[0x210:0x212], d[0x216], d[0x224:0x226]))  # noqa: E731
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
