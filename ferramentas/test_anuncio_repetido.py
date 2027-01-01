import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anuncio_repetido as a  # noqa: E402


def spl(*efs):
    """feitico minimo: um degrau com estes (opcode, parametro 1, recurso)"""
    b = bytearray(0x72 + 0x28)
    b[:8] = b"SPL V1  "
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 0x28)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for op, p1, rec in efs:
        e = bytearray(0x30)
        struct.pack_into("<HBBi", e, 0, op, 1, 0, p1)
        e[20:20 + len(rec)] = rec.encode()
        b += e
    return bytes(b)


class Falso:
    def __init__(self, **r):
        self.r = {k.replace("__", "."): v for k, v in r.items()}

    def nomes(self, ext):
        return [k.split(".")[0] for k in self.r if k.endswith("." + ext)]

    def ler(self, n, ext):
        return self.r[f"{n}.{ext}"]


def tabela(*celulas):
    return ("2DA V1.0\n****\n 1 2 3\n" + "\n".join(f"ABILITY{i} " + " ".join(c) for i, c in enumerate(celulas))).encode()


def test_frase_em_poder_repetido_e_acusada_ate_por_dentro():
    l = Falso(clabx__2da=tabela(("AP_DIRETO", "AP_DIRETO", "****"), ("AP_FORA", "AP_FORA", "AP_FORA")),
              direto__spl=spl((139, 77, "")), fora__spl=spl((146, 0, "DENTRO")), dentro__spl=spl((139, 88, "")))
    assert a.medir(l) == (2, [("clabx", "direto", 2, "direto", 77), ("clabx", "fora", 3, "dentro", 88)])


def test_uma_vez_so_poder_mudo_e_tabela_que_nao_e_de_classe_passam():
    l = Falso(clabx__2da=tabela(("AP_UMA", "****", "****"), ("AP_MUDO", "AP_MUDO", "AP_SUMIU"), ("GA_UMA", "GA_UMA", "AP_SUMIU")),
              outra__2da=tabela(("AP_UMA", "AP_UMA", "AP_UMA")), uma__spl=spl((139, 77, "")), mudo__spl=spl((54, 1, "")))
    assert a.medir(l) == (2, [])


def test_feitico_que_se_lanca_nao_trava():
    assert a.frases(Falso(eu__spl=spl((146, 0, "EU"), (139, 5, ""))), "eu") == {("eu", 5)}
