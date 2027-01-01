#!/usr/bin/env python3
"""escola_do_livro.py - P276 da EET: a escola da magia passa a ser a do livro (AD&D 2a edicao). Gera o escola_do_livro.tph e prova no WeiDU, em miniatura.

Instalar ANTES do escolas_proibidas.tph (univo-core): ele le a escola do arquivo e so acrescenta proibicao; aqui sai a proibicao da escola velha, na magia e no pergaminho.
Muda: escola (0x25), cor do gesto (0x22, se era a da escola velha), especialista proibido (so magia de mago) e a escola escrita no texto. Tambem o texto que contradiz o arquivo certo.
Uso: python3 escola_do_livro.py --gerar | --provar | --conferir [--jogo J]     saida 0 = certo; 1 = algo diferente; 2 = uso errado."""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import tempo_do_livro as base  # noqa: E402
from itens_certos import _regex, _til  # noqa: E402

JSON, TPH = AQUI / "escola_do_livro.json", AQUI / "escola_do_livro.tph"
NOME = {1: "Abjuração", 2: "Conjuração", 3: "Adivinhação", 4: "Encantamento", 5: "Ilusão", 6: "Evocação", 7: "Necromancia", 8: "Alteração"}
NUMERO = {"abjuration": 1, "conjuration": 2, "divination": 3, "enchantment": 4, "illusion": 5, "evocation": 6, "necromancy": 7, "alteration": 8}
GESTO = {7: 9, 8: 10, 4: 11, 1: 12, 5: 13, 2: 14, 6: 15, 3: 16}
OPOSTA = {1: 0x2000, 2: 0x100, 3: 0x80, 4: 0x800, 5: 0x1000, 6: 0x200, 7: 0x400, 8: 0x40}  # medido na candidata: quem o jogo proibe em cada escola
ESPECIALISTAS = 0x3FC0
# texto errado e arquivo certo: {arquivo: escola do arquivo}
SO_TEXTO = {"sppr320": 1,   # Causar Doenca: forma inversa de Cure Disease (Abjuration, Player's Handbook p. 267)
            "sppr710": 2,   # Palavra Sagrada: Holy Word (Conjuration/Summoning)
            "sppr746": 7}   # Cura Completa em Massa: Heal e Necromancy (Player's Handbook); "Conjuracao" e da 3a edicao


def nova_exclusao(x, escola):
    return x & ~ESPECIALISTAS | OPOSTA[escola]


def linha_escola(texto, nome):
    """[linha velha, nova] do cabecalho (antes de "Nivel:"): so o que esta entre parenteses muda"""
    for x in texto.replace("\r", "").split("\n"):
        if x.startswith("Nível"):
            return None
        if m := re.fullmatch(r"([^()]*)\(([^()]*)\)(\s*)", x):
            return [x, f"{m[1]}({nome}){m[3]}"]
    return None


def gerar(casos):
    r = ["// escola_do_livro.tph - P276: a escola da magia e a do livro. GERADO por escola_do_livro.py; nao editar a mao.",
         "// Instalar ANTES do escolas_proibidas.tph. So muda a magia que ainda tem a escola velha. Rodar duas vezes da no mesmo.", ""]
    for c in casos:
        r += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{c['arq']}.spl~ BEGIN", "  OUTER_SET uv_velho = 0 - 1", "  OUTER_SET uv_novo = 0 - 1", f"  COPY_EXISTING ~{c['arq']}.spl~ ~override~",
              "    READ_BYTE 0x25 uv_e", f"    PATCH_IF uv_e = {c['velha']} BEGIN"]
        if c["velha"] != c["nova"]:
            r += [f"      WRITE_BYTE 0x25 {c['nova']}", "      READ_SHORT 0x22 uv_g", f"      PATCH_IF uv_g = {GESTO[c['velha']]} BEGIN WRITE_SHORT 0x22 {GESTO[c['nova']]} END"]
            if c["mago"]:
                r += [f"      WRITE_LONG 0x1e ((THIS & BNOT 0x3fc0) | {OPOSTA[c['nova']]:#x})"]
        if c["linha"]:
            r += ["      READ_LONG 0x50 uv_velho", "      READ_STRREF 0x50 uv_txt", "      SPRINT uv_antes ~%uv_txt%~", "      INNER_PATCH_SAVE uv_txt ~%uv_txt%~ BEGIN",
                  f"        REPLACE_TEXTUALLY CASE_SENSITIVE ~^{_regex(c['linha'][0])}\\($\\)~ ~{_til(c['linha'][1])}\\1~", "      END",
                  "      PATCH_IF ~%uv_txt%~ STRING_COMPARE ~%uv_antes%~ BEGIN SAY_EVALUATED 0x50 ~%uv_txt%~ READ_LONG 0x50 uv_novo END"]
        r += [f"    END ELSE BEGIN PATCH_IF uv_e != {c['nova']} BEGIN PATCH_WARN ~escola_do_livro: {c['arq']} com outra escola; ficou como estava~ END END", "  BUT_ONLY"]
        for i in c["itens"]:
            r += [f"  ACTION_IF uv_novo > 0 AND FILE_EXISTS_IN_GAME ~{i}.itm~ BEGIN", f"    COPY_EXISTING ~{i}.itm~ ~override~", "      READ_LONG 0x54 uv_r",
                  "      PATCH_IF uv_r = uv_velho BEGIN", "        WRITE_LONG 0x54 uv_novo"]
            if c["mago"] and c["velha"] != c["nova"]:  # os mesmos especialistas, nos dois ultimos bytes de kit do item
                r += ["        WRITE_BYTE 0x2d (THIS & BNOT 0x3f)", "        WRITE_BYTE 0x2f (THIS & BNOT 0xc0)", f"        WRITE_BYTE 0x2d (THIS | {OPOSTA[c['nova']] >> 8:#x})", f"        WRITE_BYTE 0x2f (THIS | {OPOSTA[c['nova']] & 0xFF:#x})"]
            r += ["      END", "    BUT_ONLY", "  END"]
        r += ["END"]
    return "\n".join(r) + "\n"


def levantar(jogo):
    import magias_livro as livro
    from lojas_itens import Leitor
    l = Leitor(jogo)
    lista = livro.levantar(jogo, livro.PASTA)
    muda = {c["arq"]: (NUMERO[c["jogo"]["escola"]], min(NUMERO[x] for x in c["livro"]["escola"])) for c in lista if "escola" in c["dif"] and c["mesma"]}
    nomes, escola, bruto = {}, {}, {}
    for n in l.nomes("spl"):
        b = l.ler(n, "spl")
        nome = (l.txt(struct.unpack_from("<i", b, 8)[0]) or "").strip().lower() if b[:4] == b"SPL " and len(b) >= 0x72 else ""
        if nome:
            nomes[n], escola[n], bruto[n] = (nome, struct.unpack_from("<H", b, 0x1C)[0]), b[0x25], b
    todas = {**muda, **base.copias(nomes, escola, muda, {c["arq"] for c in lista} & set(nomes)), **{a: (e, e) for a, e in SO_TEXTO.items() if a in bruto and bruto[a][0x25] == e}}
    ref = {a: struct.unpack_from("<i", bruto[a], 0x50)[0] for a in todas}
    itens = base.pergaminhos(l, ref)
    r = [dict(arq=a, nome=nomes[a][0], velha=v, nova=n, mago=nomes[a][1] == 1, linha=linha_escola(l.txt(ref[a]) or "", NOME[n]), itens=sorted(itens.get(a, []))) for a, (v, n) in sorted(todas.items())]
    return [c for c in r if c["velha"] != c["nova"] or c["linha"] and c["linha"][0] != c["linha"][1]]


# copia que o enxugamento da EET (2745) tirou de proposito: ninguem mais a tem nem a lanca
TIRADAS = {"idpr415"}


def conferir(ler, texto, casos):
    erros = []
    for c in casos:
        b = ler(c["arq"], "spl")
        if not b and c["arq"] in TIRADAS:
            continue
        if not b:
            erros.append(f"{c['arq']}: a magia nao esta no jogo")
            continue
        x, r = struct.unpack_from("<I", b, 0x1E)[0], struct.unpack_from("<i", b, 0x50)[0]
        if b[0x25] != c["nova"]:
            erros.append(f"{c['arq']}: escola {b[0x25]}, devia ser {c['nova']}")
        if c["mago"] and c["velha"] != c["nova"] and not x & OPOSTA[c["nova"]]:
            erros.append(f"{c['arq']}: o especialista da escola oposta nao esta proibido ({x:#x})")
        if c["mago"] and x & {1: 0x40, 2: 0x80, 3: 0x100, 4: 0x200, 5: 0x400, 6: 0x800, 7: 0x1000, 8: 0x2000}[c["nova"]]:
            erros.append(f"{c['arq']}: proibida ao especialista da propria escola ({x:#x})")
        if c["linha"] and c["linha"][1] not in texto(r).replace("\r", "").split("\n"):
            erros.append(f"{c['arq']}: o texto nao diz {NOME[c['nova']]}")
        for i in c["itens"]:
            t = ler(i, "itm")
            if struct.unpack_from("<i", t, 0x54)[0] != r:
                erros.append(f"{i}: o pergaminho nao tem o texto da {c['arq']}")
            if c["mago"] and c["velha"] != c["nova"] and not (t[0x2D] << 8 | t[0x2F]) & OPOSTA[c["nova"]]:
                erros.append(f"{i}: o pergaminho nao proibe a escola oposta")
    return erros


def provar(jogo, casos):
    def julgar(velho, novo):
        erros = conferir(lambda n, e: novo[0][f"{n}.{e}"], lambda r: novo[1][r], casos)
        for c in casos:
            for n, e in [(c["arq"], "spl")] + [(i, "itm") for i in c["itens"]]:
                a, d = bytearray(velho[0][f"{n}.{e}"]), bytearray(novo[0][f"{n}.{e}"])
                for b in (a, d):
                    for o, k in ((0x50, 4), (0x25, 1), (0x22, 2), (0x1E, 4)) if e == "spl" else ((0x54, 4), (0x2D, 1), (0x2F, 1)):
                        b[o:o + k] = bytes(k)
                if a != d:
                    erros.append(f"{n}: mudou mais do que a escola")
            x, y = (struct.unpack_from("<I", z[0][c["arq"] + ".spl"], 0x1E)[0] for z in (velho, novo))
            if x & ~ESPECIALISTAS != y & ~ESPECIALISTAS:
                erros.append(f"{c['arq']}: mudou proibicao que nao e de especialista")
            if c["linha"] and not base.so_a_linha(velho, novo, c["arq"], c["linha"]):
                erros.append(f"{c['arq']}: mudou mais do que a escola no texto")
        return erros
    erros = base.miniatura(jogo, gerar(casos), base.arquivos(casos), julgar, "escola_do_livro:")
    print(f"{len(casos)} magias, {sum(len(c['itens']) for c in casos)} pergaminhos, {len(erros)} erros", *erros[:12], sep="\n")
    return int(bool(erros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    for x in ("gerar", "provar", "conferir"):
        ap.add_argument(f"--{x}", action="store_true")
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-p50cand")
    a = ap.parse_args(argv)
    if not (a.gerar or a.provar or a.conferir):
        ap.error("diga --gerar, --provar ou --conferir")
    if a.gerar:
        casos = levantar(a.jogo)
        if not casos:
            ap.error("nenhuma magia a mudar: o jogo ja tem o componente? os arquivos ficaram como estavam")
        JSON.write_text(json.dumps(casos, ensure_ascii=False, indent=1), encoding="utf-8")
        TPH.write_text(gerar(casos), encoding="utf-8")
        for c in casos:
            print(f"{c['arq']:9} {c['nome']}: {NOME[c['velha']]} -> {NOME[c['nova']]} {c['linha']} {' '.join(c['itens'])}")
    casos = json.loads(JSON.read_text(encoding="utf-8"))
    if a.conferir:
        from lojas_itens import Leitor
        l = Leitor(a.jogo)
        erros = conferir(l.ler, lambda r: l.txt(r) or "", casos)
        print(f"{len(casos)} magias, {len(erros)} erros", *erros[:20], sep="\n")
        return int(bool(erros))
    return provar(a.jogo, casos) if a.provar else 0


if __name__ == "__main__":
    sys.exit(main())
