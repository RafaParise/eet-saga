#!/usr/bin/env python3
"""titulos_na_ficha.py - P385 a P388: gera a tabela que mostra o titulo de cada um na placa da ficha, sem mexer em classe, kit nem poder. Componente 2720, aprovado pelo Rafael em 31/12/2026.

A tela reconhece a pessoa pelo NUMERO da biografia dela (characters[id].biography), nunca pelo nome: um protagonista chamado Xan nao ganha o titulo do Xan. Companheiro com a historia
em duas numeracoes (Baldur's Gate e a do 2) entra com as duas. Os seis usam o numero que o 2690 cria ao instalar; nos saves velhos, a abertura do texto. A lista ao lado da placa segue com a classe e os niveis.
Uso: python3 ferramentas/titulos_na_ficha.py JOGO            escreve mods/univo_eet/lib/titulos.lua
     python3 ferramentas/titulos_na_ficha.py JOGO --saves PASTA...   nos saves ja jogados (subida de nivel, passagens), o numero ainda e o da pessoa? 0 = em todos
     python3 ferramentas/titulos_na_ficha.py JOGO --conferir  o que esta no override e o que os dados mandam? 0 = sim
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_recrutaveis as m  # noqa: E402
import titulos as t  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from provar_fossos_da_equipe import equipe  # noqa: E402

LUA = t.RAIZ / "mods/univo_eet/lib/titulos.lua"
VAZIO, SALTO = 0xFFFFFFFF, 200000  # o texto do Baldur's Gate mora 200000 acima do numero que ele tinha
FUNCAO = """-- gerado por ferramentas/titulos_na_ficha.py (P385 a P388): o titulo de cada um na placa da ficha; a chave e o numero da biografia
uvTitulos = {
%s
}
-- como comeca a biografia de cada um dos seis: nos saves de antes do 2690 o texto e do save (numero de 0xF00000 para cima), igual ou editado. O primeiro nome tambem tem de bater:
-- um defeito antigo do jogo (P384) deixou o Rafael com a biografia da Bodil em sete saves dele
uvComecos = {
%s
}
function uvTitulo(c)
\tif not c then return '' end
\tlocal n = c.biography
\tif uvTitulos[n] then return uvTitulos[n] end
\tif c.PC == 1 and n >= 0xF00000 and n < 0xFFFFFFFF then
\t\tlocal s = string.gsub(Infinity_FetchString(n) or '', '^%%s+', '')
\t\tfor _, x in ipairs(uvComecos) do
\t\t\tif string.sub(s, 1, #x[1]) == x[1] and string.sub(c.name, 1, #x[3]) == x[3] then return x[2] end
\t\tend
\tend
\treturn c.class
end
"""


def numeros(l, rec):
    """{numero da biografia: titulo}"""
    out = {}
    for q, c, _i, _p in m.fichas(l):
        d = l.ler(c, "cre")
        b = struct.unpack_from("<I", d, 0x1CC)[0]
        titulo = rec[q]["titulo"]
        if b == VAZIO or not titulo or t.COPIA.fullmatch(c):
            continue
        nomes = {l.txt(struct.unpack_from("<I", d, 8)[0]).split()[0].upper(), q.rstrip("0123456789").upper()}  # a Branwen entra como "Estatua"
        out[b] = titulo
        outro = b - SALTO if b >= SALTO else b + SALTO
        if any(n in l.txt(b) and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", l.txt(outro) or "") for n in nomes):
            out[outro] = titulo
    return out


def texto(tabela, seis):
    linhas = [f"\t[{n}] = \"{x}\"," for n, x in sorted(tabela.items())] + [f"\t[%uv_bio_{i}%] = \"{x['titulo']}\"," for i, x in enumerate(seis, 1)]
    comecos = [f"\t{{\"{c}\", \"{x['titulo']}\", \"{x['nome']}\"}}," for x in seis for c in x["comecos"]]
    return FUNCAO % ("\n".join(linhas), "\n".join(comecos))


def nos_saves(pastas, tabela, rec):
    """({companheiro: niveis em que foi visto certo}, [erro]) de todo BALDUR.gam destas pastas"""
    niveis, ruim = {}, []
    for g in sorted({x for p in pastas for x in Path(p).rglob("*") if x.name.lower() == "baldur.gam"}):
        for _, c in equipe(g.read_bytes()):
            q, b = c[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower(), struct.unpack_from("<I", c, 0x1CC)[0]
            if not rec.get(q, {}).get("titulo"):
                continue
            if tabela.get(b) == rec[q]["titulo"]:
                niveis.setdefault(q, []).append(max(c[0x234:0x237]))
            else:
                ruim.append(f"{q}: biografia {b} em {g.parent}")
    return niveis, ruim


def main(argv=None):
    a = argv or sys.argv[1:]
    l, d = Leitor(Path(a[0])), json.loads(t.DADOS.read_text(encoding="utf-8"))
    tabela = numeros(l, d["recrutaveis"])
    if "--saves" in a:
        niveis, ruim = nos_saves(a[a.index("--saves") + 1:], tabela, d["recrutaveis"])
        todos = [q for q, x in d["recrutaveis"].items() if x["titulo"]]
        v = [n for x in niveis.values() for n in x]
        print(*ruim[:20], f"{len(niveis)} de {len(todos)} companheiros, {len(v)} fichas, niveis {min(v, default=0)} a {max(v, default=0)}; {len(ruim)} erro(s)", sep="\n")
        return int(bool(ruim) or len(niveis) < len(todos))
    novo = texto(tabela, d["seis"])
    if "--conferir" not in a:
        saida = Path(a[a.index("--saida") + 1]) if "--saida" in a else LUA
        saida.write_text(novo, encoding="utf-8")
        print(saida, novo.count("] = "), "numeros")
        return 0
    ruim = []
    posto = next((x.read_text(encoding="utf-8") for x in (Path(a[0]) / "override").iterdir() if x.name.lower() == "m_uvtitu.lua"), "")
    par = lambda s: dict(re.findall(r'\[(-?\w+|%\w+%)\] = "([^"]+)"', s))  # noqa: E731
    tem, quer = par(posto), par(novo)
    ruim += [f"{n}: '{tem.get(n)}' em vez de '{x}'" for n, x in quer.items() if not n.startswith("%") and tem.get(n) != x]
    for x in d["seis"]:
        n = [int(k) for k, v in tem.items() if v == x["titulo"]]
        bio = " ".join(l.txt(n[0]).split()) if n and n[0] > 0 else ""
        dele = next((" ".join(f.read_text(encoding="utf-8").split()) for f in (Path(a[0]) / "characters").iterdir() if f.name.upper() == x["ficha"] + ".BIO"), None)
        if not bio or bio != dele:
            ruim.append(f"{x['quem']}: o numero {n} nao e a biografia dele")
    menu = next(x.read_text(encoding="utf-8", errors="replace") for x in (Path(a[0]) / "override").iterdir() if x.name.lower() == "ui.menu")
    if menu.count("uvTitulo(") != 3:
        ruim.append(f"ui.menu com {menu.count('uvTitulo(')} titulos em vez de 3")
    print(*ruim, f"{len(tem)} numeros; {len(ruim)} falta(s)", sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
