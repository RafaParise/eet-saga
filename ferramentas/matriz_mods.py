#!/usr/bin/env python3
"""matriz_mods.py - cada componente instalado vale em quais jogos da saga? (so le o jogo; pedido P53 do Rafael, 23/12/2026)

Mede pelo registro que o WeiDU guarda de cada componente (MAPPINGS.n = arquivo mudado, UNINSTALL.n = arquivo criado):
- recurso de lugar (area, criatura, dialogo, roteiro, loja, item) pertence aos jogos cujas areas chegam ate ele em ate 4 passos;
- o resto (tabelas, magias, interface, sons, desenhos) e regra geral: a saga e um jogo so, entao vale em todos.
Celula: "N" = N recursos daquele jogo mudados; "regra" = so arquivo geral; "-" = o componente mexe em lugar, e nenhum e desse jogo.
Celula "-" precisa de linha em docs/matriz-motivos.json: {"MOD" ou "MOD:comp": {"JOGO" ou "*": "similar: qual" | "impossivel: motivo" | "vale: por que" | "aberto: o que falta"}}.
"aberto" continua contando como falta.
Limite: "mudou o arquivo" nao e "visto em jogo"; aponta onde olhar, nao substitui a prova.
Uso: python3 ferramentas/matriz_mods.py JOGO [--md docs/MATRIZ-MODS.md] [--json ARQ]     saida 1 = celula sem motivo
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventario_weidu import decodificar, ler_log  # noqa: E402

JOGOS = ["BP", "BG1", "SoD", "BG2", "ToB", "IWD1", "IWD2"]
AREAS = [(r"oh[89]", "BP"), (r"bg\d|oh[123]", "BG1"), (r"bd\d", "SoD"), (r"ar[0-3]|oh[4-7]", "BG2"), (r"ar[4-6]", "ToB"),
         (r"id\d", "IWD1"), (r"iw\d", "IWD2")]
LUGAR = ("cre", "dlg", "bcs", "sto", "itm")
RE_NOME = re.compile(rb"[A-Za-z0-9#_!@$%&'\-]{2,8}")
MOTIVOS = Path(__file__).resolve().parent.parent / "docs/matriz-motivos.json"


def jogo_da_area(nome):
    return next((j for r, j in AREAS if re.match(r, nome)), None)


# (onde fica o inicio, onde fica a quantidade e em que formato, tamanho, quantos bytes de nome livre no comeco) de cada tabela da area
TABELAS_ARE = [(0x54, 0x58, "<H", 0x110, 32), (0x5C, 0x5A, "<H", 0xC4, 32), (0x60, 0x64, "<I", 0xC8, 32), (0x68, 0x6C, "<I", 0x68, 32),
               (0x70, 0x74, "<H", 0xC0, 32), (0x88, 0x8C, "<I", 0x54, 0x54), (0xA8, 0xA4, "<I", 0xC8, 32), (0xB0, 0xAC, "<I", 0x4C, 32)]


def so_recursos(d, ext):
    """Os bytes sem os nomes livres: ator chamado 'Bernard' nao e a loja bernard.sto (24/12/2026)."""
    if ext in ("bcs", "dlg"):
        return b"\0".join(re.findall(rb'"([^"\n]{2,8})"', d))
    d = bytearray(d)
    if ext == "are" and d[:8] == b"AREAV1.0":
        for io, iq, fmt, tam, nome in TABELAS_ARE:
            o, q = struct.unpack_from("<I", d, io)[0], struct.unpack_from(fmt, d, iq)[0]
            for k in range(q):
                a = o + k * tam
                if a + nome <= len(d):
                    d[a:a + nome] = bytes(nome)
    elif ext == "cre" and d[:8] == b"CRE V1.0":
        d[0x280:0x2A0] = bytes(32)
    return bytes(d)


def alcance(l, passos=4):
    """{(nome, ext): {jogos}} dos recursos de lugar, partindo das areas de cada jogo; area nao leva a outra area."""
    existe = collections.defaultdict(list)
    for e in LUGAR:
        for n in l.nomes(e):
            existe[n].append((n, e))
    cita = {}

    def citados(n, e):
        if (n, e) not in cita:
            nomes = {x.decode("latin-1").lower() for x in RE_NOME.findall(so_recursos(l.ler(n, e), e))}
            cita[n, e] = {r for x in nomes if x in existe for r in existe[x] if not (e in ("itm", "sto") and r[1] != "itm")}
        return cita[n, e]

    de = collections.defaultdict(set)
    for jogo in JOGOS:
        frente = {r for a in l.nomes("are") if jogo_da_area(a) == jogo for r in citados(a, "are")}
        visto = set()
        for _ in range(passos):
            visto |= frente
            frente = {r for n, e in frente if e != "itm" for r in citados(n, e)} - visto
        for r in visto:
            de[r].add(jogo)
    return de


def tocados(pasta_comp, n):
    """Arquivos do jogo que o componente mudou ou criou, sem os do proprio mod."""
    out = set()
    for arq in (f"MAPPINGS.{n}", f"UNINSTALL.{n}"):
        p = next((x for x in pasta_comp.glob("*") if x.name.upper() == arq), None)
        if p:
            for linha in decodificar(p.read_bytes()).splitlines():
                m = re.match(r"\s*(override/[^\t]+\.\w{2,4})(?=\t|\s|$)", linha.replace("\\", "/"), re.I)
                if m:
                    out.add(m[1].split("/", 1)[1].lower())
    return out


def pasta_do_registro(jogo, tp2):
    """A pasta BACKUP do .tp2, sem depender de maiuscula."""
    p = jogo
    for parte in tp2.replace("\\", "/").split("/"):
        p = next((x for x in p.iterdir() if x.name.lower() == parte.lower()), None)
        if p is None:
            return None
    m = re.search(r'^\s*BACKUP\s+[~"]([^~"]+)[~"]', decodificar(p.read_bytes()), re.M | re.I)
    p = jogo
    for parte in m[1].replace("\\", "/").strip("/").split("/") if m else ["?"]:
        p = next((x for x in p.iterdir() if x.name.lower() == parte.lower()), None) if p else None
    return p


def celulas(arquivos, de):
    """{jogo: N | 'regra' | '-'} de um componente."""
    conta, lugar = collections.Counter(), False
    for a in arquivos:
        n, _, e = a.rpartition(".")
        if e in LUGAR:
            donos = de.get((n, e), set())
        elif e in ("are", "wed", "tis", "mos", "pvrz"):
            j = jogo_da_area(n if e != "pvrz" else n[0] + n[1:])
            donos = {j} if j else set()
        else:
            continue
        lugar |= bool(donos)
        conta.update(donos)
    return {j: conta[j] or ("-" if lugar else "regra") for j in JOGOS}


def motivo(motivos, mod, comp, jogo):
    for chave in (f"{mod}:{comp}", mod):
        d = motivos.get(chave, {})
        if t := d.get(jogo) or d.get("*"):
            return t
    return ""


def medir(jogo, l):
    de = alcance(l)
    out = []
    log = decodificar((jogo / "WeiDU.log").read_bytes())
    tp2 = {m[1].replace("\\", "/").split("/")[0].upper(): m[1] for m in re.finditer(r"^~([^~]+)~", log, re.M)}
    for mod, d in ler_log(log).items():
        reg = pasta_do_registro(jogo, tp2[mod])
        for n, nome in d["componentes"]:
            pasta = reg / str(n) if reg else None
            if not pasta or not pasta.is_dir():
                out.append({"mod": mod, "comp": n, "nome": nome, "arquivos": None, "cel": {j: "?" for j in JOGOS}})
                continue
            arqs = tocados(pasta, n)
            out.append({"mod": mod, "comp": n, "nome": nome, "arquivos": len(arqs), "cel": celulas(arqs, de)})
    return out


def abertas(linhas, motivos):
    return [(x["mod"], x["comp"], x["nome"], j) for x in linhas for j in JOGOS
            if x["cel"][j] in ("-", "?") and motivo(motivos, x["mod"], x["comp"], j).split(":")[0] in ("", "aberto")]


def texto_md(linhas, motivos):
    falta = abertas(linhas, motivos)
    t = ["# Matriz mod x jogo (P53)", "", "Gerado por `ferramentas/matriz_mods.py`; não editar à mão. Os motivos ficam em `docs/matriz-motivos.json`.",
         "Número = recursos daquele jogo que o componente mudou na versão final. `regra` = arquivo geral, vale na saga toda. Medir arquivo não é ver em jogo.", "",
         f"{len(linhas)} componentes; células sem efeito e sem motivo: {len(falta)}.", "", "| Mod | Comp. | Nome | " + " | ".join(JOGOS) + " |",
         "|---" * (3 + len(JOGOS)) + "|"]
    notas = []
    for x in linhas:
        cel = []
        for j in JOGOS:
            v = str(x["cel"][j])
            if v in ("-", "?"):
                m = motivo(motivos, x["mod"], x["comp"], j)
                if m and m not in notas:
                    notas.append(m)
                v = f"{m.split(':')[0]} [{notas.index(m) + 1}]" if m else "**FALTA**"
            cel.append(v)
        t.append(f"| {x['mod']} | {x['comp']} | {x['nome'].replace('|', '/')[:70]} | " + " | ".join(cel) + " |")
    t += ["", "## Notas", ""] + [f"{i}. {n}" for i, n in enumerate(notas, 1)]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    linhas = medir(a.jogo, Leitor(a.jogo))
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    if a.json:
        a.json.write_text(json.dumps(linhas, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.md:
        a.md.write_text(texto_md(linhas, motivos), encoding="utf-8")
    falta = abertas(linhas, motivos)
    por = collections.defaultdict(list)
    for mod, comp, _nome, j in falta:
        por[mod, comp].append(j)
    print(f"{len(linhas)} componentes, {len(falta)} celula(s) sem efeito e sem motivo, em {len(por)} componente(s)")
    return 1 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
