#!/usr/bin/env python3
"""retratos_consertar.py - P99: conserta o que o retratos_unicos.py acha em B, D e E, e o retrato do Quayle (24/12/2026).

B  generico com rosto de personagem passa para um rosto que so generico usa, do mesmo sexo e raca (de preferencia do mesmo oficio)
D  os seis prontos com rosto de personagem ganham um da lista da criacao; a equipe do Rafael nao muda
E  sai da lista da criacao todo rosto de personagem do jogo
Quayle: o PPE traz um QUAYLEM.bmp (a gosma da criatura "Quaylem") que cai em cima do retrato medio do Quayle (base QUAYLE + M). A gosma ganha
   nome proprio e o retrato original, que esta nos arquivos do jogo, volta a valer
C  Suna Seni, Dargab, duque Eltan e a Aerie vampira voltam a ter o rosto que a mesma pessoa usa nas outras fichas; o resto de C fica
M  retrato pequeno (S) usado por ficha, com o grande (L) e sem o medio (M), ganha o M copiado do L: a tela de conversa so desenha o M (P373, Suna Seni)
Nao mexe em A (o mesmo rosto em dois personagens).

Uso: python3 ferramentas/retratos_consertar.py JOGO [--aplicar | --desfazer] [--sem-b] [--folha PASTA]
  sem opcao mostra o que faria. Rodar DEPOIS do retratos.py --aplicar (que reescreve a lista); antes de refazer aquele, --desfazer este.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos as R  # noqa: E402
import retratos_unicos as U  # noqa: E402

REGISTRO, GUARDA = ".retratos-unicos.json", ".retratos-unicos-antes"
PRONTOS = {"BGBARD.chr": "ISAF012", "BGCLERIC.chr": "ANAO21", "BGFIGHT.chr": "ISAM010", "BGFIGHTM.chr": "ELFO01", "BGRANGER.chr": "MEIAEL01",
           "BGTHIEF.chr": "GNOMO03"}  # arquivo -> nome na lista da criacao; escolhidos a olho pela raca, sexo e classe
# C: a mesma pessoa com outro rosto por causa de mod (o original nao tem retrato nestas fichas): ficha -> (rosto errado, o dela)
MESMA = {"resuna": ("resuna", "sunas"), "52dargab": ("s9dfwm2", "s9dfwm5"), "c#stelta": ("s9nbm3", "deltan"), "chgood07": ("s9nbm4", "deltan"),
         "vampaer": ("branwes", "naeriem")}
GOSMA = "uvgosma"
CRIANCA = {"S9BYA", "S9GIRL"}


DO_PACOTE = set(R.ESCOLHA) | {x for v in R.RACAS.values() for x in v} | {x for _, v in R.PAPEIS for x in v}  # sem as especiais, como a S9TOOT (duende)
CIVIL = {"S9MLE", "S9FEM", "S9BEGG", "S9BART", "S9MRM", "S9MRF", "S9SLRM", "S9SLRF", "S9WWCM", "S9WWCF", "S9NBM", "S9NBW", "S9CORT"}


def planejar_b(f, s, aparece):
    """({cre: rosto novo}, [sem solucao]). f e s com todas as fichas; so muda quem aparece.
    So se oferece rosto que ja circula: do pacote de genericos ou em 2 fichas ou mais. Rosto de uma ficha so costuma ser gente especial com nome comum"""
    rosto, de = s["rosto"], s["de"]
    classe, corpo = {}, {}
    for c, *_ in f.falam:
        d = f.l.ler(c, "cre")
        classe[c], corpo[c] = d[0x273], struct.unpack_from("<H", d, 0x28)[0]
    de_gente = {rosto[r] for c, *_, p, g in f.falam if de[c] for r in (p, g)}
    fora = de_gente | {rosto[r] for n in f.lista if (r := f.da_lista(n))} | {rosto[r] for *_, p, g in f.prontos for r in (p, g) if r in rosto}
    usado = collections.Counter(rosto[p] for *_, p, _ in f.falam)
    objetos = {rosto[p] for _, nome, *_, p, _ in f.falam if not nome or re.search(R.OBJETO, R.simples(nome))}
    nomes = {w for _, nome, *_ in f.falam for w in U.proprias(nome, f.comuns)}

    def de_alguem(r):  # elmin1 e o Elminster com nome de velho qualquer
        base = re.sub(r"[\d_]+$", "", r)
        return not r.startswith("s9") and len(base) >= 4 and any(w.startswith(base) for w in nomes)
    oferta = collections.defaultdict(lambda: collections.defaultdict(set))  # (raca, sexo) -> rosto livre -> o que se sabe de quem ja o usa (182 = furao: nele cada familiar tem um rosto)
    for c, nome, raca, sexo, p, g in f.falam:
        if not de[c] and raca != 182 and rosto[p] == rosto[g] and rosto[p] not in fora | objetos and not de_alguem(p) and (
                R.colecao(p) in DO_PACOTE if p.startswith("s9") else usado[rosto[p]] >= 2):
            oferta[raca, sexo][p] |= {R.papel(nome, raca, sexo, classe[c]), R.colecao(p), R.simples(nome), corpo[c]}
    usos, novos, sem = collections.Counter(), {}, []
    for c, nome, raca, sexo, p, g in f.falam:
        if de[c] or c not in aparece or not {rosto[p], rosto[g]} & de_gente:
            continue
        quer, bicho = R.papel(nome, raca, sexo, classe[c]), raca >= 100
        povo = oferta[raca, sexo]
        if not povo and bicho:  # bicho e monstro: o sexo nao aparece no desenho
            povo = {r: q for (o, _), rs in list(oferta.items()) if o == raca for r, q in rs.items()}
        if raca == 3:  # meio-elfo: o rosto de humano serve, e ha poucos so dele
            povo = oferta[1, sexo] | povo
        notas = []
        for r, quem in povo.items():
            if bool(quem & CRIANCA) != (quer in CRIANCA):
                continue
            col, pacote = R.colecao(r), r.startswith("s9")
            if bicho and pacote and col not in (quer, R.colecao(p)):  # ogro nao recebe rosto de guerreiro humano
                continue
            if col == quer or R.simples(nome) in quem and (not bicho or corpo[c] in quem):
                nota = 3
            elif quer in quem or R.colecao(p) in quem:
                nota = 2
            elif bicho:
                nota = 1 if corpo[c] in quem else 0
            else:
                nota = 1 if (quer in CIVIL) == (R.colecao(r) in CIVIL or not R.colecao(r).startswith("S9") and bool(quem & CIVIL)) else 0
            if nota:
                notas.append((-nota, usos[r], R.ordem(r), r))
        if notas:
            novos[c] = min(notas)[3]
            usos[novos[c]] += 1
        else:
            sem.append((c, nome, raca, sexo, p))
    return novos, sem


def planejar_quayle(f):
    """{arquivo de override: bytes} para separar a gosma do retrato medio do Quayle; vazio se ja esta certo"""
    l = f.l
    dele = next((l.jogo.conteudo(n, t) for n, t in l.jogo.recursos if n == "quaylem" and t == 1), None)
    if not dele or "quaylem.bmp" not in l.over or "quaylem" not in l.nomes("cre"):
        return {}
    gosma = l.ler("quaylem", "bmp")
    if gosma == dele or not any({p, g} & {"quaylem"} for c, *_, p, g in f.falam if c != "quaylem"):
        return {}
    ficha = bytearray(l.ler("quaylem", "cre"))
    ficha[0x34:0x3C] = GOSMA.upper().encode().ljust(8, b"\0")
    return {"quaylem.bmp": dele, GOSMA + ".bmp": gosma, "quaylem.cre": bytes(ficha)}


def planejar_medios(f):
    """{arquivo: bytes} dos retratos medios que faltam, copia do grande; o que nao tem nem o grande pede desenho novo e fica de fora"""
    bases = {p[:-1] for *_, p, _ in f.falam if p.endswith("s") and p in f.bmps} | {certo[:-1] for _, certo in MESMA.values() if certo.endswith("s") and certo in f.bmps}
    return {b.upper() + "M.BMP": f.l.ler(b + "l", "bmp") for b in sorted(bases) if b + "l" in f.bmps and b + "m" not in f.bmps}


def planejar(f, s, aparece, prontos=None, com_b=True):
    """{caminho relativo: bytes}, e um resumo"""
    prontos = PRONTOS if prontos is None else prontos
    novos, sem = planejar_b(f, s, aparece) if com_b else ({}, [])
    over = {}
    for c, r in novos.items():
        d = bytearray(f.l.ler(c, "cre"))
        campo = r.upper().encode().ljust(8, b"\0")
        d[0x34:0x3C] = campo
        if R.nome8(d, 0x3C) in f.bmps - {"blank"}:
            d[0x3C:0x44] = campo
        over[c + ".cre"] = bytes(d)
    mesma = []
    for c, (errado, certo) in MESMA.items():
        if c in f.l.nomes("cre") and certo in f.bmps:
            d = bytearray(f.l.ler(c, "cre"))
            if R.nome8(d, 0x34) == errado:
                d[0x34:0x3C] = certo.upper().encode().ljust(8, b"\0")
                over[c + ".cre"] = bytes(d)
                mesma.append(c)
    quayle = planejar_quayle(f)
    over |= quayle
    medios = planejar_medios(f)
    over |= medios
    saidas = {f"override/{f.l.over[n].name if n in f.l.over else n}": b for n, b in over.items()}
    ruins = {n for n, *_ in s["E"]}
    lua = f.pasta / "override" / R.LUA
    texto = lua.read_text()
    limpo = "".join(x for x in texto.splitlines(True) if not ((m := re.match(r"\s*\{'([^']+)', [12]\}", x)) and m[1] in ruins))
    if limpo != texto:
        saidas["override/" + R.LUA] = limpo.encode()
    trocados = []
    for i, (arq, n) in enumerate(sorted(prontos.items())):
        if arq not in {x[0] for x in s["D"]}:
            continue
        r = f.da_lista(n)
        if not r or n in ruins:
            raise SystemExit(f"{arq}: o rosto {n} nao serve mais; escolha outro em PRONTOS")
        base = f"UVPRO{i + 1}"
        for t, b in R.recortar(f.l.ler(r, "bmp")).items():
            saidas[f"override/{base}{t}.bmp"] = b
        d = bytearray((f.pasta / "characters" / arq).read_bytes())
        o, = struct.unpack_from("<I", d, 0x28)
        d[o + 0x34:o + 0x44] = (base + "M").encode().ljust(8, b"\0") + (base + "L").encode().ljust(8, b"\0")
        saidas["characters/" + arq] = bytes(d)
        trocados.append((arq, n))
    faltam = sorted({x[0] for x in s["D"]} - {a for a, _ in trocados})
    return saidas, {"B": novos, "sem": sem, "D": trocados, "D sem escolha": faltam, "mais usado": collections.Counter(novos.values()).most_common(6), "E": sorted(ruins), "C": mesma, "quayle": bool(quayle), "M": sorted(medios)}


def gravar(pasta, saidas):
    guarda = pasta / GUARDA
    guarda.mkdir()
    reg = {rel: (pasta / rel).exists() for rel in saidas}
    for rel, tinha in reg.items():
        if tinha:
            (guarda / rel.replace("/", "__")).write_bytes((pasta / rel).read_bytes())
    (pasta / REGISTRO).write_text(json.dumps(reg))
    for rel, d in saidas.items():
        (pasta / rel).write_bytes(d)


def desfazer(pasta):
    reg = pasta / REGISTRO
    if not reg.exists():
        return False
    for rel, tinha in json.loads(reg.read_text()).items():
        guardado = pasta / GUARDA / rel.replace("/", "__")
        if tinha:
            (pasta / rel).write_bytes(guardado.read_bytes())
            guardado.unlink()
        else:
            (pasta / rel).unlink(missing_ok=True)
    (pasta / GUARDA).rmdir()
    reg.unlink()
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    ap.add_argument("--sem-b", action="store_true", help="so C, D, E e o Quayle: os figurantes ficam como estao")
    ap.add_argument("--folha", type=Path)
    a = ap.parse_args(argv)
    pasta = a.jogo.expanduser()
    if a.desfazer:
        print("desfeito" if desfazer(pasta) else "nada para desfazer")
        return 0
    if (pasta / REGISTRO).exists():
        print("ja aplicado aqui: use --desfazer antes de refazer")
        return 2
    f = U.Fichas(pasta, todas=True)
    s = U.levantar(f)
    saidas, r = planejar(f, s, U.quem_aparece(f.l), com_b=not a.sem_b)
    print(f"B {len(r['B'])} fichas de generico trocam de rosto, por {len(set(r['B'].values()))} rostos; {len(r['sem'])} sem rosto que sirva")
    print("  os mais repetidos entre figurantes:", ", ".join(f"{n} em {q}" for n, q in r["mais usado"]))
    for x in r["sem"]:
        print("   SEM:", *x)
    print(f"D {len(r['D'])} prontos trocam {r['D']}; sem escolha: {r['D sem escolha']}")
    print(f"E {len(r['E'])} saem da lista da criacao: {' '.join(r['E'])}")
    print(f"C {len(r['C'])} fichas voltam ao rosto da mesma pessoa: {' '.join(r['C'])}")
    print("Quayle:", "o retrato medio volta e a gosma ganha nome proprio" if r["quayle"] else "nada a fazer")
    print(f"M {len(r['M'])} retratos medios que faltavam, copia do grande: {' '.join(r['M'])}")
    if a.folha:
        antes = {c: (n, p) for c, n, _, _, p, _ in f.falam}
        U.folha(f, [(f"{c} {antes[c][0]}", [antes[c][1], novo]) for c, novo in r["B"].items()], a.folha / "conserto-B")
    if not a.aplicar:
        print(f"simulacao: {len(saidas)} arquivos; use --aplicar")
        return 0
    gravar(pasta, saidas)
    print(len(saidas), "arquivos gravados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
