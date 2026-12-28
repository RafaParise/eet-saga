#!/usr/bin/env python3
"""falas_originais_iguais.py: acréscimo passa; fala trocada, texto mudado, resposta que sumiu e gatilho sem motivo reprovam; leitura vazia é 2, nunca 0.

Tudo montado na memória (conversa, área, ficha, dialog.tlk e um chitin.key sem nenhum .bif) e gravado em pastas temporárias.
Rodado aqui em 28/12/2026 com o historia_intacta.py e o chave_jogo.py do pacote de 28/12: passa.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import falas_originais_iguais as F  # noqa: E402
from test_historia_intacta import fz_dlg  # noqa: E402

FALAS = ["Você voltou.", "Sim.", "Adeus.", "Ainda não.", "O vento leva vocês."]
# estado 0: duas respostas originais; estado 1: fim. Mesmo formato do test_historia_intacta: (texto, condição, [(texto, condição, ação, diálogo, estado)])
BASE = [(0, "", [(1, 'Global("a","GLOBAL",1)', 'SetGlobal("a","GLOBAL",2)', "DHJOLLDE", 1), (2, "", "", "", -1)]), (3, "", [(None, "", "", "", -1)])]


def fz_tlk(textos):
    """dialog.tlk V1 com estes textos"""
    corpo, entradas = b"", b""
    for t in textos:
        b = t.encode("utf-8")
        entradas += struct.pack("<H8sIIII", 1, b"", 0, 0, len(corpo), len(b))
        corpo += b
    return b"TLK V1  " + struct.pack("<HII", 0, len(textos), 18 + len(entradas)) + entradas + corpo


def fz_are(atores):
    """área só com atores: [(nome, conversa no ator, ficha)]"""
    d = bytearray(0x11C)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0x54, len(d))
    struct.pack_into("<H", d, 0x58, len(atores))
    for nome, conversa, ficha in atores:
        a = bytearray(272)
        a[:len(nome)] = nome.encode()
        a[0x48:0x48 + len(conversa)] = conversa.encode()
        a[0x80:0x80 + len(ficha)] = ficha.encode()
        d += a
    return bytes(d)


def fz_cre(conversa):
    c = bytearray(0x2D4)
    c[:8] = b"CRE V1.0"
    c[0x2CC:0x2CC + len(conversa)] = conversa.encode()
    return bytes(c)


def pasta(raiz, nome, arquivos, falas=FALAS):
    p = raiz / nome
    (p / "override").mkdir(parents=True)
    (p / "lang/pt_BR").mkdir(parents=True)
    (p / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 0, 0, 24, 24))
    (p / "lang/pt_BR/dialog.tlk").write_bytes(fz_tlk(falas))
    for n, b in arquivos.items():
        (p / "override" / n).write_bytes(b)
    return p


AREAS = {"ID1006.ARE": fz_are([("Taverneiro", "", "TAVERN")]), "TAVERN.CRE": fz_cre("DTAVERN"), "ID2109.ARE": fz_are([("Hjollder", "DHJOLLDE", "")])}
ORIGINAL = {"DHJOLLDE.DLG": fz_dlg(BASE), "DSEER.DLG": fz_dlg(BASE), "DTAVERN.DLG": fz_dlg(BASE), **AREAS}


def rodar(tmp_path, jogo, base=None, falas_jogo=FALAS, excecoes=None):
    """cada chamada numa pasta nova"""
    ditos, raiz = [], tmp_path / str(len(list(tmp_path.glob("*"))) if tmp_path.exists() else 0)
    r = F.provar(pasta(raiz, "jogo", jogo, falas_jogo), pasta(raiz, "base", ORIGINAL if base is None else base), excecoes=excecoes or {}, diz=ditos.append)
    return r, "\n".join(ditos)


def troca(estados=BASE, **muda):
    """ORIGINAL com DSEER.DLG trocado por estes estados"""
    return {**ORIGINAL, "DSEER.DLG": fz_dlg(estados), **muda}


def test_igual_passa_e_le_as_conversas_das_areas(tmp_path):
    r, dito = rodar(tmp_path, ORIGINAL)
    assert r == 0, dito
    assert "DTAVERN.DLG (ID1006.are, ator 'Taverneiro')" in dito and "CERTO: 6 estados e 9 respostas" in dito


def test_acrescimo_passa(tmp_path):
    novo = [(0, "", [*BASE[0][2], (4, "", "", "UVHJOLL", 0)]), BASE[1], (4, "", [(None, "", "", "", -1)])]
    r, dito = rodar(tmp_path, troca(novo), falas_jogo=FALAS)
    assert r == 0, dito


def test_caso_falso_fala_trocada_reprova(tmp_path):
    """o caso que TEM de reprovar: o estado 0 do dseer aponta para outro texto"""
    r, dito = rodar(tmp_path, troca([(4, "", BASE[0][2]), BASE[1]]))
    assert r == 1 and "REPROVADO DSEER.DLG estado 0: aponta para outro texto (#0" in dito, dito


def test_texto_mudado_no_tlk_reprova(tmp_path):
    r, dito = rodar(tmp_path, ORIGINAL, falas_jogo=["Você voltou!", *FALAS[1:]])
    assert r == 1 and "estado 0: o texto #0 mudou no dialog.tlk" in dito, dito


def test_resposta_com_outro_texto_e_resposta_que_sumiu_reprovam(tmp_path):
    outro = [(0, "", [(4, *BASE[0][2][0][1:]), BASE[0][2][1]]), BASE[1]]
    r, dito = rodar(tmp_path, troca(outro))
    assert r == 1 and "estado 0, resposta 0 'Sim.': aponta para outro texto (#1 -> #4" in dito, dito
    r, dito = rodar(tmp_path, troca([(0, "", BASE[0][2][:1]), BASE[1]]))
    assert r == 1 and "estado 0, resposta 1 'Adeus.': a resposta original sumiu" in dito, dito
    r, dito = rodar(tmp_path, troca([BASE[0]]))
    assert r == 1 and "estado original sumiu" in dito, dito


def test_so_gatilho_precisa_de_motivo(tmp_path):
    gat = [(0, "", [(1, 'Global("a","GLOBAL",1) !Global("IWDEET_IWD1_COMPLETE","GLOBAL",1)', *BASE[0][2][0][2:]), BASE[0][2][1]]), BASE[1]]
    r, dito = rodar(tmp_path, troca(gat))
    assert r == 1 and "só o gatilho da resposta mudou" in dito and "sem motivo em EXCECOES" in dito, dito
    r, dito = rodar(tmp_path, troca(gat), excecoes={("DSEER.DLG", 0, "*"): "o teste"})
    assert r == 0 and "EXCEÇÃO DSEER.DLG estado 0, resposta 0 'Sim.': só o gatilho da resposta mudou" in dito and "Motivo: o teste" in dito, dito
    r, dito = rodar(tmp_path, troca([(0, "False()", BASE[0][2]), BASE[1]]))
    assert r == 1 and "só o gatilho do estado mudou" in dito, dito


def test_acao_trocada_tambem_precisa_de_motivo(tmp_path):
    acao = [(0, "", [(1, BASE[0][2][0][1], 'SetGlobal("a","GLOBAL",9)', "DHJOLLDE", 1), BASE[0][2][1]]), BASE[1]]
    r, dito = rodar(tmp_path, troca(acao))
    assert r == 1 and "a ação ou o destino da resposta mudou" in dito, dito


def test_leitura_vazia_e_2_nunca_0(tmp_path):
    vazio = {**ORIGINAL, "DSEER.DLG": fz_dlg([])}
    r, dito = rodar(tmp_path, vazio, base=vazio)
    assert r == 2 and "DSEER.DLG (pedida): não existe na BASE ou não tem estado nenhum" in dito, dito
    sem = {k: v for k, v in ORIGINAL.items() if k != "ID2109.ARE"}
    r, dito = rodar(tmp_path, sem, base=sem)
    assert r == 2 and "ID2109.ARE não existe" in dito, dito
    r, dito = rodar(tmp_path, {}, base={})
    assert r == 2 and "CERTO" not in dito, dito


def test_sem_dialog_tlk_e_2(tmp_path):
    j, b = pasta(tmp_path, "jogo", ORIGINAL), pasta(tmp_path, "base", ORIGINAL)
    (b / "lang/pt_BR/dialog.tlk").unlink()
    assert F.provar(j, b, diz=lambda x: None) == 2


def test_excecao_do_pacote_esta_escrita():
    assert all(m.strip() and len(k) == 3 for k, m in F.EXCECOES.items())
