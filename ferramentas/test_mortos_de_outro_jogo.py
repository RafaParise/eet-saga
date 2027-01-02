"""mortos_de_outro_jogo.tph com o WeiDU de verdade, e os dois conferentes: mortos_de_outro_jogo.py e fala_que_nao_abre.py"""
import difflib
import re
import subprocess

import fala_que_nao_abre as f
import mortos_de_outro_jogo as m
import pytest
from mini_weidu import COPIA, instalar

TPH, BCS = "mortos_de_outro_jogo.tph", ("k#telbgt", "id0000", "iw6201", "62pexit", "dorn_", "nalia")
precisa = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def le(pasta, n):
    subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--noautoupdate", "--no-exit-pause", "--out", ".", f"override/{n}.bcs"], cwd=pasta, capture_output=True)
    baf = next(p for p in pasta.iterdir() if p.name.lower() == f"{n}.baf")
    t = [x.split("//")[0].strip() for x in baf.read_text(errors="replace").splitlines()]
    baf.unlink()
    return t


@precisa
def test_so_entra_o_que_falta_e_repetir_da_no_mesmo(tmp_path):
    l = instalar(tmp_path / "a", TPH, [(n, "bcs") for n in BCS], tipos=("ids",))
    novo = {n: (tmp_path / f"a/override/{n}.bcs").read_bytes() for n in BCS}
    depois = {n: le(tmp_path / "a", n) for n in BCS}
    instalar(tmp_path / "b", TPH, tipos=("ids",), prontos={f"{n}.bcs": b for n, b in novo.items()})
    assert novo == {n: (tmp_path / f"b/override/{n}.bcs").read_bytes() for n in BCS}
    zera = lambda x: f'+ SetGlobal("SPRITE_IS_DEAD{x}","GLOBAL",0)'  # noqa: E731
    porta = ['- Global("SPRITE_IS_DEADSaablic_Tan","GLOBAL",1)', '+ GlobalGT("SPRITE_IS_DEADSaablic_Tan","GLOBAL",0)']
    quer = {"k#telbgt": [zera("NEB"), zera("GUARD3")], "id0000": [zera("Saablic_Tan"), zera("Gorg")], "iw6201": porta, "62pexit": porta,
            "dorn_": ['+ Global("KRYLLDEAD","GLOBAL",1)', '+ Global("DORNPLOT","GLOBAL",2)']}
    quer["nalia"] = ['+ Global("TalkedDaleson","GLOBAL",0)'] * sum(x == 'Global("NaliaAR1302","LOCALS",0)' for x in depois["nalia"])
    assert quer["nalia"]
    for n in BCS:
        velho = l.ler(n, "bcs")
        if velho == novo[n]:  # so vale se a copia ja veio com o conserto: as linhas novas tem de estar la (02/01/2027: sem isto o Dorn passou sem conserto nenhum)
            linhas = " ".join(depois[n])
            assert all(x[2:] in linhas for x in quer[n] if x[0] == "+") and (n != "dorn_" or " ".join(x[2:] for x in quer[n]) + ' GlobalLT("kryll_conv","GLOBAL",2)' in linhas), n
            continue
        (tmp_path / f"a/override/{n}.bcs").write_bytes(velho)
        assert sorted(x for x in difflib.ndiff(le(tmp_path / "a", n), depois[n]) if x[0] in "+-") == sorted(quer[n]), n


@precisa
def test_roteiro_que_mudou_para_a_instalacao(tmp_path):
    from lojas_itens import Leitor
    l = Leitor(COPIA)
    prontos = {f"{n}.bcs": l.ler(n, "bcs") for n in BCS}
    prontos["id0000.bcs"] = prontos["id0000.bcs"].replace(b"SPRITE_IS_DEADMalavon", b"SPRITE_IS_DEADMalavox")
    with pytest.raises(AssertionError):
        instalar(tmp_path / "c", TPH, tipos=("ids",), prontos=prontos)


def test_pergunta_pela_morte_no_roteiro_e_na_conversa():
    d = b'CO\nTR\n16465 0 0 0 0 "Neb" "" OB\n0 ""OB\nTR\nTR\n16399 1 0 0 0 "GLOBALSPRITE_IS_DEADSaablic_Tan" "" OB\n0 ""OB\nTR\nTR\n16399 1 0 0 0 "GLOBALOUTRA" "" OB\n0 ""OB\nTR\n'
    assert m.perguntas(d, "bcs", {0x4051}) == {"neb", "saablic_tan"}
    assert m.perguntas(b'x !Dead("Mummy") Global("SPRITE_IS_DEADGorg","GLOBAL",1) See("mummyx")', "dlg", set()) == {"mummy", "gorg"}


def test_o_rotulo_do_ator_so_vale_com_a_bandeira():
    """a 'MUMMY' de BD0130 e so rotulo; o 'saablic_tan' de ID6003 e o nome"""
    def ator(rotulo, bandeira, ficha):
        a = bytearray(0x110)
        a[:len(rotulo)], a[0x28], a[0x80:0x80 + len(ficha)] = rotulo, bandeira, ficha
        return bytes(a)
    b = bytearray(0x11C)
    b[0x54:0x58], b[0x58] = (0x11C).to_bytes(4, "little"), 2
    assert m.atores(bytes(b) + ator(b"MUMMY", 1, b"BDMUMM01") + ator(b"Saablic_Tan", 9, b"SAABLIC")) == {("bdmumm01", ""), ("saablic", "saablic_tan")}


def test_antes():
    assert m.antes("SoD", "BG2") and not m.antes("BG2", "SoD") and m.antes("IWD1", "BG1") and m.antes("IWD1", "IWD2") and not m.antes("IWD2", "IWD1")


def test_bloco_que_manda_falar_sem_fala_prende():
    """o caso do Dorn: o roteiro pede a Kryll morta, a fala pede tambem a marca"""
    bloco = [("dead kryll", ">", 0, True), ("v kryll_conv global", "<", 2, True)]
    fala = f.da_fala('Global("KRYLLDEAD","GLOBAL",1) Global("DORNPLOT","GLOBAL",2) GlobalLT("kryll_conv","GLOBAL",2)')
    assert set(f.prende(bloco, [fala])) & {"v krylldead global", "v dornplot global"}
    assert f.prende([*bloco, ("v krylldead global", "=", 1, True), ("v dornplot global", "=", 2, True)], [fala]) is None
    assert f.prende(bloco, [f.da_fala('Global("X","GLOBAL",1)')]) == "sem par"


def test_duas_falas_juntas_cobrem_e_o_ou_do_roteiro_vale():
    falas = [f.da_fala(f'Global("A","LOCALS",{k})') for k in (1, 3)]
    a = lambda c, n, v=True: ("v a locals", c, n, v)  # noqa: E731
    assert f.prende([], falas, [[a("=", 1), a("=", 3)]]) is None
    assert f.prende([a("<", 4)], falas) is not None


def test_fala_com_ou_nao_acusa():
    so, cita = f.da_fala('OR(2) Global("A","GLOBAL",1) Global("B","GLOBAL",1) Global("C","GLOBAL",2)')
    assert so == [("v c global", "=", 2, True)] and cita == {"v a global", "v b global", "v c global"}


def test_roteiro_compilado_vira_condicao():
    t = 'TR\n16399 2 0 0 0 "GLOBALDORNPLOT" "" OB\n0 ""OB\nTR\nTR\n16465 0 1 0 0 "KRYLL" "" OB\n0 ""OB\nTR\n'
    assert f.do_roteiro(t, {16399: "global", 16465: "dead"}) == ([("v dornplot global", "=", 2, True), ("dead kryll", ">", 0, False)], [])
    assert re.search("Dorn", f.__doc__)
