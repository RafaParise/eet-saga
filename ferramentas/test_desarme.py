import struct

import convidados
import desarme


class Jogo:
    """leitor de mentira: magia = circulo"""
    def __init__(self, **m):
        self.m = m

    def ler(self, n, _):
        return b"" if n not in self.m else bytes(0x34) + struct.pack("<I", self.m[n]) + bytes(8)


def arma(nome, classe, desarmar=30, magias=(), area="AR0001"):
    return {"area": area, "nome": nome, "classe": classe, "desarmar": desarmar, "magias": list(magias)}


def test_so_entra_o_que_alguem_pode_desarmar():
    v = [arma("Dardo", "mecanica"), arma("Teia", "magica", magias=["teia", "raio"]), arma("Cena", "duvidosa"), arma("Alarme", "nenhuma"), arma("Selada", "magica", 100)]
    assert desarme.linhas(Jogo(teia=2, raio=6), v) == (["ar0001\tdardo\tm\t1", "ar0001\tteia\tg\t12"], [])


def test_nome_repetido_com_tipo_diferente_fica_fora():
    v = [arma("Trap", "mecanica"), arma("trap", "magica"), arma("Bis", "mecanica"), arma("bis", "mecanica"), arma("Meia", "mecanica"), arma("Meia", "nenhuma")]
    assert desarme.linhas(Jogo(), v) == (["ar0001\tbis\tm\t1"], [("ar0001", "meia"), ("ar0001", "trap")])


def test_o_nivel_vem_do_circulo():
    assert [desarme.nivel(Jogo(a=c), ["a"]) for c in (0, 1, 3, 9)] == [1, 1, 5, 18]
    assert desarme.nivel(Jogo(), None) == 1


def test_a_biblioteca_e_do_mesmo_executavel_e_compila(tmp_path):
    assert convidados.build_id(desarme.FONTE.read_text(encoding="utf-8")) == convidados.build_id()
    assert desarme.compilar(tmp_path / "x.so").is_file()
