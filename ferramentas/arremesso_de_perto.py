#!/usr/bin/env python3
"""arremesso_de_perto.py - P341: a arma de arremesso usada de perto esta como o componente 2330 deixa (so le).

Uso: python3 ferramentas/arremesso_de_perto.py JOGO      saida 0 = tudo certo; 1 = lista o que falta; 2 = nao deu para ler
Confere em 100% dos itens: a marca em toda arma que se arremessa e golpeia com ataque a mais, uma vez so, e em nenhuma outra; os dois estados sem outro dono no jogo inteiro (magia, item e .eff);
os dois feiticos, efeito por efeito; os doze blocos de cada roteiro de campanha; o texto das tres pericias e o do item que promete ataque adicional.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from medir_classes import ler_2da  # noqa: E402

NOMES = ("UV_ARREMESSO", "UV_DE_PERTO")
ROTEIROS = ("baldur", "baldur25", "bdbaldur")
PERICIAS = ("DAGGER", "WARHAMMER", "AXE")
FRASE = "só valem no arremesso"


def vestir(d):
    """[(efeito, alvo, p1, p2, tempo, especial)] do que vale por estar na mao"""
    e, i, n = struct.unpack_from("<IHH", d, 0x6A)
    return [(*struct.unpack_from("<HB", d, p), *struct.unpack_from("<ii", d, p + 4), d[p + 12], struct.unpack_from("<i", d, p + 44)[0]) for p in range(e + 48 * i, e + 48 * (i + n), 48) if p + 48 <= len(d)]


def devia(d):
    """a arma se arremessa E golpeia, e da ataque a mais por estar na mao"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    tipos = {d[o + 56 * i] for i in range(n)}
    return {1, 2} <= tipos and any(x[0] == 1 and x[2] > (1 if x[3] == 1 else 0) for x in vestir(d))


def faltas_do_item(d, marca):
    if d[:4] != b"ITM " or len(d) < 0x72:
        return []
    tem, certo = [x for x in vestir(d) if x[0] == 328 and x[3] == marca], [(328, 1, 0, marca, 2, 1)] if devia(d) else []
    return [] if tem == certo else [f"marca {tem}, e o certo e {certo}"]


def donos(l, estados):
    """{estado: arquivos que o poem por 328}"""
    out = {e: set() for e in estados}
    for ext in ("spl", "itm"):
        for n in l.nomes(ext):
            d = l.ler(n, ext)
            if len(d) >= 0x72:
                for p in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 47, 48):
                    if d[p:p + 2] == b"\x48\x01" and (e := struct.unpack_from("<i", d, p + 8)[0]) in out:
                        out[e].add(f"{n}.{ext}")
    for n in l.nomes("eff"):
        d = l.ler(n, "eff")
        if len(d) == 272 and struct.unpack_from("<I", d, 0x10)[0] == 328 and (e := struct.unpack_from("<i", d, 0x20)[0]) in out:
            out[e].add(f"{n}.eff")
    return out


def feitico(d):
    """[(efeito, alvo, p1, p2, tempo, segundos, chance, recurso, especial)] da unica habilidade"""
    if len(d) < 0x9A or struct.unpack_from("<H", d, 0x68)[0] != 1 or len(d) != 0x9A + 48 * struct.unpack_from("<H", d, 0x90)[0]:
        return None
    return [(*struct.unpack_from("<HB", d, p), *struct.unpack_from("<ii", d, p + 4), d[p + 12], struct.unpack_from("<I", d, p + 14)[0], d[p + 18], res(d[p + 20:p + 28]).lower(), struct.unpack_from("<i", d, p + 44)[0]) for p in range(0x9A, len(d), 48)]


def certos(perto):
    tira = (321, 2, 0, 0, 1, 0, 100, "uvperto", 0)
    return {"uvperto": [tira, (1, 2, -1, 0, 0, 14, 100, "", 0), (328, 2, 0, perto, 0, 12, 100, "", 1)], "uvlonge": [tira]}


def faltas(pasta):
    l, fora = Leitor(pasta), []
    linhas = [x.split() for x in (l.ler("splstate", "ids") or b"").decode("latin-1").splitlines()]
    achou = [[int(x[0], 0) for x in linhas if len(x) == 2 and x[1] == n] for n in NOMES]
    if any(len(x) != 1 for x in achou):
        return [f"splstate.ids: {NOMES} com os numeros {achou}"]
    marca, perto = achou[0][0], achou[1][0]
    fora += [f"splstate.ids: o estado {e} tem {k} nomes" for e in (marca, perto) if (k := sum(x[:1] == [str(e)] for x in linhas)) != 1]
    marcadas = set()
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        fora += [f"{n}.itm: {x}" for x in faltas_do_item(d, marca)]
        if d[:4] == b"ITM " and len(d) >= 0x72 and devia(d):
            marcadas.add(f"{n}.itm")
            r = struct.unpack_from("<i", d, 0x54)[0]
            if r > 0 and re.search(r"ataque adicional por rodada(?! ao arremessar)", l.txt(r) or ""):
                fora.append(f"{n}.itm: o texto promete o ataque a mais tambem de perto")
    if not marcadas:
        fora.append("nenhuma arma de arremesso achada: a leitura nao vale")
    quem = donos(l, (marca, perto))
    fora += [f"o estado {e} tambem e de {sorted(quem[e] - certo)[:6]}" for e, certo in ((marca, marcadas), (perto, {"uvperto.spl"})) if quem[e] - certo]
    fora += [f"{n}.spl: {tem}, e o certo e {certo}" for n, certo in certos(perto).items() if (tem := feitico(l.ler(n, "spl"))) != certo]
    for n in ROTEIROS:
        if d := l.ler(n, "bcs"):
            k = {x: d.count(b'"' + x + b'"') for x in (b"UVPERTO", b"UVLONGE")}
            if set(k.values()) != {6}:
                fora.append(f"{n}.bcs: {k}, e o certo e 6 de cada")
    p = ler_2da(l.ler("weapprof", "2da").decode("latin-1"))[1]
    return fora + [f"o texto da pericia {r} fala do arremesso {k} vez(es)" for r in PERICIAS if (k := (l.txt(int(p[r]["DESC_REF"])) or "").count(FRASE)) != 1]


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1 or not Path(a[0], "chitin.key").is_file():
        print(__doc__)
        return 2
    f = faltas(a[0])
    print("\n".join(f[:60] + [f"{len(f)} falta(s)"]))
    return int(bool(f))


if __name__ == "__main__":
    raise SystemExit(main())
