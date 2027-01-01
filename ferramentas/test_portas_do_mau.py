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


def test_marca_da_fala_unica_nao_e_porta(tmp_path):  # 01/01/2027: 8 conversas pediam veredito so por ela
    (tmp_path / "bcs.txt").write_text("")
    fala = """a.dlg f0 IF ReputationGT(LastTalkedToBy,8) Global("%s","GLOBAL",0) DIZ Ola
a.dlg f0 r1 IF  RESP oi FAZ SetGlobal("%s","GLOBAL",1) VAI FIM"""
    conta = lambda n: len(m.portas(m.ler((fala % (n, n)).splitlines()), tmp_path)[0])  # noqa: E731
    assert conta("UVF6D3E5968") == 0 and conta("UVF6D3E59") and conta("MISSAO")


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


def test_escolha_boa_contra_ma():
    g = m.ler('''a.dlg f0 IF True() DIZ me ajude
a.dlg f0 r1 IF  RESP ajudo FAZ ReputationInc(1) VAI a f1
a.dlg f0 r2 IF  RESP pague FAZ ReputationInc(-1) GivePartyGold(50) VAI FIM
a.dlg f0 r3 IF  RESP tchau FAZ  VAI a f0
a.dlg f1 IF  DIZ obrigado
a.dlg f1 r1 IF  RESP  FAZ AddexperienceParty(600) GiveItem("x",Player1) VAI FIM
b.dlg f0 IF True() DIZ so bem
b.dlg f0 r1 IF  RESP oi FAZ ReputationInc(1) VAI FIM
'''.splitlines())
    assert m.escolhas(g) == [{"conversa": "a", "fala": 0, "bem": (100, 0, ("x",)), "mal": (0, 50, ())}]
    assert m.ganho("AddXPObject(Player1,500) AddXPObject(Player2,500)")[0] == 500


def test_roteiro_que_so_vale_para_um_lado(tmp_path):
    (tmp_path / "bcs.txt").write_text('''a.bcs b1 IF Alignment(#21,3) THEN GiveItem(#21,0 0"X" "")
a.bcs b2 IF !Alignment(#21,3) !ReputationLT(#21,8) THEN SetGlobal(1 0 0"GLOBALq" "") Continue(0"" "")
a.bcs b3 IF ReputationLT(#21,8) THEN Continue(0"" "")
b.bcs b1 IF Alignment(#21,17) THEN Enemy(0"" "")
c.bcs b1 IF Alignment(#2,3) THEN Enemy(0"" "")
''')
    r = m.roteiros(tmp_path)
    vai = {(x["roteiro"], x["bloco"], x["de"], x["para"]) for x in r}
    assert vai == {("a.bcs", b, d, p) for b, d, p in (("b1", "mau1", "bom18"), ("b1", "mau10", "bom18"), ("b2", "bom18", "mau1"), ("b2", "bom18", "mau10"))} | {("b.bcs", "b1", "bom18", "mau1"), ("b.bcs", "b1", "bom18", "mau10")}
    assert [x["acoes"] for x in r if x["bloco"] == "b2"][0] == ['SetGlobal(1"GLOBALq" "")']  # o Continue os dois fazem
    assert m.do_roteiro("Alignment(#21,16)") == "True()"
