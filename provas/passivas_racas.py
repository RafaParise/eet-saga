#!/usr/bin/env python3
"""passivas_racas.py JOGO [--md ARQUIVO] - P191: cada passiva de raca que tem fonte, contra os arquivos do jogo instalado (so le).
Fonte = manual do Icewind Dale 2 (pagina impressa) ou tabela/texto do proprio BG2:EE. O que so tem fonte de wiki nao entra aqui.
Saida 0 = tudo o que tem fonte esta no jogo e os textos dizem o numero certo; 1 = falta algo (uma linha FALTA por item).
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

DA2, SPL, ITM = 0x3F4, 0x3EE, 0x3ED
ELFO, MEIO = 15, 19  # linhas da SPLPROT: RACE=ELF e RACE=HALF_ELF
ORC, GOBLIN, HOBGOBLIN, KOBOLD, BUGBEAR = 143, 161, 111, 112, 165
PARALISIA = {109, 175, 185}
# encanto e sono de verdade que precisam do teste da raca. O efeito 39 (inconsciente) tambem e queda, gas e terremoto: esses nao sao sono magico
SONO_MAGICO = {"IWIN169", "IDIN169"}
CENA = "cena ou roteiro: so entra por ForceSpell, o enredo depende de pegar"
PSI = "poder psionico do devorador de mentes e afins; a magia original tambem nao testa"
FORA_ENCANTO = {"IDITM99": "so pega elemental do fogo", "OHRMJAR": "Jarro Magico: possessao, escola necromancia", "SPIN910": PSI, "SPIN975": PSI, "JWSLEEP": "ninguem usa",
                "SPIN614": "carta do Baralho das Muitas Coisas, por roteiro; a original tambem nao testa", **dict.fromkeys(("BDSLEEP", "DW#CKSLP", "SPIN785", "SPIN892", "SPWI939", "SPWI996"), CENA)}
PERICIA = {"Abrir Trancas": "OPEN_LOCKS", "Achar Armadilhas": "FIND_TRAPS", "Bater Carteiras": "PICK_POCKETS", "Mover-se em Silêncio": "MOVE_SILENTLY",
           "Esconder-se nas Sombras": "HIDE_IN_SHADOWS", "Detectar Ilusões": "DETECT_ILLUSION", "Armar Armadilhas": "SET_TRAPS"}
ATRIB = {"Força": "MOD_STR", "Destreza": "MOD_DEX", "Constituição": "MOD_CON", "Inteligência": "MOD_INT", "Sabedoria": "MOD_WIS", "Carisma": "MOD_CHR"}
TEXTO = {"ELF": (9552, 209552), "DWARF": (9551, 209551), "GNOME": (9553, 209553), "HALFLING": (9554, 209554), "HALF_ELF": (9555, 209555)}


def tabela(texto):
    """{linha: {coluna: valor}}"""
    ls = [x.split() for x in texto.splitlines()[2:] if x.split()]
    return {x[0]: dict(zip(ls[0], x[1:])) for x in ls[1:]}


def efeitos(b):
    """[(opcode, p1, p2, especial, prob alta, prob baixa, alvo)] de todos os efeitos da magia"""
    o, = struct.unpack_from("<I", b, 0x6A)
    return [(struct.unpack_from("<H", b, i)[0], *struct.unpack_from("<ii", b, i + 4), struct.unpack_from("<i", b, i + 0x2C)[0], b[i + 0x12], b[i + 0x13], b[i + 2]) for i in range(o, len(b) - 47, 48)]


def numeros_errados(texto, soma, atr):
    """[(o que, o texto diz, o arquivo faz)]: '+5% Abrir Trancas' contra a tabela, '+1 Destreza' contra os ajustes"""
    out = []
    corpo = texto.split("características:")[-1].replace("–", "-")
    for n, nome in re.findall(r"([+-]\d+)% ([^,.\n]+)", corpo):
        c = next((c for p, c in PERICIA.items() if p.lower() == nome.strip().lower()), None)
        if c and int(n) != soma[c]:
            out.append((nome.strip(), int(n), soma[c]))
    for nome, c in ATRIB.items():
        m = re.search(rf"([+-]\d+) (?:de |em )?{nome}", corpo)
        tem = int(m[1]) if m else 0
        if tem != int(atr[c]):
            out.append((nome, tem, int(atr[c])))
    return out


def encantos(ler, nomes):
    """[(magia, 'elfo'|'meio-elfo')] de encanto ou sono magico sem o teste da raca"""
    out = []
    for n in sorted(nomes):
        b = ler(n)
        if not b or b[:4] != b"SPL " or n in FORA_ENCANTO:
            continue
        fo, = struct.unpack_from("<I", b, 0x6A)
        ao, an = struct.unpack_from("<IH", b, 0x64)
        sem = set()
        for a in range(an):
            q, i0 = struct.unpack_from("<HH", b, ao + 40 * a + 0x1E)
            ef = [(struct.unpack_from("<H", b, o)[0], b[o + 2], struct.unpack_from("<i", b, o + 8)[0]) for o in range(fo + 48 * i0, fo + 48 * (i0 + q), 48)]
            if any(op == 5 and alvo == 2 or op == 39 and n in SONO_MAGICO for op, alvo, _ in ef):
                testa = {p for op, _, p in ef if op in (318, 324)}
                sem |= {q for q, linha in (("elfo", ELFO), ("meio-elfo", MEIO)) if linha not in testa}
        out += [(n, q) for q in sorted(sem)]
    return out


def tlk(jogo):
    b = (jogo / "lang/pt_BR/dialog.tlk").read_bytes()
    o, = struct.unpack_from("<I", b, 14)

    def t(i):
        off, n = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        return b[o + off:o + off + n].decode("utf-8", "replace")
    return t


def conferir(jogo):
    """[(raca, traco, fonte, o que o jogo tem, True|False)]"""
    k, out = K(jogo), []
    k.pega("RACETHAC", DA2)
    d = {n: tabela(k.pega(n, DA2).decode("latin1")) for n in ("RACETHAC", "RACEFEAT", "SAVECNDH", "SAVECNG", "SKILLRAC", "ABRACEAD")}
    por = lambda quem, traco, fonte, tem, ok: out.append((quem, traco, fonte, str(tem), bool(ok)))  # noqa: E731
    ath = lambda raca, *ps: [int(d["RACETHAC"][str(p)][raca]) for p in ps]  # noqa: E731
    por("elfo", "+1 no acerto com arcos, espada curta e espada longa", "RACETHAC original do BG2:EE", ath("ELF", 90, 91, 104, 105), ath("ELF", 90, 91, 104, 105) == [1] * 4)
    por("halfling", "+1 no acerto com funda", "RACETHAC original do BG2:EE", ath("HALFLING", 107), ath("HALFLING", 107) == [1])
    por("halfling", "+1 no acerto com arma de arremesso (o motor so separa o dardo)", "manual do IWD2, p. 48", ath("HALFLING", 106), ath("HALFLING", 106) == [1])
    for r, n in (("ELF", "elfo"), ("DWARF", "anao"), ("GNOME", "gnomo"), ("HALF_ELF", "meio-elfo"), ("HALFORC", "meio-orc")):
        v = d["RACEFEAT"].get(r, {}).get("VALUE")
        por(n, "infravisao", "RACEFEAT original do BG2:EE", v, v == "1")
    quer = {4: 1, 7: 2, 11: 3, 14: 4, 18: 5}
    for t, n, linhas in (("SAVECNDH", "anao e halfling", ("DEATH", "WANDS", "SPELL")), ("SAVECNG", "gnomo", ("WANDS", "SPELL"))):
        v = {x: {c: int(d[t][x][str(c)]) for c in quer} for x in linhas}
        por(n, f"salvaguarda pela Constituicao (+1 a +5): {', '.join(linhas)}", f"{t} original do BG2:EE", list(v[linhas[0]].values()), all(x == quer for x in v.values()))
    # pacotes das sub-racas
    pac = {n: efeitos(k.pega(n, SPL)) for n in ("UVS_ESCU", "UVS_ROCH", "SR_DWGLD", "SR_DUERG", "SR_SVIRF")}
    contra = lambda n: {p1 for op, p1, p2, esp, *_ in pac[n] if op == 178 and p2 == 4 and esp > 0}  # noqa: E731
    gig = lambda n: next((esp for op, p1, p2, esp, *_ in pac[n] if op == 219), 0)  # noqa: E731
    por("anao do escudo", "+1 no acerto contra orcs, goblins e bugbears", "manual do IWD2, p. 46", sorted(contra("UVS_ESCU")), contra("UVS_ESCU") >= {ORC, GOBLIN, BUGBEAR})
    por("gnomo das rochas", "+1 no acerto contra kobolds, goblins, hobgoblins e bugbears", "manual do IWD2, p. 47", sorted(contra("UVS_ROCH")), contra("UVS_ROCH") >= {KOBOLD, GOBLIN, HOBGOBLIN, BUGBEAR})
    por("gnomo das profundezas", "+1 no acerto contra kobolds, goblins, hobgoblins e bugbears", "manual do IWD2, p. 48", sorted(contra("SR_SVIRF")), contra("SR_SVIRF") >= {KOBOLD, GOBLIN, HOBGOBLIN, BUGBEAR})
    por("anao dourado", "+1 no acerto contra aberracoes", "manual do IWD2, p. 46", sorted(contra("SR_DWGLD")), len(contra("SR_DWGLD")) >= 3)
    for n, q, p in (("UVS_ESCU", "anao do escudo", 46), ("SR_DWGLD", "anao dourado", 46), ("SR_DUERG", "duergar", 46), ("UVS_ROCH", "gnomo das rochas", 47)):
        por(q, "+2 na CA contra gigantes (o manual da 4; o efeito 219 do motor vale sempre 2)", f"manual do IWD2, p. {p}", gig(n), gig(n) == 2)
    im = {p2 for op, _, p2, *_ in pac["SR_DUERG"] if op == 101}
    por("duergar", "imune a paralisia", "manual do IWD2, p. 46", sorted(im), im >= PARALISIA)
    ceg = [n for n, e in pac.items() if any(op == 101 and p2 == 74 for op, _, p2, *_ in e)]
    por("todas", "ninguem imune a cegueira so por ver no escuro", "nenhuma fonte lida da a imunidade", ceg or "nenhuma", not ceg)
    # sono e encanto
    nomes = {n for n, t in k.r if t == SPL} | {p.stem.upper() for p in (Path(jogo) / "override").iterdir() if p.suffix.lower() == ".spl"}
    def ler(n):
        try:
            return k.pega(n, SPL)
        except Exception:  # noqa: BLE001 - recurso listado no chitin.key sem bif
            return None
    sem = encantos(ler, nomes)
    por("elfo e meio-elfo", "90% e 30% de resistencia a sono e encanto, magia por magia", "teste da raca nas magias originais (SPWI104, SPWI116...)", ", ".join(sorted({n for n, _ in sem})) + " sem o teste" if sem else "todas testam", not sem)
    # os textos
    t = tlk(Path(jogo))
    for raca, refs in TEXTO.items():
        soma = {c: int(v) - int(d["SKILLRAC"]["HUMAN"][c]) for c, v in d["SKILLRAC"][raca].items()}
        for ref in refs:
            for o, diz, faz in numeros_errados(t(ref), soma, d["ABRACEAD"][raca]):
                por(raca, f"texto {ref}: {o}", "SKILLRAC e ABRACEAD instaladas", f"diz {diz:+d}, o jogo faz {faz:+d}", False)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    r = conferir(a.jogo)
    for quem, traco, fonte, tem, ok in r:
        print("ok   " if ok else "FALTA", f"{quem}: {traco} | {tem} | {fonte}")
    ruim = sum(not x[4] for x in r)
    print(f"{len(r)} passivas com fonte, {ruim} faltando ou erradas")
    if a.md:
        a.md.write_text("| Raça | Passiva | Fonte | No jogo | |\n|---|---|---|---|---|\n" + "".join(f"| {q} | {t} | {f} | {v} | {'certo' if ok else '**FALTA**'} |\n" for q, t, f, v, ok in r), encoding="utf-8")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
