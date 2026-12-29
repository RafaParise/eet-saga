#!/usr/bin/env python3
"""poderes_vazios.py JOGO - todo efeito que aplica um arquivo .eff ou lanca um feitico cita um que existe, e nenhum poder de um dano so tem dano zero. So le, ~5 s. saida 0 = certo; 1 = falta algum.
Conserto: componente 2260.
Sem o arquivo o poder nao faz nada (aura da salamandra, IWIN996), ou derruba o jogo no 248 com o 4 ligado (Golpe Estonteante, 29/12/2026).
No dano zero: ao lado de outro dano do mesmo tipo e marca (interrompe conjuracao), e no feitico B da carga estatica (333) os dados vem dela; so o resto reprova.
Os de fabrica, iguais no jogo original e sem fonte que diga o que fariam, estao em DE_FABRICA: aparecem na conta, nao reprovam."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

QUE_CITAM = {**dict.fromkeys((177, 183, 248, 249, 272, 283), "eff"), **dict.fromkeys((146, 147, 148, 232, 326, 402), "spl")}
DE_FABRICA = {("spin840.spl", "golada01"), ("ohsmode1.spl", "ohstory"), ("ohsmode4.spl", "ohstory"), ("k#rest.spl", "ohstory"),
              ("sw1h43.itm", "sw1h43"), ("sw1h46.itm", "sw1h46"), ("sw1h48.itm", "sw1h48")}  # 1% de chance de lancar um feitico que jogo nenhum tem
SEM_DANO = {"misc7n.itm"}  # Vara de Raios do BG2: igual no jogo original


def citados(b, quais=None):
    """[(efeito, arquivo citado)] de uma magia ou item"""
    if len(b) < 0x72:
        return []
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    es = [(struct.unpack_from("<H", b, o)[0], b[o + 20:o + 28].split(b"\0")[0].decode("latin-1").lower()) for o in range(oe, len(b) - 47, 48)]
    return [(op, r) for op, r in es if (op in quais if quais else op in QUE_CITAM and r)]


def dano_zero(b):
    """tem dano sem numero nem dados, e nenhum outro dano do mesmo tipo com numero"""
    if len(b) < 0x72:
        return False
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    d = [(*struct.unpack_from("<ii", b, o + 4), *struct.unpack_from("<ii", b, o + 28)) for o in range(oe, len(b) - 47, 48) if b[o:o + 2] == b"\x0c\0"]
    cheio = {tipo >> 16 for fixo, tipo, n, lados in d if fixo or n and lados or tipo & 0xFFFF}
    return any(tipo >> 16 not in cheio for _, tipo, _, _ in d)


def vazios(jogo):
    """os arquivos cujo dano e zero"""
    l = Leitor(jogo)
    carga = {n.lower() + "b" for n in l.nomes("spl") if any(op == 333 for op, _ in citados(l.ler(n, "spl") or b"", {333}))}
    return sorted(f"{n.lower()}.{t}" for t in ("spl", "itm") for n in l.nomes(t) if n.lower() not in carga and dano_zero(l.ler(n, t) or b""))


def faltas(jogo):
    l = Leitor(jogo)
    ha, out = {(n.lower(), t) for t in ("eff", "spl") for n in l.nomes(t)}, []
    for t in ("spl", "itm"):
        for n in sorted(l.nomes(t)):
            out += [(f"{n.lower()}.{t}", op, r) for op, r in citados(l.ler(n, t) or b"") if (r, QUE_CITAM[op]) not in ha]
    return out, len(ha)


def main(jogo):
    f, n = faltas(jogo)
    ruins = [x for x in f if (x[0], x[2]) not in DE_FABRICA]
    for a, op, r in ruins:
        print(f"{a}: o efeito {op} cita {r}.{QUE_CITAM[op]}, que nao existe")
    zero = [x for x in vazios(jogo) if x not in SEM_DANO]
    print(*[f"{x}: dano zero" for x in zero], sep="\n", end="\n" if zero else "")
    print(f"{n} arquivos .eff e .spl no jogo; {len(ruins)} citado(s) que falta(m); {len(zero)} com dano zero; {len(f) - len(ruins)} de fabrica")
    return bool(ruins or zero) or not n


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
