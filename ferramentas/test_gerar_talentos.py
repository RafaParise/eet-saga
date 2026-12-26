"""testes do gerar_talentos.py, sem jogo"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_talentos as g  # noqa: E402

ARQ = g.arquivos()


def efeitos(b):
    o, = struct.unpack_from("<I", b, 0x6A)
    n, i = struct.unpack_from("<HH", b, 0x72 + 0x1E)
    assert len(b) == o + 48 * n and i == 0
    return [(*struct.unpack_from("<HBBiiBBI", b, o + 48 * z), b[o + 48 * z + 20:o + 48 * z + 28].rstrip(b"\0").decode()) for z in range(n)]


def test_todo_talento_do_documento_tem_destino():
    assert g.sem_destino() == [] and not set(g.TALENTOS) & set(g.FALTA) and not set(g.TALENTOS) & g.FORA


@pytest.mark.parametrize("n", g.TALENTOS)
def test_cada_grau_tira_todos_e_grava_a_escolha_na_pessoa(n):
    graus = g.TALENTOS[n][1]
    for k in range(1, graus + 1):
        eu = g.nome(n, k)
        es = efeitos(ARQ[eu + ".spl"])
        assert [e[8] for e in es[:graus]] == [g.nome(n, z) for z in range(1, graus + 1)] and {e[0] for e in es[:graus]} == {321}
        assert [(e[0], e[4], e[5], e[8]) for e in es[-2:]] == [(177, 2, 1, eu + "A"), (177, 2, 9, eu + "F")]
        for letra, modo, especial in (("A", 1, 0), ("F", 9, 1)):
            b = ARQ[f"{eu}{letra}.eff"]
            assert len(b) == 272 and struct.unpack_from("<I", b, 0x10)[0] == 187 and struct.unpack_from("<i", b, 0x1C)[0] == k
            assert struct.unpack_from("<I", b, 0x24)[0] == modo and struct.unpack_from("<i", b, 0x48)[0] == especial
            assert b[0xA8:0xC8].rstrip(b"\0") == f"UVQ{n:02d}".encode()


@pytest.mark.parametrize("n", g.TALENTOS)
def test_o_que_o_talento_da_e_permanente_e_viaja(n):
    meio = efeitos(ARQ[g.nome(n, 1) + ".spl"])[g.TALENTOS[n][1]:-2]
    assert (meio or n in {z for z, *_ in g.ROTEIRO.values()}) and all(e[5] == 9 for e in meio)


def test_nomes_cabem_no_motor_e_tudo_que_e_chamado_existe():
    tem = {n.split(".")[0] for n in ARQ}
    assert all(len(n) <= 8 and n == n.upper() for n in tem)
    for n, b in ARQ.items():
        if n.endswith(".spl"):
            assert {e[8] for e in efeitos(b) if e[8]} <= tem


def test_dureza_da_tres_por_grau():
    assert [[e[3] for e in efeitos(ARQ[f"UVQ69{k}.spl"]) if e[0] == 18] for k in range(1, 6)] == [[3]] * 5


def test_magia_do_roteiro_se_tira_antes_e_dura_mais_que_a_volta():
    for m, (n, _, _) in g.ROTEIRO.items():
        es = efeitos(ARQ[m + ".spl"])
        assert n in g.TALENTOS and (es[0][0], es[0][8]) == (321, m) and len(es) > 1 and all((e[5], e[7]) == (0, 7) for e in es[1:])


def test_roteiro_um_bloco_por_pessoa_e_magia_sem_sobra_de_marcador():
    t = g.roteiro()
    assert t.count("IF\n") == 6 * len(g.ROTEIRO) == t.count("END\n") and "{" not in t and "Player6" in t
    assert '"uvqa29"' in g.roteiro(["uvqa29"], na_equipe=False) and "InParty" not in g.roteiro(["uvqa29"], na_equipe=False)


DES = {**dict.fromkeys(range(6, 16), 0), 5: -1, 4: -2, 3: -3, 16: 1, 17: 2, 18: 2, 19: 3, 20: 3, 21: 4, 22: 4, 23: 4, 24: 5, 25: 5}
FOR = {(n, 0): b for n, b in {**dict.fromkeys(range(8, 17), 0), 3: -3, 4: -2, 5: -2, 6: -1, 7: -1, 17: 1, 18: 1, 19: 3, 20: 3, 21: 4, 22: 4, 23: 5, 24: 6, 25: 7}.items()} | {(18, 50): 1, (18, 51): 2, (18, 99): 2, (18, 100): 3}


def test_acuidade_soma_a_diferenca_e_nunca_fica_negativa():
    import re
    for d, bd in DES.items():
        for (f, pc), bf in FOR.items():
            v = {"DEX": d, "STR": f, "STREXTRA": pc}
            soma = 0
            for _, gat in g.degraus():
                r = [(v[s] > int(n)) if op == "GT" else (v[s] < int(n)) for op, n, s in re.findall(r"CheckStat(GT|LT)\(\{q\},(\d+),(\w+)\)", " ".join(gat))]
                soma += r[0] and r[1] and (len(r) == 2 or r[2] or r[3])
            assert soma == max(0, bd - bf), (d, f, pc)


@pytest.mark.parametrize("tem", [{1}, {70}, {1, 70}])
def test_duas_armas_nunca_passam_de_zero(tem):
    for estrelas, (dir_, esq) in enumerate(((4, 8), (2, 6), (0, 4), (0, 2))):
        ganho = {305: 0, 306: 0}
        for n, gat, efs in g.ROTEIRO.values():
            if n in (1, 70) and n in tem:
                vale = all((estrelas > int(z.split(",")[-1][:-1])) != z.startswith("!") for z in gat if "ProficiencyGT" in z)
                if vale and not (1 in tem and any("UVQ01" in z for z in gat)):
                    for e in efs:
                        ganho[struct.unpack_from("<H", e)[0]] += struct.unpack_from("<i", e, 4)[0]
        assert ganho[306] == min(dir_, 2 * (70 in tem)) and ganho[305] == min(esq, 4 * (1 in tem) + 2 * (70 in tem)), (estrelas, tem)


def test_cegueira_ou_lentidao_nunca_as_duas():
    b = ARQ["UVQ14X.spl"]
    o, = struct.unpack_from("<I", b, 0x6A)
    faixa = {struct.unpack_from("<H", b, z)[0]: (b[z + 0x13], b[z + 0x12]) for z in range(o, len(b), 48)}
    assert faixa[74] == (0, 49) and faixa[40] == (50, 99)


def test_sangramento_uma_vez_por_rodada_e_poupa_quem_nao_sangra():
    es = efeitos(ARQ["UVQ05X.spl"])
    assert [(e[3], e[5], e[7]) for e in es if e[0] == 12] == [(1, 4, 6 * n) for n in range(1, 6)] and {e[4] for e in es if e[0] == 324} == {1, 9, 27}


def test_montar_e_conferir(tmp_path):
    assert g.montar(tmp_path / "override") == len(ARQ) and g.conferir(tmp_path) == []
    (tmp_path / "override/UVQ121.spl").write_bytes(b"x")
    (tmp_path / "override/UVQ131.spl").unlink()
    assert g.conferir(tmp_path) == ["UVQ121.spl: difere do gerador", "UVQ131.spl: falta"]
