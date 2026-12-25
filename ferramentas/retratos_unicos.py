#!/usr/bin/env python3
"""retratos_unicos.py - P99: cada personagem com um rosto so, e nenhum rosto em dois personagens (24/12/2026). So le.

Compara a IMAGEM, tambem quando o recorte ou o tamanho muda, e nao o nome do arquivo. A janela de dialogo mostra o retrato pequeno da ficha
(ui.menu, getDialogPortrait: troca o S pelo M), entao vale o campo 0x34; o 0x3C (grande) e conferido contra ele.
Nome proprio ou generico: palavra que as falas do jogo escrevem em minuscula e comum ("campones"); a que nunca aparece assim e nome ("Khalid").

Uso: python3 ferramentas/retratos_unicos.py JOGO [--json ARQ] [--doc ARQ] [--folha PASTA] [--livres PASTA_PPE/RandomPortraits] [--conferir]
  --folha     grava folhas de contato (JPG) dos repetidos e dos duvidosos, para olhar      --conferir  saida 1 se houver falta
Faltas: A rosto em personagens de nome diferente; B rosto de personagem tambem em generico; C personagem com mais de um rosto;
D personagem pronto (characters/*.chr) com rosto de personagem ou de outro pronto; E lista da criacao com rosto de personagem.
"""
import argparse
import collections
import difflib
import io
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retratos as R  # noqa: E402
from itens_orfaos import de_efeitos  # noqa: E402
from unicos_repetidos import RE_ASPAS, atores_are, textos_dlg  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/retratos-motivos.json"  # {"ficha": "por que esta ficha pode ter outro rosto"}
CRIA = r"CreateCreature|ChangeAnimation"  # as acoes que poem uma ficha no jogo

LIGA = {"de", "da", "do", "das", "dos", "d", "e", "o", "a", "os", "as", "of", "the"}
TROPA = {"elite", "mago", "maga", "drow", "besteiro", "patrulheiro", "patrulheira", "espectro", "guarda", "soldado", "mercenario", "servo", "seguidor", "cultista", "sacerdote", "sacerdotisa", "milicia", "monge", "assassino", "bandido", "escravo",
         "sapeador", "centuriao", "legionario", "lanceiro", "botequineiro", "limpador", "preparador", "bramador", "olhador", "crupie", "oficial", "ceifador",
         "urso", "ladrao"}
# medido nos 2.961 retratos do jogo (24/12/2026), pares vistos um a um: tracos >= 0.60 e o mesmo desenho (recolorido, borrado, espelhado,
# recortado); abaixo de 0.42 sao rostos diferentes, salvo com a nota geral muito alta. O meio vai para a folha
CERTO, DUVIDA, GERAL = 0.60, 0.42, 0.92
CAND_GERAL, CAND_TRACOS = 0.80, 0.35  # so escolhem quais pares medir com cuidado
LARG, ALT = 16, 24
W, H, FH, FW = 36, 54, 144, 96  # comparacao por tracos: tamanho e folga da transformada
ESCALAS = (1, .93, .86, .8, .74, .68, .62)


# nomes de gente que as falas escrevem em minuscula 2 vezes ou mais (lista olhada uma a uma em 24/12/2026: dos 712 casos, os de uso raro)
GENTE = {"elminster", "maria", "torsin", "gurgle", "fuller", "dan", "eric", "valas", "malla", "rumar", "busya", "miranda", "stephan", "carras", "vesper", "prism"}


def palavras(s):
    return re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", s)


def raiz(p):
    return re.sub(r"(?<=[^\W\d_]{4})[aoe]?s?$", "", p)


def vocabulario(textos):
    """palavras que aparecem em minuscula pelo menos 2 vezes nas falas, sem a marca de genero e numero"""
    n = collections.Counter()
    for t in textos:
        n.update({raiz(R.simples(p)) for p in palavras(t) if p[0].islower()})
    return {p for p, q in n.items() if q >= 2} - {raiz(p) for p in GENTE}


def proprias(nome, comuns):
    """as palavras que fazem do nome um nome de gente; vazio = generico. 'Soldado de Amn' e generico, 'Maxiel de Silverymoon' nao"""
    ps = [R.simples(p) for p in palavras(re.sub(r"[(\[].*?[)\]]", "", nome))]
    if not ps or "charname" in ps or re.search(r"[(\[](a|o|esa|ra|sa|ja|ea|sã)[)\]]", nome):  # "Refugiado(a)": nome de papel
        return frozenset()
    achou = [i for i, p in enumerate(ps) if raiz(p) not in comuns and p not in LIGA and not all(raiz(q) in comuns for q in re.split("[-']", p))]
    if not achou or ps[0] in TROPA or 0 not in achou and all(ps[i - 1] in LIGA for i in achou):
        return frozenset()
    return frozenset(ps[i] for i in achou)


class Grupos:
    def __init__(self):
        self.pai = {}

    def raiz(self, x):
        self.pai.setdefault(x, x)
        while self.pai[x] != x:
            self.pai[x] = self.pai[self.pai[x]]
            x = self.pai[x]
        return x

    def juntar(self, a, b):
        a, b = self.raiz(a), self.raiz(b)
        if a != b:
            self.pai[max(a, b)] = min(a, b)


def pessoas(nomes):
    """{nome simples: pessoa}. 'Corwin' e 'Schael Corwin' sao a mesma; 'Arden Thurlow' e 'Baldemar Thurlow' nao. nomes: {simples: proprias}"""
    g, por_conj = Grupos(), collections.defaultdict(list)
    for n, p in nomes.items():
        g.raiz(n)
        por_conj[p].append(n)
    for p, ns in por_conj.items():
        for n in ns[1:]:
            g.juntar(ns[0], n)
        maiores = [q for q in por_conj if p < q]
        if len(maiores) == 1:  # o sobrenome sozinho de uma familia inteira nao junta a familia
            g.juntar(ns[0], por_conj[maiores[0]][0])
    return {n: g.raiz(n) for n in nomes}


def normal(m):
    m = m.reshape(len(m), -1).astype(np.float32)
    m -= m.mean(axis=1, keepdims=True)
    d = np.linalg.norm(m, axis=1, keepdims=True)
    return m / np.where(d < 1e-3, 1, d), d[:, 0] >= 40  # quase lisa nao se compara


def janelas(im):
    """o desenho inteiro, espelhado, e recortes dele de 60% a 90%"""
    w, h = im.size
    yield im
    yield im.transpose(Image.FLIP_LEFT_RIGHT)
    for e in (0.9, 0.8, 0.7, 0.6):
        for y in (0, 0.25, 0.5, 1):
            for x in (0, 0.5, 1):
                a, b = (w - w * e) * x, (h - h * e) * y
                yield im.crop((int(a), int(b), int(a + w * e), int(b + h * e)))


def caixa(v, k):
    v, q = np.pad(v, k, mode="edge"), 2 * k + 1
    s = np.pad(np.cumsum(np.cumsum(v, 0, dtype=np.float64), 1), ((1, 0), (1, 0)))
    return ((s[q:, q:] - s[:-q, q:] - s[q:, :-q] + s[:-q, :-q]) / q / q).astype(np.float32)


def tracos(im, tam):
    """so os tracos, com o contraste igualado: trocar cor ou luz nao muda"""
    a = np.asarray(im.resize(tam, Image.BOX), np.float32)
    v = a - caixa(caixa(a, 1), 2)
    return v / (np.sqrt(np.maximum(caixa(v * v, 5), 0)) + 2)


def medir(cinzas, pares):
    """{(a, b): nota} pelos tracos, com b procurado em todo lugar e tamanho de a, e o contrario. cinzas: {nome: imagem L}"""
    th, tw, de, notas = H - 8, W - 6, collections.defaultdict(list), {}
    alvos = {}
    for n in {x for p in pares for x in p}:
        v = tracos(cinzas[n], (W, H))[4:-4, 3:-3]
        v = v - v.mean()
        alvos[n] = np.conj(np.fft.rfft2(v / (np.linalg.norm(v) + 1e-6), (FH, FW))).astype(np.complex64)
    for a, b in pares:
        de[a].append(b)
        de[b].append(a)
    for x, ys in de.items():
        fs, es = [], []
        for z in (cinzas[x], cinzas[x].transpose(Image.FLIP_LEFT_RIGHT)):
            for e in ESCALAS:
                v = tracos(z, (round(W / e), round(H / e)))
                s = np.pad(np.cumsum(np.cumsum(v * v, 0, dtype=np.float64), 1), ((1, 0), (1, 0)))
                en = s[th:, tw:] - s[:-th, tw:] - s[th:, :-tw] + s[:-th, :-tw]
                m = np.zeros((FH - H - 30, FW - W - 20), np.float32)
                m[:en.shape[0], :en.shape[1]] = 1 / np.sqrt(en + 1)
                fs.append(np.fft.rfft2(v, (FH, FW)).astype(np.complex64))
                es.append(m)
        fs, es = np.stack(fs), np.stack(es)
        for y in ys:
            c = np.fft.irfft2(fs * alvos[y], (FH, FW))[:, :es.shape[1], :es.shape[2]]
            k = tuple(sorted((x, y)))
            notas[k] = max(notas.get(k, 0), float((c * es).max()))
    return notas


def semelhantes(imagens, lote=60):
    """[(tracos, geral, a, b)] dos pares iguais e dos duvidosos. imagens: {nome: bytes}"""
    nomes, cinzas = [], {}
    for n, b in imagens.items():
        try:
            cinzas[n] = Image.open(io.BytesIO(b)).convert("L").resize((W * 2, H * 2), Image.BOX)
        except (OSError, ValueError):
            continue
        nomes.append(n)
    if not nomes:
        return []
    alvo, serve = normal(np.stack([np.asarray(cinzas[n].resize((LARG, ALT), Image.BOX)) for n in nomes]))
    geral = {}
    for i in range(0, len(nomes), lote):  # candidatos pelo desenho geral, com recortes
        parte = [[np.asarray(j.resize((LARG, ALT), Image.BOX)) for j in janelas(cinzas[n])] for n in nomes[i:i + lote]]
        q = len(parte[0])
        m, bom = normal(np.stack([j for p in parte for j in p]))
        c = (m @ alvo.T).reshape(len(parte), q, -1)
        c[~bom.reshape(len(parte), q)] = 0
        melhor = c.max(axis=1)
        for a, b in zip(*np.nonzero(melhor >= CAND_GERAL)):
            if a + i != b and serve[b] and serve[a + i]:
                k = tuple(sorted((nomes[a + i], nomes[b])))
                geral[k] = max(geral.get(k, 0), float(melhor[a, b]))
    pares = set(geral)
    t = np.stack([[tracos(z, (24, 36)) for z in (cinzas[n], cinzas[n].transpose(Image.FLIP_LEFT_RIGHT))] for n in nomes])
    t = t.reshape(len(nomes), 2, -1)
    t = t - t.mean(axis=2, keepdims=True)
    t /= np.linalg.norm(t, axis=2, keepdims=True) + 1e-6
    for lado in (0, 1):  # e pelos tracos, no mesmo enquadramento
        a, b = np.nonzero(t[:, lado] @ t[:, 0].T >= CAND_TRACOS)
        pares |= {tuple(sorted((nomes[i], nomes[j]))) for i, j in zip(a, b) if i != j}
    notas = medir(cinzas, sorted(pares))
    return sorted(((v, geral.get(k, 0), *k) for k, v in notas.items() if v >= DUVIDA or geral.get(k, 0) >= GERAL), reverse=True)


def quem_aparece(l):
    """fichas que o jogo usa: postas em area (ou no ponto de encontro), no comeco da campanha, em tabela, ou criadas por roteiro, conversa ou magia"""
    todas, via = set(l.nomes("cre")), set()
    acoes = collections.defaultdict(str)
    for n, resto in re.findall(r"^(\d+|0x[0-9a-fA-F]+)\s+(.+)$", l.ler("action", "ids").decode("latin-1"), re.M):
        acoes[int(n, 0)] += " " + resto
    numeros = {n for n, v in acoes.items() if re.search(CRIA, v)}
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            via |= atores_are(d)
            o, q = struct.unpack_from("<II", d, 0x60)
            via |= {R.nome8(d, o + 0xC8 * i + 0x40 + 8 * k) for i in range(q) for k in range(10)}
    for n in l.nomes("bcs"):
        for num, corpo in re.findall(r"AC\n(\d+)(OB\n.*?)AC\n", l.ler(n, "bcs").decode("latin-1"), re.S):
            if int(num) in numeros:
                via |= {x.lower() for x in RE_ASPAS.findall(corpo)}
    for n in l.nomes("dlg"):
        for corpo in re.findall(r"\b(?:" + CRIA + r")\w*\s*\(([^)]*)", textos_dlg(l.ler(n, "dlg")), re.I):
            via |= {x.lower() for x in RE_ASPAS.findall(corpo)}
    for tipo in ("spl", "itm", "eff"):
        for n in l.nomes(tipo):
            via |= de_efeitos(l.ler(n, tipo), tipo)[0]
    for n in l.nomes("2da"):
        via |= set(l.ler(n, "2da").decode("latin-1").lower().split())
    for n in l.nomes("gam"):
        via |= {x.decode() for x in re.findall(rb"[a-z0-9_#!-]{2,8}", l.ler(n, "gam").lower())}
    return via & todas


def dono_pelo_nome(entrada, proprias_todas):
    """retrato de personagem que nenhuma ficha usa (NJAHEIR, BDIMOEN): o nome do arquivo, sem o prefixo, comeca o nome de alguem. -> nome ou None"""
    if re.search(r"\d", entrada):
        return None
    n = entrada.lower()
    for v in (n, n[1:] if n[0] in "no" else "", n[2:] if n[:2] == "bd" else ""):
        if len(v) >= 5 and (achou := sorted(w for w in proprias_todas if w.startswith(v))):
            return achou[0]
    return None


class Fichas:
    def __init__(self, pasta, todas=False):
        self.pasta, self.l = pasta, R.Leitor(pasta)
        self.bmps = set(self.l.nomes("bmp"))
        self.comuns = vocabulario(self.l.tlk)
        self.falam, self.mesmo = [], {}  # (cre, nome, raca, sexo, pequeno, grande); cre -> (nome de roteiro, conversa)
        aparece = None if todas else quem_aparece(self.l)
        for c in self.l.nomes("cre"):
            d = self.l.ler(c, "cre")
            if (todas or c in aparece) and d[:8] == b"CRE V1.0" and R.nome8(d, 0x2CC) not in ("", "none"):
                num, = struct.unpack_from("<i", d, 8)
                p, g = R.nome8(d, 0x34), R.nome8(d, 0x3C)
                self.mesmo[c] = {d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower(), "dlg:" + R.nome8(d, 0x2CC)} - {"", "none"}
                if p in self.bmps and p != "blank":
                    self.falam.append((c, self.l.txt(num), d[0x272], d[0x237], p, g if g in self.bmps and g != "blank" else p))
        self.prontos = []  # (arquivo, nome, pequeno, grande)
        for a in sorted((pasta / "characters").glob("*.[cC][hH][rR]")):
            d = a.read_bytes()
            o, = struct.unpack_from("<I", d, 0x28)
            self.prontos.append((a.name, d[8:40].split(b"\0")[0].decode("latin-1"), R.nome8(d, o + 0x34), R.nome8(d, o + 0x3C)))
        lua = pasta / "override" / R.LUA
        self.lista = [n for n, _ in re.findall(r"\{'([^']+)', ([12])\}", lua.read_text())] if lua.exists() else []

    def da_lista(self, n):
        return next((x for x in (n.lower() + "l", n.lower(), n.lower() + "m") if x in self.bmps), None)


def juntar_versoes(quem, proprias_de):
    """das pessoas com o mesmo rosto, quais sao a mesma: o nome proprio escrito quase igual ("Gaelan Bayle", "Gaylan Bael"). -> [grupos]
    Conversa ou nome de roteiro igual nao serve: varios da Ordem dividem os dois (conferido em 24/12/2026)"""
    g = Grupos()
    for i, a in enumerate(quem):
        g.raiz(a)
        for b in quem[i + 1:]:
            x, y = (" ".join(sorted(proprias_de[n])) for n in (a, b))
            if difflib.SequenceMatcher(None, x, y).ratio() >= 0.75:
                g.juntar(a, b)
    grupos = collections.defaultdict(list)
    for q in quem:
        grupos[g.raiz(q)].append(q)
    return sorted(grupos.values())


def uma_so(fichas, mesmo):
    """separa homonimos: fichas [(cre, raca, sexo)] de mesmo nome, raca ou sexo diferente e sem conversa nem nome de roteiro em comum. -> [set de cre]"""
    g = Grupos()
    for i, (a, *povo) in enumerate(fichas):
        g.raiz(a)
        for b, *outro in fichas[i + 1:]:
            if povo == outro or mesmo[a] & mesmo[b]:
                g.juntar(a, b)
    grupos = collections.defaultdict(set)
    for a, *_ in fichas:
        grupos[g.raiz(a)].add(a)
    return list(grupos.values())


def levantar(f, motivos=None):
    motivos = motivos or {}
    nomes = {}
    for _, nome, *_ in f.falam:
        nomes[R.simples(nome)] = proprias(nome, f.comuns)
    de = pessoas({n: p for n, p in nomes.items() if p})
    usados = {r for *_, p, g in f.falam for r in (p, g)} | {r for *_, p, g in f.prontos for r in (p, g) if r in f.bmps}
    usados |= {r for n in f.lista if (r := f.da_lista(n))}
    pares = semelhantes({r: f.l.ler(r, "bmp") for r in sorted(usados)})
    g = Grupos()
    for nota, _, a, b in pares:
        if nota >= CERTO:
            g.juntar(a, b)
    rosto = {r: g.raiz(r) for r in usados}
    gente, comuns, rostos_de = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(lambda: collections.defaultdict(list))
    racas, fichas_de = collections.defaultdict(set), collections.defaultdict(list)
    for c, nome, raca, sexo, p, gr in f.falam:
        quem = de.get(R.simples(nome))
        if quem:
            fichas_de[quem].append((c, raca, sexo))
        for r in {rosto[p], rosto[gr]}:
            if quem:
                gente[r].add(quem)
                rostos_de[quem][r].append(c)
                racas[quem].add(raca)
            else:
                comuns[r].add(R.simples(nome))
    s = {"fichas": len(f.falam), "personagens": len(rostos_de), "genericos": len({n for n, p in nomes.items() if not p}), "rostos": len(set(rosto.values()))}
    s["A"], s["versoes"], s["faltam"] = {}, [], {"gente": 0, "criatura": 0}
    s["sair"] = {"gente": 0, "criatura": 0}  # se quem tem nome sair do rosto de generico, em vez de o generico sair
    for r, q in sorted(gente.items()):
        grupos = juntar_versoes(sorted(q), nomes)
        s["versoes"] += [(r, g) for g in grupos if len(g) > 1]
        saem = grupos if comuns.get(r) else grupos[1:]
        for g in saem:
            s["sair"]["criatura" if min(racas[g[0]]) >= 100 else "gente"] += 1
        if len(grupos) > 1:
            s["A"][r] = [" = ".join(g) for g in grupos]
            bicho = sum(min(racas[g[0]]) >= 100 for g in grupos)
            s["faltam"]["criatura"] += min(bicho, len(grupos) - 1)
            s["faltam"]["gente"] += len(grupos) - 1 - min(bicho, len(grupos) - 1)
    s["B"] = {r: [sorted(q), sorted(comuns[r])] for r, q in sorted(gente.items()) if comuns.get(r)}
    s["C"], s["excecoes"] = {}, []
    for q, rs in sorted(rostos_de.items()):
        for grupo in uma_so(fichas_de[q], f.mesmo) if len(rs) > 1 else ():
            dele = {r: [c for c in v if c in grupo] for r, v in rs.items() if grupo & set(v)}
            pode = [r for r, v in dele.items() if all(c in motivos for c in v)]
            s["excecoes"] += [f"{q} | {r}" for r in pode]
            if len(dele) - len(pode) > 1:
                s["C"][q] = {r: v[:6] for r, v in dele.items() if r not in pode}
    s["D"], vistos = [], {}
    for arq, nome, p, gr in f.prontos:
        rs = {rosto[r] for r in (p, gr) if r in rosto}
        if not rs:
            s["D"].append((arq, nome, "sem imagem", gr))
        for r in rs:
            dono = sorted(gente.get(r, ())) or sorted(comuns.get(r, ()))
            if dono:
                s["D"].append((arq, nome, r, dono[:4]))
            elif r in vistos and vistos[r] != arq:
                s["D"].append((arq, nome, r, [vistos[r]]))
            vistos.setdefault(r, arq)
    s["E"], todas = [], {w for p in nomes.values() for w in p}
    for n in dict.fromkeys(f.lista):
        r = f.da_lista(n)
        if not r:
            s["E"].append((n, "sem imagem", []))
        elif gente.get(rosto[r]) or comuns.get(rosto[r]):
            s["E"].append((n, rosto[r], sorted(gente.get(rosto[r], comuns.get(rosto[r], ())))[:4]))
        elif quem := dono_pelo_nome(n, todas):
            s["E"].append((n, rosto[r], [quem + " (pelo nome do arquivo)"]))
    s["rosto"], s["de"] = rosto, {c: de.get(R.simples(n)) for c, n, *_ in f.falam}
    s["criaturas"] = sorted(q for q, v in racas.items() if min(v) >= 100)
    s["duvidosos"] = [(round(n, 2), round(q, 2), a, b) for n, q, a, b in pares if n < CERTO and rosto[a] != rosto[b]]
    return s


def sem_dono(f, pacote, usados):
    """arquivos do pacote cujo desenho nao esta em personagem, pronto nem na lista; cada desenho uma vez"""
    arqs = {f"zz{i}": p for i, p in enumerate(sorted(pacote.rglob("*.[bB][mM][pP]"))) if p.stem.lower() not in usados}
    ims = {r: f.l.ler(r, "bmp") for r in usados} | {k: p.read_bytes() for k, p in arqs.items()}
    fora = set()
    for nota, _, a, b in semelhantes(ims):
        if nota >= CERTO and (a in arqs or b in arqs):
            fora.add(b if a not in arqs else a if b not in arqs else max(a, b))
    return [p for k, p in arqs.items() if k not in fora]


def folha(f, linhas, destino, por_folha=12):
    """linhas: [(titulo, [retratos])] em JPGs numerados"""
    destino.parent.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(linhas), por_folha):
        parte = linhas[i:i + por_folha]
        im = Image.new("RGB", (1000, 150 * len(parte)), "white")
        d = ImageDraw.Draw(im)
        for y, (titulo, rs) in enumerate(parte):
            d.text((4, 150 * y + 2), R.simples(titulo)[:160], fill="black")
            for x, r in enumerate(rs[:11]):
                try:
                    m = Image.open(io.BytesIO(f.l.ler(r, "bmp"))).convert("RGB")
                except (OSError, ValueError):
                    continue
                m.thumbnail((85, 118))
                im.paste(m, (4 + 90 * x, 150 * y + 16))
                d.text((4 + 90 * x, 150 * y + 136), r, fill="black")
        im.save(destino.with_name(f"{destino.name}-{i // por_folha + 1:02d}.jpg"), quality=80)


def documento(s, jogo, prontos, lista):
    linhas = ["# Retratos repetidos (P99)", "", f"Gerado por `ferramentas/retratos_unicos.py --doc`; não editar à mão. Base lida: `{jogo}`.",
              f"{s['personagens']} personagens com nome falam no jogo, com {s['rostos']} rostos distintos ao todo. A comparação é pela imagem: acha o desenho",
              "recolorido, borrado, espelhado ou recortado. Só contam fichas com conversa que o jogo usa: área, começo, tabela, roteiro, conversa ou magia.", "",
              "| Falta | Quantos |", "|---|---|",
              f"| A. Rosto em personagens de nome diferente | {len(s['A'])} rostos, {sum(map(len, s['A'].values()))} personagens |",
              f"| B. Rosto de personagem também em genérico | {len(s['B'])} rostos |", f"| C. Personagem com mais de um rosto | {len(s['C'])} |",
              f"| D. Pronto com rosto de personagem | {len(s['D'])} de {prontos} |", f"| E. Lista da criação com rosto de personagem | {len(s['E'])} de {lista} |", ""]
    if "livres" in s:
        linhas += [f"Rostos do pacote PPE que ninguém usa: {sum(s['livres'].values())}. Personagens de A que precisam de rosto novo: "
                   f"{sum(s['faltam'].values())} ({s['faltam']['gente']} de gente, {s['faltam']['criatura']} de criatura). "
                   f"Resolver A e B só com desenho novo, sem mexer nos genéricos: {sum(s['sair'].values())} ({s['sair']['gente']} de gente, {s['sair']['criatura']} de criatura).", ""]
    linhas += ["## A. Mesmo rosto, personagens diferentes", ""] + [f"- `{r}`: {'; '.join(q)}" for r, q in s["A"].items()]
    linhas += ["", "## A mesma pessoa com outro nome (não conta em A)", ""] + [f"- `{r}`: {' = '.join(g)}" for r, g in s["versoes"]]
    linhas += ["", "## C. Mesmo personagem, rostos diferentes (fichas)", ""]
    linhas += [f"- {q}: " + "; ".join(f"`{r}` ({', '.join(v)})" for r, v in rs.items()) for q, rs in s["C"].items()]
    linhas += ["", "## D. Prontos da lista de importar", ""] + [f"- {x[0]} ({x[1]}): {'; '.join(x[-1]) if isinstance(x[-1], list) else 'sem imagem'}" for x in s["D"]]
    linhas += ["", "## E. Lista da criação", ""] + [f"- {n}: {'; '.join(q) or 'sem imagem'}" for n, _, q in s["E"]]
    linhas += ["", "## B. Personagem que divide o rosto com genérico", ""] + [f"- `{r}`: {'; '.join(q)} | {'; '.join(c[:5])}" for r, (q, c) in s["B"].items()]
    return "\n".join(linhas) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--todas", action="store_true", help="conta tambem a ficha que o jogo nunca poe na tela")
    ap.add_argument("--doc", type=Path)
    ap.add_argument("--livres", type=Path, help="pasta do pacote PPE: conta os rostos dele que ninguem usa")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    f = Fichas(a.jogo.expanduser(), a.todas)
    s = levantar(f, json.loads(MOTIVOS.read_text()) if MOTIVOS.exists() else None)
    print(f"{s['fichas']} fichas com fala e retrato: {s['personagens']} personagens com nome, {s['genericos']} nomes genericos; {s['rostos']} rostos distintos")
    print(f"A {len(s['A'])} rostos em personagens de nome diferente ({sum(map(len, s['A'].values()))} personagens)")
    print(f"B {len(s['B'])} rostos de personagem tambem em generico")
    print(f"  faltam {sum(s['faltam'].values())} rostos para cada um ter o seu {s['faltam']}; {len(s['versoes'])} grupos eram a mesma pessoa com outro nome")
    print(f"  resolver A e B so com desenho novo, sem mexer nos genericos: {sum(s['sair'].values())} rostos {s['sair']}")
    print(f"C {len(s['C'])} personagens com mais de um rosto; {len(s['excecoes'])} excecoes com motivo")
    print(f"D {len(s['D'])} faltas nos {len(f.prontos)} personagens prontos {s['D'][:6]}")
    print(f"E {len(s['E'])} faltas nos {len(set(f.lista))} rostos da lista da criacao {s['E'][:6]}")
    if a.livres:
        livres = sem_dono(f, a.livres.expanduser(), s["rosto"])
        s["livres"] = dict(collections.Counter(R.colecao(p.stem) for p in livres))
        print(f"{len(livres)} rostos do pacote que ninguem no jogo nem na lista usa {s['livres']}")
    print(f"{len(s['duvidosos'])} pares duvidosos, para olhar")
    if a.json:
        a.json.write_text(json.dumps(s, ensure_ascii=False, indent=1))
    if a.doc:
        a.doc.write_text(documento(s, a.jogo.name, len(f.prontos), len(set(f.lista))))
    if a.folha:
        folha(f, [(" | ".join(q), [r]) for r, q in s["A"].items()], a.folha / "A-repetido")
        folha(f, [(q, list(rs)) for q, rs in s["C"].items()], a.folha / "C-varios-rostos")
        dono = collections.defaultdict(list)
        for *_, p, g in f.falam:
            dono[s["rosto"][p]] += [r for r in (p, g) if r not in dono[s["rosto"][p]]]
        ficha = {arq: g for arq, _, _, g in f.prontos}
        folha(f, [(f"{x[0]} = {x[-1]}", [ficha[x[0]]] + dono[x[2]][:3]) for x in s["D"]], a.folha / "D-prontos")
        folha(f, [(f"{n} = {q}", [f.da_lista(n)] + dono[r][:3]) for n, r, q in s["E"] if r in dono], a.folha / "E-lista")
        folha(f, [(f"{n} {q} {x} {y}", [x, y]) for n, q, x, y in s["duvidosos"]], a.folha / "duvidosos")
    return 1 if a.conferir and any(s[k] for k in "ABCDE") else 0


if __name__ == "__main__":
    sys.exit(main())
