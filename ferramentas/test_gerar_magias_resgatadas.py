"""As tres magias do P392: os numeros sao os do livro, e a Neblina monta na ordem que o motor precisa."""
import collections

import gerar_magias_resgatadas as r

POR = {m["pt"]: m for m in r.M}


def test_dois_d6_cobre_cem_por_cento_sem_buraco():
    f = r.dois_d6()
    assert [n for n, _ in f] == list(range(2, 13)) and f[0][1][0] == 0 and f[-1][1][1] == 100
    assert all(b[1][0] == a[1][1] + 1 for a, b in zip(f, f[1:])) and f[5] == (7, (43, 58))


def test_matador_tem_duas_salvaguardas_e_so_a_primeira_piora():
    primeira = lambda n: POR["Matador Fantasmal"]["f"](n)[-1]  # noqa: E731
    assert [primeira(n)["bonus"] for n in (1, 8, 12, 20, 28)] == [-1, -2, -3, -5, -7] and primeira(1)["salva"] == r.FEITICO
    d, morte = r.PECAS["uvmmata"][2](0)
    assert d["dado"] == (3, 6) and not d["salva"] and (morte["op"], morte["salva"], morte["bonus"]) == (13, r.MORTE, 0)


def test_tremor_a_salvaguarda_evita_tudo():
    treme, poupa, caido, fere = POR["Tremor de Terra"]["f"](1)
    assert treme["op"] == 269 and (poupa["op"], poupa["p2"], poupa["res"]) == (324, 43, "@")  # antes da queda e do dano, senao pega quem lanca
    assert (caido["op"], caido["dur"], caido["salva"]) == (39, 6, r.SOPRO) and (fere["dado"], fere["salva"], fere["esp"]) == ((1, 6), r.SOPRO, 0)


def test_neblina_testa_antes_e_so_pune_quem_nao_esta_protegido():
    *_, teste, ritmo = POR["Neblina Mental"]["f"](9)
    assert (teste["res"], teste["t"]) == ("uvmnebt", 1) and (ritmo["res"], ritmo["t"], ritmo["dur"]) == ("uvmnebr", 4, 1)
    protege, tira = r.PECAS["uvmnebt"][2](0)
    assert protege["res"] == "uvmnebp" and not protege["salva"] and tira["op"] == 321 and tira["salva"] == r.FEITICO and tira["res"] == "uvmnebt"
    barra, pune = r.PECAS["uvmnebr"][2](0)
    assert (barra["res"], pune["res"]) == ("uvmnebt", "uvmnebp") and barra["dur"] * 15 > r.NUVEM[3]  # o teste fica barrado ate a volta seguinte da nuvem
    p = r.pena(7)
    assert p[0]["op"] == 321 and collections.Counter((x["op"], x["p1"], x["esp"]) for x in p[1:]) == {(346, -10, 4): 11, (346, -10, 5): 11, (142, 0, 0): 11}


def test_molde_da_nuvem_sai_da_magia_e_nao_do_numero():
    """o numero da serie uvprNNN muda com a montagem; figura errada ou projetil que falta param"""
    import struct

    import pytest

    def magia(*proj):
        b = bytearray(0x72 + 40 * len(proj))
        struct.pack_into("<IH", b, 0x64, 0x72, len(proj))
        for i, x in enumerate(proj):
            struct.pack_into("<H", b, 0x72 + 40 * i + 0x26, x + 1)
        return bytes(b)

    def pro(figura):
        b = bytearray(0x300)
        b[0x21C:0x21C + len(figura)] = figura
        return bytes(b)

    nomes, arqs = {700: "uvpr020", 703: "uvpr023"}, {"uvpr020": pro(b"DFOGX"), "uvpr023": pro(b"CLOUD")}
    ler = lambda n, e: arqs[n]  # noqa: E731
    assert r.molde_da_nuvem(magia(700, 700), nomes, ler)[0] == "uvpr020"
    for ruim in (magia(703), magia(700, 703), magia(9)):
        with pytest.raises(ValueError):
            r.molde_da_nuvem(ruim, nomes, ler)
