#!/usr/bin/env python3
"""consertar_tlk_eet.py - devolve ao pt_BR o texto do BG1 que o EET gravou no idioma errado (achado em 22/12/2026).

O EET poe os textos do BG1 a partir da posicao 200.000 do dialog.tlk. Na instalacao "em pt_BR" ele leu o BG1 em portugues, mas gravou
no lang/en_US/dialog.tlk (271.678 textos); o lang/pt_BR ficou so com o BG2 (103.599) e 23.406 falas do BG1 apontavam para texto
inexistente. O jogo abria normalmente: so o menu nao prova nada. Conserto: pt_BR = pt_BR + en_US[fim do pt_BR:].
No dialogf.tlk (falas no feminino) entra a forma feminina do BG:EE em pt_BR, quando o texto da posicao e o do BG1.

Tem de rodar ANTES dos mods: eles escrevem no fim do pt_BR e pegariam as posicoes 103.599+, que ja tem dono no en_US.
Uso (simulacao por padrao):
  python3 ferramentas/consertar_tlk_eet.py PASTA_DO_JOGO [--bgee PASTA_BGEE_PT] [--aplicar | --desfazer | --conferir]
--conferir: conta as falas (.dlg do override) que apontam para fora do dialog.tlk pt_BR; saida 1 se houver.
Saida 0 = ok; 1 = reprovado; 2 = nao da para consertar esta pasta.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

INICIO_BG1 = 200000
LIMITE = 1000000  # o proprio BG2:EE tem uma referencia de teste absurda (OHBNOOB.DLG, 1007699)
COPIA = ".antes-conserto-tlk"


def ler(caminho):
    """(lingua, [(cabecalho de 18 bytes, texto em bytes)]) de um TLK V1."""
    d = Path(caminho).read_bytes()
    if d[:8] != b"TLK V1  ":
        raise ValueError(f"{caminho}: nao e TLK V1")
    lingua, total, inicio = struct.unpack_from("<HII", d, 8)
    out = []
    for i in range(total):
        p = 18 + 26 * i
        desloc, tam = struct.unpack_from("<II", d, p + 18)
        out.append((d[p:p + 18], d[inicio + desloc:inicio + desloc + tam]))
    return lingua, out


def gravar(caminho, lingua, entradas):
    tabela, textos, desloc = bytearray(), bytearray(), 0
    for cab, texto in entradas:
        tabela += cab + struct.pack("<II", desloc, len(texto))
        textos += texto
        desloc += len(texto)
    novo = Path(str(caminho) + ".tmp")
    novo.write_bytes(struct.pack("<8sHII", b"TLK V1  ", lingua, len(entradas), 18 + len(tabela)) + tabela + textos)
    novo.replace(caminho)


def fora_do_tlk(pasta):
    """(falas, falas fora do TLK pt_BR, exemplos) dos .dlg do override."""
    total_tlk = struct.unpack_from("<I", (Path(pasta) / "lang/pt_BR/dialog.tlk").read_bytes()[:18], 10)[0]
    falas, fora, ex = 0, 0, []
    for f in sorted((Path(pasta) / "override").iterdir()):
        if f.suffix.lower() != ".dlg":
            continue
        d = f.read_bytes()
        if d[:4] != b"DLG ":
            continue
        ne, oe, nt, ot = struct.unpack_from("<IIII", d, 8)
        refs = [struct.unpack_from("<I", d, oe + 16 * i)[0] for i in range(ne)]
        for i in range(nt):
            bandeiras, ref = struct.unpack_from("<II", d, ot + 32 * i)
            if bandeiras & 1:
                refs.append(ref)
        refs = [r for r in refs if r < LIMITE]
        ruins = [r for r in refs if r >= total_tlk]
        falas, fora = falas + len(refs), fora + len(ruins)
        if ruins and len(ex) < 5:
            ex.append((f.name, ruins[0]))
    return falas, fora, ex


def com_mods(pasta):
    """Mods alem do Fixpack e do EET no WeiDU.log."""
    log = Path(pasta) / "WeiDU.log"
    nomes = re.findall(r"^~([^/~]+)", log.read_text(errors="replace"), re.M) if log.is_file() else []
    return sorted({n.upper() for n in nomes} - {"EEFIXPACK", "EET"})


def consertar(pasta, bgee, aplicar):
    lang = Path(pasta) / "lang"
    l_pt, pt = ler(lang / "pt_BR/dialog.tlk")
    _l, en = ler(lang / "en_US/dialog.tlk")
    if len(pt) > INICIO_BG1:
        print(f"nada a fazer: o pt_BR ja tem {len(pt)} textos")
        return 0
    mods = com_mods(pasta)
    if mods or len(en) <= INICIO_BG1:
        print(f"NAO da: mods ja instalados {mods}; en_US com {len(en)} textos (precisa passar de {INICIO_BG1})")
        return 2
    junto = pt + en[len(pt):]
    lf, f = ler(lang / "pt_BR/dialogf.tlk")
    if len(f) != len(pt):
        print(f"NAO da: dialogf.tlk com {len(f)} textos e dialog.tlk com {len(pt)}")
        return 2
    junto_f, femininas = f + en[len(pt):], 0
    if bgee:
        _a, b_m = ler(Path(bgee) / "lang/pt_BR/dialog.tlk")
        _b, b_f = ler(Path(bgee) / "lang/pt_BR/dialogf.tlk")
        for i in range(min(len(b_m), len(b_f), len(en) - INICIO_BG1)):
            cab, texto = junto_f[INICIO_BG1 + i]
            if texto == b_m[i][1] and b_f[i][1] != texto and b_f[i][1]:
                junto_f[INICIO_BG1 + i] = (cab, b_f[i][1])
                femininas += 1
    print(f"dialog.tlk pt_BR: {len(pt)} -> {len(junto)} textos; dialogf.tlk: +{femininas} formas femininas do BG1")
    if not aplicar:
        print("simulacao: nada gravado (use --aplicar)")
        return 0
    for nome, lingua, dados in (("dialog.tlk", l_pt, junto), ("dialogf.tlk", lf, junto_f)):
        arq = lang / "pt_BR" / nome
        shutil.copy2(arq, str(arq) + COPIA)
        gravar(arq, lingua, dados)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--bgee", type=Path)
    g = ap.add_mutually_exclusive_group()
    for x in ("--aplicar", "--desfazer", "--conferir"):
        g.add_argument(x, action="store_true")
    a = ap.parse_args(argv)
    if a.conferir:
        falas, fora, ex = fora_do_tlk(a.pasta)
        print(f"[{'FAIL' if fora or not falas else 'PASS'}] {a.pasta}: {falas} falas, {fora} sem texto em pt_BR {ex}")
        return 1 if fora or not falas else 0
    if a.desfazer:
        for nome in ("dialog.tlk", "dialogf.tlk"):
            arq = a.pasta / "lang/pt_BR" / nome
            if Path(str(arq) + COPIA).is_file():
                Path(str(arq) + COPIA).replace(arq)
                print(f"{arq} voltou")
        return 0
    return consertar(a.pasta, a.bgee, a.aplicar)


if __name__ == "__main__":
    sys.exit(main())
