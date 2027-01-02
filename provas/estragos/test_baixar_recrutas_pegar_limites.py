#!/usr/bin/env python3
import unittest
from unittest.mock import patch, MagicMock
import tempfile
import hashlib
from pathlib import Path

import baixar_recrutas as b


class _Resp:
    def __init__(self, content_type, data):
        self.headers = {"Content-Type": content_type}
        self._data = data
        self._pos = 0

    def read(self, n=-1):
        if self._pos >= len(self._data):
            return b""
        if n < 0:
            chunk = self._data[self._pos:]
            self._pos = len(self._data)
            return chunk
        chunk = self._data[self._pos:self._pos + n]
        self._pos += len(chunk)
        return chunk

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class PegarMutations(unittest.TestCase):
    def _weasel_html(self, link):
        return f'<a href="{link.replace("&", "&amp;")}">Download</a>'.encode("utf-8")

    @patch("baixar_recrutas.urllib.request.urlopen")
    def test_pegar_dois_html_entao_arquivo_sucesso_original(self, mock_urlopen):
        """Original permite 2 páginas HTML (saltos 2->1->0) antes do arquivo; mutação saltos-2 falha no 2º HTML."""
        file_data = b"conteudo do arquivo teste"
        file_hash = hashlib.sha256(file_data).hexdigest()
        mock_urlopen.side_effect = [
            _Resp("text/html", self._weasel_html("https://downloads.weaselmods.net/mod?wpdmdl=2")),
            _Resp("text/html", self._weasel_html("https://downloads.weaselmods.net/mod?wpdmdl=3")),
            _Resp("application/zip", file_data),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            alvo = Path(tmp) / "teste.pacote"
            resultado = b.pegar("https://downloads.weaselmods.net/mod?wpdmdl=1", alvo)
            self.assertEqual(resultado, file_hash)
            self.assertTrue(alvo.exists())
            self.assertEqual(alvo.read_bytes(), file_data)

    @patch("baixar_recrutas.urllib.request.urlopen")
    def test_pegar_tres_html_entao_arquivo_falha_original(self, mock_urlopen):
        """Original falha com 3 páginas HTML (saltos 2->1->0 no 3º HTML); mutação saltos=3 passa."""
        file_data = b"conteudo do arquivo teste"
        mock_urlopen.side_effect = [
            _Resp("text/html", self._weasel_html("https://downloads.weaselmods.net/mod?wpdmdl=2")),
            _Resp("text/html", self._weasel_html("https://downloads.weaselmods.net/mod?wpdmdl=3")),
            _Resp("text/html", self._weasel_html("https://downloads.weaselmods.net/mod?wpdmdl=4")),
            _Resp("application/zip", file_data),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            alvo = Path(tmp) / "teste.pacote"
            with self.assertRaises(ValueError) as cm:
                b.pegar("https://downloads.weaselmods.net/mod?wpdmdl=1", alvo)
            self.assertIn("a pagina nao da o arquivo direto", str(cm.exception))
            self.assertFalse(alvo.exists())


if __name__ == "__main__":
    unittest.main()
