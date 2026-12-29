"""P322 e P336: a comparacao da prova da Escultura de Feitico (29/12/2026)"""
import provar_escultura as e


def certo(g):
    return "\n".join(f"esculpe-{'dado 1 4 6' if est == e.DADO else f'tempo 1 {op} 600'} {n}" for n, (_, est, _, quer) in e.CASOS[g].items() for op in quer)


def test_comparar():
    bom = {"um": certo("um"), "dois": certo("dois"), "um-outra": "", "dois-outra": ""}
    assert e.comparar(bom)[0] == 0
    assert e.comparar({})[0] == 2
    assert e.comparar({**bom, "um": certo("um").replace("esculpe-tempo 1 84 600 MENOR", "")})[0] == 1
    assert e.comparar({**bom, "um-outra": "esculpe-tempo 1 30 600 FOGO"})[0] == 1


def test_trocada():
    b = bytearray(0x72 + 48)
    b[0x6A] = 0x72
    b[0x72:0x74], b[0x72 + 8], b[0x72 + 20:0x72 + 27] = b"\x48\x01", 223, b"SPWI114"
    n = e.trocada(b, "SPWI204", 222)
    assert n[0x72 + 8] == 222 and n[0x72 + 20:0x72 + 28] == b"SPWI204\0" and len(n) == len(b)
