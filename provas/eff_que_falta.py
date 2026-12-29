#!/usr/bin/env python3
"""eff_que_falta.py - efeito 248/249 (golpe com efeito) que cita um .eff inexistente: com o 4 ligado no segundo parametro o jogo CAI ao lancar (CGameEffectMeleeEffect::ApplyEffect le zero); sem ela, o golpe nao faz nada. (univo-core, 29/12/2026)
Le toda magia e todo item da copia (override e BIF), so leitura. Uso: python3 eff_que_falta.py COPIA [--tudo]   sem --tudo, so os da pasta override
Saida 0 = nenhum; 1 = ha algum."""
import argparse, os, struct, sys
from pathlib import Path


def efeitos(b):
    """(deslocamento, 48 bytes) de cada efeito de SPL V1 / ITM V1"""
    if b[:8] not in (b"SPL V1  ", b"ITM V1  ") or len(b) < 0x72:
        return
    ini, fim = struct.unpack_from("<I", b, 0x6A)[0], len(b)
    for o in range(ini, fim - 47, 48):
        yield o, b[o:o + 48]


def faltas(nome, b, existe):
    for o, e in efeitos(b):
        op = struct.unpack_from("<H", e)[0]
        if op in (248, 249):
            res = e[20:28].split(b"\0")[0].decode("latin1").lower()
            if not res or not existe(res):
                yield nome, op, res, struct.unpack_from("<i", e, 8)[0], e[2], o


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--tudo", action="store_true")
    a = ap.parse_args(argv)
    sys.path.insert(0, os.environ.get("EET_FERRAMENTAS", str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")))
    from lojas_itens import Leitor
    l = Leitor(a.copia)

    def existe(r):
        try:
            return bool(l.ler(r, "eff"))
        except Exception:
            return False
    nomes = {(p.stem.lower(), p.suffix.lower()[1:]) for p in (a.copia / "override").iterdir() if p.suffix.lower() in (".spl", ".itm")}
    if a.tudo:
        nomes |= {(n, t) for t in ("spl", "itm") for n in l.nomes(t)}
    n = 0
    for nome, t in sorted(nomes):
        for f in faltas(f"{nome}.{t}", l.ler(nome, t), existe):
            n += 1
            print("%s op %d cita %r.eff, segundo parametro %d (%s), alvo %d" % (f[0], f[1], f[2], f[3], "CAI" if f[3] & 4 else "nao faz nada", f[4]))
    print(len(nomes), "arquivos lidos;", n, "faltas")
    return bool(n)


if __name__ == "__main__":
    sys.exit(main())
