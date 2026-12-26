#!/usr/bin/env python3
"""provar_pintura_bolsa.py - P198, numa CÓPIA com o univo_bolsa instalado: um exemplar de cada um dos desenhos de bolsa, na mochila de duas pessoas, pintado parte por parte. Umas 3 min por caso, uma partida por vez.

Casos: tinta = fotografa de fábrica, com UMA parte pintada de cada vez, grava, carrega e fotografa de novo; janela = a loja do Rupert com clique de verdade: escolhe a bolsa, a cor, paga, sai.
O programa julga ponto a ponto, no lugar de cada bolsa: a parte pintada mudou, o resto do ícone não, e depois de carregar está igual. A folha DESTINO/folha.png é para olhar.
Uso: python3 provar_pintura_bolsa.py COPIA DESTINO [--base SAVE] [--casos tinta,janela] [--so-comparar]      Saída 0 = certo; 1 = defeito; 2 = sem prova."""
import argparse
import re
import sys
from pathlib import Path

import gerar_pintura_bolsa as g
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_equipe as q  # noqa: E402
from provar_reforma import eval_  # noqa: E402

ESCALA = 720 / 768
MUDOU = 12  # níveis de cor; com 24, tinta escura em parte escura (o engate do estojo) passava por não pintada
CORES = (149, 47, 122)  # verde, vermelho e azul da pintura do item: longe das cores de fábrica
SAVE = "000000001-(Abdel)-Gravação-Rápida"  # a primeira gravação da partida; a segunda ganha "-2" (25/12: pedir a "-2" não carregava nada e não dava erro)
ONDE = "if e:GetActiveEngine() ~= inventoryScreen then uvLog('%s fora do inventario') return end local t = {} for k, v in pairs(characters[id].equipment) do if v.item and v.item.res and v.item.res ~= '' then t[#t + 1] = k .. '=' .. v.item.res end end uvLog('tem %s ' .. table.concat(t, ' '))"


def faz(quem, x):
    return eval_(f"ActionOverride(Player{quem},{x})")


def exemplares(b):
    """uma bolsa por desenho, a primeira que tem loja; metade para cada pessoa"""
    out = {}
    for n, ic in b.item.items():
        out.setdefault(ic, n)
    itens = [out[ic] for ic in b.nomes]
    return itens[:7], itens[7:]


def rodadas(b):
    return max(len(d["orig"]) for d in b.d.values())


def tinta(item, parte, cor):
    return f"for _, a in ipairs(uvItPinta('x', '{item}', {{ [{parte}] = {cor} }})) do C:Eval(a) end"


def original(item):
    return f"for _, a in ipairs(uvItOriginal('x', '{item}')) do C:Eval(a) end"


def fases_tinta(b, dupla):
    out = [(1200, "uvLog('comeca')")] + [(400, faz(i + 1, f'GiveItemCreate("{n}",Myself,1,0,0)')) for i in (0, 1) for n in dupla[i]]

    def ver(nome):
        o = [(1500, "e:SelectEngine(inventoryScreen)")]  # Infinity_ActivateInventory() chamada do mapa não abre nada (25/12)
        for i in (0, 1):
            o += [(1200, f"Infinity_OnPortraitLClick({i}) Infinity_UpdateLuaStats()"), (300, ONDE % ((f"{nome}{i}",) * 2)), (2000, f"uvLog('{nome}{i}')")]
        return o + [(1500, "e:SelectEngine(worldScreen)")]
    out += ver("fabrica")
    for r in range(rodadas(b)):
        for n in (*dupla[0], *dupla[1]):
            ps = list(b.d[b.item[n]]["orig"])
            out.append((120, original(n)))
            if r < len(ps):
                out.append((120, tinta(n, ps[r], CORES[r])))
        out += ver(f"parte{r}")
    # todas as partes juntas, gravar, voltar ao original, carregar: tem de vir pintada do save
    for n in (*dupla[0], *dupla[1]):
        out += [(120, tinta(n, k, c)) for k, c in zip(b.d[b.item[n]]["orig"], CORES)]
    out += ver("tudo") + [(5000, eval_("SaveGame(1)"))] + [(120, original(n)) for n in (*dupla[0], *dupla[1])]
    return out + ver("limpa") + [(12000, f"loadScreen:LoadGame('{SAVE}')")] + ver("carregada") + [(500, "uvLog('fim')")]


def fotos(b):
    return ["fabrica", *(f"parte{r}" for r in range(rodadas(b))), "tudo", "limpa", "carregada"]


def fases_janela():
    out = [(1200, "uvLog('comeca')")] + [(400, faz(1, f'GiveItemCreate("{n}",Myself,1,0,0)')) for n in ("BAG02", "BAG05", "BAG04")]
    out += [(2500, eval_("ActionOverride(Player1,GiveGoldForce(500))")), (300, "uvLog('ouro ' .. game:GetPartyGold())"), (3500, eval_('ActionOverride(Player1,StartStore("UVRUPERT",Player1))')), (22000, "uvLog('rupert')")]
    # o estado da janela a cada 0,7 s enquanto os cliques andam é o que diz em que linha e parte se clicou
    out += [(3000, "uvLog('mundo ouro ' .. game:GetPartyGold()) e:SelectEngine(inventoryScreen)"), (3000, "uvLog('saiu')")]
    return out + [(500, "uvLog('fim')")]


# a lista tem 4 linhas de 43 pontos a partir de y=163: cajado, pedras, saco e cinto (o escolhido, em 293); a 2a parte dele é o couro; 450 é o vazio abaixo delas
CLIQUES = ("log:UVREF.rupert$ espera:0.5 foto:rupert clique:444,674 espera:1 foto:lista clique:300,450 espera:0.5 foto:vazio clique:330,293 espera:0.6 foto:bolsa clique:615,330 espera:0.4 clique:936,560 espera:0.6 foto:marcada "
           "clique:803,674 espera:0.8 foto:paga clique:640,674 espera:0.8 clique:640,674 log:UVREF.saiu$ espera:0.4 foto:saiu")


def vagas(copia):
    t = (copia / "override/ui.menu").read_text(encoding="utf-8")
    t = t[t.index("name 'INVENTORY'"):]
    achou = re.findall(r'slot\s*\{[^{}]*?area\s+(\d+) (\d+) \d+ \d+[^{}]*?slotinfo\s+"characters\[id\]\.equipment\.(\w+)"', t)
    # a janela é de 1024x768 e a tela tem 720 de altura: tudo encolhe para 93,75%, com o meio em 640 (25/12: sem a escala, o recorte pegava meio saco)
    return {v: (640 + (int(x) - 512) * ESCALA, int(y) * ESCALA) for x, y, v in reversed(achou)}


def recorte(foto, onde):
    x, y = onde
    lado = g.pi.LADO * ESCALA
    return np.asarray(Image.open(foto).convert("RGB").resize((g.pi.LADO, g.pi.LADO), Image.BILINEAR, box=(x, y, x + lado, y + lado)), int)


def mascaras(d):
    """{parte: máscara LADO x LADO}, de onde a tinta pode cair"""
    out = {}
    for k, rle in zip(g.pi.PARTES, g.pi.camadas(d["parte"], d["tom"], d["xy"], d["w"], d["h"])):
        px, i = bytearray(), 0
        while i < len(rle):
            if rle[i]:
                px.append(rle[i])
                i += 1
            else:
                px += bytes(rle[i + 1] + 1)
                i += 2
        out[k] = np.frombuffer(bytes(px), np.uint8).reshape(g.pi.LADO, g.pi.LADO) > 0
    return out


def gorda(m):
    a = np.pad(m, 1)
    return np.logical_or.reduce([np.roll(a, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)])[1:-1, 1:-1]


def julga(b, copia, destino, linhas):
    """(defeitos, sem prova, [(bolsa, recortes)])"""
    onde, ruim, sem, tiras = vagas(copia), [], [], []
    for pessoa in (0, 1):
        tem = {m[1]: dict(x.split("=") for x in m[2].split()) for l in linhas if (m := re.match(r"tem (\w+?)%d (.*)" % pessoa, l))}
        if faltam := [n for n in fotos(b) if n not in tem or not (destino / "tinta" / f"{n}{pessoa}.png").is_file()]:
            sem.append(f"pessoa {pessoa}: sem {', '.join(faltam)}")
            continue
        for vaga, item in tem["fabrica"].items():
            if item.upper() not in b.item or vaga not in onde:
                continue
            d = b.d[b.item[item.upper()]]
            nome, ps, ms = f"{item} ({b.item[item.upper()]})", list(d["orig"]), mascaras(d)
            r = {n: recorte(destino / "tinta" / f"{n}{pessoa}.png", onde[vaga]) for n in fotos(b)}
            tiras.append((nome, r))
            if any(tem[n].get(vaga) != item for n in r):
                sem.append(f"{nome}: mudou de lugar")
                continue
            mexeu = {n: np.abs(x - r["fabrica"]).max(2) > MUDOU for n, x in r.items()}
            for i in range(rodadas(b)):
                m = mexeu[f"parte{i}"]
                if i >= len(ps):
                    if m.sum() > 6:
                        ruim.append(f"{nome}: mudou sem ter sido pintada ({m.sum()} pontos)")
                    continue
                dentro, fora = (m & ms[ps[i]]).sum(), (m & ~gorda(ms[ps[i]])).sum()
                if dentro < 0.5 * ms[ps[i]].sum():
                    ruim.append(f"{nome}: {g.NOMES[ps[i]]} mudou só {dentro} de {ms[ps[i]].sum()} pontos")
                if fora > 6:
                    ruim.append(f"{nome}: pintar {g.NOMES[ps[i]]} mudou {fora} pontos de outra parte")
            if mexeu["limpa"].sum() > 6:
                ruim.append(f"{nome}: a cor original não voltou")
            if (n := int((np.abs(r["carregada"] - r["tudo"]).max(2) > MUDOU).sum())) > 6:
                ruim.append(f"{nome}: depois de carregar, {n} pontos diferentes")
    if len(tiras) != len(b.nomes):
        sem.append(f"{len(tiras)} de {len(b.nomes)} desenhos fotografados")
    return ruim, sem, tiras


def folha(b, tiras, saida):
    L, ns = 140, fotos(b)
    im = Image.new("RGB", (150 + L * len(ns), L * len(tiras) + 20))
    dr = ImageDraw.Draw(im)
    for j, n in enumerate(ns):
        dr.text((150 + L * j, 4), n, fill="yellow")
    for i, (nome, r) in enumerate(tiras):
        dr.text((4, 20 + L * i + 60), nome, fill="yellow")
        for j, n in enumerate(ns):
            im.paste(Image.fromarray(r[n].astype(np.uint8)).resize((L - 2, L - 2), 0), (150 + L * j, 20 + L * i))
    im.save(saida)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/_fotos-provas/folha-p129/base-escudos")
    ap.add_argument("--casos", default="tinta,janela")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    b = g.Bolsas(a.copia)
    casos = {"tinta": fases_tinta(b, exemplares(b)), "janela": fases_janela()}
    passos = {"tinta": " ".join(f"log:UVREF.{n}{i}$ espera:0.4 foto:{n}{i}" for n in fotos(b) for i in (0, 1)) + f" {p.FIM}", "janela": f"{CLIQUES} {p.FIM} saves:save,0"}
    casos = {c: casos[c] for c in a.casos.split(",")}
    if a.so_comparar:
        rodada = {c: list(dict.fromkeys(re.findall(r"UVREF (.*)", (a.destino / c / "jogo.log").read_text(errors="replace")))) for c in casos}
    else:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("só roda numa cópia chamada _prova-*")
        rodada = folga.rodar(p, a.copia, a.destino, casos, passos, base=a.base, ganchos={"name 'STORE_BUYSELL'": "uvTick()"})
    ruim, sem = [], [f"{c}: {x}" for c, ls in rodada.items() for x in ls if x.startswith("ERRO")] + [f"{c}: não chegou ao fim" for c, ls in rodada.items() if "fim" not in ls]
    if "tinta" in casos:
        r, s, tiras = julga(b, a.copia, a.destino, rodada["tinta"])
        ruim, sem = ruim + r, sem + s
        if tiras:
            folha(b, tiras, a.destino / "folha.png")
    if "janela" in casos:
        ouro = [int(x) for l in rodada["janela"] for x in re.findall(r"ouro (\d+)", l)]
        print("janela: ouro", ouro)
        if len(ouro) < 2:
            sem.append("janela: ouro não medido")
        elif ouro[0] - ouro[1] != 20:
            ruim.append(f"janela: cobrou {ouro[0] - ouro[1]}, era 20")
    print(*(f"DEFEITO: {x}" for x in ruim), *(f"SEM PROVA: {x}" for x in sem), f"{len(ruim)} defeito(s)", a.destino / "folha.png", sep="\n")
    return 1 if ruim else 2 if sem else 0


if __name__ == "__main__":
    sys.exit(main())
