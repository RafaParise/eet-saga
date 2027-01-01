"""Familiares lancados juntos: o julgamento e o remendo, sem abrir o jogo."""
import re
from pathlib import Path

import pytest

pytest.importorskip("provar_trono")
import provar_familiares_juntos as p  # noqa: E402

GENTE = ["heroi", "a", "b", "c", "d", "e"]


def x(vagas, bichos, heroi=0, ocupadas=None):
    return {"equipe": list(zip(GENTE, vagas)), "bichos": {f"uvfam{n}": 1 for n in bichos}, "heroi": heroi, "ocupadas": sorted(bichos if ocupadas is None else ocupadas), "presos": []}


ANTES = x([0] * 6, [])


def test_um_para_cada_um():
    assert p.comparar(ANTES, x([0, 3, 1, 2, 5, 4], range(1, 6))) == []


def test_a_corrida_reprova():
    assert p.comparar(ANTES, x([0, 1, 1, 2, 3, 4], range(1, 5)))
    dobrado = x([0, 1, 2, 3, 4, 5], range(1, 6))
    dobrado["bichos"]["uvfam1"] = 2
    assert p.comparar(ANTES, dobrado)


def test_o_protagonista_tem_o_dele():
    certo = x([0, 1, 2, 3, 4, 5], range(1, 6), heroi=1)
    assert p.comparar(ANTES, certo, todos=True) == [] and p.comparar(ANTES, certo | {"heroi": 0}, todos=True)


def test_sem_prova_nao_aprova():
    assert p.comparar(ANTES, ANTES)[0].startswith("SEM PROVA") and p.comparar(x([0, 1, 0, 0, 0, 0], [1]), ANTES)[0].startswith("SEM PROVA")


def test_so_o_do_protagonista_nasceu_e_defeito():
    """visto em 4 de 4 em 31/12: os outros cinco perdem o feitico; nao e falta de prova"""
    ruim = p.comparar(ANTES, x([0] * 6, [], heroi=1), todos=True)
    assert len(ruim) == 6 and not any(z.startswith("SEM PROVA") for z in ruim)


def test_todos_lancam_na_mesma_fase():
    um = [a for _, a in p.fases(True) if "SPWI123" in a]
    assert len(um) == 1 and all(f"Player{n}" in um[0] for n in range(1, 7)) and "Player1" not in [a for _, a in p.fases() if "SPWI123" in a][0]


def test_vaga_presa_reprova():
    """a reserva antecipada nao pode sobrar: dono morto com o feitico no ar, ou que lancou duas vezes"""
    vivos = [2, 6]
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 0, 0, 2], [1, 2]), vivos) == []
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 3, 0, 2], [1, 2, 3]), vivos) == []  # nasceu antes de o dono morrer
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 0, 0, 2], [1, 2], ocupadas=[1, 2, 3]), vivos)
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 0, 0, 2], [1, 2, 3]), vivos)  # familiar sem dono
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 0, 0, 0], [1]), vivos)  # vivo sem familiar
    assert p.comparar_vagas(ANTES, ANTES, vivos)[0].startswith("SEM PROVA")
    assert p.comparar_vagas(ANTES, x([0, 1, 0, 0, 0, 2], [1, 2]) | {"presos": [3]}, vivos)  # esse dono nunca mais chamaria familiar
    assert p.comparar(ANTES, x([0, 3, 1, 2, 5, 4], range(1, 6)) | {"presos": [1]})


def test_morrem_e_lancam_na_mesma_fase():
    um = [a for _, a in p.fases(morre=True) if "SPWI123" in a]
    assert len(um) == 1 and um[0].count("Kill(Myself)") == 3 and um[0].index("SPWI123") < um[0].index("Kill")
    assert [a for _, a in p.fases(duas=True) if "SPWI123" in a][0].count("Player2,Really") == 2
    assert "Kill" not in str(p.fases()) and str(p.fases()).count("Player2,Really") == 1


def test_o_remendo_reserva_antes_de_escolher():
    z = Path(p.__file__).with_name("consertos_familiar_vaga.tph").read_text()
    assert re.search(r'~SetGlobal\("UVFOC\\1","GLOBAL",1\) SetGlobal\("UVVAGA","LOCALS",\\1\)~', z)


def test_o_remendo_compila_e_repetir_nao_muda(tmp_path):
    """no roteiro de verdade da copia: 8 reservas a mais, cada uma antes da sua escolha, e a segunda vez da o mesmo arquivo"""
    copia = next((c for c in sorted((Path.home() / "Jogos").glob("_prova-*"), reverse=True) if (c / "override").is_dir() and any(f.name.lower() == "k#famsum.bcs" for f in (c / "override").iterdir())), None)
    if copia is None:
        pytest.skip("sem copia da EET nesta maquina")
    um = p.t.cp.consertados(copia, ("k#famsum.bcs",), "consertos_familiar_vaga.tph")["k#famsum.bcs"]
    mini = tmp_path / "_prova-mini"
    (mini / "override").mkdir(parents=True)
    for x in ("chitin.key", "data", "lang"):
        (mini / x).symlink_to(copia / x)
    for f in (copia / "override").iterdir():
        if f.suffix.lower() == ".ids":
            (mini / "override" / f.name.lower()).symlink_to(f)
    (mini / "override/k#famsum.bcs").write_bytes(um)
    assert p.t.cp.consertados(mini, ("k#famsum.bcs",), "consertos_familiar_vaga.tph")["k#famsum.bcs"] == um
    velho = next(f for f in (copia / "override").iterdir() if f.name.lower() == "k#famsum.bcs").read_bytes()
    assert ordem(um) == [("UVFOC", n) if k == 0 else ("UVVAGA", n) for n in range(1, 9) for k in (0, 1)]
    assert ordem(um) != ordem(velho) or um == velho  # copia que ja tem o conserto
    assert b'"GLOBALK#FAMPRO"' in velho and b'"LOCALSUVHEROI"' in um
    blocos = [b.split(b"RS\n", 1) for b in um.split(b"CR\nCR\n")]
    assert not [c for c, *_ in blocos if b"K#FAMPRO" in c]  # ninguem mais decide pela global
    voltam = [a[0] for _, *a in blocos if a and re.search(rb'OB\n0 [-\d ]*"GLOBALUVFOC\d"', a[0])]
    assert len(voltam) == 8 and all(b'"LOCALSUVVAGA"' in a for a in voltam)  # cada vaga reservada e sem uso volta, e sai pela porta que apaga a marca do dono
    marcam, soltam = ([a[0] for _, *a in blocos if a and re.search(rb'OB\n%d [-\d ]*"GLOBALUVFDONO\d"' % k, a[0])] for k in (1, 0))
    assert len(marcam) == len(soltam) == 5 and um.count(b'AddFamiliar') == velho.count(b'AddFamiliar')
    # quem ja marcou o lugar do dono (UVFMEU) so some pela porta que o solta: "ja foi invocado" com a marca do dono atrasada prendia o lugar para sempre
    somem = [b for b in um.split(b"CR\nCR\n") if b"LOCALSUVFAM\"" in b.split(b"RS\n")[0] and b"LOCALSUVVAGA" in b.split(b"RS\n")[0] and b'"LOCALSUVFAMK"' not in b and b"8537" in b]
    assert len(somem) == 1 and b"LOCALSUVFMEU" in somem[0].split(b"RS\n")[0]


def ordem(b):
    """[(UVFOC ou UVVAGA, vaga)] do que os blocos da escolha escrevem, na ordem"""
    out = []
    for bloco in b.split(b"CR\nCR\n"):
        acao = bloco.split(b"RS\n", 1)[-1]
        if re.search(rb'OB\n[1-8] [-\d ]*"LOCALSUVVAGA"', acao):  # 9 e a saida, nao uma escolha
            out += [(m[2].decode(), int(m[3] or m[1])) for m in re.finditer(rb'OB\n(\d+) [-\d ]*"(?:GLOBAL|LOCALS)(UVFOC|UVVAGA)(\d?)"', acao)]
    return out
