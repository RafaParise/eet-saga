#!/usr/bin/env python3
"""provar_remendo_tinta.py - instala o tinta_original.tph (ou o tinta_do_texto.tph) com o WeiDU de verdade num jogo em miniatura e confere item a item (não escreve no jogo lido)

A miniatura mora numa pasta nova: chitin.key e data são atalhos, dialog.tlk é cópia, override tem só os itens do remendo.
Confere: tinta, brilho fixo e brilho que pulsa iguais aos do jogo comprado (sem --originais: só a parte que o remendo diz mudou, e para a tinta que ele diz); cabeçalho, golpes e os outros efeitos iguais aos de antes; instalar de novo não muda nada; desinstalar devolve o byte.

Uso: python3 provar_remendo_tinta.py JOGO TPH PASTA_NOVA --ferramentas PASTA [--originais PASTA...]
Saída 0 = provado; 1 = algo diferente; 2 = não deu para montar.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import cobertura_bonecos as cob
import cor_e_figura as cf


def partido(b):
    """(cabeçalho sem os números de efeito, golpes sem o índice de efeito, efeitos de uso fora 7/8/9, efeitos dos golpes)"""
    oh, nh, oe, ie, ne = struct.unpack_from("<IHIHH", b, 0x64)
    cab = b[:0x64]
    ef = [b[oe + 48 * i:oe + 48 * i + 48] for i in range((len(b) - oe) // 48)]
    golpes, dos = [], []
    for i in range(nh):
        h = bytearray(b[oh + 56 * i:oh + 56 * i + 56])
        n, k = struct.unpack_from("<HH", h, 0x1E)
        dos.append(ef[k:k + n])
        h[0x20:0x22] = b"\0\0"
        golpes.append(bytes(h))
    return cab, golpes, [e for e in ef[ie:ie + ne] if struct.unpack_from("<H", e)[0] not in (7, 8, 9)], dos


def esperado(texto, n, antes):
    """os brilhos do item depois do remendo: tinta trocada numa parte (ALTER_EFFECT) ou acrescentada (ADD_ITEM_EQEFFECT); None = o remendo não diz"""
    bloco = re.search(rf"COPY_EXISTING ~{re.escape(n)}\.itm~.*?BUT_ONLY", texto, re.S)
    novas = re.findall(r"ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 probability1 = 100 parameter1 = (\d+) parameter2 = (\d+) END", bloco[0]) if bloco else []
    if novas:
        return [x for x in antes if x[0] != 7] + [(7, int(t), int(lugar), 1, 2) for t, lugar in novas]
    m = re.search(rf"COPY_EXISTING ~{re.escape(n)}\.itm~.*?match_opcode = 7 (?:match_parameter1 = (\d+) )?match_parameter2 = (\d+) parameter1 = (\d+) END", texto, re.S)
    # match_parameter1 = a cor antiga: outra cor ali foi posta depois, e fica (31/12)
    return m and [(op, int(m[3]) if op == 7 and lugar == int(m[2]) and m[1] in (None, str(v)) else v, lugar, *r) for op, v, lugar, *r in antes]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("tph", type=Path)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--ferramentas", type=Path, required=True)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    o = ap.parse_args(argv)
    if o.pasta.exists():
        print("a pasta da miniatura já existe: dê uma nova", file=sys.stderr)
        return 2
    texto = o.tph.read_text(encoding="utf-8")
    itens = re.findall(r"FILE_EXISTS_IN_GAME ~([^~]+)\.itm~", texto)
    j = cob.Jogo(o.jogo, o.ferramentas)
    antes = {n: j.pega(n, cob.ITM) for n in itens}
    m = o.pasta
    (m / "override").mkdir(parents=True)
    (m / "tinta").mkdir()
    for x in ("chitin.key", "data"):
        (m / x).symlink_to((o.jogo / x).resolve())
    tlks = [str(p.relative_to(o.jogo)) for p in o.jogo.glob("lang/*/dialog*.tlk") if p.parent.name.lower() == "pt_br"]
    for x in ("dialog.tlk", *tlks, "engine.lua", "weidu.conf"):
        if (o.jogo / x).is_file():
            (m / x).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(o.jogo / x, m / x)
    if tlks:  # com uma pasta de idioma só, o WeiDU não acha nem ela
        (m / "lang/en_US").mkdir(exist_ok=True)
        shutil.copyfile(o.jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    for n, b in antes.items():
        (m / "override" / (j.k.ov[f"{n}.ITM"].name if f"{n}.ITM" in j.k.ov else f"{n.lower()}.itm")).write_bytes(b)  # o nome de verdade: o WeiDU do Linux grava em minúsculas
    shutil.copyfile(o.tph, m / "tinta/tinta_original.tph")
    (m / "tinta/tinta.tp2").write_text('BACKUP ~tinta/backup~\nAUTHOR ~univo~\nBEGIN ~tinta original~\nINCLUDE ~tinta/tinta_original.tph~\n', encoding="utf-8")

    def weidu(modo):
        r = subprocess.run([str(o.jogo / "weidu"), "tinta/tinta.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=m, capture_output=True, text=True, errors="replace", timeout=90, stdin=subprocess.DEVNULL)
        certo = "SUCCESSFULLY " + ("REMOVED" if "un" in modo else "INSTALLED") in r.stdout  # ele devolve 0 até em FATAL ERROR
        if not certo:
            print(r.stdout[-1500:], r.stderr[-500:], sep="\n", file=sys.stderr)
        return not certo

    def le():
        d = {}
        for p in (m / "override").iterdir():
            if p.stem.upper() in d:
                raise SystemExit(f"dois arquivos com o mesmo nome: {p.name}")
            d[p.stem.upper()] = p.read_bytes()
        return {n: d[n.upper()] for n in itens}

    if weidu("--force-install"):
        return 1
    depois, erros = le(), []
    comprados = [cob.Jogo(p, o.ferramentas) for p in o.originais]
    for n in itens:
        if partido(antes[n]) != partido(depois[n]):
            erros.append(f"{n}: mudou algo além de tinta e brilho")
        la = [esperado(texto, n, cf.brilhos(antes[n]))] if not comprados else [cf.brilhos(c.pega(n, cob.ITM)) for c in comprados if n in c.nomes(cob.ITM)]
        if (cf.brilhos(depois[n]) if comprados else sorted(cf.brilhos(depois[n]))) not in (la if comprados else [sorted(x or []) for x in la]):  # efeito novo entra em qualquer lugar da lista
            erros.append(f"{n}: tinta ou brilho {cf.brilhos(depois[n])}, esperado {la}")
    if weidu("--force-install") or le() != depois:
        erros.append("instalar de novo mudou o resultado")
    if weidu("--force-uninstall") or le() != antes:
        erros.append("desinstalar não devolveu os itens de antes")
    print(f"{len(itens)} itens, {len(erros)} erros", *erros, sep="\n")
    return int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
