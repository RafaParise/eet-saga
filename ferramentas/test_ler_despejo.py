"""python3 -m pytest -q ferramentas/test_ler_despejo.py"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ler_despejo as ld  # noqa: E402


def ficha(mapa):
    d = bytearray(ld.TAMANHO)
    struct.pack_into("<ii", d, ld.POSICAO, 1522, 1662)
    struct.pack_into("<Q", d, ld.MAPA, mapa)
    d[ld.NOME:ld.NOME + 6], d[ld.CASA:ld.CASA + 6], d[ld.CONVERSA:ld.CONVERSA + 7] = b"Anomen", b"AR0406", b"ANOMENJ"
    return bytes(d)


def test_diz_quem_e_e_se_tem_mapa():
    assert ld.pessoa(ficha(0)) == "Anomen (1522, 1662) SEM MAPA, area de casa AR0406, conversa ANOMENJ"
    assert "no mapa" in ld.pessoa(ficha(1))


def test_resumo_junta_pilha_e_pessoas_sem_repetir():
    x = f"lixo\n#0  0x0000556e in CGameSprite::Select() ()\nPESSOA 0 rdi {ficha(0).hex()}\nPESSOA 0 rdi {ficha(0).hex()}\n"
    assert ld.resumo(x) == ["#0  CGameSprite::Select() ()", "quadro 0, rdi: Anomen (1522, 1662) SEM MAPA, area de casa AR0406, conversa ANOMENJ"]
