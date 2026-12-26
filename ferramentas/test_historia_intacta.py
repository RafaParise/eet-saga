#!/usr/bin/env python3
"""historia_intacta.py: acréscimo passa, o que some ou muda aparece, e a culpa cai no mod certo."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import historia_intacta as H  # noqa: E402

FALAS = ["oi", "adeus", "tchau", "novo", "outro"]


def fz_dlg(estados):
    """estados = [(texto, condição, [(texto ou None, condição, ação, diálogo, estado ou -1)])]"""
    st, tr, tab = b"", b"", {"e": [], "c": [], "a": []}

    def ind(k, s):
        if not s:
            return H.NENHUM
        tab[k].append(s.encode())
        return len(tab[k]) - 1
    n = 0
    for tx, co, rs in estados:
        st += struct.pack("<4I", tx, n, len(rs), ind("e", co))
        n += len(rs)
        for t, c, a, g, p in rs:
            fl = (t is not None) | 2 * bool(c) | 4 * bool(a) | 8 * (p < 0)
            tr += struct.pack("<5I8sI", fl, t or 0, 0, ind("c", c), ind("a", a), g.encode(), max(p, 0))
    o = 0x34
    cab, corpo = [len(estados), o, n, o + len(st)], st + tr
    texto, tabelas = b"", b""
    fim = o + len(corpo) + 8 * sum(map(len, tab.values()))
    for k in "eca":
        cab += [o + len(corpo) + len(tabelas), len(tab[k])]
        for s in tab[k]:
            tabelas += struct.pack("<II", fim + len(texto), len(s))
            texto += s
    return b"DLG V1.0" + struct.pack("<11I", *cab, 0) + corpo + tabelas + texto


BASE = [(0, "", [(1, 'Global("a","GLOBAL",1)', 'SetGlobal("a","GLOBAL",2)', "X", 1), (2, "", "", "", -1)]), (1, "", [(None, "", "", "", -1)])]


def ver(antes, depois, nome="X.DLG", original=None, destinos=None):
    return H.Comparar(lambda n: "" if n == H.NENHUM else FALAS[n], destinos)(nome, original or antes, antes, depois)


def pesos(r):
    return [(x[0], x[1]) for x in r]


def test_resposta_e_estado_novos_passam():
    novo = [(0, "", [(3, "", "", "MOD", 0), *BASE[0][2]]), BASE[1], (4, "", [(None, "", "", "", -1)])]
    assert ver(fz_dlg(BASE), fz_dlg(novo)) == []


def test_fala_trocada_e_resposta_que_sumiu():
    novo = [(3, "", BASE[0][2][:1]), BASE[1]]
    assert pesos(ver(fz_dlg(BASE), fz_dlg(novo))) == [("GRAVE", "fala trocada"), ("GRAVE", "resposta sumiu")]


def test_condicao_a_mais_e_leve_e_trocada_e_grave():
    def com(c):
        return fz_dlg([(0, "", [(1, c, *BASE[0][2][0][2:]), BASE[0][2][1]]), BASE[1]])
    assert pesos(ver(fz_dlg(BASE), com('Global("a","GLOBAL",1) !Dead("z")'))) == [("LEVE", "condição a mais na resposta")]
    assert pesos(ver(fz_dlg(BASE), com("False()"))) == [("GRAVE", "condição da resposta trocada")]
    assert ver(fz_dlg(BASE), com(' global("A" , "global",1)\n')) == []


def test_acao_original_que_sai_e_grave():
    novo = [(0, "", [(1, BASE[0][2][0][1], 'SetGlobal("a","GLOBAL",3)', "X", 1), BASE[0][2][1]]), BASE[1]]
    assert pesos(ver(fz_dlg(BASE), fz_dlg(novo))) == [("GRAVE", "ação da resposta trocada")]


def test_desvio_que_volta_e_leve_e_o_que_nao_volta_e_grave():
    novo = fz_dlg([(0, "", [(*BASE[0][2][0][:3], "MOD", 0), BASE[0][2][1]]), BASE[1]])
    volta = {"MOD": [(3, "", [(H.NENHUM, H.NENHUM, "", "", "MOD", 1)]), (4, "", [(H.NENHUM, H.NENHUM, "", "", "X", 1)])]}
    assert pesos(ver(fz_dlg(BASE), novo, destinos=volta.get)) == [("LEVE", "desvio que volta ao mesmo lugar")]
    assert pesos(ver(fz_dlg(BASE), novo, destinos=lambda n: None)) == [("GRAVE", "destino trocado")]


def test_o_que_outro_mod_pos_nao_e_original():
    antes = [(0, "", [(3, "", "", "MOD", 0), *BASE[0][2]]), BASE[1]]
    assert ver(fz_dlg(antes), fz_dlg(BASE), original=fz_dlg(BASE)) == []


def fz_bcs(*blocos):
    t = "SC\n"
    for cs, acoes in blocos:
        t += "CR\nCO\n" + "".join(f"TR\n{c}\nTR\n" for c in cs) + "CO\nRS\nRE\n100" + "".join(f"AC\n{a}\nAC\n" for a in acoes) + "RE\nRS\nCR\n"
    return (t + "SC\n").encode()


def test_blocos():
    b = (["16399 1 0"], ['30OB\n0OB\n 1 0 0 0 0"GLOBALx" ""']), (["1"], ["7"])
    assert ver(fz_bcs(*b), fz_bcs((["9"], ["9"]), *b), "X.BCS") == []
    assert pesos(ver(fz_bcs(*b), fz_bcs(b[0]), "X.BCS")) == [("GRAVE", "bloco original sumiu")]
    assert pesos(ver(fz_bcs(*b), fz_bcs(b[0], (["1", "2"], ["7"])), "X.BCS")) == [("LEVE", "condição a mais no bloco")]
    assert pesos(ver(fz_bcs(*b), fz_bcs(b[0], (["1"], ["8"])), "X.BCS")) == [("GRAVE", "ação do bloco trocada")]
    assert pesos(ver(fz_bcs(*b), fz_bcs(b[0], (["1"], ["7", "8"])), "X.BCS")) == [("LEVE", "ação a mais no bloco")]


def test_tabela_aceita_linha_e_coluna_novas():
    a = b"2DA V1.0\n0\n A B\nX 1 2\n"
    assert ver(a, b"2DA V1.0\n0\n A B C\nX 1 2 3\nY 1 2 3\n", "T.2DA") == []
    assert [x[1] for x in ver(a, b"2DA V1.0\n0\n A B\nX 1 9\n", "T.2DA")] == ["linha original da tabela mudou ou saiu"]


def fz_cre(roteiro=b"", dv=b"", dialogo=b"FULANO"):
    d = bytearray(0x2D4)
    d[0x248:0x250], d[0x280:0x2A0], d[0x2CC:0x2D4] = roteiro.ljust(8, b"\0"), dv.ljust(32, b"\0"), dialogo.ljust(8, b"\0")
    return bytes(d)


def test_ficha_campo_vazio_cheio_e_leve_trocado_e_grave():
    assert [x[0] for x in ver(fz_cre(dv=b"none"), fz_cre(roteiro=b"NOVO", dv=b"eu"), "F.CRE")] == ["LEVE", "LEVE"]
    assert pesos(ver(fz_cre(), fz_cre(dialogo=b"OUTRO"), "F.CRE")) == [("GRAVE", "ficha: diálogo")]


def test_nome_com_outro_numero_e_o_mesmo_texto_nao_conta():
    def com(n):
        d = bytearray(fz_cre())
        d[8:16] = struct.pack("<II", n, n)
        return bytes(d)
    ver_ = H.Comparar({0: "Itona", 1: "Itona", 2: "Itona the thief"}.get)
    assert ver_("F.CRE", com(0), com(0), com(1)) == []
    assert pesos(ver_("F.CRE", com(0), com(0), com(2))) == [("GRAVE", "ficha: nome")]


def test_gravacoes_nos_dois_formatos():
    assert dict(H.gravacoes(fz_dlg(BASE), "DLG")) == {("a", 'setglobal("a","global",2)'): 1}
    acao = '30OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\nOB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\nOB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n2 0 0 0 0"GLOBALA" ""'
    assert dict(H.gravacoes(fz_bcs((["1"], [acao])), "BCS")) == {("a", 'setglobal("a","global",2)'): 1}


def test_arquivo_que_nao_se_le_e_grave():
    assert pesos(ver(fz_dlg(BASE), b"DLG V1.0")) == [("GRAVE", "arquivo que não se lê")]


def test_culpa_do_mod_certo(tmp_path, monkeypatch):
    for j in ("a", "d"):
        (tmp_path / j / "override").mkdir(parents=True)
    a, d = tmp_path / "a", tmp_path / "d"
    (a / "WeiDU.log").write_text("~VELHO/VELHO.TP2~ #0 #0 // v\n")
    (d / "WeiDU.log").write_text("~VELHO/VELHO.TP2~ #0 #0 // v\n~UM/UM.TP2~ #0 #0 // u\n~DOIS/SETUP-DOIS.TP2~ #0 #3 // d\n~TRES/TRES.TP2~ #0 #0 // t\n")
    for m, tp, n in (("um", "um.tp2", 0), ("dois", "setup-dois.tp2", 3)):
        g = d / m / "backup" / str(n)
        g.mkdir(parents=True)
        (d / m / tp).write_text(f"BACKUP ~{m}/backup~\n")
        (g / f"UNINSTALL.{n}").write_text("override/X.dlg\noverride/novo.dlg\n")
    (d / "dois/backup/3/X.dlg").write_text("guarda")
    (d / "dois/backup/3/MAPPINGS.3").write_text('override/X.dlgTB#"SPACE"dois/backup/3/X.dlg\n')
    comps, sem = H.componentes(a, d)
    assert [(H.curto(t), n) for t, n, _ in comps] == [("um", 0), ("dois", 3)] and [H.curto(t) for t, _ in sem] == ["tres"]
    assert comps[0][2]["X.DLG"] is None and comps[1][2]["X.DLG"].read_text() == "guarda"


def test_sem_motivo():
    a = {"scs #1": [["GRAVE", "roteiro", "X"], ["GRAVE", "fala trocada", "Y"], ["LEVE", "outra", "Z"]], "nosso #2": [["GRAVE", "fala trocada", "Y"]]}
    m = {"scs": {"tipos": ["roteiro"], "motivo": "luta"}, "nosso #2": {"motivo": "pedido"}}
    assert H.sem_motivo(a, m) == {"scs #1": {"fala trocada": 1}}
    assert H.sem_motivo(a, {**m, "scs #1": {"motivo": "lida"}}) == {}
    assert H.sem_motivo({"nosso #2": a["nosso #2"]}, {"nosso #2": {"motivo": ""}}) == {"nosso #2": {"fala trocada": 1}}
