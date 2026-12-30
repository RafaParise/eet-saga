#!/usr/bin/env python3
"""retratos_racas.py - P318: os retratos das racas novas entram na lista da criacao. Componente 4 do univo_aparencia.

As imagens sao nossas (gerar_retratos.py) e ficam em docs/retratos-racas/BASE.jpg; nome no jogo, sexo e pedido em docs/retratos-racas.json.
Cada uma vira BASE + S, M e L no tamanho do jogo e um nome a mais no fim da lista do retratos.py (M_ZZRET.lua), que tem de estar no jogo antes.
Uso: python3 ferramentas/retratos_racas.py guardar DESENHOS       (depois de OLHAR a folha.png: leva os desenhos aprovados para docs/)
     python3 ferramentas/retratos_racas.py montar|instalar|tirar|conferir JOGO [--aplicar] [--final]
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as g  # noqa: E402
import iwd2_ui  # noqa: E402
import retratos as rt  # noqa: E402
from gerar_retratos import arquivo  # noqa: E402

DOCS = Path(__file__).resolve().parent.parent / "docs"
IMAGENS = DOCS / "retratos-racas"
LISTA = rt.LUA.upper()


def itens():
    return json.loads((DOCS / "retratos-racas.json").read_text(encoding="utf-8"))


def guardar(origem, destino=IMAGENS):
    """leva os desenhos do gerador para o projeto; falta de um para tudo antes de gravar"""
    pares = [(origem / f"{arquivo(x['nome'])}.png", x["base"]) for x in itens()]
    faltam = [p.name for p, _ in pares if not p.is_file()]
    if faltam:
        raise SystemExit(f"falta desenhar: {', '.join(faltam)}")
    destino.mkdir(parents=True, exist_ok=True)
    for p, base in pares:
        Image.open(p).convert("RGB").save(destino / f"{base}.jpg", quality=93)
    return len(pares)


def lista_tpa(xs):
    pares = ", ".join(f"{{'{x['base']}', {x['sexo']}}}" for x in xs)
    return ("// gerado por ferramentas/retratos_racas.py\n"
            f"APPEND ~{rt.LUA}~ ~-- univo_aparencia 4: racas novas\nfor _, r in ipairs({{ {pares} }}) do table.insert(portraits, r) end~\n")


def montar(mod, imagens=IMAGENS):
    xs, d = itens(), mod / "dados/retratos"
    faltam = [x["base"] for x in xs if not (imagens / f"{x['base']}.jpg").is_file()]
    if faltam:
        raise SystemExit(f"sem imagem aprovada em {imagens}: {', '.join(faltam)}")
    shutil.rmtree(d, ignore_errors=True)
    (d / "bmp").mkdir(parents=True)
    for x in xs:
        for t, b in rt.recortar((imagens / f"{x['base']}.jpg").read_bytes()).items():
            (d / "bmp" / f"{x['base']}{t}.bmp").write_bytes(b)
    (d / "lista.tpa").write_text(lista_tpa(xs))
    for p in g.FONTE.iterdir():
        if p.is_file() and p.resolve().parent != mod.resolve():
            shutil.copy2(p, mod)


def instalado(jogo):
    return bool(re.search(r"^~UNIVO_APARENCIA/\S+ #\d+ #4 ", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def tamanho(p):
    with Image.open(p) as im:
        return im.size


def conferir(jogo):
    ov = {p.name.upper(): p for p in (jogo / "override").iterdir()}
    falhas = [] if instalado(jogo) else ["componente 4 do univo_aparencia fora do WeiDU.log"]
    if LISTA not in ov:
        return falhas + [f"falta {rt.LUA}"]
    lista = re.findall(r"\{'([^']+)', ([12])\}", ov[LISTA].read_text(errors="replace"))
    marcas = {}
    for n, _ in lista:
        p = next((ov[k] for k in (f"{n}L.BMP".upper(), f"{n}.BMP".upper(), f"{n}M.BMP".upper()) if k in ov), None)
        if p:
            marcas[n] = rt.impressao(p.read_bytes())
    for x in itens():
        b = x["base"]
        if lista.count((b, str(x["sexo"]))) != 1:
            falhas.append(f"{x['nome']}: {b} aparece {lista.count((b, str(x['sexo'])))} vez(es) na lista")
        for t, tam in rt.TAMANHOS.items():
            p = ov.get(f"{b}{t}.BMP")
            if not p or tamanho(p) != tam:
                falhas.append(f"{x['nome']}: {b}{t}.bmp falta ou tem outro tamanho")
        falhas += [f"{x['nome']}: mesmo rosto que {n}" for n, m in marcas.items() if n != b and b in marcas and (m ^ marcas[b]).bit_count() <= rt.PERTO]
    return falhas


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("guardar", "montar", "instalar", "tirar", "conferir"))
    p.add_argument("pasta", type=Path)
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--final", action="store_true")
    a = p.parse_args(argv)
    jogo = a.pasta.resolve()
    if a.acao == "guardar":
        print(f"{guardar(jogo)} retratos em {IMAGENS}")
        return 0
    if a.acao == "montar":
        montar(g.MOD)
        return 0
    if a.acao == "conferir":
        falhas = conferir(jogo)
        print("\n".join(falhas) or f"{len(itens())} retratos das racas novas na lista da criacao")
        return int(bool(falhas))
    if jogo == iwd2_ui.FINAL.resolve() and not a.final:
        print("RECUSADO: a versao final so muda com o Rafael (--final)")
        return 2
    tem = instalado(jogo)
    if not a.aplicar:
        print(f"simulacao: {a.acao} em {jogo} (instalado agora: {'sim' if tem else 'nao'})")
        return 0
    if tem:
        g.weidu(jogo, "--force-uninstall", "4")
        if instalado(jogo):
            print("nao desinstalou")
            return 1
    if a.acao == "tirar":
        return 0
    montar(jogo / "univo_aparencia")
    saida = g.weidu(jogo, "--force-install", "4")
    falhas = conferir(jogo)
    print("\n".join(falhas + [saida[-1500:]]) if falhas else f"{len(itens())} retratos das racas novas na lista da criacao")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
