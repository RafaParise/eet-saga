"""os nove poderes das racas (P374) sem arquivo do jogo: cada numero da ficha aprovada esta no feitico, e o roteiro da os usos do nivel certo"""
import json
import re
import struct
from pathlib import Path

import gerar_racas as r
import poderes_racas as p

FICHAS = json.loads((Path(__file__).resolve().parent.parent / "docs/fichas-racas.json").read_text(encoding="utf-8"))["racas"]
ESTADO = {n: 200 + i for i, n in enumerate(p.ESTADOS)}
ARQ = p.arquivos(ESTADO)


def efeitos(b, qual=0):
    """[(codigo, alvo, p1, p2, segundos, recurso, dados, salvaguarda, especial)] de uma habilidade"""
    h, _, e = struct.unpack_from("<IHI", b, 0x64)
    n, i = struct.unpack_from("<HH", b, h + 40 * qual + 0x1E)
    out = []
    for o in range(e + 48 * i, e + 48 * (i + n), 48):
        op, alvo, _, p1, p2, _, _, dur, _, _, res, a, f, salva, _, esp = struct.unpack_from("<HBBiiBBIBB8sIIIiI", b, o)
        out.append((op, alvo, p1, p2, dur, res.rstrip(b"\0").decode(), (a, f), salva, esp))
    return out


def test_todo_poder_aprovado_esta_no_gerador():
    tem = {n for n, f in FICHAS.items() if f["poderes"]}
    assert tem == set(p.BOTOES) | {"orc", "minotauro"} and all(x["hoje"] == "sim" for n in tem for x in FICHAS[n]["poderes"])
    for n, b in p.BOTOES.items():
        if b.nome:
            assert b.nome == FICHAS[n]["poderes"][0]["nome"] and b.texto.startswith(b.nome)


def test_usos_por_dia_sao_os_da_ficha():
    for n, b in p.BOTOES.items():
        regra = FICHAS[n]["poderes"][0]["regra"]
        quer = [3, 3, 3] if regra.startswith("3 vezes por dia") else [0, 1, 1] if "a partir do nível 3" in regra else [1, 2, 3]
        assert [len(p.ate(n, x)) for x in (1, 9, 17)] == quer, n


def test_numeros_de_cada_poder():
    assert (1, 2, 1, 0, 6, "", (0, 0), 0, 0) in efeitos(ARQ["UVRPGNO.spl"])
    assert (0, 2, -5, 0, 6, "", (0, 0), 0, 0) in efeitos(ARQ["UVRPKOB.spl"])
    assert {(op, 9, 1, 0, 6, "", (0, 0), 0, 0) for op in (278, 325)} <= set(efeitos(ARQ["UVRPHOBC.spl"])) and efeitos(ARQ["UVRPHOB.spl"])[1][:6] == (326, 2, 0, 0, 0, "UVRPHOBC")
    assert p.PROJETEIS["UVRPTRO"][0x244] == 3 and p.PROJETEIS["UVRPTRO"][0x246] == 1
    assert efeitos(ARQ["UVRPBUGD.spl"])[0] == (12, 2, 0, 0, 0, "", (2, 6), 0, 0)
    assert efeitos(ARQ["UVRPGOBD.spl"])[0] == (12, 2, 0, 0x100000, 0, "", (1, 6), 0, 0)
    b = ARQ["UVRPLAG.spl"]
    vida = {struct.unpack_from("<H", b, 0x72 + 40 * k + 0x10)[0]: [e[2] for e in efeitos(b, k) if e[0] == 18] for k in range(5)}
    assert vida == {1: [2], 4: [3], 8: [4], 12: [5], 16: [6]}


def test_o_poder_sai_de_quem_bateu_so_quando_o_golpe_vale():
    for eu in ("UVRPBUG", "UVRPGOB"):
        assert [(e[0], e[5]) for e in efeitos(ARQ[f"{eu}.spl"])] == [(321, eu), (248, eu), (249, eu)]
        assert efeitos(ARQ[f"{eu}D.spl"])[-1][:2] == (321, 9)
    porta = efeitos(ARQ["UVRPGOBP.spl"])
    assert porta[-1][0] == 326 and porta[-1][5] == "UVRPGOBD" and {e[0] for e in porta[:-1]} == {318} and {e[5] for e in porta[:-1]} == {"UVRPGOBP"}


def test_tamanhos():
    pequenas, enormes = p.racas_por_tamanho()
    assert {5, 6, 112, 161} <= set(pequenas) and not {1, 2, 4, 143, 113} & set(pequenas)  # halfling, gnomo, kobold e goblin; nunca humano, elfo, anao, orc ou ogro
    assert {142, 146} <= set(enormes) and not {1, 113, 129, 171} & set(enormes)           # gigante e dragao; ogro, troll e outro minotauro ele empurra


def test_o_vigor_do_orc_se_gasta_e_volta_no_descanso():
    assert {(208, 1), (232, 0)} <= {(e[0], e[2]) for e in efeitos(ARQ["UVRPORC.spl"])}
    assert next(e for e in efeitos(ARQ["UVRPORC.spl"]) if e[0] == 232)[3:9] == (19, 0, "UVRPORF", (0, 0), 0, 2)
    assert [(e[0], e[5]) for e in efeitos(ARQ["UVRPORF.spl"])] == [(139, ""), (321, "UVRPORC")]
    t = p.roteiro(r.RACAS, "Player3")
    assert re.search(r"PartyRested\(\)\n  InParty\(Player3\)\n  Race\(Player3,ORC\)\n  !CheckSpellState\(Player3,UV_OGRO2\)", t) and t.count("IF\n") == 4


def test_o_empurrao_vem_da_arma_do_minotauro():
    i = r.do_natural("minotauro")["UVTCABS.itm"]
    assert struct.unpack_from("<HH", i, 0x72 + 0x1E) == (1, 1) and i[-28:-20].rstrip(b"\0") == b"UVRPMIN"
    e = efeitos(ARQ["UVRPMIN.spl"])
    assert e[-2][0] == 235 and e[-2][7] == 4 and e[-1][:2] == (206, 2) and e[-1][4] == 6


def test_nomes_cabem_no_motor():
    assert all(len(n.split(".")[0]) <= 8 for n in [*ARQ, *(b.arq + "B.bam" for b in p.BOTOES.values() if b.cabeca), *(x + ".pro" for x in p.PROJETEIS)])


def test_estado_do_ogro_mago_so_serve_a_quem_nunca_o_teria():
    """nenhuma raca usa o mesmo estado em dois degraus, e o ogro mago nao tem poder novo"""
    for raca in [*p.BOTOES, "orc"]:
        usa = [p.ESTADO["vigor"]] if raca == "orc" else [p.ESTADO[n] for n in p.BOTOES[raca].niveis]
        assert len(usa) == len(set(usa)) and raca != "ogro mago"
    assert "UV_RACA" not in p.roteiro(r.RACAS, "Player1") and set(p.ESTADOS) <= {f"UV_OGRO{n}" for n in range(2, 6)}


def test_a_morte_instantanea_ainda_mata_o_orc_com_vigor():
    assert efeitos(ARQ["UVRPORM.spl"])[0][:6] == (318, 2, 143, 114, 1, "UVRPORM") and efeitos(ARQ["UVRPORM.spl"])[1][:4] == (55, 2, 0, 2)
    t = p.tpa("x", ESTADO, ["SPIN952.SPL", "AX1H15.ITM"])
    assert f"match_opcode = 13 opcode = 326 parameter1 = {ESTADO['UV_OGRO2']} parameter2 = 110" in t and "savingthrow" not in t  # a salvaguarda e a do efeito original
    assert "IN ~ax1h15.itm~ ~spin952.spl~ BEGIN" in t
    mata, fere = p.feitico([p.ef(13, 0, 4, 0)]), p.feitico([p.ef(12, 5, 0, 0)])
    assert p.com_morte_direta(mata) and not p.com_morte_direta(fere) and not p.com_morte_direta(b"SPL V1  ") and not p.com_morte_direta(mata[:0x72])
