"""enxuga_efeitos.py: sai so o efeito que nunca age, as outras listas da ficha continuam inteiras, e o .eff sem dono so sai se nada o cita."""
import struct
from types import SimpleNamespace

import enxuga_efeitos as x
import pytest

NUNCA = lambda *_: False  # noqa: E731


def ef(op, rec="", p1=0):
    e = bytearray(48)
    struct.pack_into("<HBBii", e, 0, op, 1, 0, p1, 0)
    e[20:28] = rec.encode().ljust(8, b"\0")
    return bytes(e)


@pytest.fixture(autouse=True)
def regra(monkeypatch):
    monkeypatch.setattr(x.ec, "sem_funcao", lambda b, e, solto=False: ("soma zero", "0") if e["op"] == 0 and not e["p1"] else None)


def cre(efs, depois=b"DEPOIS", antes=b"ANTES"):
    d = bytearray(0x2D4)
    o = 0x2D4 + len(antes)
    struct.pack_into("<II", d, 0x2C4, o, len(efs))
    struct.pack_into("<I", d, 0x2A0, 0x2D4)
    struct.pack_into("<I", d, 0x2BC, o + 48 * len(efs))
    return bytes(d) + antes + b"".join(efs) + depois


def test_a_ficha_perde_so_o_que_nao_age():
    d = cre([ef(0), ef(59, p1=5), ef(0)])
    n = x.da_ficha(None, "a", d, NUNCA)
    o, q = struct.unpack_from("<II", n, 0x2C4)
    assert q == 1 and n[o:o + 48] == ef(59, p1=5) and len(d) - len(n) == 96
    assert n[struct.unpack_from("<I", n, 0x2BC)[0]:] == b"DEPOIS" and n[struct.unpack_from("<I", n, 0x2A0)[0]:o] == b"ANTES"
    assert x.da_ficha(None, "a", n, NUNCA) == n and x.da_ficha(None, "a", d, lambda *_: True) == d


def test_lista_no_meio_dos_efeitos_para():
    d = bytearray(cre([ef(0), ef(59)]))
    struct.pack_into("<I", d, 0x2B8, struct.unpack_from("<I", d, 0x2C4)[0] + 10)
    with pytest.raises(x.ex.NaoSei):
        x.da_ficha(None, "a", bytes(d), NUNCA)


def test_consertos():
    assert x.do_feitico(None, "effhist1", [ef(111, "00cwyut2"), ef(111, "outro")], NUNCA) == [ef(111, "Z0CWYUT2"), ef(111, "outro")]
    assert x.do_feitico(None, "ohdmask", [ef(12, p1=12), ef(39, p1=1)], NUNCA) == [ef(12), ef(39, p1=1)]
    assert x.do_feitico(None, "outro", [ef(12, p1=12), ef(0)], NUNCA) == [ef(12, p1=12)]


def test_textos_uma_vez_so():
    casos = ["(Salvamento contra Feitiço para sofrer 2d8 de dano em vez de morrer)", "A pedra causa 1d4 de dano a seu alvo. As pedras são consideradas armas +1 ao determinar se atinge, mas sem bônus."]
    for (_, _, velho, novo), t, fim in zip(x.TEXTO, casos, ["sofrer 2d8+1 de dano em vez de morrer)", "a seu alvo."]):
        r = velho.sub(novo, t)
        assert r.endswith(fim) and not velho.search(r)


def test_eff_sem_dono(tmp_path):
    (tmp_path / "t.2da").write_text('1 "CITADO"')
    over = {f"{n}.eff": None for n in ("solto", "citado", "usado", "nosave")} | {"t.2da": tmp_path / "t.2da"}
    b = SimpleNamespace(eff=dict.fromkeys(("solto", "citado", "usado", "nosave", "dobif")), l=SimpleNamespace(over=over))
    assert x.orfaos(b, {"usado"}, {"nosave"}) == {"solto"}


def test_o_eff_que_so_o_183_chama_tem_dono():
    """31/12, leva 19: o 2780 apagou o UVQ71M, que da +1 de acerto com arma leve na mao, porque o 183 nao contava como quem chama .eff"""
    import feiticos_repetidos as fr
    import itens_repetidos as ir
    import poderes_vazios as pv
    chamam = {op for op, x in pv.QUE_CITAM.items() if x == "eff"}
    assert 183 in chamam and chamam <= fr.POR_EFF and all(ir.RECURSO.get(op) == ("eff",) for op in chamam)
