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
    assert i == 0 and (len(b) == o + 48 * n or struct.unpack_from("<H", b, 0x68)[0] > 1)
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
    assert (meio or n in {36, 58, 69} | {z for z, *_ in (*g.ROTEIRO.values(), *g.melhoras().values())}) and all(e[5] == 9 for e in meio)


def test_nomes_cabem_no_motor_e_tudo_que_e_chamado_existe():
    tem = {n.split(".")[0] for n in ARQ}
    assert all(len(n) <= 8 and n == n.upper() for n in tem)
    for n, b in ARQ.items():
        if n.endswith(".spl"):
            assert {e[8] for e in efeitos(b) if e[8]} <= tem | {"SPCL152", "CDIPLSE", "CDIDRBB", "UVQ73P", "UVQ74P"}
        if n.endswith(".eff") and b[0x30:0x38].strip(b"\0"):
            assert b[0x30:0x38].rstrip(b"\0").decode() in tem
        if n.endswith(".2da"):
            assert {z.split()[1] for z in b.decode().splitlines()[3:]} <= tem | {m for _, m in g.FORMAS_DRUIDA}


def test_dureza_da_tres_por_grau():
    assert not any(e[0] == 18 for k in range(1, 6) for e in efeitos(ARQ[f"UVQ69{k}.spl"]))  # na base ela sumia ao importar: quem poe a vida e o roteiro
    for k in range(1, 6):
        es = efeitos(ARQ[f"UVQ69V{k}.spl"])
        assert [(e[3], e[5]) for e in es if e[0] == 18] == [(3 * k, 0)] and [(e[4], e[5]) for e in es if e[0] == 328] == [(1, 0)] and sum(e[0] == 321 for e in es) == 5


def test_nenhum_talento_poe_vida_permanente():
    """vida (18) permanente entra na base, e o jogo refaz a base de quem importa"""
    assert not [n for n, b in ARQ.items() if n.endswith(".spl") for e in efeitos(b) if e[0] == 18 and e[5] in (1, 4, 7, 9)]


def test_roteiro_da_dureza_repoe_e_troca_de_grau():
    t = g.roteiro_dureza(210)
    assert t.count("IF\n") == 30 and "!CheckSpellState(Player6,210)" in t and '!Global("UVQ69V","LOCALS",5)' in t and "!StateCheck(Player1,STATE_REALLY_DEAD)" in t


class Saga:
    def __init__(self, ids, ov=()):
        self.ids, self.ov = ids, dict(ov)

    def pega(self, n, t):
        return self.ids.encode()


def test_estado_da_dureza(tmp_path):
    f = tmp_path / "x"
    f.write_bytes(g.magia([g.por(328, 0, 2, dura=9)]))  # 2 usado por um feitico, sem registro
    assert g.estado_dureza(Saga("65\r\n0 A\r\n1 B\r\n", {"X.SPL": f})) == 3
    assert g.estado_dureza(Saga("65\r\n0 A\r\n1 B\r\n77 UVQ_DUREZA\r\n", {"X.SPL": f})) == 77

def test_magia_do_roteiro_se_tira_antes_e_dura_mais_que_a_volta():
    for m, (n, _, _) in g.ROTEIRO.items():
        es = efeitos(ARQ[m + ".spl"])
        assert n in g.TALENTOS and (es[0][0], es[0][8]) == (321, m) and len(es) > 1 and all((e[5], e[7]) == (0, 7) for e in es[1:])


def test_roteiro_um_bloco_por_pessoa_e_magia_sem_sobra_de_marcador():
    t = g.roteiro()
    assert t.count("IF\n") == 6 * (len(g.ROTEIRO) + len(g.melhoras()) + 3) == t.count("END\n") and "{" not in t and "Player6" in t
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


def test_1d6_tem_seis_faixas_sem_vao():
    faixas = [(e[0x13], e[0x12], struct.unpack_from("<i", e, 4)[0]) for e in g.CONST]
    assert faixas[0][0] == 0 and faixas[-1][1] == 99 and all(a[1] + 1 == b[0] for a, b in zip(faixas, faixas[1:])) and [z[2] for z in faixas] == [-1, -2, -3, -4, -5, -6]


@pytest.mark.parametrize("m", [m for m in g.AJUDA])
def test_imunidade_a_si_mesma_vem_no_fim(m):
    es = efeitos(ARQ[m + ".spl"])
    assert all(i == len(es) - 1 for i, e in enumerate(es) if e[0] == 206 and e[8] == m)


@pytest.mark.parametrize("n, ganha", [(19, (0, 1)), (47, (285, 1))])
def test_modo_troca_ponto_por_ponto_e_desliga(n, ganha):
    for k in range(6):
        es = efeitos(ARQ[f"UVQ{n}M{k}.spl"])
        assert [e[8] for e in es if e[0] == 321] == [f"UVQ{n}M{z}" for z in range(6)]
        assert {e[0]: e[3] for e in es if e[0] in (0, 54, 284, 285)} == ({54 if n == 19 else 284: -k, ganha[0]: k} if k else {})


def test_teto_do_modo_e_o_bonus_de_ataque_e_o_poder_velho_sai():
    m = g.melhoras()
    assert m["UVQ47U1"][3] == ["CheckStatLT({q},20,THAC0)"] and m["UVQ47U5"][3] == ["CheckStatLT({q},16,THAC0)"]
    es = efeitos(ARQ["UVQ47U3.spl"])
    assert [(e[0], e[8]) for e in es if e[0] in (171, 172)] == [(172, "UVQ47P2"), (171, "UVQ47P3")]


def test_forma_extra_abre_a_lista_do_nivel():
    b = ARQ["UVQ21P.spl"]
    h, n, o = struct.unpack_from("<IHI", b, 0x64)
    vistos = []
    for z in range(n):
        c, i = struct.unpack_from("<HH", b, h + 40 * z + 0x1E)
        nivel, e = struct.unpack_from("<H", b, h + 40 * z + 0x10)[0], o + 48 * i
        lista = b[e + 20:e + 28].rstrip(b"\0").decode()
        vistos.append((nivel, len(ARQ[lista + ".2da"].decode().splitlines()) - 3))
        assert c == 1 and struct.unpack_from("<H", b, e)[0] == 214
    assert vistos == [(1, 1), (7, 2), (9, 3), (11, 4), (13, 5), (15, 6)]


def cancao(*efs):
    return g.magia([g.por(22, 1, dura=7), g.ef(318, 0, 66, "SPWI205", tempo=0, dura=1), *efs])


def test_cancao_longa_dura_duas_rodadas_a_mais_e_nao_soma():
    es = efeitos(g.alongada(cancao(), "VELHA", "NOVA"))
    assert (es[0][0], es[0][8]) == (321, "NOVA") and [(e[0], e[7]) for e in es[1:]] == [(22, 19), (318, 1)]
    es = efeitos(g.alongada(cancao(g.ef(321, rec="VELHA", tempo=1)), "VELHA", "NOVA"))
    assert [e[0] for e in es].count(321) == 1 and es[-1][8] == "NOVA"  # quem ja se tira nao ganha outro
    assert 321 not in [e[0] for e in efeitos(g.alongada(cancao(), "SPCL751A", "NOVA"))]


def test_golpe_atordoante_um_uso_a_cada_quatro_niveis():
    assert [z[3][0] for z in g.melhoras().values() if z[0] == 67] == [f"LevelGT({{q}},{n})" for n in range(3, 40, 4)]


def test_todo_poder_que_aparece_tem_nome_texto_e_icone():
    for m, (rotulo, texto) in g.textos().items():
        if m in ("UVQ73P", "UVQ74P"):  # so saem com o jogo aberto
            continue
        b = ARQ[m + ".spl"]
        assert rotulo and texto and b[0x3A:0x42].strip(b"\0") and b[0x74] == 4


def test_cegueira_ou_lentidao_nunca_as_duas():
    b = ARQ["UVQ14X.spl"]
    o, = struct.unpack_from("<I", b, 0x6A)
    faixa = {struct.unpack_from("<H", b, z)[0]: (b[z + 0x13], b[z + 0x12]) for z in range(o, len(b), 48)}
    assert faixa[74] == (0, 49) and faixa[40] == (50, 99)


def test_sangramento_uma_vez_por_rodada_e_poupa_quem_nao_sangra():
    es = efeitos(ARQ["UVQ05X.spl"])
    assert [(e[3], e[5], e[7]) for e in es if e[0] == 12] == [(1, 4, 6 * n) for n in range(1, 6)] and {e[4] for e in es if e[0] == 324} == {1, 9, 27}


def test_montar_e_conferir(tmp_path):
    assert g.montar(tmp_path / "override") == len(ARQ)
    com_nome = [m for m in g.textos() if f"{m}.spl" in ARQ]
    assert com_nome and g.conferir(tmp_path, False) == [f"{n}: sem nome ou sem texto" for n in ARQ if n[:-4] in com_nome and n.endswith(".spl")]
    for m in com_nome:  # o que o instalador faz
        f = tmp_path / f"override/{m}.spl"
        b = bytearray(f.read_bytes())
        struct.pack_into("<i", b, 0x08, 7)
        struct.pack_into("<i", b, 0x50, 8)
        f.write_bytes(b)
    assert g.conferir(tmp_path, False) == []
    (tmp_path / "override/UVQ121.spl").write_bytes(b"x")
    (tmp_path / "override/UVQ131.spl").unlink()
    assert g.conferir(tmp_path, False) == ["UVQ121.spl: difere do gerador", "UVQ131.spl: falta"]


def test_espelho_cobre_todo_grau_de_todo_talento_nas_seis_vagas():
    t = g.espelho()
    assert t.count("IF\n") == 2 + 6 * (2 + sum(z[1] + 1 for z in g.TALENTOS.values())) and 'SetGlobal("UVQE669","GLOBAL",5)' in t and "PartySlot6" in t


def test_dados_da_tela_sao_lua_de_verdade():
    import shutil
    import subprocess
    lua = shutil.which("luajit") or shutil.which("lua")
    if not lua:
        pytest.skip("sem Lua")
    x = subprocess.run([lua, "-"], input=g.dados_lua() + "print(#uvTal, uvTal[1].nome, #uvTalExtra[2]) for _, t in ipairs(uvTal) do if t.n == 13 then print(t.req.atributo.DEX, t.texto) end end", capture_output=True, text=True)
    assert x.stdout.splitlines() == [f"{len(g.TALENTOS)}\tAcuidade com Arma\t16", "13\t+1 na classe de armadura contra projéteis."], x.stderr


def test_tac0_igual_ao_da_tabela_do_jogo():
    """THAC0.2DA lida em 25/12, niveis 1, 4, 7, 10, 13, 16, 19, 22, 25, 28"""
    niveis = range(1, 29, 3)
    assert [g.tac0(1, n) for n in niveis] == [20, 19, 18, 17, 16, 15, 14, 13, 13, 13]
    assert [g.tac0(2, n) for n in niveis] == [20, 17, 14, 11, 8, 5, 2, 0, 0, 0]
    assert [g.tac0(3, n) for n in niveis] == [20, 18, 16, 14, 12, 10, 8, 6, 6, 6]
    assert [g.tac0(4, n) for n in niveis] == [20, 19, 17, 16, 14, 13, 11, 10, 10, 10]


def test_botao_dos_modos_usa_o_desenho_que_existe():
    """os botoes de fabrica tem B no fim: SPCL907.bam e SPCL906.bam nao existem, e o botao saia vazio na barra (univo-core, 29/12)"""
    assert {n: x[1] for n, x in g.MODOS.items()} == {19: "SPCL907B", 47: "SPCL906B"}
