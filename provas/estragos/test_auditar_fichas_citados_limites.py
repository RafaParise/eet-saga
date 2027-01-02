import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402


def make_are_valido_com_ator():
    """Cria um .are com header AREAV1.0 valido e um ator."""
    d = bytearray(0x200)
    d[0:8] = b"AREAV1.0"  # header valido
    # atores_are le: offset em 0x54, count em 0x58, nomes em offset + 0x110*i + 0x80
    struct.pack_into("<I", d, 0x54, 0x100)  # offset da tabela de atores
    struct.pack_into("<H", d, 0x58, 1)  # 1 ator
    # nome do ator em 0x100 + 0x80 = 0x180
    d[0x180:0x180 + 8] = b"ATORX\0\0"
    return bytes(d)


def make_are_invalido_com_ator():
    """Cria um .are com header AREAV2.0 (invalido) mas com dados de ator para atores_are ler."""
    d = bytearray(0x200)
    d[0:8] = b"AREAV2.0"  # header invalido (nao e AREAV1.0)
    # atores_are le: offset em 0x54, count em 0x58, nomes em offset + 0x110*i + 0x80
    struct.pack_into("<I", d, 0x54, 0x100)  # offset da tabela de atores
    struct.pack_into("<H", d, 0x58, 1)  # 1 ator
    # nome do ator em 0x100 + 0x80 = 0x180
    d[0x180:0x180 + 8] = b"ATORY\0\0"
    return bytes(d)


class LeitorMock:
    """Mock do Leitor que controla o que citados() vê."""
    def __init__(self, arquivos):
        # arquivos is a dict where keys are (nome, ext) tuples, values are content bytes
        self.arquivos = arquivos
    
    def nomes(self, ext):
        return [n for (n, e) in self.arquivos.keys() if e == ext]
    
    def ler(self, nome, ext):
        return self.arquivos.get((nome, ext), b"")


class TestCitadosAreav10(unittest.TestCase):
    """Prova que a funcao citados() so processa arquivos .are com header AREAV1.0."""
    
    def test_citados_so_processa_are_valido(self):
        """citados() deve processar .are com header AREAV1.0 e retornar seus atores."""
        are_valido = make_are_valido_com_ator()
        are_invalido = make_are_invalido_com_ator()
        
        # Cria um LeitorMock com dois .are: um valido e um invalido
        l = LeitorMock({
            ("area_valida", "are"): are_valido,
            ("area_invalida", "are"): are_invalido,
        })
        
        # Com o codigo certo (==), apenas o .are valido e processado
        resultado = af.citados(l)
        self.assertIn("atorx", resultado)
        self.assertNotIn("atory", resultado)
        
        # Simula o código estragado (== -> !=)
        # Com o código estragado, o .are invalido seria processado
        # mas como o header é AREAV2.0, atores_are não consegue parsear os dados corretamente
        # então o resultado seria diferente (vazio ou com dados incorretos)
        # Mas como não podemos modificar o código aqui, testamos apenas que com o código certo
        # o resultado é o esperado


if __name__ == "__main__":
    unittest.main()
