#!/usr/bin/env python3
"""onde_estao.py DESTINO [PREFIXO]: em cada save de uma prova (s1 e s0), a posicao e se esta invisivel cada bicho nosso; e a area. So le."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_detectar as d  # noqa: E402
import provar_resistencias as q  # noqa: E402
import provar_risco as r  # noqa: E402


def onde(save, prefixo="uvq"):
    out = {}
    for nome, ar in r.pi.area(next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, t = struct.unpack_from("<II", ar, z + 0x88)
                f = ar[c:c + t]
                if (eu := q.v.c.txt(f[0x280:0x2A0]).lower()).startswith(prefixo):
                    out[eu] = (nome, *struct.unpack_from("<HH", ar, z + 0x20), "invisivel" if d.efeitos(f, 20) else "")
    return out


if __name__ == "__main__":
    ss = {struct.unpack_from("<I", q.v.gam_de(s).read_bytes(), 8)[0]: s for x in ("s1", "s0") for s in Path(sys.argv[1]).glob(f"{x}/000000001-*")}
    for t in sorted(ss):
        print(t - min(ss), *(f"{n}:{v[1]}.{v[2]}{'*' if v[3] else ''}" for n, v in sorted(onde(ss[t], *sys.argv[2:3]).items())))
