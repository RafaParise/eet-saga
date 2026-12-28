"""avisos_passagens.tph (P285): as passagens sem volta que levavam a equipe calada avisam antes, uma vez, no lugar de onde ainda se fica; nada do roteiro ou da conversa original muda"""
import re
import struct
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-final-n"  # so leitura
if not (JOGO / "chitin.key").exists():
    JOGO = Path.home() / "Jogos/EET-iwd/eet"
TPH = Path(__file__).with_name("avisos_passagens.tph")
CONDICAO = {"bg5506": "", "bg2608": 'Global("Chapter","GLOBAL",6)', "ar0603": "", "ar2300": 'PartyHasItem("miscbi")',
            "id1000": 'Global("Supply_Quest","GLOBAL",2)', "bd4600": ""}
FALAS = {"sarmel01": (54, 'SetGlobal("MelissanYagaKillJob","GLOBAL",1)'), "11oswald": (51, 'SetGlobal("53Talked_to_Oswald","GLOBAL",1)')}
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")


def instala(vezes=1):
    return rc.consertar(JOGO, TPH, list(CONDICAO), vezes=vezes, dialogos=list(FALAS))


@pytest.fixture(scope="module")
def saiu():
    return instala()


def blocos(texto):
    return [re.sub(r"\s+", " ", re.sub(r"//.*", "", b)).strip() for b in re.split(r"(?m)^END\s*$", texto) if b.strip()]


@pytest.fixture(scope="module")
def antes(tmp_path_factory):
    vazio = tmp_path_factory.mktemp("v") / "nada.tph"
    vazio.write_text("PRINT ~nada~\n")
    return rc.consertar(JOGO, vazio, list(CONDICAO), dialogos=list(FALAS))


@pytest.mark.parametrize("area", CONDICAO)
def test_avisa_uma_vez_e_nao_mexe_no_resto(area, saiu, antes):
    novo, velho = blocos(saiu[area][1]), blocos(antes[area][1])
    assert novo[1:] == velho  # so um bloco a mais, em cima
    b = novo[0]
    marca = re.search(r'Global\("(UVPASS\d)","GLOBAL",0\)', b)[1]
    assert f'SetGlobal("{marca}","GLOBAL",1)' in b and "Continue()" in b
    assert "DisplayStringHead(Player1," in b and re.search(r"AddJournalEntry\(\d+,INFO\)", b)
    assert CONDICAO[area].lower() in b.lower()


def test_marcas_diferentes(saiu):
    m = [re.search(r"UVPASS\d", saiu[a][1])[0] for a in CONDICAO]
    assert len(set(m)) == len(m)


@pytest.mark.parametrize("fala", FALAS)
def test_a_conversa_so_ganha_a_nota(fala, saiu, antes):
    def le(b):
        n, o, nt, ot = struct.unpack_from("<4I", b, 8)
        oa, na = struct.unpack_from("<2I", b, 0x28)
        falas = [struct.unpack_from("<4I", b, o + 16 * i) for i in range(n)]
        acoes = [b[p:p + t].decode("latin1") for p, t in (struct.unpack_from("<2I", b, oa + 8 * i) for i in range(na))]
        trans = [struct.unpack_from("<4I", b, ot + 32 * i) + struct.unpack_from("<4s8sI", b, ot + 32 * i + 16) for i in range(nt)]
        return falas, acoes, trans
    (f1, a1, t1), (f0, a0, t0) = le(saiu[fala][0]), le(antes[fala][0])
    assert f1 == f0 and len(t1) == len(t0)
    alvo = f0[FALAS[fala][0]][1]
    novas = [a for a in a1 if a not in a0]
    assert len(novas) == 1 and "AddJournalEntry(" in novas[0] and FALAS[fala][1] in novas[0]
    assert [i for i, (x, y) in enumerate(zip(t1, t0)) if x[:3] != y[:3]] in ([], [alvo])


def test_instalar_de_novo_da_no_mesmo(saiu):
    dois = instala(2)
    for a in CONDICAO:
        assert dois[a][1].count("UVPASS") == saiu[a][1].count("UVPASS")
    assert all(dois[f][0] == saiu[f][0] for f in FALAS)
