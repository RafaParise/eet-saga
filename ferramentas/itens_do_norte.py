#!/usr/bin/env python3
"""itens_do_norte.py - P289 (Rafael, 26/12/2026): os itens unicos que so existem nos dois Icewind Dale, para a lista das lojas do resto da saga (so le o jogo)

Do Norte = item com nome proprio (lojas_itens.unico), que se veste ou empunha, largavel, com preco, e que so se consegue em IWD1 ou IWD2: loja, chao, bau, criatura, sorteio,
ou entrega por conversa e roteiro. Quem ja se consegue em outro jogo da saga nao precisa de loja nova.
O jogo de cada um sai da FORCA medida contra o proprio jogo: o encantamento cabe no TETO do universo.py e nenhum efeito passa do maior que aquele jogo ja da num item do mesmo
grupo (arma, armadura, joia). Efeito que o jogo nao da em item nenhum = forte demais para ele. O que nao cabe em nenhum vai para o Trono.
E da HISTORIA: a 1a viagem parte do BG1 e a 2a do BG2; so depois dela se sabe o que ficou para tras. Item do Icewind Dale 2 nunca aparece no BG1 nem em Dragonspear.
Feito por encomenda para a equipe (ENCOMENDA) nunca existiu se ela nao pediu: nenhuma das formas vai a venda, nem quando uma foi feita.
As datas das frases ficam entre 1311 (depois do Icewind Dale 2, que pode citar o que ainda estava la) e 1367 (antes do BG1).
Uso: python3 ferramentas/itens_do_norte.py JOGO [--json ARQ] [--md ARQ] [--conferir]
  --conferir: saida 1 se algum item ficar sem lugar, frase ou loja, ou se um do Icewind Dale 2 cair antes do BG2
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, unico  # noqa: E402
from matriz_mods import JOGOS, alcance  # noqa: E402
from universo import COPIA, TETO, encantamento, fontes  # noqa: E402

NORTE = {"IWD1", "IWD2"}
# conversas em que alguem FAZ a peca para a equipe, com escolha ou material dela
FORJAS = {"dtiernon", "djhonen", "dvexing", "ddirtyll", "11oswald", "53forge", "51barud"}
FEITOS = {"orrshld", "cdharmor", "cdwuff", "nymshld", "cdscale"}  # os mesmos, de quem tambem entrega coisa pronta (Orrick, Nym, Conlan)
MINIMO = 500  # ja vem identificado (mesmo nome nos dois campos): conta como achado daquele lugar se vale isto e tem menos de cinco fontes
LOJAS = {"BG1": {"arma": ["taerum", "ulgoth"], "armadura": ["taerum"], "joia": ["highhedg", "ulgoth"]},
         "SoD": {"arma": ["bdwaizah"], "armadura": ["bdwaizah"], "joia": ["bdkazzre"]},
         "BG2": {"arma": ["ribald", "trmer04", "shthstor"], "armadura": ["ohnhuegr", "trmer04"], "joia": ["ohnimim", "ribald"]},
         "ToB": {"arma": ["sarbar01", "hgkar01"], "armadura": ["sarbar01"], "joia": ["sarbar01"]}}
# prefixo da area: (lugar, frase). O mais comprido vale. Frases NOVAS, propostas ao Rafael
LUGARES = {
    "id1": ("Abrigo-leste", "Saiu do Norte em 1314, na bagagem de uma família de Abrigo-leste que vendeu o que tinha para recomeçar em Luskan."),
    "id2": ("Kuldahar", "Saiu do Norte em 1316, trocado em Kuldahar por sal e ferro com a caravana de Luskan."),
    "id3": ("Vale das Sombras", "Saiu do Norte em 1322, com saqueadores que abriram as tumbas do Vale das Sombras e venderam tudo em Luskan."),
    "id36": ("Templo do Deus Esquecido", "Saiu do Norte em 1325, tirado das ruínas do Templo do Deus Esquecido por um estudioso que não viveu para explicá-lo."),
    "id4": ("Olho do Dragão", "Saiu do Norte em 1319, com aventureiros que desceram ao Olho do Dragão e voltaram em menor número."),
    "id5": ("Mão Separada", "Saiu do Norte em 1331, levado das torres da Mão Separada por catadores que o venderam sem saber o que era."),
    "id6": ("Abismo de Dorn", "Saiu do Norte em 1328, com mineiros que reabriram um túnel do Abismo de Dorn e fecharam outra vez no mesmo mês."),
    "id7": ("Presa do Wyrm", "Saiu do Norte em 1326, achado no degelo da Presa do Wyrm por caçadores que o trocaram por mantimentos."),
    "id8": ("Abismo de Dorn Inferior", "Saiu do Norte em 1334, trazido do fundo do Abismo de Dorn por uma expedição de anões que pagou com ele a viagem de volta."),
    "id91": ("Bosque Desolado", "Saiu do Norte em 1315, vendido por um caçador do Bosque Desolado ao último barco antes do gelo."),
    "id92": ("Acampamento Bárbaro", "Saiu do Norte em 1318, dado em troca de aço por uma tribo que não quis dizer de quem tinha sido."),
    "id93": ("Ilha do Sepultamento", "Saiu do Norte em 1337, roubado da Ilha do Sepultamento por marinheiros que depois não quiseram ficar com ele."),
    "id94": ("Ilha do Sepultamento", "Saiu do Norte em 1337, roubado da Ilha do Sepultamento por marinheiros que depois não quiseram ficar com ele."),
    "id95": ("Escuridão Fria", "Saiu do Norte em 1340, solto do gelo por um verão mais quente e recolhido por um barco baleeiro."),
    "id96": ("Mar do Gelo em Movimento", "Saiu do Norte em 1342, pescado do Mar do Gelo em Movimento por uma rede que esperava trutas."),
    "id97": ("Castelo Maluradek", "Saiu do Castelo Maluradek em 1345, com um comprador de relíquias que não disse como entrou."),
    "id98": ("Castelo Maluradek", "Saiu do Castelo Maluradek em 1345, com um comprador de relíquias que não disse como entrou."),
    "id99": ("Castelo Maluradek", "Saiu do Castelo Maluradek em 1345, com um comprador de relíquias que não disse como entrou."),
    "iw1": ("Targos", "Saiu do Norte em 1313, num navio que deixou Targos com mais carga do que declarou."),
    "iw2": ("Vau de Shaengarne", "Saiu do Norte em 1317, achado às margens do Shaengarne por carroceiros da estrada de Bremen."),
    "iw3": ("Fortaleza da Horda", "Saiu do Norte em 1311, no espólio da guerra, dividido entre soldados que preferiram o ouro."),
    "iw4": ("Passo Ocidental", "Saiu do Norte em 1321, desenterrado da neve do Passo Ocidental por guias que cobravam pela travessia."),
    "iw41": ("Templo de Gelo", "Saiu do Norte em 1324, retirado das ruínas do Templo de Gelo quando parte do teto cedeu."),
    "iw5": ("Vila Errante", "Saiu do Norte em 1327, com um mascate que jurava ter comprado numa vila que ninguém mais encontrou."),
    "iw51": ("Cavernas do Rio", "Saiu do Norte em 1329, levado pela cheia para fora das Cavernas do Rio e achado por pescadores."),
    "iw52": ("Mosteiro do Corvo Negro", "Saiu do Norte em 1333, vendido pelo Mosteiro do Corvo Negro para pagar um inverno ruim."),
    "iw53": ("Umbreterna", "Saiu do Norte em 1336, subindo do Subterrâneo de mão em mão até alguém que o vendeu à luz do dia."),
    "iw6": ("Kuldahar", "Saiu do Norte em 1320, trocado em Kuldahar por sementes e ferramentas com a caravana de Luskan."),
    "iw61": ("Olho do Dragão", "Saiu do Norte em 1332, com aventureiros que desceram ao Olho do Dragão atrás de outra coisa."),
    "iw62": ("Campos de matança", "Saiu do Norte em 1312, recolhido num campo de batalha por quem foi enterrar os mortos."),
    "iw63": ("Mão Separada", "Saiu do Norte em 1339, comprado de catadores que ainda vasculhavam a Mão Separada."),
    "iw64": ("Mão Separada", "Saiu do Norte em 1339, comprado de catadores que ainda vasculhavam a Mão Separada."),
    "iw65": ("Mão Separada", "Saiu do Norte em 1339, comprado de catadores que ainda vasculhavam a Mão Separada."),
    "iw66": ("Mão Separada", "Saiu do Norte em 1339, comprado de catadores que ainda vasculhavam a Mão Separada."),
    "id": ("Vale do Vento Gelado", "Saiu do Norte em 1323, com a caravana que desce todo ano do Vale do Vento Gelado até Luskan."),
    "iw": ("Vale do Vento Gelado", "Saiu do Norte em 1330, com a caravana que desce todo ano do Vale do Vento Gelado até Luskan.")}
TIPO = {1: "amuleto", 2: "armadura", 3: "cinto", 4: "botas", 6: "luvas", 7: "elmo", 0x0A: "anel", 0x0C: "escudo", 0x20: "manto", 0x43: "roupa"}
SAGA = ["BG1", "SoD", "BG2", "ToB"]
DESDE = {"IWD1": 0, "IWD2": 2}  # primeira posicao da SAGA em que pode estar a venda
SOMA = {0, 1, 6, 10, 15, 19, 33, 34, 35, 36, 37, 44, 49, 54, 73, 97}  # 1o numero e o valor que soma (tipo 0) ou que fixa (outro): CA, ataques, atributo, vida, salvaguarda, acerto, dano
VALE1 = {27, 28, 29, 30, 31, 84, 85, 86, 87, 88, 89, 166, 173, 98}  # resistencia ou regeneracao: o valor manda
LANCA = {146, 148}  # lanca magia: alem de contar o efeito, vale o nivel dela
SEM_FORCA = {7, 8, 9, 50, 51, 52, 61, 65, 66, 139, 141, 142, 169, 174, 206, 215, 240, 267, 287, 291, 295, 296, 315, 318, 321, 324, 327, 328, 330, 339}  # cor, som, figura, texto, icone, protecao contra o proprio


def grupo(cat):
    return "joia" if cat in (1, 3, 4, 6, 0x0A, 0x20) else "armadura" if cat in (2, 7, 0x0C, 0x43) or cat >= 0x3C and cat <= 0x44 else "arma"


def nivel_da_magia(l):
    """f(nome da magia) -> nivel dela no arquivo, 0 se nao existe"""
    visto = {}

    def f(nome):
        if nome not in visto:
            s = l.ler(nome, "spl") if nome else b""
            visto[nome] = struct.unpack_from("<I", s, 0x34)[0] if s and s[:4] == b"SPL " else 0
        return visto[nome]
    return f


def efeitos(d, nivel=lambda nome: 0):
    """{(opcode, modo): forca} do item inteiro: o que se veste e cada golpe. CA conta ao contrario so no valor fixo (tipo 16: menor e melhor)"""
    oh, nh, of, ini, qtos = struct.unpack_from("<IHIHH", d, 0x64)
    faixas = [(ini, qtos, "veste")]
    for k in range(nh):
        q, i = struct.unpack_from("<HH", d, oh + 56 * k + 0x1E)
        faixas.append((i, q, "usa" if d[oh + 56 * k] == 3 else "bate"))
        dd, lados, soma = struct.unpack_from("<H", d, oh + 56 * k + 0x18)[0], struct.unpack_from("<B", d, oh + 56 * k + 0x16)[0], struct.unpack_from("<h", d, oh + 56 * k + 0x1A)[0]
        if d[oh + 56 * k] in (1, 2):
            faixas.append((-1, 0, dd * (lados + 1) / 2 + soma))
    x = {}
    for i, q, modo in faixas:
        if i < 0:
            x["dano medio"] = max(x.get("dano medio", 0), modo)
            continue
        for z in range(i, i + q):
            p = of + 48 * z
            if p + 48 > len(d):
                break
            op, v, t = struct.unpack_from("<H", d, p)[0], struct.unpack_from("<i", d, p + 4)[0], struct.unpack_from("<i", d, p + 8)[0]
            if op in SEM_FORCA:
                continue
            if op in LANCA and modo != "veste":  # sem o nivel, Luz e Murchamento Horrendo contavam o mesmo 1 (28/12); a que se lanca ao vestir e maldicao
                n = nivel(d[p + 0x14:p + 0x1C].split(b"\0")[0].decode("latin-1").lower())
                if n:
                    x["nivel da magia", modo] = max(x.get(("nivel da magia", modo), 0), n)
            if op == 0:
                chave, f = ("CA fixa", 10 - v) if t == 16 else ("CA", v)
            elif op in SOMA:
                chave, f = (f"{op}{'' if t == 0 else ' fixo'}", v)
            elif op in VALE1:
                chave, f = str(op), v
            elif op == 12:
                chave, f = "12", v + struct.unpack_from("<I", d, p + 0x1C)[0] * (struct.unpack_from("<I", d, p + 0x20)[0] + 1) / 2
            else:
                chave, f = str(op), 1
            if f > 0:
                x[chave, modo] = max(x.get((chave, modo), 0), f)
    return x


def medir(l, tem, nivel=lambda nome: 0):
    """{jogo: {(grupo, efeito): maior}}: o que cada jogo da saga ja oferece, e o acumulado dos anteriores"""
    maior, atual = {}, {}
    for j in SAGA:
        for n in tem[j]:
            d = l.ler(n, "itm")
            if d[:4] != b"ITM " or len(d) < 0x72:
                continue
            i = ler_itm(d)
            if i["cat"] in EQUIPAMENTO and i["flags"] & 4:
                for k, v in efeitos(d, nivel).items():
                    atual[grupo(i["cat"]), k] = max(atual.get((grupo(i["cat"]), k), 0), v)
        maior[j] = dict(atual)
    return maior


def jogo_certo(d, cat, enc, jogos, maior, nivel=lambda nome: 0):
    """(jogo da saga, por que nao antes)"""
    motivo, comeco = "", max(DESDE[j] for j in jogos)
    for k, j in enumerate(SAGA):
        if k < comeco:
            motivo = "a 2a viagem parte do BG2"
            continue
        demais = [f"+{enc}"] if enc > TETO.get(j, 99) else []
        demais += [f"{q if isinstance(q, str) else ' '.join(q)} {v:g} > {maior[j].get((grupo(cat), q), 0):g}" for q, v in efeitos(d, nivel).items() if v > maior[j].get((grupo(cat), q), 0)]
        if not demais:
            return j, motivo
        motivo = f"{j}: " + ", ".join(demais[:3])
    return "ToB", motivo


def perto(l):
    """alcance() com cada recurso so nos jogos MAIS PROXIMOS dele: em quatro passos a conversa de Tiernon "existia" no BG1, e as sete armas dele sumiam da lista (27/12/2026)"""
    de = {}
    for k in range(1, 5):
        for r, jogos in alcance(l, k).items():
            de.setdefault(r, jogos)
    return de


def moradas(l):
    """{criatura: [areas em que ela esta]}"""
    m = collections.defaultdict(list)
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if a[:2] in ("id", "iw") and d[:8] == b"AREAV1.0":
            o, n = struct.unpack_from("<IH", d, 0x54)
            for k in range(n):
                m[d[o + 0x110 * k + 0x80:o + 0x110 * k + 0x88].split(b"\0")[0].decode("latin-1").lower()].append(a)
    return m


def lugar(fs, jogos, onde):
    """a area de onde o item vem: a dele; senao a de quem o larga; no Icewind Dale 2 o nome do recurso comeca pelo numero da area"""
    for tipo in ("are", "cre", "sto", "dlg", "bcs"):
        for f in fs:
            t, n = f.split(":")
            if t != tipo:
                continue
            if t == "are" and n[:2] in ("id", "iw"):
                return n
            if t == "cre" and onde.get(n):
                return onde[n][0]
            if n[:2].isdigit() and "IWD2" in jogos and "iw" + n[:2] in {k[:4] for k in LUGARES} | {"iw" + str(x) for x in range(10, 67)}:
                return "iw" + n[:2]
    return "iw" if "IWD2" in jogos else "id"


def frase(area):
    return next(LUGARES[area[:k]] for k in range(len(area), 1, -1) if area[:k] in LUGARES)


def casa(quem):
    """os jogos de um item que so se recebe de alguem. Se um dos que entregam so existe no Norte, e de la: a conversa do companheiro repete a entrega de quem ele interrompe (Tiernon)"""
    norte = [q for q in quem if q and q <= NORTE]
    return {j for q in norte or quem for j in q}


def cargas(d):
    """as cargas cheias do 1o poder do item (1 se nao tem): com menos do que isso o motor tira o item da prateleira quando a loja abre"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    return max(1, struct.unpack_from("<H", d, o + 0x22)[0]) if n else 1


def levantar(l):
    onde_vive = moradas(l)
    """[{arquivo, nome, tipo, enc, preco, jogos, fontes, conversas}] dos unicos do Norte, e quantos unicos ha ao todo"""
    de = perto(l)
    tem = fontes(l, de)
    nivel = nivel_da_magia(l)
    maior = medir(l, tem, nivel)
    dados = collections.defaultdict(set)  # item: conversas e roteiros que o entregam (so quem CRIA: GiveItem passa adiante o que ja existe, e os companheiros so citam)
    itens = set(l.nomes("itm"))
    for (n, e), jogos in de.items():
        if e in ("dlg", "bcs"):
            texto = l.ler(n, e).decode("latin-1").lower()
            for acao in ("giveitemcreate(", "createitem(", "createitemnumglobal("):
                k = texto.find(acao)
                while k >= 0:
                    nome = texto[k + len(acao):k + len(acao) + 12].split('"')[1:2]
                    if nome and nome[0] in itens:
                        dados[nome[0]].add(f"{e}:{n}")
                    k = texto.find(acao, k + 1)
            if e == "bcs":
                for nome in {p for p in texto.replace('"', " ").split() if p in itens}:
                    dados[nome].add(f"bcs:{n}")
    out, total = [], 0
    for n in sorted(itens):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72 or COPIA.match(n):
            continue
        i = ler_itm(d)
        ident, geral, preco = l.txt(i["ident"]), l.txt(i["geral"]), struct.unpack_from("<I", d, 0x34)[0]
        if i["cat"] not in EQUIPAMENTO or not i["flags"] & 4 or not preco or not (ident or geral):
            continue
        achado = {j: sorted(tem[j][n]) for j in JOGOS if n in tem[j]}
        jogos = set(achado) or casa([de.get(tuple(q.split(":")[::-1]), set()) for q in dados.get(n, ())])
        if not unico(geral, ident) and (preco < MINIMO or len({f for v in achado.values() for f in v}) >= 5):
            continue
        total += 1
        ident = ident or geral
        if not jogos or jogos - NORTE:
            continue
        onde, motivo = jogo_certo(d, i["cat"], encantamento(d, ident), jogos, maior, nivel)
        o_texto = l.txt(struct.unpack_from("<i", d, 0x54)[0])
        out.append({"arquivo": n, "nome": ident, "tipo": TIPO.get(i["cat"], "arma"), "enc": encantamento(d, ident), "preco": preco, "cargas": cargas(d), "jogos": sorted(jogos), "vende": onde, "sem_nivel": jogo_certo(d, i["cat"], encantamento(d, ident), jogos, maior)[0], "motivo": motivo,
                    "fontes": {j: f for j, f in achado.items()}, "entrega": sorted(dados.get(n, ())), "texto": o_texto})
        x = out[-1]
        x["lugar"], x["frase"] = frase(lugar([f for v in achado.values() for f in v] + x["entrega"], jogos, onde_vive))
        x["encomenda"] = not achado and (n in FEITOS or any(e.split(":")[1] in FORJAS for e in x["entrega"]))
    vistos, vez = {}, collections.Counter()
    ordem = sorted(out, key=lambda x: (x["nome"], -x["preco"], x["arquivo"]))
    for x in ordem:
        x["igual_a"] = vistos.setdefault(x["nome"], x["arquivo"]) if not x["encomenda"] else x["arquivo"]
        x["loja"] = ""
    # primeiro a vez de cada loja como na lista aprovada em 27/12, depois quem o nivel da magia mudou de jogo: os outros ficam onde estavam
    for campo_, quais in (("sem_nivel", ordem), ("vende", [x for x in ordem if x["vende"] != x["sem_nivel"]])):
        for x in quais:
            if not x["encomenda"] and x["igual_a"] == x["arquivo"]:
                g = "joia" if x["tipo"] in ("amuleto", "anel", "botas", "cinto", "luvas", "manto") else "arma" if x["tipo"] == "arma" else "armadura"
                v = LOJAS[x[campo_]][g]
                x["loja"] = v[vez[x[campo_], g] % len(v)]
                vez[x[campo_], g] += 1
    return out, total


def documento(l, out):
    nome = {n: l.txt(struct.unpack_from("<i", l.ler(n, "sto"), 12)[0]) for j in LOJAS.values() for v in j.values() for n in v}
    venda = [x for x in out if x["loja"]]
    t = ["# Itens do Norte à venda no resto da saga (P289): APROVADO PELO RAFAEL em 27/12/2026", "",
         "Gerado por `ferramentas/itens_do_norte.py`. Não editar à mão. **Traz nomes de lugares e itens do Icewind Dale 2, que ele ainda não jogou.**", "",
         "## As regras", "",
         "1. **Quando:** só depois da volta da viagem, e só o que não veio: nem na mochila de quem partiu, nem guardado com o Luth ou no baú.",
         "2. **Onde a saga está:** a 1ª viagem parte do BG1 e a 2ª do BG2. Por isso nenhum item do Icewind Dale 2 aparece no BG1 nem em Dragonspear, por mais fraco que seja.",
         "3. **Força:** o item entra no primeiro jogo que já dá efeitos iguais ou maiores em itens do mesmo grupo (arma, armadura, joia), com encantamento até +2 no BG1 e em Dragonspear. Não comprado, segue à venda nos jogos seguintes.",
         "4. **Feito por encomenda:** se a equipe não encomendou, nunca existiu; se encomendou uma forma, as outras também não. Nenhuma vai à venda.",
         "5. **Descrição:** o texto original fica inteiro; ganha uma frase no fim, com a data e o motivo.", "",
         "## Os números", "", "| Jogo | Loja | Itens |", "|---|---|---|"]
    t += [f"| {j} | {nome[n]} (`{n}`) | {q} |" for (j, n), q in sorted(collections.Counter((x["vende"], x["loja"]) for x in venda).items(), key=lambda x: (SAGA.index(x[0][0]), x[0][1]))]
    fora = [x for x in out if x["encomenda"]]
    t += ["", f"À venda: {len(venda)}. Por encomenda, fora: {len(fora)}. Repetidos do mesmo nome, um só à venda: {len(out) - len(venda) - len(fora)}.", "", "## As frases novas, por lugar de origem", "", "| Lugar | Itens | Frase |", "|---|---|---|"]
    t += [f"| {a} | {q} | {f} |" for (a, f), q in sorted(collections.Counter((x["lugar"], x["frase"]) for x in venda).items())]
    t += ["", "## Fora: feitos por encomenda", ""] + [f"- {x['nome']} (`{x['arquivo']}`)" for x in fora]
    for j in SAGA:
        t += ["", f"## {j}", "", "| Item | Tipo | De onde | Loja | Por que não antes |", "|---|---|---|---|---|"]
        t += [f"| {x['nome']} (`{x['arquivo']}`) | {x['tipo']} | {x['lugar']} | {nome[x['loja']]} | {x['motivo'] or '-'} |" for x in sorted(venda, key=lambda x: (x["tipo"], x["nome"])) if x["vende"] == j]
    return "\n".join(t) + "\n"


def defeitos(out):
    r = [f"{x['arquivo']}: do Icewind Dale 2 a venda em {x['vende']}" for x in out if "IWD2" in x["jogos"] and SAGA.index(x["vende"]) < 2]
    r += [f"{x['arquivo']}: sem lugar, frase ou loja" for x in out if not x["encomenda"] and x["igual_a"] == x["arquivo"] and not (x["lugar"] and x["frase"] and x["loja"])]
    return r + [f"{x['arquivo']}: encomenda a venda" for x in out if x["encomenda"] and x["loja"]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    out, total = levantar(l)
    if a.md:
        a.md.write_text(documento(l, out), encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{total} unicos na saga; {len(out)} so no Norte")
    for chave in ("jogos", "vende", "enc", "tipo"):
        print(chave, dict(sorted(collections.Counter(str(x[chave]) for x in out).items())))
    print("sem fonte achada (so citados):", sum(not x["fontes"] and not x["entrega"] for x in out))
    ruim = defeitos(out)
    print(*ruim or [f"{sum(bool(x['loja']) for x in out)} a venda, todos com lugar, frase e loja; {sum(x['encomenda'] for x in out)} por encomenda ficam fora"], sep="\n")
    return int(a.conferir and bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
