#!/usr/bin/env python3
"""triar_luta.py - P154: da um destino proposto a cada linha do texto_efeito.py --todos --luta (so le; 01/01/2027)

Quatro grupos: outro = a tela mostra o texto de outro feitico; mudo = o texto so diz de quanto em quanto tempo a criatura usa; numero = o texto diz um valor e o arquivo faz outro;
calado = o arquivo faz algo que o texto nao conta. O resto e motivo (nao e defeito), com a razao escrita aqui. Nada muda no jogo: quem decide e aplica e a EET.
Uso: python3 triar_luta.py JOGO SAIDA.md SAIDA.json      saida 1 = nenhum texto lido
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import texto_efeito as t

SINONIMO = {"spcl412", "spcl811", "spwm101d", "spcl104", "idwi220", "iwwi220", "spin112", "spin182", "spin644", "spin185", "spin165", "spin155", "iwpr719", "iwpr720", "bdsumfir", "dw#adban", "spin774", "spwi298", "dw#andri",
            "dw#abyfs", "spin181", "dw#mfesc", "dw#nyopp"}
MENU = "O texto é o do poder inteiro, com as opções; o nome diz qual delas é esta."
MOTIVO = {
    "uvty": MENU, "uvds01": MENU, "uvas03": MENU, "uvth06": MENU, "uvdv06": "O texto diz o resultado (falha ou passa), e o ajuste de 10 é o meio de chegar nele.",
    "uvss05": "A cura é somada pela biblioteca do jogo (CURA_PROPRIA), 1d8 por círculo; no arquivo ela é 0 de propósito.",
    "uvsw02b": MENU, "uvdv02": "O texto diz metade do nível; o arquivo traz o valor de cada nível.", "uvim08": "O texto diz 1 ponto de vida por nível; \"perde\" não é dreno de nível.",
    **{n: "A cura a mais é do Discípulo da Vida (2 mais o círculo), só para quem tem o poder, e a ficha dele já diz." for n in
       ("sppr103", "sppr215", "sppr315", "sppr401", "sppr404", "sppr502", "sppr607", "sppr713", "sppr746", "sppr737")},
    "uvogas": "O texto diz que essas armas e elementos não ferem: é a imunidade.", "uvs3f": "O texto diz que nada o atinge e que ele não age.",
    "uvlgarr": "É o botão de desligar: o texto é o da arma do corpo.", "uvtcabr": "É o botão de desligar: o texto é o da arma do corpo.",
    "uvph04": "Os golpes moram na lâmina criada.", "spwi633": "Os golpes moram na criatura chamada.", "uvw633": "Os golpes moram na criatura chamada.", "spwi621": "Os golpes moram na criatura chamada.",
    "uvw621": "Os golpes moram na criatura chamada.", "spwi718": "O redemoinho mora na criatura chamada.", "spin127": "Os golpes e o sopro moram na arma do corpo novo.",
    "uvds13": "Duas garras de 1d4 e mordida de 1d6 viram três ataques de 1d5: o motor só tem uma arma por corpo, e a média é a mesma.",
    "uvtd05": "O motor só tem uma arma por corpo: garras e mordida de dados diferentes viram ataques iguais, perto da média.",
    "uvfi01": "O texto diz dois terços de 1d10 mais o nível: no 20 é o 1d7+13 do arquivo.", "spwi999": "O arquivo põe a vida em -11: mata.",
    "uvrn08": "A morte mora no golpe seguinte.", "uvma05": "O texto diz \"uma ilusão dele\": é a cópia chamada.", "uvje05": "O texto diz que o inimigo luta por ele.",
    "uvds10": "O texto diz que voa até o ponto.", "spwi299": "Piada do jogo original, de propósito.", "ohnrdkil": "Resultado sorteado da magia desvairada: o texto é o da mágica que sorteia.",
    "ohnvrd2": "Resultado sorteado da magia desvairada: o texto é o da mágica que sorteia.", "dw#cc": "Pacote do SCS: lança feitiços prontos, e cada um tem o próprio texto.",
    "ohbcdis": "A lentidão vem por dentro da doença (efeito 78).", "ohbjoke2": "A lentidão vem por dentro da doença (efeito 78).", "spin836": "O Desejo sorteia o resultado.",
    "spin829": "O dano e o atordoamento moram no projétil criado.", "dwsw505": "É a criatura-sombra que luta; \"fugir\" aí é do lançador.", "ohbdemi3": "Aprisionamento e labirinto, no motor, são o mesmo sumiço do alvo.",
    "iwwi719": "O dano é o da víbora chamada.", "spin117": "O dano a mais vem com a Força que o texto já diz.",
}
NUMERO = {"uvbk01", "uvbb01", "uvss01", "uvss02", "iwwi909", "iwpr427", "iwpr323", "iwpr514", "iwpr517", "iwwi612", "iwpr717", "iwwi511", "iwwi902", "iwwi220", "uvocon", "sppr698", "sppr984", "ohhdrain", "iwwi421", "spin783", "spin822"}
GRUPOS = {"outro": "Mostra o texto de outro feitiço", "mudo": "O texto só diz de quanto em quanto tempo", "numero": "O número do texto não é o do arquivo", "calado": "O arquivo faz e o texto não conta", "motivo": "Não é defeito"}


def prefixo(n, casas):
    return max((k for k in casas if n.startswith(k)), key=len, default=None)


def grupo(campo, diz, feitico, texto, outros):
    """(grupo, razao) de uma linha"""
    if k := prefixo(feitico, MOTIVO):
        return "motivo", MOTIVO[k]
    if feitico in outros and feitico not in SINONIMO:
        return "outro", f"A tela mostra a descrição de {outros[feitico]}."
    if campo == "outro feitiço":
        return "motivo", "Mesma magia com outro nome, ou variação dela: o texto serve."
    if texto.strip().splitlines()[-1].startswith("Esta criatura pode usar este poder") and len(texto) < 90:
        return "mudo", "Falta dizer o que o poder faz."
    if prefixo(feitico, NUMERO) or campo == "dano e cura" and diz != "não diz" or campo == "promessa":
        return "numero", "O texto diz um valor ou um efeito e o arquivo faz outro."
    return "calado", "O arquivo faz e o texto não conta."


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if len(a) != 3 or a[0].startswith("-"):
        sys.exit(__doc__)
    import magias_iguais as g
    from lojas_itens import Leitor
    jogo, fora = Path(a[0]), Counter()
    linhas, total = t.levantar(jogo, None, fora, t.LUTA)
    casos = json.loads(t.MOTIVOS.read_text(encoding="utf-8"))
    l2, m2, tem, esconde, *_ = t.f.carregar(jogo)
    ficha = set(t.alvos(l2, m2, tem, esconde))  # o que se aprende ou a classe, o kit, a raca e o alto nivel dao
    l, soltas = Leitor(jogo), [k for k, c in t.com_destino(linhas, casos) if not c]
    outros = {n: k[2].removeprefix("o texto é o de ") for k in soltas if k[0] == "outro feitiço" for n in k[4]}
    out = []
    for campo, nome, diz, faz, fs, juiz in soltas:
        gr, por = grupo(campo, diz, fs[0], g.descricao(l, fs[0]), outros)
        out.append({"campo": campo, "nome": nome, "feiticos": fs, "texto": diz, "arquivo": faz, "grupo": gr, "por": por, "do_jogador": bool(ficha & set(fs)), "veio_do_original": bool(juiz and juiz[1] == "igual")})
    Path(a[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    com_texto = total + sum(v for k, v in fora.items() if k != "sem texto")
    conta, feiticos = Counter(x["grupo"] for x in out), defaultdict(set)
    for x in out:
        feiticos[x["grupo"]] |= set(x["feiticos"])
    md = ["# Dano, bônus e estado: o texto contra o arquivo", "",
          f"Gerado por `univo-core/entregas-eet/triar_luta.py` na `{jogo.name}`. Não editar à mão. É proposta: nada foi mudado no jogo.", "",
          f"Lidos {total} textos dos {com_texto} que existem. Ficaram fora: " + ", ".join(f"{v} ({k})" for k, v in fora.items() if k != "sem texto") + ".", "",
          "| Grupo | Linhas | Feitiços | Linhas do que o jogador aprende ou ganha |", "|---|---|---|---|",
           *(f"| {GRUPOS[k]} | {conta[k]} | {len(feiticos[k])} | {sum(x['grupo'] == k and x['do_jogador'] for x in out)} |" for k in GRUPOS), "", "**Negrito** = o jogador aprende ou ganha; o resto é poder de criatura, lido na ficha dela.", ""]
    for k in GRUPOS:
        md += [f"## {GRUPOS[k]}", "", "| Feitiço | Arquivo | Campo | O texto diz | O arquivo faz | " + ("Por quê |" if k == "motivo" else "Já vinha do original |"), "|---|---|---|---|---|---|"]
        md += ["| " + " | ".join(str(y).replace("|", "/") for y in (("**{}**" if x["do_jogador"] else "{}").format(x["nome"] or "(sem nome)"), " ".join(x["feiticos"]), x["campo"], x["texto"], x["arquivo"], x["por"] if k == "motivo" else "sim" if x["veio_do_original"] else "")) + " |"
               for x in sorted((x for x in out if x["grupo"] == k), key=lambda x: (not x["do_jogador"], x["nome"], x["campo"]))] + [""]
    Path(a[1]).write_text("\n".join(md), encoding="utf-8")
    print(total, "lidos de", com_texto, dict(conta), {k: len(v) for k, v in feiticos.items()})
    return int(not total)


if __name__ == "__main__":
    sys.exit(main())
