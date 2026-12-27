#!/usr/bin/env python3
"""so_acrescimo.py - P31: nenhum dialogo original perdeu ou trocou fala depois dos nossos mods (so le).

Compara o jogo com uma foto de antes: cada estado que existia continua no mesmo lugar, com o mesmo numero de texto, e nenhuma resposta sumiu.
Tambem le os nossos .d: comando que troca fala (REPLACE_SAY, REPLACE, ALTER_TRANS com REPLY) reprova.
Uso: python3 ferramentas/so_acrescimo.py JOGO --antes FOTO [--mods mods]
Saida 1 = algo original mudou.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

# ALTER_TRANS so passa se mexe apenas em condicao, acao ou destino, sem tocar no texto da resposta (os consertos de conversa da P174); forma que nao sei ler reprova
SEM_TEXTO = r"\s+\S+\s+BEGIN[\d\s]*END\s+BEGIN[\d\s]*END\s+BEGIN(?:\s+(?:TRIGGER|ACTION|EPILOGUE)\s+~[^~]*~)+\s+END\b"
PROIBIDO = re.compile(r"\b(REPLACE_SAY|REPLACE\s+~|ALTER_TRANS(?!" + SEM_TEXTO + r")|STRING_SET\s+\d|DELETE_STATE)", re.I)


def estados(d):
    """[(numero do texto, [numero do texto de cada resposta])]"""
    if d[:4] != b"DLG ":
        return []
    n, o, nt, ot = struct.unpack_from("<IIII", d, 8)
    out = []
    for i in range(n):
        fala, t0, q = struct.unpack_from("<iII", d, o + 16 * i)
        out.append((fala, [struct.unpack_from("<Ii", d, ot + 32 * t)[1] if struct.unpack_from("<I", d, ot + 32 * t)[0] & 1 else -1
                           for t in range(t0, min(t0 + q, nt))]))
    return out


def mudou(antes, depois):
    """[o que o original perdeu]"""
    out = []
    for i, (fala, resp) in enumerate(antes):
        if i >= len(depois):
            out.append(f"estado {i} sumiu")
        elif depois[i][0] != fala:
            out.append(f"estado {i}: fala {fala} -> {depois[i][0]}")
        elif falta := [r for r in set(resp) - set(depois[i][1]) if r >= 0]:
            out.append(f"estado {i}: sumiu a resposta {falta}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--antes", type=Path, required=True)
    ap.add_argument("--mods", type=Path, default=Path(__file__).resolve().parent.parent / "mods")
    a = ap.parse_args(argv)
    ruim = [f"{f.name}: {m[0]}" for f in a.mods.rglob("*") if f.suffix.lower() in (".d", ".tpa", ".tp2", ".tph")
            for m in PROIBIDO.finditer(re.sub(r"//.*", "", f.read_text(encoding="utf-8", errors="replace"))) if f.suffix.lower() == ".d" or m[0].upper() != "REPLACE ~"]
    x, y = Leitor(a.antes), Leitor(a.jogo)
    nomes = x.nomes("dlg")
    # o EET_end junta num arquivo so as conversas que cada companheiro tem em cada jogo: fala que mudou de arquivo nao sumiu
    todas = {t for n in y.nomes("dlg") for fala, resp in estados(y.ler(n, "dlg")) for t in (fala, *resp)}
    juntas = 0
    for n in nomes:
        antes = estados(x.ler(n, "dlg"))
        if m := mudou(antes, estados(y.ler(n, "dlg"))):
            falta = {t for fala, resp in antes for t in (fala, *resp) if t >= 0} - todas
            juntas += not falta
            ruim += [f"{n}: {t}" for t in m] if falta else []
    print(*ruim[:20], sep="\n")
    print(f"{juntas} dialogo(s) com as falas mudadas de arquivo, nenhuma perdida")
    print(f"{len(nomes)} dialogos de antes conferidos; {len(ruim)} coisa(s) original(is) mudada(s)")
    return int(bool(ruim) or not nomes)


if __name__ == "__main__":
    sys.exit(main())
