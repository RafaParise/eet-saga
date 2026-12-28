#!/usr/bin/env python3
"""textos_convertidos.py COPIA [--conferir] - os .tra que um mod converteu para UTF-8 ficam no lugar quando o WeiDU o tira e repoe.

O HANDLE_CHARSETS grava banter-soa.tra por cima do original. Ao desinstalar, o WeiDU devolve o original como BANTER-SOA.TRA: no Linux e outro arquivo, o mod
nao acha as falas ao voltar e cai (banterpack), ou volta sem texto (mapa-mundi). Foi a parada da leva de 28/12, 3h53. Aqui essas linhas saem do UNINSTALL do mod:
o texto convertido e a marca fl#utf8.mrk ficam, e a volta nao converte de novo. So numa _prova-*. Rodar de novo nao muda nada.
--conferir: 1 se algum texto que existia antes sumiu ou ficou vazio (o instalar_na_prova.sh confere depois de cada instalacao). Desfazer: UNINSTALL.N.antes-tra ao lado.
"""
import json
import re
import sys
from pathlib import Path


def alvos(c):
    """{UNINSTALL do mod que converteu textos: linhas dos .tra e das marcas}"""
    out = {}
    for q in list(c.glob("*/[Bb]ackup/*/UNINSTALL.*")) + list(c.glob("weidu_external/backup/*/*/UNINSTALL.*")) + list(c.glob("weidu_external/*/backup/*/UNINSTALL.*")):
        if not re.fullmatch(r"UNINSTALL\.\d+", q.name):
            continue
        t = q.read_text(encoding="utf-8", errors="surrogateescape")
        if "fl#utf8" in t.lower():
            # so o que mora na pasta do proprio mod: o worldmap/map_mods_*_trans.tra e montado na instalacao e, se ficasse, repetia a cada volta (univo-core)
            casa = (q.relative_to(c).parts[0].lower() + "/", "weidu_external/")
            out[q] = [x for x in t.splitlines() if re.search(r"\.(tra|mrk)$", x.strip(), re.I) and x.strip().replace("\\", "/").lower().startswith(casa)]
    return out


def main(argv):
    c = Path(argv[0]).resolve()
    if not c.name.startswith("_prova-"):
        print("so numa copia _prova-*"); return 2
    guarda = c / ".textos-convertidos.json"
    if "--conferir" in argv:
        if not guarda.exists():
            print("sem lista: nada a conferir"); return 0
        ruim = [x for x in json.loads(guarda.read_text(encoding="utf-8")) if not (c / x).is_file() or not (c / x).stat().st_size]
        print(len(ruim), "texto(s) sumidos", *ruim[:5]); return 1 if ruim else 0
    a = alvos(c)
    if not guarda.exists():
        pastas, tem = {}, set()
        for x in {x.strip().replace("\\", "/") for l in a.values() for x in l}:
            d = c / Path(x.lower()).parent
            nomes = pastas.setdefault(d, {f.name for f in d.iterdir()} if d.is_dir() else set())
            if Path(x).name.lower() in nomes and "fl#utf8" not in x.lower():
                tem.add(x.lower())
        guarda.write_text(json.dumps(sorted(tem)), encoding="utf-8"); print(len(tem), "textos a vigiar")
    for q, linhas in a.items():
        if not linhas:
            continue
        g = q.with_name(q.name + ".antes-tra")
        d = q.read_bytes()
        if not g.exists():
            g.write_bytes(d)
        fora = {x.encode("utf-8", "surrogateescape").strip() for x in linhas}
        q.write_bytes(b"".join(x for x in d.splitlines(True) if x.strip() not in fora))
        print(q.relative_to(c), len(linhas), "linhas fora")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or "-h" in sys.argv:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
