#!/usr/bin/env python3
"""itens_a_venda.py - P339: de CADA item do jogo, onde se compra; e, se em lugar nenhum, por que (so le; pc-linux, 30/12/2026)

Decisao de 100% dos itens, a primeira que servir:
  VENDIDO     loja que alguem abre o vende, de fabrica ou por roteiro (AddStoreItem: os itens do Norte); recipiente e loja de teste nao contam
  SO ARENA    vendido so em loja do Black Pits, que e outro jogo: quem joga a saga nao o compra. E DA FILA
  GEMEO       outro arquivo de mesmo nome e mesmos efeitos e vendido: para o jogador e o mesmo
  INTERNO     sem nome, ou que nao se move, ou que so existe no corpo de criatura e na mao por magia
  MOTIVO      motivo ja escrito na EET (itens-inacabados.json, itens-decididos-motivos.json, itens-presos-motivos.json)
  HISTORIA    chave, ou item que nao e equipamento e que roteiro ou conversa procura na equipe ou em alguem
  MALDITO     maldito de verdade: a venda seria armadilha; decisao de quem manda
  VERSAO      o mesmo nome e vendido, com efeitos diferentes: escolher qual e o certo antes de por em loja
  CITADO      equipamento que roteiro ou conversa procura pelo nome (forja, missao): ler antes de vender um segundo
  SEM LOJA    chega ao jogador e ninguem vende: E A FILA DO P339
  SEM USO     carta, livro de leitura, corpo, gema e joia sem nenhum poder: nada a comprar neles; conta a parte
  NUNCA       ninguem entrega nem vende, e sem motivo escrito: tambem e da fila
O jogo de cada item e o primeiro da saga em que ele se alcanca (balanco_armas.alcance); "so sorteio" = so sai de tesouro sorteado. Preco e o do arquivo: 0 = a loja daria de graca, arrumar antes.
NAO entra: capitulo em que a loja abre, condicao do roteiro que poe na loja, texto e desenho do item.
Uso: python3 itens_a_venda.py JOGO [--classe "SEM LOJA"] [--json ARQ] [--md ARQ]   (~1 min)     o JSON leva nome de item do jogo comprado: fora do git
Saida 0 = fila vazia; 1 = ha item sem loja; 2 = falta dado
"""
import argparse
import collections
import fnmatch
import json
import os
import re
import struct
import sys
from pathlib import Path

FERRAMENTAS = Path(os.environ.get("EET_FERRAMENTAS") or Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")
sys.path.insert(0, str(FERRAMENTAS))
FILA = ("SEM LOJA", "NUNCA", "SO ARENA")
SAGA = ("BG1", "Icewind Dale 1", "Dragonspear", "BG2", "Icewind Dale 2", "Trono de Bhaal", "Black Pits 1", "Black Pits 2")
TIPO = {0: "diverso", 1: "amuleto", 2: "armadura", 3: "cinto", 4: "bota", 5: "flecha", 6: "bracal", 7: "elmo", 8: "chave", 9: "pocao", 0xA: "anel", 0xB: "pergaminho", 0xC: "escudo", 0xD: "comida", 0xE: "bala de funda",
        0xF: "arco", 0x10: "adaga", 0x11: "maca", 0x12: "funda", 0x13: "espada curta", 0x14: "espada", 0x15: "martelo", 0x16: "mangual", 0x17: "mangual", 0x18: "dardo", 0x19: "machado", 0x1A: "bordao", 0x1B: "besta",
        0x1C: "punho", 0x1D: "lanca", 0x1E: "alabarda", 0x1F: "virote", 0x20: "capa", 0x21: "ouro", 0x22: "gema", 0x23: "varinha", 0x24: "recipiente", 0x25: "livro", 0x26: "familiar", 0x27: "tatuagem", 0x28: "lente",
        0x29: "escudo", 0x2F: "escudo", 0x31: "escudo", 0x35: "escudo", 0x39: "espada grande", 0x3C: "armadura", 0x3D: "armadura", 0x3E: "armadura", 0x3F: "armadura", 0x40: "armadura", 0x41: "armadura", 0x42: "armadura",
        0x43: "tunica", 0x44: "tunica", 0x45: "espada bastarda", 0x2D: "corpo", 0x48: "pedra ioun"}
GASTA = {"flecha", "bala de funda", "virote", "dardo", "pocao", "pergaminho", "gema", "comida", "livro", "ouro"}


def julgar(itens, vende, fonte, historia, motivo, arena=frozenset()):
    """{item: (decisao, detalhe)}. itens = {arquivo: {nome, jogo (o que muda a conta), move, maldito, tipo, equipa}}; vende = {item: lojas}; fonte = {item: de onde sai}; historia = {item: motivos}; motivo(item) = texto ou None; arena = lojas que so o Black Pits abre"""
    da_saga = lambda i: set(vende.get(i, ())) - arena  # noqa: E731
    por_nome = collections.defaultdict(list)
    for i in sorted(i for i in vende.keys() & itens.keys() if da_saga(i)):
        por_nome[itens[i]["nome"].lower()].append(i)
    out = {}
    for i, x in itens.items():
        iguais = por_nome.get(x["nome"].lower(), []) if x["nome"] else []
        gemeo = next((g for g in iguais if itens[g]["jogo"] == x["jogo"]), None)
        if da_saga(i):
            r = "VENDIDO", ", ".join(sorted(da_saga(i))[:4])
        elif not x["nome"] or not x["move"]:
            r = "INTERNO", "sem nome" if not x["nome"] else "nao se move"
        elif gemeo:
            r = "GEMEO", gemeo
        elif q := motivo(i):
            r = "MOTIVO", q
        elif "chave" in historia.get(i, ()) or i in historia and not x["equipa"]:
            r = "HISTORIA", "+".join(sorted(historia[i]))
        elif not x["serve"]:
            r = "SEM USO", x["tipo"]
        elif vende.get(i) and i in historia:
            r = "CITADO", "+".join(sorted(historia[i])) + "; so arena"
        elif vende.get(i):
            r = "SO ARENA", ", ".join(sorted(vende[i])[:4])
        elif not fonte.get(i):
            r = ("INTERNO", "so no corpo de criatura ou na mao por magia") if x.get("preso") else ("NUNCA", "")
        elif all(f.startswith("spl:") for f in fonte[i]):
            r = "INTERNO", "so uma magia o cria"
        elif x["maldito"]:
            r = "MALDITO", ""
        elif iguais:
            r = "VERSAO", ", ".join(iguais[:4])
        elif i in historia:
            r = "CITADO", "+".join(sorted(historia[i]))
        else:
            r = "SEM LOJA", ", ".join(sorted(fonte[i])[:3])
        out[i] = r
    return out


def nomes_na_fila(dec, itens):
    """a fila contada por nome: as versoes por nivel e as copias de um mesmo item sao uma tarefa so"""
    f = collections.defaultdict(list)
    for i, (d, _) in dec.items():
        if d in FILA:
            f[itens[i]["nome"].lower()].append(i)
    return dict(f)


PAPEL = {"diverso", "livro", "pergaminho", "chave", "gema", "ouro", "amuleto", "anel", "comida", "tatuagem", "corpo", "outro"}  # outro = tipo que o motor nao veste nem empunha
CONTAM = {"uvnorte", "uvnortc"}  # contam os itens do Norte para a loja: citar ali nao e historia


def serve(d, tipo):
    """tem algum poder: efeito ao vestir ou ao usar (gema tem cabecalho de uso vazio). Fora do PAPEL (arma, armadura, varinha...) sempre serve"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    return tipo not in PAPEL or bool(struct.unpack_from("<H", d, 0x70)[0] or any(struct.unpack_from("<H", d, o + 56 * k + 0x1E)[0] for k in range(n)))


def conversas(d):
    """[texto] das tres tabelas do .dlg: gatilhos de estado, de resposta e acoes. A da EET so dava as acoes e, no itens_historia, nenhuma contava (30/12/2026, historia_conversas.patch)"""
    if d[:8] != b"DLG V1.0" or len(d) < 0x30:
        return []
    return [d[p:p + t].decode("latin-1") for c in (0x18, 0x20, 0x28) for o, n in [struct.unpack_from("<II", d, c)] for p, t in struct.iter_unpack("<II", d[o:o + 8 * n])]


def postos_na_loja(l, numero, textos_dlg):
    """{(loja, item)} do AddStoreItem de roteiros e conversas"""
    acao = re.compile(rb'AC\n%dOB\n.*?"([^"]*)" ?"([^"]*)" ?AC\n' % numero, re.S)
    out = {(a, b) for n in l.nomes("bcs") for a, b in acao.findall(l.ler(n, "bcs"))}
    dlg = re.compile(r'AddStoreItem\s*\(\s*"([^"]*)"\s*,\s*"([^"]*)"', re.I)
    return {(a.decode("latin-1").lower(), b.decode("latin-1").lower()) for a, b in out} | {(a.lower(), b.lower()) for n in l.nomes("dlg") for a, b in dlg.findall(textos_dlg(l.ler(n, "dlg")))}


class SemContador:
    """o mesmo leitor, sem os roteiros que so contam"""
    def __init__(self, l):
        self.l, self.ler, self.txt = l, l.ler, l.txt

    def nomes(self, ext):
        return [n for n in self.l.nomes(ext) if n not in CONTAM]


def tabela(dec, itens, conta):
    """a fila em Markdown, por jogo e tipo; um nome por linha"""
    m = ["# De cada item, onde se compra: a fila do P339", "", "Gerado por `itens_a_venda.py JOGO --md`. Não editar à mão.", "",
         f"{len(dec)} itens olhados: " + ", ".join(f"{d.lower()} {n}" for d, n in conta.most_common()) + ".", ""]
    linhas = collections.defaultdict(list)
    for v in nomes_na_fila(dec, itens).values():
        x = itens[v[0]]
        linhas[x["saga"] or "Nenhum jogo o alcança"].append((x["tipo"], x["nome"], x["preco"], ", ".join(v[:4]) + (f" e mais {len(v) - 4}" if len(v) > 4 else ""), dec[v[0]]))
    for j in sorted(linhas):
        m += [f"## {j}: {len(linhas[j])}", "", "| Tipo | Item | Preço | Arquivo | Por que está na fila | De onde sai hoje |", "|---|---|---|---|---|---|"]
        m += [f"| {t} | {n.replace('|', '/')} | {p}{' **sem preço**' if not p else ''} | {a} | {d.lower()} | {q} |" for t, n, p, a, (d, q) in sorted(linhas[j])] + [""]
    return "\n".join(m)


def motivos_escritos(docs):
    ina = json.loads((docs / "itens-inacabados.json").read_text(encoding="utf-8"))["motivos"]
    outros = [m for a in ("itens-decididos-motivos.json", "itens-presos-motivos.json") for m in json.loads((docs / a).read_text(encoding="utf-8"))]
    # REPETIDO e ICONE explicam outro defeito, nao a falta de loja
    outros = [m for m in outros if m["classe"] in ("PRESO", "SEM PERICIA", "SEM TEXTO")]

    def motivo(i):
        return next((m for m, v in ina.items() if any(fnmatch.fnmatchcase(i, p) for p in v)), None) or next((m["motivo"] for m in outros if re.fullmatch(m["item"], i)), None)
    return motivo


def medir(jogo):
    import balanco_armas
    import decidir_itens
    import itens_historia
    import itens_orfaos
    import itens_presos as ip
    from lojas_itens import EQUIPAMENTO, Leitor, ler_itm, ler_sto
    l = Leitor(jogo)
    certo, sorte = balanco_armas.alcance(l), balanco_armas.alcance(l, sorteio=True)
    abre = set().union(*(t["sto"] for t in certo.values()))
    vende, lojas = collections.defaultdict(set), {}
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] != b"STORV1.0" or n not in abre:
            continue
        tipo, nome, v = ler_sto(d)
        if tipo == 5 or not struct.unpack_from("<I", d, 0x10)[0] & 1:  # recipiente, ou o balcao nao deixa comprar
            continue
        lojas[n] = l.txt(nome)
        for i, *_ in v:
            vende[i].add(n)
    numero = next(int(x.split()[0], 0) for x in l.ler("action", "ids").decode("latin-1").splitlines() if re.search(r"\bAddStoreItem\(", x, re.I))
    for loja, i in postos_na_loja(l, numero, itens_orfaos.textos_dlg):
        if loja in lojas:
            vende[i].add(loja)
    linhas = ip.linhas_de_sorteio(l)
    fonte = collections.defaultdict(set)
    f, _ = ip.fontes(l, lambda i: bool((d := l.ler(i, "itm")) and len(d) > 0x72 and struct.unpack_from("<I", d, 0x18)[0] & 4))
    for i, de in f.items():
        for x in ip.abrir(i, linhas):
            fonte[x] |= de - {s for s in de if s.startswith("sto:")}
    _, presos, _ = itens_orfaos.levantar(l)
    itens = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72 or n in linhas:
            continue
        i = ler_itm(d)
        itens[n] = {"nome": l.txt(i["ident"]) or l.txt(i["geral"]), "jogo": decidir_itens.de_jogo(d), "move": bool(i["flags"] & 4), "maldito": i["flags"] & 0x14 == 0x14, "tipo": (tipo := TIPO.get(i["cat"], "outro")), "serve": serve(d, tipo),
                    "equipa": i["cat"] in EQUIPAMENTO, "preso": n in presos, "preco": struct.unpack_from("<I", d, 0x34)[0], "magico": bool(i["flags"] & 0x40), "enc": i["enc"],
                    "saga": next((j for j in SAGA if n in certo[j]["itm"]), "") or next((j + " (so sorteio)" for j in SAGA if n in sorte[j]["itm"]), "")}
    itens_historia.textos_dlg = conversas
    historia = {i: m for i, (m, *_) in itens_historia.levantar(SemContador(l)).items()}
    arena = set(lojas) - set().union(*(certo[j]["sto"] for j in SAGA if not j.startswith("Black Pits")))
    return itens, dict(vende), dict(fonte), historia, lojas, arena


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--classe", default="")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    if not (o.jogo / "chitin.key").is_file():
        print("falta dado: a pasta nao e um jogo")
        return 2
    itens, vende, fonte, historia, lojas, arena = medir(o.jogo)
    dec = julgar(itens, vende, fonte, historia, motivos_escritos(FERRAMENTAS.parent / "docs"), arena)
    conta = collections.Counter(d for d, _ in dec.values())
    fila = nomes_na_fila(dec, itens)
    print(f"{len(itens)} itens, {len(lojas)} lojas que vendem: {dict(conta.most_common())}; na fila, {len(fila)} nomes")
    por = collections.Counter((itens[v[0]]["saga"] or "nenhum jogo", itens[v[0]]["tipo"]) for v in fila.values())
    for j in dict.fromkeys(k[0] for k in sorted(por)):
        print(f"  {j}: " + ", ".join(f"{t} {n}" for (k, t), n in por.most_common() if k == j))
    if o.classe:
        for i, (d, q) in sorted(dec.items(), key=lambda z: (itens[z[0]]["saga"], itens[z[0]]["tipo"], itens[z[0]]["nome"])):
            if d == o.classe:
                x = itens[i]
                print(f"{i:9} {x['tipo']:12} {x['preco']:6} {x['saga']:28} {x['nome'][:44]:44} {q}")
    if o.md:
        o.md.write_text(tabela(dec, itens, conta), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps({i: {"decisao": d, "porque": q, **{k: v for k, v in itens[i].items() if k != "jogo"}} for i, (d, q) in dec.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(bool(fila))


if __name__ == "__main__":
    sys.exit(main())
