#!/usr/bin/env python3
"""manual_dos_kits.py - P205 da EET: o que o manual oficial promete por nivel a cada kit, a tabela do jogo cumpre? (so le; 26/12/2026)

Promessas: manual_dos_kits.json, colhido do manual do BG2EE (Mastering Melee and Magic, paginas anotadas) nas DUET-MAGIAS-DE-KIT-1 a 8; kits do IWD1 sem pagina.
Regra de cada linha: "cada N desde D" (1 uso no nivel D e mais um a cada N), "D e cada N" (no D e nos multiplos de N) ou a lista de niveis. Vale ate o nivel 20;
acima disso o original e que manda (habilidades_originais.py). Os NUMEROS de cada poder sao do poderes_de_classe.py; aqui so quando e quantas vezes ele vem.
Uso: python3 manual_dos_kits.py [--jogo PASTA] [--md ARQ]       saida 1 = promessa que a tabela nao cumpre, ou poder que nao existe
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

DADOS = Path(__file__).with_name("manual_dos_kits.json")
TETO = 20
NOTAS = """
## O que a leitura do manual deixou (26/12/2026)
- Livro contra jogo não muda kit: a fonte de cada kit é o jogo original (P199, P206). As diferenças do livro ficam nas DUET-MAGIAS-DE-KIT-1 a 8, quase todas sem página conferida.
- Matador de Magos: o manual diz 10% de falha de magia por golpe; o BG2 comprado e a saga têm 25% (efeito 60 da `SPCL133`), e o texto do kit na tela diz 25%. O manual é que está velho.
- Números também iguais ao manual e ao BG2: Fúria do Berserker e do Bárbaro, Postura Defensiva, Kai, Giro Ofensivo e Defensivo, Bênção de Lathander.
- Druida: a imunidade a veneno vem no 9 (Icewind Dale) e não no 15, e as formas do Icewind Dale se somam às do Baldur's Gate (componente 1380).
- Paladino e patrulheiro (DUET-MAGIAS-DE-KIT-1 e 2): níveis e usos iguais aos do BG2 comprado. Única diferença, a favor do livro: Detectar o Mal é à vontade (a magia se devolve ao ser usada), do componente 100 do IWDification.
- Inimigo racial: o manual se contradiz (+4 no dano na p. 30, no ataque na p. 60). É do motor, não de arquivo nosso: fica.
- A tabela do Algoz é a `CLABPA06`; a `CLABPA05` não é dele.
- NÃO conferido aqui: canções, armadilhas por faixa de nível, dança do xamã e os poderes da Lua Negra e da Alma Solar contra um manual (o arquivo não traz os níveis).
"""


def niveis(regra):
    """os niveis ate 20 em que a regra da um uso"""
    if isinstance(regra, list):
        return sorted(regra)
    if m := re.fullmatch(r"cada (\d+) desde (\d+)", regra):
        return list(range(int(m[2]), TETO + 1, int(m[1])))
    if m := re.fullmatch(r"(\d+) e cada (\d+)", regra):
        return sorted({int(m[1]), *range(int(m[2]), TETO + 1, int(m[2]))})
    raise ValueError(f"regra desconhecida: {regra}")


def conferir(promessas, tabelas, existe):
    """[(linha, niveis no jogo, erro)]; tabelas = {tabela: {AP_x: niveis}}"""
    out = []
    for x in promessas:
        tem = [n for n in tabelas.get(x["tabela"], {}).get(x["poder"], []) if n <= TETO]
        quer = niveis(x["regra"])
        out.append((x, tem, "" if tem == quer and existe(x["poder"][3:].lower()) else "o arquivo do poder nao existe" if tem == quer else f"o manual pede {quer}"))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--jogo", default=str(Path.home() / "Jogos/_prova-iwd2ui"))
    a.add_argument("--md")
    a = a.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import magias_iguais as g
    sys.path.insert(0, str(g.EET / "ferramentas"))
    from fontes_classes import poderes
    from lojas_itens import Leitor
    l = Leitor(Path(a.jogo))
    ps = json.loads(DADOS.read_text(encoding="utf-8"))
    tabelas = {t: poderes((l.ler(t, "2da") or b"").decode("latin-1")) for t in {x["tabela"] for x in ps}}
    import classes_do_livro as cl
    for t, trocas in (cl.no_lugar(l) if cl.instalado(l) else {}).items():  # poder da ficha no lugar do poder do jogo: a promessa de quando e quantas vezes vale para ele
        for velha, (p, ns) in trocas.items():
            tabelas.get(t, {}).setdefault("GA_" + velha, ns)
            if p.troca[1] is None:  # saiu de vez: o numero e o nivel agora sao os da fonte da ficha (P341), e quem os cobra e o classes_do_livro.py
                ps = [x for x in ps if (x["tabela"], x["poder"]) != (t, "AP_" + velha)]
    from enxuga import trocados
    for velho, novo in trocados(a.jogo).items():  # 2750: a tabela passou a dar o que ficou
        for t in tabelas.values():
            for p in ("AP_", "GA_"):
                if p + novo.upper() in t:
                    t.setdefault(p + velho.upper(), t[p + novo.upper()])
    r = conferir(ps, tabelas, lambda n: bool(l.ler(n, "spl")))
    ruins = [x for x in r if x[2]]
    if a.md:
        def nome(n):
            d = l.ler(n, "spl") or b""
            return l.txt(struct.unpack_from("<i", d, 8)[0]) if len(d) > 0x72 else ""
        linhas = ["# O que o manual promete a cada kit e o que o jogo dá (P205)", "",
                  f"Gerado por `manual_dos_kits.py` em cima de `{Path(a.jogo).name}`. Não editar à mão. {len(r)} promessas, {len(ruins)} sem cumprir. Níveis até {TETO}.", "",
                  "| Kit | Poder | Manual | No jogo | Resposta |", "|---|---|---|---|---|"]
        linhas += [f"| {x['kit']} | {nome(x['poder'][3:].lower()) or x['o_que']} (`{x['poder']}`) | {x['o_que']}; {x['fonte']} | {', '.join(map(str, t))} | {e or 'cumpre'} |" for x, t, e in r]
        Path(a.md).write_text("\n".join(linhas) + "\n" + NOTAS, encoding="utf-8")
    print(f"{len(r)} promessas do manual | sem cumprir: {len(ruins)}")
    for x, t, e in ruins:
        print("  ", x["kit"], x["poder"], x["o_que"], "| no jogo", t, "|", e)
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
