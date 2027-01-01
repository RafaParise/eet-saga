#!/usr/bin/env python3
"""provar_equipe.py - P38 e P39: cada um dos seis da equipe do Rafael, escolhido na lista de prontos, chega ao BG1 igual ao que ele fez?

Comeca um jogo com cada um (so abre o jogo: foto_jogo.py, perfil de mentira) e compara a ficha do save que o jogo faz sozinho com o .chr da pasta characters do jogo:
atributos, classe, raca, kit, pericias, cores, retratos, magias, efeitos da sub-raca e a biografia (o texto do save contra o .bio). Fotos: ficha e inventario.
Poder que a tabela do kit DESTA instalacao da ate o nivel da ficha entra na entrada e e certo, na conta exata dela; a mais, ou faltando, reprova.
Uso: python3 ferramentas/provar_equipe.py JOGO DESTINO [NOME_DO_CHR...] [--so-comparar]   (~4 min os seis, dois de cada vez)
Saida 0 = os seis iguais; 1 = diferenca; 2 = alguem sem save.
"""
import argparse
import collections
import concurrent.futures
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import equipe_padrao as q  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as rapida  # noqa: E402
import saves_rapidos as sr  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LUGAR = {n: i for i, n in enumerate("OBBLADE OCTOTEMI ODSHADOW OEPRIEST OFSORCER OGBERSER".split(), 1)}  # .chr: linha na lista; os seis vem no alto (P97)
# nome do campo: (onde, tamanho) na ficha CRE V1.0
CAMPOS = {"cores": (0x2C, 7), "retrato pequeno": (0x34, 8), "retrato grande": (0x3C, 8), "kit": (0x244, 4), "raca": (0x272, 1), "classe": (0x273, 1),
          "genero": (0x275, 1), "tendencia": (0x27B, 1), "pericias antigas": (0x6E, 20), "ladrao": (0x64, 9)}
SACERDOTE = {3, 11}  # clerigo e druida
BIO = 0xA4 + 4 * q.BIO


def passos(nome):
    return (f"{f.MENU} {f.CRIAR} foto:lista equipe:{LUGAR[nome]} {f.APARENCIA} {f.JOGAR} tecla:Escape espera:5 foto:jogo {f.FICHA} foto:ficha "
            "tecla:i espera:2 foto:inventario saves:save,0").split()


def ficha_do_chr(b):
    o, n = struct.unpack_from("<II", b, 0x28)
    return b[o:o + n]


def protagonista(gam):
    o, _ = struct.unpack_from("<II", gam, 0x20)
    co, ct = struct.unpack_from("<II", gam, o + 4)
    return gam[co:co + ct]


def pericias(cre):
    """{pericia: estrelas} pelos efeitos 233"""
    out = {}
    eo, en = struct.unpack_from("<II", cre, 0x2C4)
    for i in range(en):
        if cre[0x33]:
            p = eo + 264 * i
            op, n, qual = struct.unpack_from("<I", cre, p + 8)[0], *struct.unpack_from("<ii", cre, p + 0x14)
        else:
            p = eo + 48 * i
            op, n, qual = struct.unpack_from("<H", cre, p)[0], *struct.unpack_from("<ii", cre, p + 4)
        if op == 233:
            out[qual] = n
    return {k: n for k, n in out.items() if n}


def da_tabela(l, cre):
    """{"GA": Counter, "AP": Counter}: o que a tabela do kit da a esta ficha ate o nivel dela (1a classe: os seis sao de classe unica)"""
    k = struct.unpack_from("<I", cre, 0x244)[0] >> 16
    out = {"GA": collections.Counter(), "AP": collections.Counter()}
    kits = [x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]]
    clab = next((x[5] for x in kits if len(x) > 5 and x[0] == str(k & 0xFFF)), "*") if k & 0xFFF else "*"
    for x in (l.ler(clab.lower(), "2da") or b"").decode("latin1").splitlines()[3:] if clab != "*" else []:
        for v in x.split()[1:1 + cre[0x234]]:
            if v[:3].upper() in ("GA_", "AP_"):
                out[v[:2].upper()][v[3:].upper()] += 1
    return out


def comparar(chr_, save, bio=None, texto=None, tabela=None):
    """[diferencas] entre a ficha pronta e a do save; tabela = da_tabela()"""
    out = [f"{k}: {chr_[o:o + n].hex()} -> {save[o:o + n].hex()}" for k, (o, n) in CAMPOS.items() if chr_[o:o + n].rstrip(b"\0").upper() != save[o:o + n].rstrip(b"\0").upper()]
    if pericias(chr_) != pericias(save):
        out.append(f"pericias: {pericias(chr_)} -> {pericias(save)}")
    a, b = c.ler_cre(chr_), c.ler_cre(save)
    if chr_[0x273] in SACERDOTE:  # o jogo ensina ao sacerdote todas as do 1o circulo DESTA instalacao
        b["sabe"] -= collections.Counter({m: n for m, n in (b["sabe"] - a["sabe"]).items() if m.startswith("SPPR1")})
    if tabela:
        out += [f"a tabela do kit da {m} e ele nao chegou" for m in sorted(tabela["GA"]) if not b["sabe"][m]]
        for k in ("sabe", "memo"):
            b[k] -= collections.Counter({m: min(n, tabela["GA"][m]) for m, n in (b[k] - a[k]).items()})
        b["efeitos"] -= collections.Counter({e: min(n, tabela["AP"][e[2]]) for e, n in (b["efeitos"] - a["efeitos"]).items()})
    b = c.sem_poder_novo(a, b)
    # 177 = "so se o alvo for da raca X", aplicado na propria pessoa: o motor descarta na entrada, e nunca valeu nada (defeito do mod de sub-racas, P36)
    a["efeitos"] = collections.Counter({k: n for k, n in a["efeitos"].items() if k[0] != 177 or k in b["efeitos"]})
    out += c.diferencas(a, b)
    if bio is not None and texto != bio:
        out.append(f"biografia: {str(texto)[:60]!r} no lugar de {bio[:60]!r}")
    return out


def nome_do_save(pasta):
    return next((c.txt(g[struct.unpack_from("<I", g, 0x20)[0] + 0xC0:][:32]) for g in lidos(pasta)), "")


def lidos(pasta):
    """os saves da pasta, do mais velho para o mais novo (a partida de origem vem antes)"""
    return [sr.gam_de(s).read_bytes() for s in sr.em_ordem(p.parent for p in (pasta / "save").glob("*/*") if p.name.lower() == "baldur.gam")]


def uma(jogo, destino, nome):
    """ate 3 vezes: com a maquina cheia um clique da rolagem se perde e entra o vizinho da lista"""
    quem = c.txt((jogo / "characters" / f"{nome}.chr").read_bytes()[8:0x28])
    for _ in range(3):
        shutil.rmtree(destino / nome, ignore_errors=True)
        rapida.jogar([sys.executable, str(Path(f.__file__)), str(jogo), str(destino / nome), "--sem-depuracao", *passos(nome)], 280)
        if nome_do_save(destino / nome) == quem:
            return


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("nomes", nargs="*", metavar="NOME_DO_CHR")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    nomes = a.nomes or list(LUGAR)
    if set(nomes) - set(LUGAR):
        ap.error("nomes: " + " ".join(LUGAR))
    if not a.so_comparar:
        with concurrent.futures.ThreadPoolExecutor(2) as fila:
            list(fila.map(lambda n: uma(a.jogo, a.destino, n), nomes))
    tlk = q.ler_tlk(a.jogo / "lang/pt_BR/dialog.tlk")[1]
    l, ruim = Leitor(a.jogo), 0
    for n in nomes:
        gams = lidos(a.destino / n)
        if not gams:
            print(f"{n}: SEM SAVE")
            ruim = 2
            continue
        pronto = (a.jogo / "characters" / f"{n}.chr").read_bytes()
        cre = protagonista(gams[-1])
        ref = struct.unpack_from("<i", cre, BIO)[0]
        bio = a.jogo / "characters" / f"{n}.bio"
        texto = tlk[ref][1] if 0 <= ref < len(tlk) else None
        difs = comparar(ficha_do_chr(pronto), cre, q.texto_bio(bio.read_bytes()) if bio.is_file() else None, texto, da_tabela(l, cre))
        ruim = ruim or int(bool(difs))
        print(f"{n} ({c.txt(pronto[8:0x28])}): " + ("igual, com a biografia dele" if not difs else "; ".join(difs)))
    return ruim


if __name__ == "__main__":
    sys.exit(main())
