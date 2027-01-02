import unittest

import conferir_foruns as f


class _LeituraBytes:
    def __init__(self, texto=""):
        self._texto = texto.encode("latin1") if isinstance(texto, str) else texto

    def read_text(self, enc="latin1"):
        return self._texto.decode("latin1")

    def read_bytes(self):
        return self._texto


class _Pasta:
    def __init__(self, texto=""):
        self._texto = texto

    def __truediv__(self, nome):
        return _LeituraBytes(self._texto)


class JogoFake:
    def __init__(self, log="", solto=None, ler=None, ha=None, todos=None):
        self.pasta = _Pasta(log)
        self.solto = solto or {}
        self._ler = {k.lower(): v.encode("latin1") if isinstance(v, str) else v for k, v in (ler or {}).items()}
        self._ha = set(k.lower() for k in (ha or []))
        self._todos = todos or {}

    def ler(self, nome):
        return self._ler.get(nome.lower())

    def ha(self, nome):
        return nome.lower() in self._ha

    def todos(self, tipo):
        for n, b in self._todos.get(tipo, []):
            yield n, b


def jogo_base():
    return JogoFake(
        log="",
        solto={
            "ui.menu": _LeituraBytes("START_CAMPAIGN_ID1 START_CAMPAIGN_ID2"),
            "bgee.lua": _LeituraBytes("START_CAMPAIGN_ID1 START_CAMPAIGN_ID2"),
            "watch.cre": _LeituraBytes(""),
        },
        ler={
            "instant.ids": "34 UseItem",
            "projectl.ids": "IDS\n5 Fogo\n5 Gelo",
            "dw#p1ptr.spl": None,
            "spwnmon.bcs": "",
            "dw#bags.2da": "linha1\nlinha2\nlinha3\nitem1\nitem2\nitem3",
            "baldur.bcs": "",
        },
        ha={"bg2700.are": True},
        todos={
            "cre": [],
            "bcs": [],
            "dlg": [],
        },
    )


class TestConferirForunsMutante(unittest.TestCase):
    def test_menu_abre_as_duas_campanhas(self):
        j = jogo_base()
        r = f.conferir(j)
        self.assertEqual([ok for ok, x, *_ in r if 'menu abre' in x], [True])

    def test_bgee_lua_sem_resto_do_stratagems(self):
        j = jogo_base()
        r = f.conferir(j)
        self.assertEqual([ok for ok, x, *_ in r if 'BGEE.LUA' in x], [True])

    def test_guarda_prisao_quando_watch_cre_nao_existe(self):
        j = jogo_base()
        r = f.conferir(j)
        self.assertIn(
            (
                True,
                "guarda da prisao pelo duque (watch.cre) com a IA de combate do Stratagems: um relato de queda na cena, a provar em jogo",
            ),
            r,
        )

    def test_trolls_sem_regeneracao_antes_do_stratagems_tp2(self):
        log = "#8130 algo stratagems.tp2 depois sem 8130"
        j = jogo_base()
        j.pasta = _Pasta(log)
        r = f.conferir(j)
        self.assertIn(
            (
                True,
                "trolls do Icewind Dale: sem a regeneracao do Stratagems (8130), que tira so o anel dela e os deixa com 1 de vida; sem o anel que os derruba []",
            ),
            r,
        )


if __name__ == "__main__":
    unittest.main()
