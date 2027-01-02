import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_feitico as V  # noqa: E402


def _sons_de(texto):
    return V.lista(texto)


class TestCorrigido(unittest.TestCase):


    def test_aplicar_linha_41_bug(self):
        """Testa aplicar() com bug na linha 41: arquivo com hash errado na fonte não é detectado"""
        with tempfile.TemporaryDirectory() as t:
            fonte, jogo = Path(t) / "f", Path(t) / "j"
            for p in (fonte, jogo / "override"):
                p.mkdir(parents=True)
            
            # Setup: CAS_M01 na fonte tem hash ERRADO (diferente do esperado na lista)
            # Escrevemos conteúdo errado no arquivo
            (fonte / "CAS_M01.wav").write_bytes(b"conteudo_errado")
            # CAS_M02 na fonte tem hash CORRETO
            (fonte / "CAS_M02.wav").write_bytes(b"conteudo_certo")
            # No jogo: CAS_M01 já existe com conteúdo certo, CAS_M02 não existe
            (jogo / "override" / "CAS_M01.wav").write_bytes(b"conteudo_certo")
            
            # Criamos a lista com hashes esperados (conteúdo_certo para ambos)
            lista_texto = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in 
                                [("CAS_M01.wav", b"conteudo_certo"), ("CAS_M02.wav", b"conteudo_certo")])
            sons = _sons_de(lista_texto)
            
            # Com código correto (OR): deve falhar porque CAS_M01 na fonte tem hash errado
            # n not in fonte = False, mas hash diferente = True → OR = True → ruína detectada → SystemExit
            try:
                V.aplicar(jogo, fonte, sons)
                self.fail("Deve ter falhado: CAS_M01 na fonte tem hash errado")
            except SystemExit as e:
                self.assertIn("a fonte nao tem", str(e))

    def test_aplicar_linha_49_bug(self):
        """Testa aplicar() com bug na linha 49: duplica arquivo no backup para arquivo que era 'novo'"""
        with tempfile.TemporaryDirectory() as t:
            fonte, jogo = Path(t) / "f", Path(t) / "j"
            for p in (fonte, jogo / "override"):
                p.mkdir(parents=True)
            
            # Setup: CAS_M01 está correto (presente e checksum igual)
            (fonte / "CAS_M01.wav").write_bytes(b"original")
            (jogo / "override" / "CAS_M01.wav").write_bytes(b"original")
            
            # CAS_M02: NÃO existe no jogo inicialmente, mas existe na fonte
            (fonte / "CAS_M02.wav").write_bytes(b"original")
            
            lista_texto = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in 
                                [("CAS_M01.wav", b"original"), ("CAS_M02.wav", b"original")])
            sons = _sons_de(lista_texto)
            
            # Primeira aplicação: CAS_M02 falta no jogo → entra em 'novos' e é copiado para jogo/override
            V.aplicar(jogo, fonte, sons)
            
            # Verifica estado após primeira aplicação
            guarda = jogo / ".vozes-antes"
            self.assertTrue(guarda.exists())
            self.assertTrue((guarda / "novos.json").exists())
            # CAS_M01 já existia no jogo → não foi copiado para backup
            self.assertFalse((guarda / "CAS_M01.wav").exists())
            # CAS_M02 não existia no jogo → foi adicionado a 'novos' e copiado para jogo/override
            self.assertTrue((jogo / "override" / "CAS_M02.wav").exists())
            
            # Segunda aplicação: agora CAS_M02 EXISTE no jogo/override (foi copiado na primeira)
            # Mas 'novos' ainda contém 'cas_m02.wav' da primeira execução
            # O loop 'for n in faltam' vai processar CAS_M02 (está em jogo/override, hash certo → NÃO está em faltam)
            # Wait, CAS_M02 agora tem hash certo no jogo, então NÃO está em faltam
            # O bug só aparece se o arquivo ESTÁ em faltam E em novos
            
            # Para disparar o bug, precisamos que CAS_M02 esteja em faltam na segunda execução
            # Isso acontece se o hash no jogo for DIFERENTE do esperado
            # Vamos corromper CAS_M02 no jogo após a primeira aplicação
            (jogo / "override" / "CAS_M02.wav").write_bytes(b"corrompido")
            
            # Agora CAS_M02 está em faltam (hash errado no jogo)
            # E CAS_M02 está em 'novos' (da primeira execução)
            # Com código correto (AND): n not in novos = False → não copia para backup
            # Com bug (OR): not (guarda / tem[n].name).exists() = True → copia para backup (BUG!)
            V.aplicar(jogo, fonte, sons)
            
            # Se o bug existe, CAS_M02 foi copiado para .vozes-antes
            if (guarda / "CAS_M02.wav").exists():
                # Bug presente: copiou arquivo que já estava em 'novos' para backup
                self.fail("Bug linha 49: duplicou arquivo no backup (arquivo que era 'novo')")


if __name__ == "__main__":
    unittest.main()
