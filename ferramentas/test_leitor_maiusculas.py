"""O Leitor de lojas_itens acha o arquivo da override com o nome em maiusculas (28/12/2026: devolvia, calado, o do .bif antigo)."""
from lojas_itens import TIPOS, Leitor


class DoBif:
    def conteudo(self, nome, tipo):
        return b"velho " + nome.encode() if tipo == TIPOS["itm"] else None


def leitor(pasta):
    (pasta / "novo.itm").write_bytes(b"novo")
    x = Leitor.__new__(Leitor)
    x.jogo, x.over = DoBif(), {p.name.lower(): p for p in pasta.glob("*")}
    return x


def test_maiusculas_leem_a_override(tmp_path):
    x = leitor(tmp_path)
    assert x.ler("NOVO", "itm") == x.ler("novo", "itm") == b"novo"


def test_sem_override_vai_ao_bif_em_minusculas(tmp_path):
    assert leitor(tmp_path).ler("OUTRO", "itm") == b"velho outro"
