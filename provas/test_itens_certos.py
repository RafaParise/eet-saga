"""itens_certos.py: linhas de mentira; o jogo de verdade é conferido por --provar."""
import itens_certos as m


def test_so_o_numero_muda_e_o_jeito_de_escrever_fica():
    assert m.linha_nova("Peso: 5", "Peso", 15) == "Peso: 15"
    assert m.linha_nova("PACA0: +3", "Acerto", 5) == "PACA0: +5"
    assert m.linha_nova("Dano: 1d8+3 (corte)", "Dano", [1, 8, 4]) == "Dano: 1d8+4 (corte)"
    assert m.linha_nova("Dano: 1d10 +3", "Dano", [2, 4, 3]) == "Dano: 2d4 +3"
    assert m.linha_nova("Dano: 1d6 +4, dobrado contra demônios", "Dano", [1, 6, 0]) == "Dano: 1d6, dobrado contra demônios"
    assert m.linha_nova("Dano: 1d6 (corte)", "Dano", [1, 6, 2]) == "Dano: 1d6+2 (corte)"
    assert m.linha_nova("  4 Força", "Força", 5) == "  5 Força"
    assert m.linha_nova("Peso máximo: 5", "Peso", 9) is None


def test_so_a_primeira_linha_do_campo():
    assert m.acertar("PACA0: +1\nPACA0: +4 contra trolls\nPeso: 2", [("Acerto", 2)]) == ("PACA0: +2\nPACA0: +4 contra trolls\nPeso: 2", [("PACA0: +1", "PACA0: +2")])


def test_o_ponto_da_linha_nao_vira_curinga():
    assert m._regex("Dano: 1d6 +4.") == r"Dano: 1d6 \+4\."


class Falso:
    """Um baú que sorteia: a área guarda SH_BOW, e o RNDTRES diz o que sai de lá, linha chamando linha."""
    import struct as _s
    _are = bytearray(0x78 + 4 + 0x14)
    _s.pack_into("<H", _are, 0x76, 1)
    _s.pack_into("<I", _are, 0x78, 0x7C)
    _are[0x7C:0x7C + 6] = b"SH_BOW"
    _tab = b"2DA V1.0\n*\n    1 2 3\nSH_BOW  CLBHAND RT01_V *\nRT01_V  Z0SHLD93*2 * *\nNINGUEM Z0SLNG89 * *\n"

    def nomes(self, tipo):
        return {"are": ["id5301"], "2da": ["rndtres"]}.get(tipo, [])

    def ler(self, nome, tipo):
        return bytes(self._are) if tipo == "are" else self._tab if (nome, tipo) == ("rndtres", "2da") else b""


def test_o_tesouro_sorteado_chega_ao_jogador():
    r = m.alcance(Falso(), {"CLBHAND", "Z0SHLD93", "Z0SLNG89"})
    assert r["CLBHAND"] == ["tesouro SH_BOW em bau id5301"]
    assert r["Z0SHLD93"] == ["tesouro SH_BOW em bau id5301"]  # pela linha que a linha chama
    assert "Z0SLNG89" not in r  # linha que nenhum bau, loja ou criatura sorteia


def fabrica(op, item):
    import struct
    b = bytearray(0x72 + 0x30)
    struct.pack_into("<I", b, 0x6A, 0x72)
    struct.pack_into("<H", b, 0x72, op)
    b[0x72 + 0x14:0x72 + 0x14 + len(item)] = item.encode()
    return bytes(b)


class Oficina(Falso):
    """O mesmo baú; dele sai a estatueta CLBHAND, que vira SHAKTI1. O poder PODER1 faz o item PODER1, de nome igual (como a flecha do Jan); o PODER2 faz NADA e ninguém o dá; o ORFAO faz SOLTO e ninguém o larga."""
    _faz = {("clbhand", "itm"): fabrica(111, "shakti1"), ("orfao", "itm"): fabrica(122, "SOLTO"), ("poder1", "spl"): fabrica(122, "PODER1"), ("poder2", "spl"): fabrica(122, "NADA"),
            ("egoista", "itm"): fabrica(111, "EGOISTA")}

    def nomes(self, tipo):
        return [n for n, e in self._faz if e == tipo] or super().nomes(tipo)

    def ler(self, nome, tipo):
        return self._faz.get((nome, tipo)) or super().ler(nome, tipo)


def test_item_que_outro_item_ou_poder_fabrica_chega_ao_jogador(tmp_path):
    (tmp_path / "cena.baf").write_text('AddSpecialAbility("Poder1")')
    r = m.alcance(Oficina(), {"SHAKTI1", "PODER1", "NADA", "SOLTO", "EGOISTA"}, tmp_path)
    assert r == {"SHAKTI1": ["feito por CLBHAND"], "PODER1": ["poder PODER1 dado por CENA"]}


def test_somar_nao_perde_o_que_ja_estava_certo():
    velhos = {"casos": [{"item": "A", "linhas": []}], "fora": [{"item": "B", "campo": "Peso", "motivo": "x"}, {"item": "C", "campo": "Peso", "motivo": "y"}]}
    novo = m.somar(velhos, [{"item": "B", "linhas": [["Peso: 1", "Peso: 2"]], "trocas": [["Peso", 1, 2]]}])
    assert [c["item"] for c in novo["casos"]] == ["A", "B"]
    assert [f["item"] for f in novo["fora"]] == ["C"]
    assert m.somar(novo, [{"item": "B", "linhas": [], "trocas": []}]) == novo  # repetir nao duplica


def test_separar_so_prova_o_que_ainda_nao_bate(monkeypatch):
    """jogo com o 1020 instalado: antes, a prova parava em "nenhuma linha" no primeiro item já certo"""
    import struct
    peso = {"a": 2, "b": 2, "c": 1}
    monkeypatch.setattr(m.t, "dado", lambda d: {"Peso": d[0x60]})
    monkeypatch.setattr(m.t, "texto", lambda s: {"Peso": int(s.split(": ")[1])})

    class Jogo:
        def ler(self, n, tipo):
            return n in peso and bytes(0x54) + struct.pack("<i", "abc".index(n)) + bytes(8) + bytes([peso[n]]) or None
    casos = [{"item": i, "linhas": [["Peso: 1", "Peso: 2"]], "trocas": [["Peso", 1, 2]]} for i in "ABCD"]
    provar, certos, sem = m.separar(Jogo(), ["Peso: 1", "Peso: 2", "Peso: 1"], casos)
    # A ainda mente; B já foi acertado; C virou outro item, e o texto dele bate; D não existe aqui
    assert [[c["item"] for c in x] for x in (provar, certos, sem)] == [["A"], ["B", "C"], ["D"]]


def test_arma_de_criatura_que_o_jogador_fabrica_tem_o_texto_lido(monkeypatch):
    """a espada da estatueta Shakti: a triagem dizia "ninguem le"; quem usa a estatueta lê"""
    import lojas_itens
    motivo = m.DE_CRIATURA + ": nao cai, ninguem le o texto"
    bruto = [dict(item=i, campo="Peso", errado="nada", motivo=motivo) for i in ("ESPADA", "GARRA")]
    monkeypatch.setattr(m, "triar", lambda *a: bruto)
    monkeypatch.setattr(m, "alcance", lambda l, alvo, p=None: {"ESPADA": ["feito por ESTATUA"], "GARRA": ["bau x"]})
    monkeypatch.setattr(m, "ler_tlk", lambda p: ["Peso: 1"])
    monkeypatch.setattr(m.t, "dado", lambda d: {"Peso": 2})
    monkeypatch.setattr(m.t, "texto", lambda s: {"Peso": 1})
    monkeypatch.setattr(lojas_itens, "Leitor", lambda j: type("L", (), {"ler": lambda self, n, x: bytes(0x60)})())
    casos, fora = m.levantar(m.Path("."), None)
    assert [c["item"] for c in casos] == ["ESPADA"] and [f["item"] for f in fora] == ["GARRA"]
