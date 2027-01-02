import struct
import unittest

import unicos_repetidos as u


OBJ = 'OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n' * 3


def acao(n, a="", b=""):
    return f'AC\n{n}{OBJ}1 0 0 0 0"{a}" "{b}" AC\n'


def make_itm(cat, flags, geral=0, ident=1, enc=0):
    """Cria um ITM mínimo válido."""
    d = bytearray(0x72)
    d[:4] = b"ITM "
    struct.pack_into("<ii", d, 8, geral, ident)
    struct.pack_into("<IH", d, 0x18, flags, cat)
    struct.pack_into("<I", d, 0x60, enc)
    # ataques vazios
    struct.pack_into("<IH", d, 0x64, 0x6C, 0)
    return bytes(d)


def make_are(itens_chao):
    """Cria uma ARE mínima com itens no chão. itens_chao = [resref, ...]"""
    q = len(itens_chao)
    # Header: 0x7C bytes (0x78 + 4 para o offset)
    d = bytearray(0x7C + 20 * q)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<H", d, 0x76, q)
    struct.pack_into("<I", d, 0x78, 0x7C)  # offset para os itens
    for i, resref in enumerate(itens_chao):
        p = 0x7C + 20 * i
        d[p:p+8] = resref.ljust(8, "\0").encode("latin-1")[:8]
    return bytes(d)


def make_cre(nome_ref, morte_ref, itens):
    """Cria uma CRE mínima. itens = [(resref, pode_cair)]"""
    q = len(itens)
    d = bytearray(0x2D4 + 20 * q)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<i", d, 8, nome_ref)
    struct.pack_into("<II", d, 0x2BC, 0x2D4, q)
    for i, (resref, cai) in enumerate(itens):
        p = 0x2D4 + 20 * i
        d[p:p+8] = resref.ljust(8, "\0").encode("latin-1")[:8]
        flags = 0 if cai else 8
        struct.pack_into("<I", d, p + 0x10, flags)
    d[0x280:0x2A0] = morte_ref.ljust(32, "\0").encode("latin-1")[:32]
    return bytes(d)


class LeitorFake:
    """Leitor que usa arquivos temporários em vez de jogo real."""
    def __init__(self, arquivos):
        # arquivos = {("nome", "ext"): bytes}
        self.arquivos = {}
        for (nome, ext), conteudo in arquivos.items():
            self.arquivos[(nome.lower(), ext.lower())] = conteudo
        # TLK falso mínimo
        self.tlk = ["", "Nome Identificado", "Nome Geral", "Varscona +2", "Varscona  +2", "Item Chão 1", "Item Chão 2", "Nome Criatura", "Morte Criatura"]

    def nomes(self, ext):
        # Retorna todos os nomes que correspondem ao ext
        return sorted({n for (n, e) in self.arquivos if e == ext})

    def ler(self, nome, ext):
        # Retorna o conteúdo do arquivo ou vazio se não existir
        return self.arquivos.get((nome.lower(), ext.lower()), b"")

    def txt(self, i):
        return self.tlk[i] if 0 <= i < len(self.tlk) else ""


class TestLevantarEstragos(unittest.TestCase):
    """Testes que pegam estragos na função levantar."""

    def test_estrago_linha_102_filtro_equipamento_invertido(self):
        """
        Estrago: linha 102 troca 'in' por 'not in' no filtro EQUIPAMENTO.
        Entrada: item ITM com categoria FORA de EQUIPAMENTO (ex.: poção cat=0x28),
        mas com flag 4 (único) e nome identificado diferente do geral.
        Versão certa: NÃO entra em itens (cat não em EQUIPAMENTO).
        Versão estragada: ENTRA em itens (cat not in EQUIPAMENTO é True).
        """
        # cat 0x28 = poção (NÃO está em EQUIPAMENTO)
        # flags = 4 (único), ident != geral
        itm_bytes = make_itm(cat=0x28, flags=4, geral=2, ident=1)  # geral="Nome Geral", ident="Nome Identificado"
        arquivos = {("pocao_unica", "itm"): itm_bytes}
        leitor = LeitorFake(arquivos)

        itens, fontes = u.levantar(leitor)

        # Versão certa: itens deve estar vazio (poção não é equipamento)
        # Versão estragada: itens terá 1 item (bug)
        self.assertEqual(itens, {}, "Poção única não deve entrar na lista de itens únicos")

    def test_estrago_linha_109_comeco_avulso_ou_forjas(self):
        """
        Estrago: linha 109 troca 'or' por 'and' na verificação COMECO_AVULSO / FORJAS.
        Entrada: script BCS chamado "bd0120" (está en COMECO_AVULSO, NÃO em FORJAS)
        que entrega um item único.
        Versão certa: pula o script (continua), NÃO adiciona fonte.
        Versão estragada: NÃO pula (bd0120 in COMECO_AVULSO and bd0120 in FORJAS = False),
        processa e adiciona a fonte.
        """
        # BCS bd0120 entrega "helm01"
        bcs_bytes = acao(82, "HELM01").encode("latin-1")
        # Item único válido (espada longa cat=0x10, flag 4)
        itm_bytes = make_itm(cat=0x10, flags=4, geral=2, ident=1)
        arquivos = {
            ("bd0120", "bcs"): bcs_bytes,
            ("helm01", "itm"): itm_bytes,
        }
        leitor = LeitorFake(arquivos)

        itens, fontes = u.levantar(leitor)

        # Versão certa: bd0120 é começo avulso, não conta como fonte
        # O item helm01 existe mas não tem fontes da saga
        self.assertEqual(fontes.get("helm01", set()), set(),
                         "Script de começo avulso (bd0120) não deve contar como fonte")

    def test_estrago_linha_122_offset_chao_errado(self):
        """
        Estrago: linha 122 usa 21*k em vez de 20*k no offset do item no chão.
        Entrada: área ARE com 2 itens no chão: "item1" no slot 0, "item2" no slot 1.
        Versão certa: lê item1 no offset 0x7C+0, item2 no offset 0x7C+20.
        Versão estragada: lê item1 no offset 0x7C+0, item2 no offset 0x7C+21 (lixo).
        """
        are_bytes = make_are(["item1", "item2"])
        # Itens válidos únicos
        itm1 = make_itm(cat=0x10, flags=4, geral=5, ident=1)  # "Item Chão 1"
        itm2 = make_itm(cat=0x10, flags=4, geral=6, ident=1)  # "Item Chão 2"
        arquivos = {
            ("ar0100", "are"): are_bytes,
            ("item1", "itm"): itm1,
            ("item2", "itm"): itm2,
        }
        leitor = LeitorFake(arquivos)

        itens, fontes = u.levantar(leitor)

        # Versão certa: ambos itens têm fonte "chao:ar0100"
        self.assertIn("item1", fontes)
        self.assertIn("item2", fontes)
        self.assertIn(("saga", "chao", "ar0100"), fontes["item1"])
        self.assertIn(("saga", "chao", "ar0100"), fontes["item2"])

    def test_estrago_linha_127_nome_criatura_invertido(self):
        """
        Estrago: linha 127 troca 'not in' por 'in' na condição da variável de morte.
        Entrada: CRE citada por um script, com nome no offset 8 vazio (strref=-1 -> ""),
        mas variável de morte = "morte_criatura" (não vazia, não "none").
        Versão certa: quem = "morte_criatura" (morte not in ("", "none") é True).
        Versão estragada: quem = "drizzt" (nome do arquivo CRE, pois morte in ("", "none") é False).
        """
        cre_bytes = make_cre(nome_ref=-1, morte_ref="morte_criatura", itens=[("sw1h01", True)])
        itm_bytes = make_itm(cat=0x10, flags=4, geral=2, ident=1)
        # CRE precisa estar em citados (via 2da)
        da_bytes = b"2DA V1.0\ndrizzt\n"
        arquivos = {
            ("drizzt", "cre"): cre_bytes,
            ("sw1h01", "itm"): itm_bytes,
            ("spawn", "2da"): da_bytes,
        }
        leitor = LeitorFake(arquivos)

        itens, fontes = u.levantar(leitor)

        # Versão certa: quem = "morte_criatura" (variável de morte)
        self.assertIn(("saga", "cre", "morte_criatura"), fontes["sw1h01"])
        # Versão estragada: quem = "drizzt" (nome do arquivo CRE)
        self.assertNotIn(("saga", "cre", "drizzt"), fontes["sw1h01"])

if __name__ == "__main__":
    unittest.main()
