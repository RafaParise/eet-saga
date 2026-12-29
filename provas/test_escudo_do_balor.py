"""escudo_do_balor.tph com o WeiDU de verdade, numa pasta em miniatura: o gatilho vai para o fim, nenhum efeito muda, e repetir da no mesmo. (univo-core, 29/12/2026)"""
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"), str(AQUI)]
import gatilho_no_meio as g  # noqa: E402
import mini_weidu as m  # noqa: E402


def efeitos(b):
    fo = int.from_bytes(b[0x6A:0x6E], "little")
    return [b[z:z + 48] for z in range(fo, len(b), 48)]


def ops(b):
    return [int.from_bytes(e[:2], "little") for e in efeitos(b)]


def test_gatilho_no_fim_e_repetir(tmp_path, monkeypatch):
    (tmp_path / "mod").mkdir()
    (tmp_path / "mod/lib").symlink_to(AQUI)
    monkeypatch.setattr(m, "MOD", tmp_path / "mod")
    velho = m.instalar(tmp_path / "a", "escudo_do_balor.tph", [("balshld", "spl")]).ler("balshld", "spl")
    novo = next(p for p in (tmp_path / "a/override").iterdir() if p.name.lower() == "balshld.spl").read_bytes()
    assert ops(novo)[-1] == 232 and not g.perdidos(novo)
    assert sorted(efeitos(novo)) == sorted(efeitos(velho)) and len(novo) == len(velho)
    assert novo[:0x6E] == velho[:0x6E]
    if ops(velho)[-1] != 232:  # a copia ainda sem o conserto
        assert g.perdidos(velho)

    class Ja:  # a segunda vez parte do que a primeira deixou
        def __init__(self, _): pass
        def ler(self, *_): return novo
        def nomes(self, _): return []
    monkeypatch.setattr(m, "Leitor", Ja)
    m.instalar(tmp_path / "b", "escudo_do_balor.tph", [("balshld", "spl")])
    assert (tmp_path / "b/override/balshld.spl").read_bytes() == novo
