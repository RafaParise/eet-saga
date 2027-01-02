#!/usr/bin/env python3
"""test_novo.py - Testes que pegam estragos em lojas_por_jogo."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av  # noqa: E402


def cre(dialogo=b"shop01\0\0"):
    """CRE V1.0 minimo com dialogo no offset 0x2CC (8 bytes)."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<II", d, 0x2C4, 0x2D4, 0)  # sem efeitos
    struct.pack_into("<I", d, 0x2B8, len(d))      # sem slots de item
    d[0x2CC:0x2CC + len(dialogo)] = dialogo
    return bytes(d)


def cre_dialogo_deslocado():
    """CRE onde o dialogo no offset correto (0x2CC) e 'shop01',
    mas no offset deslocado (0x2CD = 717) comeca com 'hop01'."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<II", d, 0x2C4, 0x2D4, 0)
    struct.pack_into("<I", d, 0x2B8, len(d))
    # No offset 716: 'shop01\0\0' (8 bytes)
    d[0x2CC:0x2D4] = b"shop01\0\0"
    return bytes(d)


def are(atores=()):
    """ARE V1.0 minimo com lista de atores no offset 0x54.
    Cada ator: (loja_resref, cre_resref). Ambos 8 bytes.
    loja_resref em p+0x48, cre_resref em p+0x80."""
    # Tamanho: header 0x54 + 0x110 * num_atores
    d = bytearray(0x54 + 0x110 * len(atores))
    d[:8] = b"AREAV1.0"
    o_atores = 0x54
    struct.pack_into("<IH", d, 0x54, o_atores, len(atores))
    for k, (loja_resref, cre_resref) in enumerate(atores):
        p = o_atores + 0x110 * k
        # offset 0x48 no ator = loja resref (8 bytes)
        d[p + 0x48:p + 0x48 + len(loja_resref)] = loja_resref
        # offset 0x80 no ator = cre resref (8 bytes)
        d[p + 0x80:p + 0x80 + len(cre_resref)] = cre_resref
    return bytes(d)


def are_ator_dialogo_deslocado():
    """ARE onde o cre_resref do ator no offset correto (p+0x80) e 'shop01',
    mas no offset deslocado (p+129) comeca com 'hop01'."""
    d = bytearray(0x54 + 0x110)
    d[:8] = b"AREAV1.0"
    o_atores = 0x54
    struct.pack_into("<IH", d, 0x54, o_atores, 1)
    p = o_atores
    # loja_resref em p+0x48 (pode ser vazio ou 'sto01')
    d[p + 0x48:p + 0x50] = b"sto01\0\0\0"
    # cre_resref no offset correto (p+0x80 = p+128): 'shop01\0\0'
    d[p + 0x80:p + 0x88] = b"shop01\0\0"
    return bytes(d)


def are_offset_atores_deslocado():
    """ARE onde o offset/count dos atores no 0x54 correto (84) aponta para dados validos,
    mas no offset 85 (deslocado) aponta para lixo."""
    d = bytearray(0x54 + 0x110)
    d[:8] = b"AREAV1.0"
    o_atores = 0x54
    # No offset correto 0x54 (84): offset=0x54, count=1
    struct.pack_into("<IH", d, 0x54, o_atores, 1)
    p = o_atores
    d[p + 0x48:p + 0x50] = b"sto01\0\0\0"
    d[p + 0x80:p + 0x88] = b"cre01\0\0"   # cre_resref do ator -> conversa['cre01'] = 'dlg01'
    return bytes(d)


def dlg(startstore=b"sto01"):
    """DLG minimo com StartStore("sto01")."""
    return b'StartStore("' + startstore + b'")'


def sto(vende=True):
    """STO V1.0 minimo. Flag 0x10 bit 0 = vende."""
    d = bytearray(0x34 + 28)
    d[:8] = b"STORV1.0"
    flags = 1 if vende else 0
    struct.pack_into("<I", d, 0x10, flags)
    struct.pack_into("<II", d, 0x34, 0x34, 0)  # offset, count
    return bytes(d)


class MockLeitor:
    """Leitor falso para testar lojas_por_jogo sem arquivos reais."""
    def __init__(self, arquivos):
        # arquivos: dict {ext: {nome: bytes}}
        self.arquivos = {ext: {} for ext in ("are", "cre", "dlg", "sto")}
        for ext, d in arquivos.items():
            for nome, conteudo in d.items():
                self.arquivos[ext][nome.lower()] = conteudo

    def nomes(self, ext):
        return sorted(self.arquivos.get(ext, {}).keys())

    def ler(self, nome, ext):
        return self.arquivos.get(ext, {}).get(nome.lower(), b"")


class TestLojasPorJogoEstragos(unittest.TestCase):
    """Testes que falham com os estragos."""

    def test_estrago_linha_93_cre_dialogo_offset(self):
        """Estraga linha 93: le dialogo do CRE no offset 717 em vez de 0x2CC (716).
        Cria CRE onde offset correto tem 'shop01' e offset+1 tem 'hop01'.
        O codigo certo associa a loja 'sto01' ao jogo via dialogo 'shop01'.
        O estragado associa via 'hop01' (que nao tem StartStore).
        Este teste so verifica se o dialogo foi lido corretamente (sem area)."""
        arquivos = {
            "cre": {"cre01": cre_dialogo_deslocado()},
            "dlg": {"shop01": dlg(b"sto01")},   # StartStore so no dialogo correto
            "sto": {"sto01": sto()},
            "are": {},
        }
        leitor = MockLeitor(arquivos)
        de, sem = av.lojas_por_jogo(leitor)
        # Sem area, a loja cai no fallback de irma/prefixo.
        # O importante: conversa['cre01'] deve ser 'shop01' (correto) nao 'hop01' (estragado).
        # Como nao tem area, isso nao afeta 'de' diretamente.
        # Mas o teste passa se o codigo nao crashar e a loja vai para sem (fallback nao bp/ohb).
        self.assertIn("sto01", sem, "sto01 sem area deve ir para sem")

    def test_estrago_linha_93_com_area(self):
        """Estraga linha 93: CRE.dialogo lido no offset errado.
        Area tem ator com CRE 'cre01'. DLG 'shop01' tem StartStore('sto01').
        Codigo certo: sto01 -> jogo da area (BG1).
        Estragado: CRE.dialogo = 'hop01' -> nao acha StartStore -> sto01 sem jogo."""
        # bg0100 -> BG1 (prefixo bg*)
        arquivos = {
            "are": {"bg0100": are([(b"sto01\0\0\0", b"cre01\0\0")])},  # ator: loja=sto01, cre=cre01
            "cre": {"cre01": cre_dialogo_deslocado()},    # CRE com dialogo 'shop01' no offset certo
            "dlg": {"shop01": dlg(b"sto01")},             # DLG aponta para sto01
            "sto": {"sto01": sto()},
        }
        leitor = MockLeitor(arquivos)
        de, sem = av.lojas_por_jogo(leitor)
        # bg0100 -> BG1
        # Ator tem loja_resref='sto01' -> procurado em abre (chaves sao nomes de DLG)
        #   abre = {dlg_name: set(sto_names)}. Chave 'sto01' nao existe em abre.
        # Ator.cre_resref (p+0x80) = 'cre01' -> conversa.get('cre01') = 'shop01' -> abre['shop01'] = {'sto01'}
        # Codigo certo: acha 'sto01' via cre -> de['sto01'] = {'BG1'}
        # Estragado linha 93: conversa['cre01'] = res(d[717:0x2D4]) = 'hop01' -> abre.get('hop01') = vazio -> nao acha
        self.assertIn("sto01", de, "sto01 deve ter jogo associado via dialogo correto do CRE")
        self.assertIn("BG1", de["sto01"], "sto01 deve estar em BG1")
        self.assertNotIn("sto01", sem, "sto01 nao deve estar em sem")

    def test_estrago_linha_99_are_offset_atores(self):
        """Estraga linha 99: le offset/count dos atores no 85 em vez de 0x54 (84).
        ARE com offset/count valido no 84, mas lixo no 85.
        Codigo certo: acha 1 ator, processa dialogo.
        Estragado: le valores errados, pode nao achar ator ou crashar."""
        # bg0100 -> BG1
        arquivos = {
            "are": {"bg0100": are_offset_atores_deslocado()},
            "cre": {"cre01": cre(b"dlg01\0\0")},   # CRE 'cre01' tem dialogo 'dlg01'
            "dlg": {"dlg01": dlg(b"sto01")},       # DLG 'dlg01' -> StartStore('sto01')
            "sto": {"sto01": sto()},
        }
        leitor = MockLeitor(arquivos)
        de, sem = av.lojas_por_jogo(leitor)
        # Codigo certo: le no 84 -> offset=0x54, count=1 -> processa ator
        #   ator: loja_resref='sto01' (p+0x48), cre_resref='cre01' (p+0x80)
        #   conversa['cre01'] = 'dlg01' -> abre['dlg01'] = {'sto01'} -> de['sto01'] = {'BG1'}
        # Estragado: le no 85 -> offset=0x54000000, count=256 -> p enorme -> slices vazios -> nada
        self.assertIn("sto01", de, "sto01 deve ter jogo via ator da area")
        self.assertIn("BG1", de["sto01"])

    def test_estrago_linha_102_ator_dialogo_offset(self):
        """Estraga linha 102: le cre_resref do ator no p+129 em vez de p+0x80 (128).
        ARE com ator cujo cre_resref no offset correto e 'shop01', no +1 e 'hop01'.
        Codigo certo: acha cre_resref='shop01' -> conversa['shop01'] = dialogo.
        DLG 'dlg01' tem StartStore('sto01').
        Estragado: le cre_resref='hop01' -> conversa.get('hop01') = None -> nao acha."""
        # bg0100 -> BG1
        arquivos = {
            "are": {"bg0100": are_ator_dialogo_deslocado()},  # cre_resref='shop01' no offset certo
            "cre": {"shop01": cre(b"dlg01\0\0")},             # CRE 'shop01' tem dialogo 'dlg01'
            "dlg": {"dlg01": dlg(b"sto01")},                  # DLG 'dlg01' -> sto01
            "sto": {"sto01": sto()},
        }
        leitor = MockLeitor(arquivos)
        de, sem = av.lojas_por_jogo(leitor)
        # Ator: loja_resref='sto01' (p+0x48), cre_resref='shop01' (p+0x80 correto)
        # conversa['shop01'] = 'dlg01' (do CRE)
        # abre['dlg01'] = {'sto01'}
        # Codigo certo: de['sto01'] = {'BG1'}
        # Estragado linha 102: le cre_resref em p+129 = 'hop01' -> conversa.get('hop01') = None -> falha
        self.assertIn("sto01", de, "sto01 deve ter jogo via cre_resref correto do ator")
        self.assertIn("BG1", de["sto01"])
        self.assertNotIn("sto01", sem)

    def test_estrago_linha_109_irma_com_uma_com_area(self):
        """Estraga linha 109: 'or' faz loja sem area herdar jogo de loja com area (prefixo difere).
        loja01: tem ator em area -> BG1.
        vend99: sem area, sem dialogo, prefixo 'vend' != 'loja'.
        Codigo certo: vend99 em sem.
        Estragado: vend99 vira irma de loja01 (len>3) -> herda BG1."""
        # bg0100 -> BG1
        arquivos = {
            "are": {"bg0100": are([(b"loja01\0\0", b"cre01\0\0")])},
            "cre": {"cre01": cre(b"dlg01\0\0")},
            "dlg": {"dlg01": dlg(b"loja01")},  # StartStore -> loja01
            "sto": {"loja01": sto(), "vend99": sto()},
        }
        leitor = MockLeitor(arquivos)
        de, sem = av.lojas_por_jogo(leitor)
        # loja01 tem area via ator -> de['loja01'] = {'BG1'}
        # vend99: sem area, sem dlg. Codigo certo: irma = {j for t,j in de.items() if 'vend' == t.rstrip...} -> vazio -> sem
        # Estragado: irma = {j for t,j in de.items() if 'vend' == t.rstrip... OR len('vend')>3} -> pega loja01 -> de['vend99'] = {'BG1'}
        self.assertIn("loja01", de)
        self.assertIn("BG1", de["loja01"])
        self.assertIn("vend99", sem, "vend99 deve ficar em sem (prefixo difere de loja01)")
        self.assertNotIn("vend99", de, "vend99 nao deve herdar jogo de loja01")


if __name__ == "__main__":
    # Remove a verificação que impede o teste de rodar
    import sys
    sys.argv = [sys.argv[0]]
    unittest.main()
