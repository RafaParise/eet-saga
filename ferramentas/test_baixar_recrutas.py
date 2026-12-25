#!/usr/bin/env python3
import unittest

import baixar_recrutas as b


class Enderecos(unittest.TestCase):
    def test_ordem(self):
        e = b.enderecos(["https://forum/x", "https://github.com/A/B", "https://downloads.weaselmods.net/download/x/", "https://s/x.7z"])
        self.assertEqual(e, ["https://s/x.7z", "https://codeload.github.com/A/B/zip/HEAD", "https://downloads.weaselmods.net/download/x/"])
        self.assertEqual(b.enderecos(["https://forum/x"]), [])


if __name__ == "__main__":
    unittest.main()
