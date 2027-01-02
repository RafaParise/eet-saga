import sys
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402

TXT1 = """{{infobox companion
|gender = Male
|race = [[Half-elf|Half-elf]]
|class = Fighter / Cleric
|kit = None
|strength = 18/<br />93
|alignment = {{alignment|lawful_good = no|true_neutral = yes}}
}} resto"""

TXT2 = """{{infobox companion
|gender = Male
|race = [[Half-elf|Half-elf]]
|class = Fighter / Cleric
|kit = None
|strength = 17/<br />93
|alignment = {{alignment|lawful_good = yes|true_neutral = no}}
}} resto"""

_BODY1 = json.dumps({"parse": {"wikitext": {"*": TXT1}}}).encode("utf-8")
_BODY2 = json.dumps({"parse": {"wikitext": {"*": TXT2}}}).encode("utf-8")


class _Resp:
    def __init__(self, req, *a, **k):
        # req é um Request; pega a URL dele
        url = req.full_url if hasattr(req, "full_url") else str(req)
        # Detecta se o URL tem redirects=2
        if "redirects=2" in url:
            self._body = _BODY2
        else:
            self._body = _BODY1

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, *a):
        return self._body


class TestBaixar(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        for onde, nome, novo in ((W.urllib.request, "urlopen", _Resp), (W, "DADOS", Path(pasta.name) / "fichas-wiki.json")):
            p = patch.object(onde, nome, novo)
            p.start()
            self.addCleanup(p.stop)

    def test_link_monta_com_mais(self):
        W.baixar()
        d = json.loads(W.DADOS.read_text(encoding="utf-8"))
        self.assertEqual(d["Imoen"]["link"], "https://baldursgate.fandom.com/wiki/Imoen")

    def test_grava_arquivo_com_quebra_de_linha(self):
        W.baixar()
        texto = W.DADOS.read_text(encoding="utf-8")
        d = json.loads(texto)
        self.assertEqual(d["Imoen"]["versoes"][0]["race"], "Half-elf")
        self.assertTrue(texto.endswith("\n"))

    def test_redirects_1_vs_2_muda_resultado(self):
        # Com redirects=1 (correto) vem TXT1 (strength 18), com redirects=2 vem TXT2 (strength 17)
        W.baixar()
        d = json.loads(W.DADOS.read_text(encoding="utf-8"))
        # O mock usa redirects=1 por padrão, então deve ter strength 18
        self.assertEqual(d["Imoen"]["versoes"][0]["strength"], "18/ 93")




if __name__ == "__main__":
    unittest.main()
