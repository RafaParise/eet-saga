#!/usr/bin/env python3
"""feiticos_iguais.py - P153 e P155 da EET: feiticos que fazem a mesma coisa com nomes diferentes, e feiticos de verdade que ninguem alcanca (so le; 25/12/2026)

P153: compara efeito por efeito, em cada nivel de conjurador, todo feitico que se aprende, sem olhar o nome.
P155: todo feitico com nome e descricao que o jogador nao alcanca: escondido na HIDESPL.2DA, sem pergaminho no mundo, ou sem classe, kit, raca ou item que o de.
Uso: python3 feiticos_iguais.py [--jogo PASTA] [--md FEITICOS-IGUAIS-E-ESCONDIDOS.md]       saida 1 = par igual na mesma lista sem motivo em IGUAIS, ou feitico de verdade sem destino em VEREDITO
"""
import argparse
import json
import itertools
import re
import struct
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iguais as g  # noqa: E402

NIVEIS = (1, 3, 5, 7, 9, 11, 13, 15, 17, 18, 20, 25, 30)
ENFEITE = g.ENFEITE["saga"]
# o recurso so conta onde muda o efeito: criatura chamada, arte de forma, feitico dado ou tirado, lista de escolha
COM_NOME = {67, 331, 135, 171, 172, 214, 151, 147, 148, 146, 232, 255, 122, 123, 112}


def limpo(e):
    """o que o efeito faz, sem o que so desenha"""
    p2 = e["p2"] if e["op"] != 12 or e["p1"] or e["dados"] else 0
    return (str(e["op"]), e["p1"], p2, e["quando"], e["dur"], e.get("atraso", 0), e["dados"], e["lados"], e["sv"], e["sb"], e.get("chance", (0, 100)),
            e["res"] if e["op"] in COM_NOME else "", e.get("filtro", ()))


def raio(l, ids, proj):
    """(raio da area do projetil, quem ela poupa); 0 = um alvo so"""
    d = l.ler(ids.get(proj - 1, ""), "pro") if proj > 1 else b""
    if len(d) < 0x300 or struct.unpack_from("<H", d, 8)[0] != 3:
        return 0, ""
    return struct.unpack_from("<H", d, 0x206)[0], ("", "só inimigos", "", "só aliados")[struct.unpack_from("<I", d, 0x200)[0] >> 6 & 3]


IMUNE = {15: "elfo é imune", 19: "meio-elfo é imune", 36: "só bons", 183: "só maus", 1: "morto-vivo é imune"}  # linhas da SPLPROT.2DA


def marcas(l):
    """linhas da SPLPROT que nao sao imunidade: a 63 (esquiva) e as UV_INCHADA do componente 1250, que so trocam o feitico pela sombra; pelo nome, porque o numero muda a cada montagem"""
    return {63} | {int(x.split("_")[0]) for x in l.ler("splprot", "2da").decode("latin-1").split() if re.fullmatch(r"\d+_UV_(NAO_)?INCHADA\w*", x)}


def imunes(efeitos, nome, fora=frozenset({63})):
    """quem o proprio feitico deixa de fora (efeitos 318 e 324 contra ele mesmo), sem as linhas de 'fora' (marcas)"""
    v = {(e["p1"], e["p2"]) for e in efeitos if e["op"] in (318, 324) and e["res"] == nome and not e["fundo"] and e["p2"] not in fora}
    return tuple(sorted({IMUNE.get(y, "tem outros imunes") if not x else "tem outros imunes" for x, y in v})), tuple(sorted(v))


def projeteis(l):
    out = {}
    for x in l.ler("projectl", "ids").decode("latin-1").splitlines():
        p = x.split()
        if len(p) > 1 and re.fullmatch(r"\d+|0x[0-9a-fA-F]+", p[0]):
            out[int(p[0], 0)] = p[1].lower()
    return out


def digital(l, ids, nome, cedo, fora=frozenset({63})):
    """{nivel: (efeitos, uso)}: uso = (alvo, alcance, raio, quem a area poupa, imunes)"""
    d, out = l.ler(nome, "spl"), {}
    for nv in (n for n in NIVEIS if n >= cedo):
        b = g.habilidade(d, nv)
        if b is None:
            return {}
        tudo = g.colher(l.ler, "saga", nome, nv)
        ef = tuple(sorted(limpo(e) for e in tudo if e["op"] not in ENFEITE and not (e["op"] in g.SEGUE["saga"] and e["op"] not in (111, 122))
                          and not (e["op"] == 146 and e["res"].startswith("dw#"))))
        out[nv] = (ef, (d[b + 0xC], struct.unpack_from("<H", d, b + 0xE)[0], *raio(l, ids, struct.unpack_from("<H", d, b + 0x26)[0]), imunes(tudo, nome, fora)))
    return out


def so_forca(ef):
    """o mesmo efeito sem tempo, teste nem chance"""
    return tuple(sorted({(x[0], x[1], x[2], x[6], x[7], x[11], x[12]) for x in ef}))


def compara(a, b):
    """'igual' | 'uso' (so alcance, alvo ou area) | 'tempo' (so duracao, teste ou chance) | None"""
    nvs = [n for n in a if n in b]
    if not nvs or not all(a[n][0] and b[n][0] for n in nvs):
        return None
    if all(a[n][0] == b[n][0] for n in nvs):
        return "igual" if all(a[n][1] == b[n][1] for n in nvs) else "uso"
    return "tempo" if all(so_forca(a[n][0]) == so_forca(b[n][0]) for n in nvs) else None


# ---------------------------------------------------------------- P155: quem alcanca
def citados(l, ext, conhecidos):
    """{feitico: [arquivos dessa extensao que o citam]} pelo nome de 8 letras"""
    out = defaultdict(list)
    er = re.compile(rb"[#a-z0-9_\-!]{4,}" if ext == "2da" else rb"[#a-z0-9_\-!]{4,8}")
    for n in l.nomes(ext):
        achados = {y.decode("latin-1") for y in er.findall(l.ler(n, ext).lower())}
        if ext == "2da":  # nas tabelas de kit e de alto nivel o nome vem com AP_, GA_ ou FA_ na frente
            achados |= {x[3:] for x in achados if x[:3] in ("ap_", "ga_", "fa_")}
        for x in achados & conhecidos:
            out[x].append(n)
    return out


def carregar(jogo):
    from conferir_magias import ensinadas, levantar, magias
    from lojas_itens import Leitor, levantar as mundo
    l = Leitor(jogo)
    m = magias(l)
    tem, _ = levantar(m, ensinadas(l))
    esconde = {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin-1").splitlines()[3:] if "1" in x.split()[1:]}
    _itens, lojas, onde = mundo(l)
    return l, m, tem, esconde, lojas, onde


def pergaminhos(l):
    """{magia: [itens que a ensinam]}"""
    out = defaultdict(list)
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) < 0x72 or struct.unpack_from("<H", d, 0x1C)[0] != 11:
            continue
        o, q, fx = struct.unpack_from("<IHI", d, 0x64)
        for k in range(q):
            c, i = struct.unpack_from("<HH", d, o + 56 * k + 0x1E)
            for z in range(i, i + c):
                e = g.efeito(d, fx + 48 * z)
                if e["op"] == 147:
                    out[e["res"]].append(n)
    return out


def sem_enfeite(nome):
    """nome para comparar: sem acento, sem '(lancado anteriormente)'"""
    t = unicodedata.normalize("NFKD", re.sub(r"\(.*?\)", "", nome)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", t.lower())


# feitico de verdade (mago ou sacerdote, com nivel) que ninguem alcanca e que nao e copia: destino escrito a mao, conferido em 25/12/2026
OPCAO, PECA = "opção", "peça"
VEREDITO = {
    # 29/12: ja tinham nome e ganharam o texto no 2230
    "bdmepwat": ("poder", "Sopro do mephit da água."), "beguile": ("poder", "Olhar de demônio."), "dw#fitel": ("poder", "O salto dos demônios."), "spwi931": ("poder", "O salto dos demônios."),
    "spwi015": ("poder", "Golpe de gelo de mercenário."), "spwi025": ("poder", "Raio de criatura, versão curta."), "spwi026": ("poder", "Raio de criatura, versão curta."), "spwi027": ("poder", "Raio de criatura, versão curta."),
    "iwwi081": (PECA, "Só a figura: não muda regra nenhuma da luta."), "iwpr609": (PECA, "O jogador tem o mesmo no Escudo Entrópico (`sppr615`)."),
    "ohddivrt": (OPCAO, "Castigo Divino de inimigo, 9º nível: 4d10 de frio e inconsciência em toda a área à vista. Sem pergaminho."),
    "spwi402": (OPCAO, "Pronto, com pergaminho (`scrl1v_`), mas escondido e sem loja. O BG2 o escondeu de propósito: quem salta por cima de porta ou de cena pode travar uma missão. Decidir sabendo disso."),
    "spin825": (OPCAO, "Vira drow de verdade. Falta texto próprio: usa o de Transmutar Outro. É de 1º nível no arquivo: escolher um nível."),
    "marw201": (OPCAO, "Pronto, com texto próprio e quatro formas por nível: lança feitiços mais rápido."),
    "marw301": (OPCAO, "Pronto, com texto próprio e quatro formas por nível: Destreza e ataque mais rápido."),
    "marw401": (OPCAO, "Pronto, com texto próprio e cinco formas por nível: tira a espera entre um feitiço e outro. É forte."),
    "ohprgd10": (OPCAO, "Pronto, de sacerdote, 14 formas por nível. Útil para grupo mau."),
    "idwi904": (OPCAO, "A névoa de 9º nível do Malavon, do IWD1. Uma forma só: faltam as por nível, se for para crescer."),
    "spwi299": (OPCAO, "Brincadeira do BG2, com pergaminho e sem loja. Funciona."),
    "idwi517": (PECA, "Contatar Outros Planos, do IWD1: só abre a conversa com o espírito numa cena."),
    "iwwi526": (PECA, "Mesmo efeito da Porta Dimensional (`spwi402`): se ela entrar, este sobra (P153)."),
    "dw#mfesc": (PECA, "Fuga das criaturas do SCS: faz sumir quem lança."), "dw#nyopp": (PECA, "Versão do SCS para inimigo, feita com a Projetar Imagem."),
    "dw#darkl": (PECA, "Poder de inimigo do SCS."), "dw#abyfs": (PECA, "Golpe de Fogo de demônio, com o texto do comum."), "dw#adban": (PECA, "Aprisionamento com outro nome, para inimigo."),
    "dw#qalac": (PECA, "Atividade Melhorada, que já é poder de alto nível."),
    "idpr398": (PECA, "Invocação de um xamã do IWD1; cabe na conta das invocações do P93."), "idpr399": (PECA, "Invocação de um xamã do IWD1; cabe na conta das invocações do P93."),
    "spin813": (PECA, "Maldição de cena, com o texto do Dedo da Morte."), "spin824": (PECA, "Maldição de cena, com o texto do Dedo da Morte."),
    "spin530": (PECA, "Efeito de criatura: só baixa a resistência a veneno."), "spin545": (PECA, "Poder dos githyanki."), "spin723": (PECA, "Efeito de anel do SoD."),
    "spin632": (PECA, "Carta de um baralho mágico, com o texto de outro feitiço."), "spin634": (PECA, "Carta de um baralho mágico, com o texto de outro feitiço."),
    "spin635": (PECA, "Carta de um baralho mágico, com o texto de outro feitiço."), "spin636": (PECA, "Carta de um baralho mágico, com o texto de outro feitiço."),
    "spin956": (PECA, "Sopro de criatura."), "spyanc01": (PECA, "Poder de elemental, sem ícone."), "bddelend": (PECA, "Luz de cena do SoD."), "ibodhi7": (PECA, "Escudo da Bodhi (Ascension), com o texto do Escudo de Fogo."),
    "mdk2summ": (PECA, "Brincadeira ligada a um item."), "u!kgen": (PECA, "Uso da lâmpada do gênio."), "spja01": (PECA, "O Chamado Harpista da Jaheira."),
    **{n: (PECA, "Outra versão da Porta Dimensional (`spwi402`), de cena ou de criatura.") for n in ("dw#vmjum", "spwi926", "spwi982", "spwi994", "spwi995")},
    **{n: (PECA, "Resposta da Mortalha de Fogo ao pular de um alvo para outro.") for n in ("idwi511x", "idwi511y", "iwwi511x", "iwwi511y")},
    **{n: (PECA, "Versão de criatura ou item das Bolas de Neve de Snilloc, que já se aprende (`spwi204`).") for n in ("idwi220", "iwwi220")},
    **{n: (PECA, "Versão de criatura do Escudo Antimagia, que já se aprende (`spwi630`).") for n in ("iwwi087", "iwwi601")},
    "effv1": (PECA, "Parte do Vômito de Víboras do IWD2 (P93)."), "iwpr720": (PECA, "Parte do Tremor do IWD2 (P93)."), "spwm188": (PECA, "Surto de magia selvagem."),
    "dwsw723": (PECA, "Marca do SCS para inimigo que já começa protegido."),
    "spwi298": (PECA, "Sub-escolha de contingência."), "iwwi605": (PECA, "A Névoa Ácida do IWD2 para criatura; o par dela já se aprende (`spwi614`)."),
}


# P153: par igual em tudo na MESMA lista (mago ou sacerdote) que fica, e por que; conferido em 25/12/2026
IGUAIS = {
    ("sppr221", "sppr332"): "É a mesma magia em duas listas: a do druida no 2º nível e a do clérigo no 3º, como no IWD2. O arquivo de uma exclui o clérigo e o da outra, o druida. Tirar uma tira a magia daquela classe.",
    ("sppr504", "sppr550"): "O Chamar Espírito é a versão do xamã e fica escondido do clérigo e do druida. Tirar um tira a magia do xamã ou do clérigo.",
}


def sem_motivo(ps, m):
    """pares iguais em tudo, da mesma lista, sem motivo escrito. Entre mago e sacerdote nao conta: tirar um tira o feitico daquela classe inteira"""
    return [(a, b) for c, a, b, *_ in ps if c == "igual" and m[a][0] == m[b][0] and (a, b) not in IGUAIS]


def nomeados(pasta):
    """os poderes de criatura a que o 2230 deu nome: nunca foram feitico de livro"""
    f = Path(pasta) / "univo_eet/poderes/textos.json"
    return {n for n, x in json.loads(f.read_text(encoding="utf-8")).items() if "nome" in x.get("muda", [])} if f.exists() else set()


def escondidos(l, m, tem, esconde, poder=()):
    """[(feitico, nome, tipo, nivel, classe, motivo)] dos que tem nome e descricao e o jogador nao alcanca; classe: copia | poder | P93 | opcao | peca | ?"""
    from magias_iwd2 import CRIAR, EQUIVALE
    p93 = {"iw" + x[2:] for x in CRIAR | set(EQUIVALE)}
    nome = {n: l.txt(struct.unpack_from("<i", d, 8)[0]) for n in l.nomes("spl") if len(d := l.ler(n, "spl")) > 0x72}
    livre = (tem[1] | tem[2]) - esconde | {"spwi124", "spwi222", "spwi723"}  # os tres da magia selvagem vem com o kit do mago selvagem
    alvo = {n for n, v in nome.items() if v and v != "<NO TEXT>" and (n in p93 or len(g.descricao(l, n)) > 60) and n not in livre}
    c2, cs = citados(l, "2da", alvo), citados(l, "spl", alvo)
    alcanca = livre | {n for n in alvo if set(c2.get(n, [])) - {"hidespl", "wildmag", "speldesc", "splautos"}}
    while novos := {n for n in alvo - alcanca if set(cs.get(n, [])) & (alcanca - {n})}:
        alcanca |= novos
    nomes, out = {sem_enfeite(nome[n]) for n in alcanca if n in nome}, []
    for n in sorted(alvo - alcanca):
        d = l.ler(n, "spl")
        tipo, nv = struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x34)[0]
        if n in VEREDITO:
            c = VEREDITO[n]
        elif sem_enfeite(nome[n]) in nomes:
            c = ("cópia", "")
        elif n in p93:
            c = ("P93", "")
        elif tipo not in (1, 2) or not nv or n in poder:
            c = ("poder", "")
        else:
            c = ("?", "")
        out.append((n, nome[n], tipo, nv, *c))
    return out, len(alvo & alcanca), len(alvo)


def pares(l, m, usa):
    """[(tipo da igualdade, a, b, medidas de a, medidas de b)]"""
    ids, fora = projeteis(l), marcas(l)
    d = {n: digital(l, ids, n, 2 * m[n][1] - 1, fora) for n in usa}
    out = []
    for a, b in itertools.combinations(sorted(usa), 2):
        c = compara(d[a], d[b])
        if c:
            out.append((c, a, b, medidas(l, a, d[a]), medidas(l, b, d[b])))
    return out


def medidas(l, n, d):
    nv = max(x for x in d if x <= 20)
    ef, (_alvo, alcance, area, poupa, fora) = d[nv]
    x = g.medir(l.ler, "saga", n, nv)
    return {"alcance": 0 if _alvo in (5, 7) else alcance, "área": area, "poupa": poupa, "fora": fora[0], "duração": max((e[4] for e in ef if e[3] in (0, 10)), default=0),
            "teste": g.resiste(x), "ajuste": min((e[9] for e in ef if e[8]), default=0)}


def mostra(m, x, n):
    area = "um alvo" if not x["área"] else "em área" + (f", {x['poupa']}" if x["poupa"] else ", pega todos")
    alc = "no próprio" if not x["alcance"] else "toque" if x["alcance"] <= 5 else f"{round(x['alcance'] * 0.3)} m"
    return f"{m[n][2]} (`{n}`, {m[n][1]}º): {alc}; {area}; {g.tempo(x['duração'])}; {x['teste']}" + (f" com {x['ajuste']:+d}" if x["ajuste"] else "") + "".join(f"; {y}" for y in x["fora"])


def relatorio(ps, m, esc, alcancados, total, semloja, jogo):
    so = lambda c: [x for x in esc if x[4] == c]  # noqa: E731
    mesma = lambda p: m[p[1]][0] == m[p[2]][0]  # noqa: E731
    nome = lambda n: f"{m[n][2]} (`{n}`)"  # noqa: E731
    iguais = [p for p in ps if p[0] == "igual"]
    a = [p for p in iguais if mesma(p)]
    b = [p for p in iguais if not mesma(p) and sem_enfeite(m[p[1]][2]) != sem_enfeite(m[p[2]][2])]
    c = [p for p in iguais if not mesma(p) and p not in b]
    perto = [p for p in ps if p[0] != "igual" and mesma(p)]
    t = ["# Feitiços iguais e feitiços escondidos (P153 e P155)", "",
         f"Gerado por `feiticos_iguais.py`; não editar à mão. Base lida: `{jogo}`. Tudo saiu dos arquivos; nada foi lançado em jogo para estas listas.", "",
         "## Resumo", "",
         f"- **Iguais com outro nome:** na mesma lista (só mago ou só sacerdote) há {len(a)} {'par igual' if len(a) == 1 else 'pares iguais'} em tudo" + (": " + "; ".join(f"{m[p[1]][2]} e {m[p[2]][2]}" for p in a) if a else "") + ".",
         f"- Entre mago e sacerdote há {len(b)} pares iguais com nome diferente. Tirar um deles tira o feitiço daquela classe inteira.",
         f"- {len(perto)} pares da mesma lista têm o mesmo efeito, mas mudam tempo, alcance, área ou teste. Não são iguais; estão na tabela para decidir.",
         f"- **Escondidos ou sem acesso:** {len(so(OPCAO))} feitiços de verdade podem virar opção. {len(so('P93'))} são do IWD2 e já estão na conta do P93.",
         f"- Só com uma criatura, sem loja: {', '.join(m[n][2] for n in semloja) or 'nenhum'}. O mago comum não tem onde comprar o pergaminho.", "",
         "## Iguais em tudo, na mesma lista (P153)", "", "Ficam os dois de cada par, cada um com o motivo. Par novo sem motivo faz o programa sair 1.", "", "| Um | Outro | Por que ficam os dois |", "|---|---|---|"]
    t += [f"| {nome(x)} | {nome(y)} | {IGUAIS.get((x, y), 'SEM MOTIVO ESCRITO')} |" for _, x, y, _, _ in a]
    t += ["", "O patrulheiro/clérigo usa as duas listas e pode ver a Lâmina de Gelo nos dois níveis [Provável, pela regra das classes; não visto em jogo]. É a mesma magia, sem prejuízo.", ""]
    t += ["## Iguais em tudo, um do mago e outro do sacerdote", "", "Recomendo manter os dois; no máximo, dar o mesmo nome.", "", "| Um | Outro |", "|---|---|"]
    t += [f"| {nome(x)} | {nome(y)} |" for _, x, y, _, _ in b]
    t += ["", f"Com o mesmo nome nas duas listas, o que é normal: {'; '.join(m[p[1]][2] for p in c)}.", "",
          "## Mesmo efeito, com outra medida, na mesma lista", "", "Tempo, alcance e teste medidos no nível 20. \"Pega todos\" inclui o seu grupo. Na Escuridão, os 6 s são de cada toque: a área continua no chão.", "", "| Um | Outro |", "|---|---|"]
    t += [f"| {mostra(m, u, x)} | {mostra(m, v, y)} |" for _, x, y, u, v in perto]
    t += ["", "## Escondidos que podem virar opção (P155 e P156)", "", "| Feitiço | De quem | Nível no arquivo | O que falta e o cuidado |", "|---|---|---|---|"]
    t += [f"| {x[1]} (`{x[0]}`) | {'mago' if x[2] == 1 else 'sacerdote'} | {x[3]}º | {x[5]} |" for x in so(OPCAO)]
    t += ["", "Todos os de mago precisam de pergaminho à venda, e de sair da `HIDESPL.2DA` os que estão nela.", "",
          "## Do IWD2, já trazidos só para as criaturas (P93)", "", "Têm uma forma só, com a força de nível alto. Servem de base, não prontos. A `iwwi214` também existe, mas é a Força do BG2, não a do IWD2.", "",
          "; ".join(f"{x[1]} (`{x[0]}`)" for x in so("P93")) + ".", "",
          "## Peças internas: deixar escondidas", "", "| Feitiço | Por quê |", "|---|---|"]
    t += [f"| {x[1]} (`{x[0]}`) | {x[5]} |" for x in so(PECA)]
    t += ["", "## O resto, só a conta", "",
          f"- São {total} arquivos com nome e descrição fora das listas de aprender. {alcancados} o jogador alcança por classe, kit, alto nível, domínio ou outro feitiço.",
          f"- {len(so('cópia'))} repetem o nome de um que já se alcança: versões para criatura, item ou cena.",
          f"- {len(so('poder'))} são poderes de criatura, de item ou de cena, e não feitiços de livro.",
          "- Escuridão e Luzes Dançantes já saíram da `HIDESPL.2DA`. O feiticeiro já as escolhe; falta o pergaminho à venda para o mago.",
          "- Defeito de nome: `idwi511x`, `idwi511y`, `iwwi511x` e `iwwi511y` mostram uma fala de personagem no lugar do nome (texto 272795). São peças da Mortalha de Fogo.",
          "- `sppr414`, `sppr510` e `sppr699` são as versões do BG2 de Causar Ferimentos e Ferir. Estão escondidas com razão.", ""]
    return "\n".join(t).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-iwd2ui")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l, m, tem, esconde, _lojas, onde = carregar(a.jogo)
    xama = {n for n in tem[2] & esconde if re.fullmatch(r"sppr[1-6]50", n)}
    usa, p = (tem[1] | tem[2]) - esconde | xama, pergaminhos(l)
    ps = pares(l, m, usa)
    esc, alcancados, total = escondidos(l, m, tem, esconde, nomeados(a.jogo))
    semloja = [n for n in sorted(tem[1] - esconde) if not any(o.startswith("sto:") for i in p[n] for o in onde.get(i, []))]
    conta = {c: sum(x[4] == c for x in esc) for c in dict.fromkeys(x[4] for x in esc)}
    print(f"{len(usa)} feitiços que se aprendem; pares: " + ", ".join(f"{c} {sum(x[0] == c for x in ps)}" for c in ("igual", "uso", "tempo")) + f"; fora do alcance: {conta}; sem loja: {semloja}")
    ruim = [x for x in esc if x[4] == "?"]
    for x in ruim:
        print("  sem destino escrito:", *x[:4])
    iguais = sem_motivo(ps, m)
    for x, y in iguais:
        print(f"  igual sem motivo escrito: {m[x][2]} ({x}) e {m[y][2]} ({y})")
    if a.md:
        a.md.write_text(relatorio(ps, m, esc, alcancados, total, semloja, a.jogo.name), encoding="utf-8")
    return int(bool(ruim or iguais) or not usa)


if __name__ == "__main__":
    sys.exit(main())
