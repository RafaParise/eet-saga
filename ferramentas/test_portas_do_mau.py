import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portas_do_mau as m  # noqa: E402

BOM, MAU = m.PERFIS["bom18"], m.PERFIS["mau1"]
CONVERSA = '''a.dlg f0 IF True() DIZ Ola
a.dlg f0 r1 IF Alignment(Player1,MASK_GOOD) RESP sou bom FAZ SetGlobal("Q","GLOBAL",1) VAI a f1
a.dlg f0 r2 IF ReputationLT(LastTalkedToBy,5) RESP sou mau FAZ GiveItem("x",Player1) VAI FIM
a.dlg f1 IF  DIZ entao tome
a.dlg f1 r1 IF  RESP sim FAZ StartStore("l",Player1) VAI FIM DIARIO fiz
b.dlg f0 IF Global("Q","GLOBAL",1) DIZ voce ajudou
b.dlg f0 r1 IF  RESP sim FAZ AddexperienceParty(500) VAI FIM
c.dlg f0 IF  DIZ ninguem chega aqui
c.dlg f0 r1 IF  RESP oi FAZ JoinParty() VAI FIM
'''.splitlines()


def test_condicao_do_heroi():
    f = lambda c, p: m.pode(c, p, {})  # noqa: E731
    assert f("Alignment(Player1,MASK_GOOD)", BOM) and not f("Alignment(Player1,MASK_GOOD)", MAU)
    assert f("!Alignment(Player1,MASK_GOOD)", MAU) and f("Alignment(Player1,MASK_LAWFUL)", MAU)
    assert f("Alignment(LastTalkedToBy,LAWFUL_EVIL)", MAU) and f("!Alignment(LastTalkedToBy,LAWFUL_EVIL)", MAU)  # leal ou nao, nao se sabe
    assert f('Alignment("Sarevok",MASK_GOOD)', MAU)  # nao e o heroi
    assert f("ReputationGT(Player1,17)", BOM) and not f("ReputationGT(Player1,18)", BOM) and f("ReputationLT(Player1,2)", MAU)
    assert f('OR(2) Alignment(Player1,MASK_GOOD) Global("x","GLOBAL",1)', MAU)
    assert not f("OR(2) Alignment(Player1,MASK_GOOD) ReputationGT(Player1,9)", MAU)
    assert not f("OR(2) True() False() Alignment(Player1,MASK_GOOD)", MAU)


def test_porta_fechada_fecha_o_que_depende_dela(tmp_path):
    (tmp_path / "bcs.txt").write_text("")
    ps, al = m.portas(m.ler(CONVERSA), tmp_path)
    vai = {(p["conversa"], p["tipo"]) for p in ps if (p["de"], p["para"]) == ("bom18", "mau1")}
    assert vai == {("a", "marca"), ("a", "loja"), ("a", "diario"), ("b", "experiencia")}
    assert {p["tipo"] for p in ps if (p["de"], p["para"]) == ("mau1", "bom18")} == {"item"}
    assert not any(p["conversa"] == "c" for p in ps)


def test_marca_que_o_roteiro_tambem_da_nao_fecha(tmp_path):
    (tmp_path / "bcs.txt").write_text('z.bcs b1 IF True(0) THEN SetGlobal(1 0 0 0 0"GLOBALq" "")\n')
    ps, _ = m.portas(m.ler(CONVERSA), tmp_path)
    assert not any(p["conversa"] == "b" for p in ps)


def test_porta_sem_veredito_reprova_e_o_escrito_a_mao_fica(tmp_path):
    (tmp_path / "bcs.txt").write_text("")
    (tmp_path / "dlg.txt").write_text("\n".join(CONVERSA))
    mot, md = tmp_path / "m.json", tmp_path / "d.md"
    mot.write_text('{"a": ["so a fala muda", "x"]}')
    args = [str(tmp_path), "--motivos", str(mot), "--md", str(md)]
    assert m.main(args) == 1 and "FALTA LER" in md.read_text()  # b nao foi lida
    md.write_text(md.read_text() + "minha nota\n")
    mot.write_text('{"a": ["so a fala muda", "x"], "b": ["so a fala muda", "y"]}')
    assert m.main(args) == 0 and "FALTA LER" not in md.read_text() and md.read_text().endswith("minha nota\n")
