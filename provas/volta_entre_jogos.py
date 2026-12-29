#!/usr/bin/env python3
"""volta_entre_jogos.py - de cada jogo concluido para cada outro, ha caminho? E cada area, se alcanca? (P284; so le o jogo; pc-linux, 29/12/2026)

Usa o grafo do pontos_sem_volta.py da EET (portas, mapa-mundi, cenas), com tres cuidados que ele nao tem:
  so o WORLDMAP conta, que e o mapa da saga inteira na campaign.2da (o BGMAP e do palacio do Dragonspear; somar os tres dava caminho que nao existe)
  livre = porta e mapa, quando quiser; cena = roteiro ou conversa, em geral uma vez so e com condicao: nao se conta como volta
  a area inicial de cada zona e onde a equipe FICA depois do fim do jogo (FICA)
Limite: estar ligada no mapa nao diz se a area esta a vista e alcancavel naquele save; isso so a partida responde.
O juizo escrito de cada par mora no volta-entre-jogos-juizo.json; par sem juizo, ou juizo que o grafo desmente, da saida 1.
Uso: python3 volta_entre_jogos.py JOGO [--md ARQ] [--json ARQ] [--com-luth]      ~20 s.   --com-luth: conta a ligacao Easthaven-Kuldahar do mod
Saida 0 = tudo julgado e de acordo com o grafo; 1 = nao
"""
import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import pontos_sem_volta as s  # noqa: E402
from matriz_mods import JOGOS, jogo_da_area  # noqa: E402

JUIZO = Path(__file__).with_name("volta-entre-jogos-juizo.json")
SAGA = ("BG1", "SoD", "BG2", "ToB")
FICA = {"saga": "ar0020", "IWD1": "id2000", "IWD2": "iw1000", "BP": "oh8000"}  # vencido o IWD2, o navio (cais.tph); o IWD1, a casa do Hjollder, em Kuldahar (vitoria_no_hjollder.tph)
LUTH = {("id2100", "id1000"), ("id1000", "id2100")}  # saida_de_easthaven.tph
zona = lambda a: "saga" if jogo_da_area(a) in SAGA else jogo_da_area(a)  # noqa: E731


def ler(jogo, com_luth=False):
    l = s.Leitor(jogo)
    r = s.levantar(l)
    _marca, liga = s.mapa(l.ler("worldmap", "wmp"))
    r["mapa"] = {(a, b) for a, b in liga if a in r["areas"] and b in r["areas"]} | (LUTH if com_luth else set())
    return r


def medir(r):
    """{area: 'livre' | 'cena' | 'nunca' | 'solta'} (solta = o programa nao achou quem entra nela: sala de teste, ou furo da leitura) a partir de onde a equipe fica, na zona da propria area; e {(zona, zona): 'livre'|'cena'|'nunca'}"""
    fora = s.soltas(r)
    todas = {a for a in r["areas"] if zona(a) in FICA}
    livre = s.grafo(r["porta"], r["mapa"])
    tudo = s.grafo(r["porta"], r["mapa"], {(a, b) for a, b in r["cena"] if a != "*"})
    alc = {z: (s.alcance(a, livre), s.alcance(a, tudo)) for z, a in FICA.items()}
    area = {a: "livre" if a in alc[zona(a)][0] else "cena" if a in alc[zona(a)][1] else "solta" if a in fora else "nunca" for a in todas}
    par = {(x, y): "livre" if FICA[y] in alc[x][0] else "cena" if FICA[y] in alc[x][1] else "nunca" for x in FICA for y in FICA}
    return area, par


def conferir(par, juizo):
    ruim = [f"par sem juizo: {x}|{y}" for x, y in par if f"{x}|{y}" not in juizo]
    ruim += [f"juizo que sobrou: {k}" for k in juizo if tuple(k.split("|")) not in par]
    for (x, y), v in par.items():
        j = juizo.get(f"{x}|{y}", {}).get("volta", "")
        if x != y and v == "nunca" and j.startswith(("sim", "uma vez")):
            ruim.append(f"{x}|{y}: o juizo diz '{j}' e o jogo nao tem caminho nenhum")
        if x != y and v == "livre" and not j.startswith("sim"):
            ruim.append(f"{x}|{y}: ha caminho livre e o juizo diz '{j}'")
    return ruim


def texto(r, area, par, juizo, jogo):
    conta = collections.defaultdict(collections.Counter)
    for a, v in area.items():
        conta[jogo_da_area(a)][v] += 1
    out = ["# P284: de cada jogo concluído, dá para voltar aos outros?", "", f"Gerado por `volta_entre_jogos.py` lendo `{jogo}`; não editar à mão. O juízo de cada par está em `volta-entre-jogos-juizo.json`. Nada foi jogado para esta tabela.", "",
           "saga = Baldur's Gate, Dragonspear, Baldur's Gate II e Trono de Bhaal, que são um mapa só.", "", "## De cada jogo para cada outro", "", "| De (concluído) | Para | No jogo | Volta? | Por onde | O que falta | Proposta |", "|---|---|---|---|---|---|---|"]
    for (x, y), v in par.items():
        j = juizo.get(f"{x}|{y}", {})
        out.append(f"| {x} | {y} | {v if x != y else '-'} | {j.get('volta', '?')} | {j.get('como') or '-'} | {j.get('falta') or '-'} | {j.get('proposta') or '-'} |")
    out += ["", "No jogo: livre = porta ou mapa, quando quiser; cena = só por roteiro ou conversa; nunca = nenhum caminho.", "", "## Áreas de cada jogo, contadas de onde a equipe fica depois do fim", "", "| Jogo | Áreas | Livres | Só por cena | Nenhum caminho | Entrada não achada |", "|---|---|---|---|---|---|"]
    out += [f"| {g} | {sum(conta[g].values())} | {conta[g]['livre']} | {conta[g]['cena']} | {conta[g]['nunca']} | {conta[g]['solta']} |" for g in JOGOS]
    out += ["", "Só por cena, na saga, é quase tudo sala de sonho, de vídeo, de desafio ou masmorra de uma passagem (Irenicus, Spellhold, o Abismo). A lista área por área sai com `--json`.", "", "## O que só a partida responde", "",
            "1. **O norte de Baldur's Gate depois do Dragonspear.** `bdcut08` tira de dez áreas (de BG0100 a BG1300) as marcas de alcançável e visitada, e nenhum roteiro as devolve. Fica a de abrir pelo vizinho: chegando a pé pela ponte do Wyrm, talvez reabra.",
            "2. **A estrada do Dragonspear** (`BD1000`) nasce escondida no mapa e só aparece a quem passou por ela; o acampamento (`BD3000`) fecha e reabre `BD2000`, `BD5000` e `BD7400` conforme o enredo.", "3. **O palácio do Dragonspear** (`BD0010` a `BD0050`) está em outro mapa e `ar0602` o apaga ao começar o Baldur's Gate II: conta como fechado.",
            "4. **A saga fechada:** vencida a última luta, o jogo acaba no epílogo. O último lugar de onde se anda por tudo é o plano de bolso, antes dela; o guia já avisa (componente 840).", "5. **Ida e volta em cada par, com uma missão esquecida feita em cada jogo:** é o critério do pedido, e nada disso foi jogado.", ""]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--com-luth", action="store_true")
    o = ap.parse_args(argv)
    r, juizo = ler(o.jogo, o.com_luth), json.loads(JUIZO.read_text(encoding="utf-8"))
    area, par = medir(r)
    if o.md:
        o.md.write_text(texto(r, area, par, juizo, o.jogo.name), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps({a: [jogo_da_area(a), v] for a, v in sorted(area.items())}, indent=0), encoding="utf-8")
    ruim = conferir(par, juizo)
    c = collections.Counter((jogo_da_area(a), v) for a, v in area.items())
    print(*(f"{g}: {sum(c[g, v] for v in ('livre', 'cena', 'nunca', 'solta'))} areas, livres {c[g, 'livre']}, so por cena {c[g, 'cena']}, sem caminho {c[g, 'nunca']}, entrada nao achada {c[g, 'solta']}" for g in JOGOS), sep="\n")
    print({f"{x}>{y}": v for (x, y), v in par.items() if x != y})
    print(*ruim or ["todo par julgado, e o juizo bate com o jogo"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
