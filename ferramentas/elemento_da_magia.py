#!/usr/bin/env python3
"""elemento_da_magia.py - P343: o elemento de cada magia que tem brilho de escola (campo 0x22 de 9 a 16), tirado dos DADOS dela (so le).

Segue a magia, os subfeiticos (146, 148, 326, 232, 333...), os .eff (177, 283) e o que o projetil lanca, e soma pontos por efeito; o nome so desempata ou decide quando os efeitos nao dizem nada.
Sem elemento nenhum, vale a referencia da escola (REFERENCIA). A escolha e a prova de cada uma saem na tabela.
Uso: python3 ferramentas/elemento_da_magia.py JOGO [--tabela ARQUIVO.md] [--so NOME...]
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

BRILHO = {9: "necromancia", 10: "alteração", 11: "encantamento", 12: "abjuração", 13: "ilusão", 14: "invocação", 15: "evocação", 16: "adivinhação"}
# sem elemento nos dados: a referencia que a escola pede
REFERENCIA = {9: "morte", 10: "mudança", 11: "mente", 12: "escudo", 13: "miragem", 14: "portal", 15: "força", 16: "visão"}
# magia de sacerdote (tipo 2 em 0x1C) sem elemento: o poder vem da divindade
REFERENCIA_SACERDOTE = {**REFERENCIA, 15: "sagrado", 14: "sagrado"}
DANO = {0x1: "ácido", 0x2: "frio", 0x4: "raio", 0x8: "fogo", 0x20: "veneno", 0x40: "força", 0x200: "fogo", 0x400: "frio"}
# efeito: (elemento, pontos)
EFEITO = {30: ("fogo", 3), 84: ("fogo", 3), 28: ("frio", 3), 85: ("frio", 3), 29: ("raio", 3), 27: ("ácido", 3), 173: ("veneno", 3), 25: ("veneno", 6), 78: ("veneno", 4),
          13: ("morte", 6), 216: ("morte", 6), 238: ("morte", 6), 55: ("morte", 6), 17: ("vida", 6), 32: ("vida", 8), 11: ("vida", 4), 79: ("vida", 4), 224: ("vida", 4), 98: ("vida", 5),
          5: ("mente", 5), 24: ("mente", 5), 39: ("mente", 5), 128: ("mente", 5), 241: ("mente", 5), 76: ("mente", 4), 3: ("mente", 4), 109: ("mente", 3), 175: ("mente", 3), 185: ("mente", 3),
          67: ("portal", 6), 124: ("portal", 6), 186: ("portal", 4), 213: ("portal", 6), 211: ("portal", 6), 331: ("portal", 6), 410: ("portal", 6), 411: ("portal", 6),
          16: ("tempo", 5), 40: ("tempo", 5), 317: ("tempo", 5), 231: ("tempo", 9), 20: ("miragem", 5), 119: ("miragem", 6), 159: ("miragem", 6), 65: ("miragem", 4), 154: ("raiz", 5), 157: ("raiz", 4),
          134: ("pedra", 6), 218: ("pedra", 5), 64: ("pedra", 5), 74: ("morte", 3), 116: ("visão", 5), 193: ("visão", 5), 262: ("visão", 3), 69: ("visão", 3), 63: ("visão", 3)}
NOME = [(r"fog|\bchamas?\b|flam|incendi|ígne|incêndi|meteor|solar|vulcân|magma|lava\b", "fogo"), (r"gelo|gélid|glaci|\bfrio|friment|neve|nevasca|congel|inverno|geada", "frio"),
        (r"relâmpago|raio elétric|elétric|trovão|trovoada|tempestade|choque|\bcadeia de rel", "raio"), (r"ácid|corros", "ácido"), (r"venen|pestil|praga|doença|insetos|nuvem mortal|esporo", "veneno"),
        (r"sagrad|\bdivin|bênção|abençoar|santuári|\borar|\boração|recitar|celestial|sol\b|luz\b|exaltaç|prece|benigna|contra o mal", "sagrado"),
        (r"\bmorte|morto|cadáver|esquelet|espectr|vamp[ií]r|crânio|caveira|sombra|trevas|escurid|negra\b|energia negativa|profan|maldi", "morte"),
        (r"cura|curar|regenera|restaura|reviver|ressurrei|vida\b|vigor", "vida"), (r"pedra|terra\b|terremoto|petrific|rocha|espinhos de ped", "pedra"), (r"água|\bonda|\bmaré|chuva|névoa", "água"),
        (r"vento|\bar\b|furacão|ciclone|nuvem|voo|levita", "vento"), (r"raiz|raízes|emaranh|carvalho|árvore|\bplanta|espinho|casca|animal|animais|\burso|\blobo|natureza|teia", "raiz"),
        (r"invoca|conjura|portal|dimension|teletransp|convocar|chamar", "portal"), (r"feitiço|mágic|mísse", "força")]
# lidas uma a uma em 29/12/2026: onde os dados ou o nome enganam, o que a magia E nos livros (o titulo sem "(lançado anteriormente)")
DECIDIDO = {t: el for el, ts in {
    "sagrado": "Ajudar; Graça de Ilmater; Favor de Ilmater; Resistência de Ilmater; Força de Tempus; Escudo de Helm; Vigília de Helm; Espada de Selûne; Liberdade de Selûne; Escudo de Lathander; Escudo de Lathander Maior; "
               "Escudo da Lua; Lâmina da Lua; Fagulhas da Lua; Parede de Luz Lunar; Porrete de Metal Estelar; Lança de Alicórnio; Raio de Sol; Falso Amanhecer; Palavra Sagrada; Remover Maldição; Proteção Contra Mortos; "
               "Repelir Mortos-vivos; Castigo Divino; Louvação; Recitação; Fúria Virtuosa dos Fiéis; Armadura de Fé; Concha Divina; Aura de Coragem; Aura de Determinação; Aura do Bem; Barreira de Lâminas; Globo de Lâminas; Martelo Espiritual; Caos da Batalha",
    "morte": "Absorver Vida; Drenagem de Vida; Drenar Vida; Deterioração Dolorosa; Beber Sangue; Ritual Sombrio; Causar Dor; Pacto Sombrio; Nuvem de Morcegos; Devorador de Almas; Prender a Alma; Controlar Mortos-vivos; "
             "Proteção contra o Bem; Proteção contra o Bem, Raio de 3m; Proteção contra o Bem, Raio de 3 metros",
    "vida": "Curar Doença; Desacelerar Veneno; Neutralizar Veneno; Evitar Morte; Proteção contra Morte",
    "raiz": "Beleza da Natureza; Frutas Boas; Casco de Tartaruga; Garra Feral; Monte Cambaleante; Convocar Seres do Bosque; Invocar Fungos",
    "veneno": "Destruição Rastejante; Picada de Cobra; Vômito de Víboras; Nuvem Fedorenta; Nuvem de Gás; Contágio",
    "vento": "Grito; Grande Grito; Sufocar; Silêncio, Raio 5 m; Serviçal Aéreo; Viagem Eólica; Redemoinho",
    "água": "Murchamento Horrendo de Abi-Dalzim; Vapor Escaldante; Graxa",
    "pedra": "Tremor; Aprisionamento; Corpo de Ferro",
    "raio": "Aperto Chocante; Carga Estática; Lâminas de Energia; Cadeia de Raios",
    "ácido": "Névoa da Morte",
    "tempo": "Estase Temporal",
    "portal": "Chamar Serpe; Gerar Demônios; Labirinto; Desejo; Desejo Limitado; Expulsão; Teleportar; Teleporte Sem Erro; Viagem Planar; Plano de Bolso; Piscar",
    "mente": "Palavra de Poder; Palavra de Poder, Atordoar; Palavra de Poder: Cegar; Palavra de Poder: Silenciar; Símbolo, Atordoar; Símbolo, Dor; Símbolo, Desesperança; Errar Magia; Perdição",
    "miragem": "Matador Fantasmal; Cegueira; Jato de Cores; Não Detecção",
    "visão": "Adivinhação; Olho do Mago; Olho do Espírito; Óculos de Vistas; Luzes Dançantes",
    "mudança": "Desintegrar; Transmutar Outro; Raio de Enfraquecimento; Mudar Frango; Antifrangador",
    "força": "Arma Encantada; Mão Esmagadora de Bigby; Punho Cerrado de Bigby; Espada de Mordenkainen; Lâmina Fantasma; Raio Rubi de Reversão; Repulsão; Contingência; Dweomer Descuidado de Nahal; Jato Prismático; Esfera Cromática",
    "escudo": "Armadura; Armadura Fantasma; Resistir ao Fogo/Frio; Barreira Elemental Menor; Barreira Inercial; Resistência à Magia; Resistir à Magia; Diminuir Resistência; Dissipar Magia; Imunidade a Feitiços; Imunidade: Conjuração; "
              "Imunidade: Adivinhação; Proteção contra Armas Mágicas; Proteção contra Energia Mágica; Absorção de Feitiço; Absorção de Feitiço Menor; Desvio de Feitiço; Desvio de Feitiço Menor; Escudo de Feitiço; Armadilha de Feitiço",
}.items() for t in ts.split("; ")}
LANCA = {146, 148, 232, 326, 333, 248, 249, 340, 341}


def cabecas(d):
    if len(d) < 0x72:
        return []
    o, n, f = struct.unpack_from("<IHI", d, 0x64)
    out = []
    for h in range(o, o + 40 * n, 40):
        if h + 40 <= len(d):
            q, i = struct.unpack_from("<HH", d, h + 0x1E)
            out.append((struct.unpack_from("<H", d, h + 0x26)[0], [d[f + 48 * k:f + 48 * k + 48] for k in range(i, i + q)]))
    return out


def recurso(e):
    return e[20:28].split(b"\0")[0].decode("latin-1").lower()


class Leitura:
    def __init__(self, l):
        self.l, self.pro = l, {}
        for m in re.finditer(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", l.ler("projectl", "ids").decode("latin-1")):
            self.pro[int(m[1], 0) + 1] = m[2].lower()

    def pontos(self, nome, vistos=None, fundo=0):
        """Counter {(elemento, prova): pontos} da magia e do que ela lanca"""
        vistos = set() if vistos is None else vistos
        c = collections.Counter()
        d = self.l.ler(nome, "spl")
        if nome in vistos or fundo > 3 or not d:
            return c
        vistos.add(nome)
        hs = cabecas(d)
        if not hs:
            return c
        projetil, efs = hs[-1]  # a ultima habilidade e a magia no nivel mais alto
        feitos = set()
        for e in efs:
            if len(e) < 48:
                continue
            op, p1, p2 = struct.unpack_from("<H", e)[0], *struct.unpack_from("<iI", e, 4)
            self.um(c, feitos, op, p1, p2, recurso(e), vistos, fundo, struct.unpack_from("<II", e, 28))
        p = self.l.ler(self.pro.get(projetil, ""), "pro") if projetil > 1 else b""
        if len(p) >= 0x300 and struct.unpack_from("<H", p, 8)[0] == 3:  # projetil de area: magia que ele lanca em volta
            sec = p[0x28:0x30].split(b"\0")[0].decode("latin-1").lower()
            if sec:
                c.update(self.pontos(sec, vistos, fundo + 1))
        return c

    def um(self, c, feitos, op, p1, p2, res, vistos, fundo, dados):
        if op == 12:
            tipo = DANO.get(p2 >> 16)
            if tipo and (op, tipo) not in feitos and (p1 or dados[0]):
                feitos.add((op, tipo))
                c[tipo, "dano"] += 4 if tipo == "força" else 10
        elif op in EFEITO and op not in feitos and not (op in (30, 28, 29, 27, 84, 85, 173) and p1 == 0):
            feitos.add(op)
            el, n = EFEITO[op]
            c[el, f"efeito {op}"] += n
        elif op in (177, 283) and res:
            f = self.l.ler(res, "eff")
            if len(f) >= 0x50:
                self.um(c, feitos, struct.unpack_from("<I", f, 0x10)[0], *struct.unpack_from("<iI", f, 0x1C), f[0x30:0x38].split(b"\0")[0].decode("latin-1").lower(), vistos, fundo, struct.unpack_from("<II", f, 0x38))
        elif op in LANCA and res:
            c.update(self.pontos(res, vistos, fundo + 1))

    def escolher(self, nome):
        """(elemento, prova, brilho, nome na tela)"""
        d = self.l.ler(nome, "spl")
        brilho, r = struct.unpack_from("<H", d, 0x22)[0], struct.unpack_from("<i", d, 8)[0]
        titulo = (self.l.txt(r) or "") if r > 0 else ""
        if limpo(titulo) in DECIDIDO:
            return DECIDIDO[limpo(titulo)], "decidida", brilho, titulo
        c = self.pontos(nome)
        soma, prova = collections.Counter(), collections.defaultdict(list)
        for (el, pr), n in c.items():
            soma[el] += n
            prova[el].append(pr)
        do_nome = next((el for er, el in NOME if re.search(er, titulo.lower())), None)
        if do_nome:
            soma[do_nome] += 7
            prova[do_nome].append("nome")
        if len([1 for el in ("fogo", "frio", "raio", "ácido", "veneno") if "dano" not in prova[el] and soma[el]]) >= 3 and not any("dano" in p for p in prova.values()):
            return "escudo", "protege de vários elementos", brilho, titulo
        if brilho == 9 and soma["força"]:  # dano magico de necromancia (Causar Ferimentos, Toque Macabro) e energia negativa, nao forca pura
            soma["morte"] += soma.pop("força")
            prova["morte"] += prova.pop("força")
        if soma and max(soma.values()) >= 3:
            el = max(soma, key=lambda x: (soma[x], x == do_nome))
            return el, ", ".join(prova[el]), brilho, titulo
        sacerdote = struct.unpack_from("<H", d, 0x1C)[0] == 2
        return (REFERENCIA_SACERDOTE if sacerdote else REFERENCIA)[brilho], "escola", brilho, titulo


def limpo(titulo):
    return titulo.replace("(lançado anteriormente)", "").strip()


def juntar(linhas):
    """mesmo titulo, mesmo elemento: vale o que tem prova nos dados, depois no nome, depois a referencia; no empate, o mais comum"""
    grupos = collections.defaultdict(list)
    for x in linhas:
        if limpo(x[4]):
            grupos[limpo(x[4])].append(x)
    melhor = {}
    for t, xs in grupos.items():
        if len({x[1] for x in xs}) > 1:
            n = collections.Counter(x[1] for x in xs)
            melhor[t] = max(xs, key=lambda x: (("dano" in x[2]) * 3 + (x[2] not in ("escola", "nome")) * 2 + (x[2] == "nome"), n[x[1]], x[0]))
    return [(x[0], m[1], f"igual a {m[0]}", x[3], x[4]) if (m := melhor.get(limpo(x[4]))) and m[1] != x[1] else x for x in linhas]


def todas(l):
    """os nomes com brilho de escola"""
    return [n for n in sorted(l.nomes("spl")) if len(d := l.ler(n, "spl")) >= 0x72 and struct.unpack_from("<H", d, 0x22)[0] in BRILHO]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--tabela", type=Path)
    ap.add_argument("--so", nargs="*")
    a = ap.parse_args()
    r = Leitura(Leitor(a.jogo))
    linhas = [(n, *r.escolher(n)) for n in (a.so or todas(r.l))]
    if a.so:
        for x in linhas:
            print(*x, sep=" | ")
        return
    linhas = juntar(linhas)
    sobra = set(DECIDIDO) - {limpo(x[4]) for x in linhas}
    if sobra:  # um texto mudou de nome: a decisao ficou sem magia
        sys.exit(f"decidida sem magia no jogo: {sorted(sobra)}")
    c = collections.Counter(x[1] for x in linhas)
    print(len(linhas), "magias e poderes;", dict(c.most_common()))
    print("pela prova:", dict(collections.Counter(x[2] if x[2] in ("escola", "nome", "decidida") else "efeito" for x in linhas)))
    print("pares escola x elemento:", len({(x[3], x[1]) for x in linhas}))
    if a.tabela:
        a.tabela.write_text("# Elemento de cada magia (P343)\n\nGerado por `ferramentas/elemento_da_magia.py`; não editar à mão. O desenho da escola fica; o elemento entra por cima.\n\n"
                            + "| Magia | Arquivo | Escola | Elemento | De onde vem |\n|---|---|---|---|---|\n"
                            + "".join(f"| {t.strip().replace('|', '/') or '(sem nome)'} | {n} | {BRILHO[b]} | {el} | {pr} |\n" for n, el, pr, b, t in sorted(linhas, key=lambda x: (x[4].lower(), x[0]))), encoding="utf-8")


if __name__ == "__main__":
    main()
