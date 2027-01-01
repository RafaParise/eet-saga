"""test_passivas_tabela.py - P327: os fiscais acusam o que devem, com um jogo de mentira"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import passivas_tabela as p


def ef(op, p1=0, p2=0):
    return struct.pack("<HBBiiBBiBB8siiiii", op, 1, 0, p1, p2, 9, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)


def spl(*formas):
    """formas = (nivel minimo, [efeitos])"""
    d = bytearray(0x72)
    n = len(formas)
    struct.pack_into("<IHIHH", d, 0x64, 0x72, n, 0x72 + 40 * n, 0, 0)
    cab, efs, k = b"", b"", 0
    for minimo, es in formas:
        b = bytearray(40)
        struct.pack_into("<H", b, 0x10, minimo)
        struct.pack_into("<HH", b, 0x1E, len(es), k)
        cab, efs, k = cab + bytes(b), efs + b"".join(es), k + len(es)
    return bytes(d) + cab + efs


class Jogo:
    def __init__(self, texto, **poderes):
        self.texto = texto
        col = lambda ns: " ".join(ns)  # noqa: E731
        self.a = {("kitlist", "2da"): b"2DA V1.0\n*\n ROWNAME LOWER MIXED HELP ABILITIES\n1 K 0 0 7 clabk 0 0 0\n",
                  ("thiefscl", "2da"): b"2DA V1.0\n0\n K MAGE\nFIND_TRAPS 100 0\nHIDE_IN_SHADOWS 0 0\n",
                  ("clabk", "2da"): ("2DA V1.0\n****\n 1 2 3\n" + "\n".join(f"A{i} {col(ns)}" for i, ns in enumerate(poderes.pop("clab")))).encode()}
        self.a.update({(k, "spl"): v for k, v in poderes.items()})

    def ler(self, nome, ext):
        return self.a.get((nome, ext))

    def nomes(self, ext):
        return sorted(n for n, e in self.a if e == ext)

    def txt(self, n):
        return self.texto if n == 7 else ""


def olhar(texto, clab, **sp):
    return {(r, f) for r, f, _ in p.levantar(Jogo(texto, clab=clab, **sp))["K"]["olhar"]}


def test_o_que_esta_certo_passa_e_a_pericia_aparece():
    j = Jogo("No nível 2, +1 de armadura; total +3.", clab=[["****", "AP_X", "****"]], x=spl((1, [ef(0, 1)])))
    m = p.levantar(j)["K"]
    assert m["olhar"] == [] and m["pericias"] == ["Achar Armadilhas"] and m["passivas"][0][:2] == ("x", [2])
    assert "classe de armadura +1" in p.markdown({"K": m}, {})


def test_vazia_inexistente_e_repetida():
    assert olhar("", [["AP_X", "AP_Y", "****"]], x=spl((1, [ef(139)]))) == {("x", "vazia"), ("y", "vazia")}
    assert olhar("+5", [["AP_X", "****", "****"], ["AP_Y", "****", "****"]], x=spl((1, [ef(0, 5)])), y=spl((1, [ef(0, 5)]))) == {("y", "repetida")}
    assert olhar("+5", [["AP_X", "****", "****"], ["****", "AP_Y", "****"]], x=spl((1, [ef(0, 5)])), y=spl((1, [ef(0, 5)]))) == set()  # noutro nivel soma, nao repete


def test_evasao_e_efeito_e_outro_estado_nao():
    assert olhar("", [["AP_X", "****", "****"]], x=spl((1, [ef(328, 0, 252)]))) == set()
    assert olhar("", [["AP_X", "****", "****"]], x=spl((1, [ef(328, 0, 251)]))) == {("x", "vazia")}


def test_estado_que_outro_feitico_consulta_e_efeito():
    j = Jogo("", clab=[["AP_X", "****", "****"]], x=spl((1, [ef(328, 0, 231)])), aura=spl((1, [ef(324, 231, 0)])))
    assert p.levantar(j)["K"]["olhar"] == [("x", "vazia", "so aparencia ou marcador: 328")]  # sem a linha na splprot, ninguem pergunta
    j.a["splprot", "2da"] = b"2DA V1.0\n*\n STAT VALUE RELATION\n0_SPLSTATE=n 0x112 -1 1\n1_SPLSTATE=7 0x112 7 1\n2_OU 0x103 0 1\n"
    assert p.estados_lidos(j) == {231} and p.levantar(j)["K"]["olhar"] == []
    j.a["aura", "spl"] = spl((1, [ef(324, 231, 2)]))
    assert p.estados_lidos(j) == {231, 7}


def test_texto_pelo_passo_pelo_total_e_pela_imunidade():
    tres = [["AP_X", "AP_X", "AP_X"]]
    assert olhar("cresce 10 por nível", tres, x=spl((1, [ef(30, 10)]))) == set()
    assert olhar("chega a 30%", tres, x=spl((1, [ef(30, 10)]))) == set()
    assert olhar("chega a 310%", tres, x=spl((1, [ef(30, 10)]))) == {("x", "texto")}
    assert olhar("imune a veneno", [["AP_X", "****", "****"]], x=spl((1, [ef(173, 100)]))) == set()


def test_a_forma_do_nivel_mais_alto_aparece():
    x = p.levantar(Jogo("9", clab=[["AP_X", "****", "AP_X"]], x=spl((1, [ef(0, 9, 16)]), (3, [ef(0, -2, 16)]))))["K"]
    assert x["passivas"][0][3] and "no nível 3: classe de armadura -2" in p.markdown({"K": x}, {})


def test_niveis_e_motivo():
    assert p.niveis([2, 2, 2]) == "2 (3 vezes)"  # saia "2 a 2, a cada 0"
    assert p.niveis([1, 5, 9]) == "1 a 9, a cada 4" and p.niveis([14] * 14 + [15, 16]) == "14 a 16, todo nível; 14 vezes no 14"
    assert p.motivo({"* x vazia": "a"}, "K", "x", "vazia") == "a" and p.motivo({"J x vazia": "a"}, "K", "x", "vazia") is None


def test_feitico_sob_condicao_nao_e_bonus():
    assert p.diz({"op": 326, "p1": -2147483648, "p2": 109, "rec": "UVWM02A"}) == "lança `UVWM02A` em quem passa na pergunta 109 da splprot"


def test_texto_por_nivel_so_vale_com_a_conta_certa():
    texto = "- Nível 5: Língua de todos. +1 de Conhecimento por nível, do 5 em diante."
    e = {"op": 21, "p1": 12, "p2": 0}
    assert p.por_nivel(e, [16], texto) and p.citado(e, [16], {21: 999}, texto)
    assert not p.por_nivel({**e, "p1": 13}, [16], texto) and not p.por_nivel(e, [15], texto)
    assert not p.por_nivel(e, [16, 17], texto)  # parou de crescer no 16 e o texto diz que segue
    assert not p.por_nivel({**e, "op": 12}, [16], texto) and not p.por_nivel({**e, "p1": 0}, [4], texto)
