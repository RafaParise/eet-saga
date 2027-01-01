#!/usr/bin/env python3
"""retratos.py - retrato para TODO personagem que conversa e lista de escolha sem repetir rosto (pedido do Rafael, 23/12/2026).

O pacote PPE (Portraits Everywhere) reconhece os genericos pelo nome em INGLES ("Commoner"); com o jogo em pt-BR, "Campones", "Nobre" etc.
passam em branco. Aqui o papel sai do nome em portugues, da raca, do sexo e da classe, e o rosto sai das colecoes do proprio PPE.
Lista de escolha: so entra retrato que NENHUM personagem do jogo usa, comparando a IMAGEM (o mesmo desenho aparece com nomes diferentes).

Uso: python3 ferramentas/retratos.py JOGO [--pacote PASTA_PPE] [--aplicar | --desfazer | --conferir] [--meus PASTA]
  sem opcao    mostra o que faria              --conferir  saida 1 se alguem que conversa esta sem retrato ou se a lista repete rosto
  --meus       pasta dos retratos personalizados (padrao: a do Baldur's Gate EE): abrem a lista, recortados em S 54x84, M 169x266 e L 210x330
Rodar DEPOIS do equipe_padrao.py, do PPE e de todo mod que acrescenta personagem. So vale para area ainda nao visitada: use jogo novo. Reaplicar refaz tudo.
"""
import argparse
import collections
import io
import json
import re
import struct
import sys
import unicodedata
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

REGISTRO, GUARDA, LUA = ".retratos.json", ".retratos-antes", "M_ZZRET.lua"
MEUS = Path.home() / "Documentos/Baldur's Gate - Enhanced Edition"
TAMANHOS = {"S": (54, 84), "M": (169, 266), "L": (210, 330)}  # os do jogo: o mesmo enquadramento nos tres
# sem colecao no pacote: rosto do proprio pacote que combina (conferido a olho)
OBJETO = r"charname|anotac|painel|\bcama de|^altar|^portal|^tocha|^estatua|^cervo|\bkeg\b|barrel|lever|\blab$|cocoon|heart$|essence|statue|\bbarril\b|alavanca|\bcasulo\b|coracao$|^essencia"
FIXOS = [(r"^olh(ador|o da aguia)$", "S9BEH"), (r"homem-lagarto", "LIZKING1"), (r"golem", "S9GOL"), (r"cerebro mestre", "BPXITHIS"),
         (r"^estatua", "DPSTAT01"), (OBJETO, "BLANK"), (r"drider", "S9DRWM"), (r"o'wisp|^fogo-fatuo", "S9GSTM")]  # BLANK: o proprio jogo usa em objeto que fala
PERTO = 18  # bits de 256: abaixo disso e o mesmo desenho

# papel pelo nome em pt-BR (sem acento, minusculo); a 1a regra que casa vale. Valor: (colecao do homem, colecao da mulher)
PAPEIS = [
    (r"\bgarot[oa]\b|\bmenin[oa]\b|crianca|\bfilh[oa]\b", ("S9BYA", "S9GIRL")),
    (r"punho flamejante", ("S9FFM", "S9FFF")),
    (r"aguas profundas", ("S9WDVM", "S9WDVF")),
    (r"soldad[oa].* (de )?amn|amniano", ("S9AMN", "S9LFF")),
    (r"encapuzad", ("S9COWL", "S9COWL")),
    (r"mag[oa].*vermelh", ("S9RWZM", "S9RWZF")),
    (r"drow", ("S9DRWM", "S9DRWF")),
    (r"fantasma|espirito|aparicao|espectr|banshee|\bvoz\b|sombra demoniaca", ("S9GSTM", "S9GSTF")),
    (r"mendig|pedinte|beggar", ("S9BEGG", "S9FEM")),
    (r"taverneir|estalajadeir|garcom|barman|bartender|innkeep", ("S9BART", "S9FEM")),
    (r"cortesa\b|cortesa\(|meretriz|prostitut|dancarina", ("S9NBM", "S9CORT")),
    (r"nobre|cortesa|dama\b|lorde\b|duque|condes|senador|embaixador", ("S9NBM", "S9NBW")),
    (r"mercador|comerciante|merchant|lojist|vendedor|ambulante|agiota|coletor", ("S9MRM", "S9MRF")),
    (r"marinheir|sailor|pirata|estivador|pescador|capita.* do navio", ("S9SLRM", "S9SLRF")),
    (r"herege|lua negra", ("S9BMM", "S9BMF")),
    (r"\bmonge|\bmonk|\bmonja", ("S9GMM", "S9GMF")),
    (r"druid", ("S9DRUM", "S9DRUF")),
    (r"\bmag[oa]\b|\bmag[oa]\(|feiticeir|bruxa|\bnecromante|conjurador|aprendiz|wizard|\bmage\b|sorcer", ("S9WIZM", "S9WIZF")),
    (r"sacerdot|clerig|cleric|priest|padre|acolit|devot", ("S9PREM", "S9PREF")),
    (r"profeta", ("S9PROM", "S9PREF")),
    (r"cavaleir|paladin|sargent[oa] da cruzada|elite", ("S9KM", "S9KF")),
    (r"ladra|ladro|thief|rogue|assassin|bandid|trombadinha|salteador|contrabandist|cacador.* de recompensas|vigarist|rufia|capanga|espia", ("S9TFM", "S9TFF")),
    (r"cruzad|warrior|fighter|archer|soldier|guard\b|sentry|soldad|guarda|milici|mercenari|guerreir|lutador|arqueir|patrulheir|vigilante|vigia|sentinela|sargent|capita|oficial|"
     r"tenente|comandante|gladiador|batedor|executor|porteir|mateir", ("S9LFM", "S9LFF")),
    (r"campon|commoner|refugee|villager|follower|cultist|slave|campesin|refugiad|plebe|aldea|fazendeir|mineir|servente|criad[oa]\b|cliente|escrav|prisioneir|cidada|trabalhador|cozinheir|"
     r"\bhomem\b|\bmulher\b", ("S9MLE", "S9FEM")),
]
POR_CLASSE = {1: ("S9WIZM", "S9WIZF"), 2: ("S9LFM", "S9LFF"), 3: ("S9PREM", "S9PREF"), 4: ("S9TFM", "S9TFF"), 6: ("S9KM", "S9KF"),
              11: ("S9DRUM", "S9DRUF"), 12: ("S9LFM", "S9LFF"), 19: ("S9WIZM", "S9WIZF"), 20: ("S9GMM", "S9GMF")}
COMUM = ("S9MLE", "S9FEM")
RACAS = {2: ("S9ELFM", "S9ELFF"), 3: ("S9HEM", "S9HEF"), 4: ("S9DFWM", "S9DFWF"), 5: ("S9HFM", "S9HFF"), 6: ("S9GNM", "S9GNF"), 7: ("S9HOM", "S9HOF"),
         110: ("S9GNL",) * 2, 111: ("S9HOBM",) * 2, 112: ("S9KBLD",) * 2, 113: ("S9OGRM", "S9OGRF"), 115: ("S9SKEL",) * 2, 121: ("S9DEMM",) * 2,
         123: ("S9BEH",) * 2, 129: ("S9TRL",) * 2, 131: ("S9SHRM", "S9SHRF"), 132: ("S9GSTM", "S9GSTF"), 134: ("S9GSTM", "S9GSTF"),
         143: ("S9ORC",) * 2, 144: ("S9GOL",) * 2, 148: ("S9ZOM",) * 2, 150: ("S9LICH",) * 2, 152: ("S9GITH",) * 2, 163: ("S9SVN",) * 2,
         141: ("S9IMPM", "S9IMPF"), 147: ("S9GENI",) * 2, 156: ("S9PLNM", "S9PLNF"), 157: ("S9PLNM", "S9PLNF"), 158: ("S9PLNM", "S9PLNF"),
         159: ("S9PLNM", "S9PLNF"), 108: ("S9GHUL",) * 2, 133: ("S9GSTM", "S9GSTF"), 175: ("S9GSTM", "S9GSTF"), 195: ("S9GENI",) * 2,
         196: ("S9DRWM", "S9DRWF"), 197: ("S9DFWM", "S9DFWF"), 138: ("S9DFWM", "S9DFWF")}  # 133 e 175 fantasma, 138 e 197 duergar
MORTOS = [(r"mumia", "S9MUMM"), (r"zumbi", "S9ZOM"), (r"esqueleto", "S9SKEL"), (r"lich", "S9LICH")]
# colecao -> (nome que aparece na tela, sexo). So povos e oficios jogaveis entram na escolha
ESCOLHA = {"S9ELFM": ("ELFO", 1), "S9ELFF": ("ELFA", 2), "S9HEM": ("MEIOEL", 1), "S9HEF": ("MEIAEL", 2), "S9DRWM": ("DROW", 1), "S9DRWF": ("DROWF", 2),
           "S9DFWM": ("ANAO", 1), "S9DFWF": ("ANA", 2), "S9HFM": ("HALFL", 1), "S9HFF": ("HALFLF", 2), "S9HFTM": ("HALFLD", 1), "S9HFTF": ("HALFLA", 2),
           "S9GNM": ("GNOMO", 1), "S9GNF": ("GNOMA", 2), "S9HOM": ("MEIORC", 1), "S9HOF": ("MEIAOR", 2), "S9TIFM": ("TIEFM", 1), "S9TIFF": ("TIEFF", 2),
           "S9LFM": ("GUERRO", 1), "S9LFF": ("GUERRA", 2), "S9LFWM": ("LOBOM", 1), "S9LFWF": ("LOBAF", 2), "S9KM": ("CAVAL", 1), "S9KF": ("DAMACV", 2),
           "S9WIZM": ("MAGO", 1), "S9WIZF": ("MAGA", 2), "S9RWZM": ("MAGOV", 1), "S9RWZF": ("MAGAV", 2), "S9PREM": ("CLERIG", 1), "S9PREF": ("CLERIA", 2),
           "S9PRBM": ("CULTO", 1), "S9PRBF": ("CULTA", 2), "S9DRUM": ("DRUIDO", 1), "S9DRUF": ("DRUIDA", 2), "S9GMM": ("MONGE", 1), "S9GMF": ("MONJA", 2),
           "S9BMM": ("MONGEN", 1), "S9BMF": ("MONJAN", 2), "S9TFM": ("LADRAO", 1), "S9TFF": ("LADRA", 2), "S9NBM": ("NOBREM", 1), "S9NBW": ("NOBREF", 2),
           "S9MRM": ("MERCAM", 1), "S9MRF": ("MERCAF", 2), "S9SLRM": ("MARUJO", 1), "S9SLRF": ("MARUJA", 2), "S9MLE": ("PLEBEU", 1), "S9FEM": ("PLEBEA", 2),
           "S9WWCM": ("RURALM", 1), "S9WWCF": ("RURALF", 2), "S9CORT": ("CORTES", 2)}


def simples(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def nome8(d, o):
    return d[o:o + 8].split(b"\0")[0].decode("latin-1").lower()


def impressao(bmp):
    """256 bits do desenho: cada um diz se o ponto e mais claro que o vizinho. Aguenta mudanca de tamanho."""
    p = Image.open(io.BytesIO(bmp)).convert("L").resize((17, 16), Image.BILINEAR).tobytes()
    return sum((p[y * 17 + x] > p[y * 17 + x + 1]) << (y * 16 + x) for y in range(16) for x in range(16))


def colecao(nome):
    return re.sub(r"\d+$", "", nome.upper())


def ordem(nome):
    return colecao(nome), int(re.search(r"\d*$", nome)[0] or 0)


def papel(nome, raca, sexo, classe):
    """colecao de quem nao tem retrato; None = raca sem colecao no pacote (usa o rosto de outro da mesma raca)"""
    n, f = simples(nome), sexo == 2
    if raca >= 100 and raca not in (122, 255):
        for padrao, col in MORTOS:
            if raca in (108, 115, 148, 150) and re.search(padrao, n):
                return col
        if raca == 113 and "mago" in n:
            return "S9OGMM"
        if raca == 145 and re.search(r"\bar\b|terra", n):
            return "S9AIR" if re.search(r"\bar\b", n) else "S9URF"
        return RACAS[raca][f] if raca in RACAS else None
    achou = next((c for p, c in PAPEIS if re.search(p, n)), None)
    if achou and achou[0] in ("S9BYA", "S9DRWM", "S9GSTM", "S9COWL"):
        return achou[f]
    if raca in RACAS:  # povo vem antes do oficio: um anao cruzado precisa parecer anao
        return RACAS[raca][f]
    if raca == 255 and not achou:
        return None
    return (achou or POR_CLASSE.get(classe, COMUM))[f]


def recortar(imagem):
    """{S, M, L: bmp} de uma imagem qualquer: corta so o que sobra da proporcao (tira mais de baixo que de cima, para nao cortar a cabeca)"""
    im = Image.open(io.BytesIO(imagem)).convert("RGB")
    saida = {}
    for t, (w, h) in TAMANHOS.items():
        if im.size == (w, h):
            igual = im
        else:
            escala = min(im.width / w, im.height / h)
            cw, ch = w * escala, h * escala
            x, y = (im.width - cw) / 2, (im.height - ch) * 0.2
            igual = im.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))
        b = io.BytesIO()
        igual.save(b, "BMP")
        saida[t] = b.getvalue()
    return saida


def base_do_nome(nome):
    """BLADEL -> BLADE; YANNER2A -> YANNE2A (sobra 1 letra para o S, M ou L)"""
    n = nome.upper()
    if n[-1] in "SML":
        return n[:-1][:7]
    return n if len(n) < 8 else n[:5] + n[6:]


def meus_retratos(pasta):
    """[(base, sexos, {S,M,L: bmp})]: primeiro os da equipe dele, depois os outros; o mesmo desenho com dois nomes entra uma vez"""
    da_equipe = {}
    for c in sorted((pasta / "characters").glob("*.[cC][hH][rR]")):
        d = c.read_bytes()
        o, = struct.unpack_from("<I", d, 0x28)
        da_equipe[nome8(d, o + 0x3C)] = d[o + 0x237]
    arqs = [p for p in (pasta / "portraits").glob("*") if p.suffix.lower() in (".bmp", ".png", ".jpg", ".jpeg", ".webp")]
    dito = {}
    for lua in (pasta / "portraits").glob("*.lua"):
        dito.update({n.lower(): int(s) for n, s in re.findall(r"\{\s*'([^']+)'\s*,\s*([12])", lua.read_text(errors="replace"))})
    saida, marcas = [], []
    for p in sorted(arqs, key=lambda p: (p.stem.lower() not in da_equipe, p.name.lower())):
        m = impressao(p.read_bytes())
        if any((m ^ u).bit_count() <= PERTO for u in marcas):
            continue
        marcas.append(m)
        sexo = da_equipe.get(p.stem.lower()) or dito.get(p.stem.lower())
        saida.append((base_do_nome(p.stem), (sexo,) if sexo in (1, 2) else (1, 2), recortar(p.read_bytes())))
    return saida


class Jogo:
    def __init__(self, pasta, pacote):
        self.pasta, self.leitor = pasta, Leitor(pasta)
        self.bmps = set(self.leitor.nomes("bmp"))
        tabela = pacote / "tbl/NPCPortraits.tbl"  # a do PPE: quem ele nomeia e ainda esta sem rosto recebe o que ele reservou
        linhas = [x.split() for x in tabela.read_text(errors="replace").splitlines()] if tabela.exists() else []
        self.reservado = {x[0].lower(): x[1].lower() for x in linhas if len(x) > 1}
        self.falam = []  # quem tem conversa: (cre, nome, raca, sexo, classe, animacao, retrato ou "")
        self.usados = collections.Counter()
        for c in self.leitor.nomes("cre"):
            d = self.leitor.ler(c, "cre")
            if d[:8] != b"CRE V1.0":
                continue
            peq = [nome8(d, 0x34), nome8(d, 0x3C)]
            for r in {r for r in peq if r in self.bmps}:
                self.usados[r] += 1
            if nome8(d, 0x2CC) not in ("", "none"):
                num, = struct.unpack_from("<i", d, 8)
                self.falam.append((c, self.leitor.txt(num), d[0x272], d[0x237], d[0x273], struct.unpack_from("<H", d, 0x28)[0],
                                   self.valido(peq[0], self.leitor.txt(num), d[0x272])))
        self.colecoes = collections.defaultdict(list)
        self.proprios = {p.stem.lower(): p for p in (pacote / "Portraits").glob("*.[bB][mM][pP]")}
        for p in sorted((pacote / "RandomPortraits").rglob("*.[bB][mM][pP]"), key=lambda p: ordem(p.stem)):
            self.colecoes[colecao(p.stem)].append(p)

    def valido(self, retrato, nome, raca):
        """BLANK e o vazio de proposito: vale em objeto, anotacao e no sosia do jogador; gente com nome ganha rosto"""
        vazio = retrato == "blank" and raca < 200 and not re.search(OBJETO, simples(nome))
        return retrato if retrato in self.bmps and not vazio else ""

    def rostos(self, retrato):
        """o retrato e as versoes L, M e S dele"""
        irmaos = {retrato[:-1] + t for t in "sml"} if retrato[-1:] in "sml" else {retrato + t for t in "sml"}
        return {retrato} | (irmaos & self.bmps)


def dividir(jogo):
    """de cada colecao, os rostos dos personagens: os que ja circulam e, se forem menos de 8, ate metade dos livres (o resto fica para a escolha)"""
    partes = {}
    for col, arqs in jogo.colecoes.items():
        ja = [p for p in arqs if p.stem.lower() in jogo.usados]
        livres = [p for p in arqs if p not in ja]
        partes[col] = arqs if col not in ESCOLHA else ja if len(ja) >= 8 else ja + livres[:min(8 - len(ja), (len(livres) + 1) // 2)]
    return partes


def planejar(jogo):
    """({cre: retrato}, {retrato: arquivo do pacote}, [sem solucao])"""
    partes, vez, novos, arquivos, sobrou = dividir(jogo), collections.Counter(), {}, {}, []
    mesmo_nome, da_raca = {}, collections.defaultdict(collections.Counter)
    da_anim = {}
    for c, nome, raca, sexo, classe, anim, ret in jogo.falam:
        r = jogo.reservado.get(c)
        if not ret and r and r != "blank" and (r in jogo.bmps or r in jogo.proprios):
            novos[c] = ret = r
            if r not in jogo.bmps:
                arquivos[r] = jogo.proprios[r]
        if ret and ret != "blank":
            da_anim.setdefault((anim, sexo), ret)
        if ret:
            mesmo_nome.setdefault((simples(nome), raca, sexo), ret)
            if ret != "blank":
                da_raca[raca][ret, anim, sexo] += 1
    for c, nome, raca, sexo, classe, anim, ret in jogo.falam:
        if ret or c in novos:
            continue
        chave = (simples(nome), raca, sexo)
        generico = any(re.search(p, chave[0]) for p, _ in PAPEIS) or not chave[0]
        if not generico and chave in mesmo_nome:  # a mesma pessoa em outra ficha tem de ter o mesmo rosto
            novos[c] = mesmo_nome[chave]
            continue
        fixo = next((r for f, r in FIXOS if raca not in RACAS and re.search(f, chave[0])), None)
        if fixo and fixo not in partes:
            r = fixo.lower()
            if r in jogo.bmps or r in jogo.proprios:
                novos[c] = r
                if r not in jogo.bmps:
                    arquivos[r] = jogo.proprios[r]
                continue
        col = fixo if fixo in partes else papel(nome, raca, sexo, classe)
        if col and partes.get(col):
            arq = partes[col][vez[col] % len(partes[col])]
            vez[col] += 1
            novos[c] = arq.stem.lower()
            if novos[c] not in jogo.bmps:
                arquivos[novos[c]] = arq
        elif not generico and (outro := next((r for (n, *_), r in mesmo_nome.items() if n == chave[0]), None)):
            novos[c] = outro
        elif da_raca[raca] and raca != 255:
            def nota(k):
                ret_, anim_, sexo_ = k
                return anim_ == anim, sexo_ == sexo, da_raca[raca][k], ret_
            novos[c] = max(da_raca[raca], key=nota)[0]
        elif raca >= 100 and (anim, sexo) in da_anim:  # bicho ou monstro de raca rara: o mesmo corpo
            novos[c] = da_anim[anim, sexo]
        else:
            sobrou.append((c, nome, raca, sexo, anim))
            continue
        if not generico:
            mesmo_nome[chave] = novos[c]
    return novos, arquivos, sobrou


def lista_atual(pasta):
    """[(nome, sexo)] de bgee.lua e dos M_*.lua, sem o nosso"""
    ov = pasta / "override"
    arqs = [p for p in ov.iterdir() if p.name.lower() == "bgee.lua"] + sorted(p for p in ov.iterdir() if re.match(r"(?i)m_.*\.lua$", p.name) and p.name != LUA)
    fora = {}
    for p in arqs:
        for n, s in re.findall(r"[({]\s*'([^']+)'\s*,\s*([12])\s*[)}]", p.read_text(errors="replace")):
            fora.setdefault(n, int(s))
    return list(fora.items())


def escolher(jogo, novos, meus=()):
    """[(nome na tela, sexo, {arquivo: bmp} a gravar)] sem nenhum rosto de personagem nem repetido; e quantos cairam"""
    em_uso = set()
    for r in set(jogo.usados) | set(novos.values()):
        em_uso |= jogo.rostos(r)
    marcas, cairam, saida = [], 0, []
    for r in em_uso:
        bmp = jogo.leitor.ler(r, "bmp") if r in jogo.bmps else None
        if bmp is None:
            bmp = next((p for ps in jogo.colecoes.values() for p in ps if p.stem.lower() == r), jogo.proprios.get(r)).read_bytes()
        try:
            marcas.append(impressao(bmp))
        except (OSError, ValueError):
            pass

    def novo(nomes, dado):
        nonlocal cairam
        try:
            m = impressao(dado)
        except (OSError, ValueError):
            return False
        if nomes & em_uso or any((m ^ u).bit_count() <= PERTO for u in marcas):
            cairam += 1
            return False
        marcas.append(m)
        return True

    for base, sexos, bmps in meus:  # os dele entram sempre, no comeco da lista
        marcas.append(impressao(bmps["L"]))
        saida += [(base, s, {(base + t).lower(): b for t, b in bmps.items()}) for s in sexos]
    for n, s in lista_atual(jogo.pasta):
        r = next((x for x in (n.lower() + "l", n.lower(), n.lower() + "m") if x in jogo.bmps), None)
        if r and novo({r, n.lower()}, jogo.leitor.ler(r, "bmp")):
            saida.append((n, s, {}))
    for col, (nome, sexo) in ESCOLHA.items():
        k = 0
        for p in jogo.colecoes.get(col, []):
            if novo({p.stem.lower()}, p.read_bytes()):
                k += 1
                saida.append((f"{nome}{k:02d}", sexo, {f"{nome}{k:02d}".lower(): p.read_bytes()}))
    return saida, cairam


def desfazer(pasta):
    reg = pasta / REGISTRO
    if not reg.exists():
        return False
    for rel, tinha in json.loads(reg.read_text()).items():
        if tinha:
            (pasta / rel).write_bytes((pasta / GUARDA / Path(rel).name).read_bytes())
        else:
            (pasta / rel).unlink(missing_ok=True)
    for p in (pasta / GUARDA).glob("*"):
        p.unlink()
    (pasta / GUARDA).rmdir()
    reg.unlink()
    return True


def gravar(jogo, novos, arquivos, escolha):
    pasta, ov, saidas = jogo.pasta, "override", {}
    for c, r in novos.items():
        d = bytearray(jogo.leitor.ler(c, "cre"))
        d[0x34:0x3C] = r.upper().encode().ljust(8, b"\0")
        atual = jogo.leitor.over.get(c + ".cre")
        saidas[f"{ov}/{atual.name if atual else c + '.cre'}"] = bytes(d)
    for r, p in arquivos.items():
        saidas[f"{ov}/{r}.bmp"] = p.read_bytes()
    eq = pasta / ".equipe-padrao.json"  # os seis ja gravados por equipe_padrao.py, no recorte deles (P373): esses ficam
    eq = json.loads(eq.read_text(encoding="utf-8")) if eq.exists() else {}
    da_equipe = {Path(x).stem.lower() for x in (eq["arquivos"] if isinstance(eq, dict) and eq else eq) if x.lower().endswith(".bmp")}
    for _, _, bmps in escolha:
        for r, b in bmps.items():
            if r not in jogo.bmps:
                saidas[f"{ov}/{r}.bmp"] = b
            elif r not in da_equipe and impressao(jogo.leitor.ler(r, "bmp")) != impressao(b):
                raise SystemExit(f"ja existe outro {r}.bmp no jogo: troque o nome")
    linhas = "".join(f"\t{{'{n}', {s}}},\n" for n, s, _ in escolha)
    saidas[f"{ov}/{LUA}"] = f"-- retratos.py: so rostos que nenhum personagem usa\nportraits =\n{{\n{linhas}}}\n".encode()
    (pasta / GUARDA).mkdir()
    reg = {rel: (pasta / rel).exists() for rel in saidas}
    for rel, tinha in reg.items():
        if tinha:
            (pasta / GUARDA / Path(rel).name).write_bytes((pasta / rel).read_bytes())
    (pasta / REGISTRO).write_text(json.dumps(reg))
    for rel, d in saidas.items():
        (pasta / rel).write_bytes(d)
    return len(saidas)


SEM_ROSTO = {"fwlilcor"}  # Lilarcor, a espada que fala (banterpack): nao tem rosto


def conferir(jogo):
    sem = [(c, n) for c, n, *_, ret in jogo.falam if not ret and c.lower() not in SEM_ROSTO]
    lua = jogo.pasta / "override" / LUA
    na_lista = re.findall(r"\{'([^']+)', ([12])\}", lua.read_text()) if lua.exists() else []
    em_uso = {x for r in jogo.usados for x in jogo.rostos(r)}
    marcas = {}
    for r in em_uso:
        try:
            marcas[r] = impressao(jogo.leitor.ler(r, "bmp"))
        except (OSError, ValueError):
            pass
    ruins = []
    for n, _ in na_lista:
        r = next((x for x in (n.lower() + "l", n.lower(), n.lower() + "m") if x in jogo.bmps), None)
        m = impressao(jogo.leitor.ler(r, "bmp")) if r else None
        if not r:
            ruins.append((n, "sem imagem"))
        else:
            ruins += [(n, u) for u, v in marcas.items() if (m ^ v).bit_count() <= PERTO][:1]
    print(f"{len(jogo.falam)} personagens conversam; {len(sem)} sem retrato {sem[:8]}")
    print(f"{len(na_lista)} retratos para escolher ({sum(s == '1' for _, s in na_lista)} homens, {sum(s == '2' for _, s in na_lista)} mulheres); "
          f"{len(ruins)} repetem personagem {ruins[:8]}")
    return 1 if sem or ruins or not na_lista else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--pacote", type=Path, help="pasta do PPE (padrao: a do proprio jogo)")
    for o in ("aplicar", "desfazer", "conferir"):
        ap.add_argument("--" + o, action="store_true")
    ap.add_argument("--meus", type=Path, default=MEUS, help="pasta com portraits/ e characters/ do Rafael")
    a = ap.parse_args(argv)
    pasta = a.jogo.expanduser()
    if a.desfazer:
        print("desfeito" if desfazer(pasta) else "nada para desfazer")
        return 0
    pacote = (a.pacote or pasta / "PPE").expanduser()
    if not (pacote / "RandomPortraits").is_dir():
        print(f"falta o pacote PPE em {pacote} (use --pacote)")
        return 2
    if a.aplicar:
        if (pasta / REGISTRO).exists():  # desfazer poe por cima as fichas guardadas na 1a vez: em 28/12 apagou o que 2.615 delas tinham ganhado depois
            print("ja aplicado aqui. Se os retratos se perderam numa montagem, devolver pela base (comparar_copias.py); de novo, so depois de --desfazer")
            return 2
    jogo = Jogo(pasta, pacote)
    if a.conferir:
        return conferir(jogo)
    novos, arquivos, sobrou = planejar(jogo)
    escolha, cairam = escolher(jogo, novos, meus_retratos(a.meus.expanduser()))
    print(f"{len(jogo.falam)} conversam; {len(novos)} ganham retrato; {len(sobrou)} sem solucao")
    for s in sobrou:
        print("   SEM:", *s)
    print(f"{len(escolha)} para escolher ({sum(s == 1 for _, s, _ in escolha)} homens, {sum(s == 2 for _, s, _ in escolha)} mulheres); "
          f"{cairam} fora por repetir rosto")
    if not a.aplicar:
        print("simulacao: use --aplicar")
        return 1 if sobrou else 0
    print(gravar(jogo, novos, arquivos, escolha), "arquivos gravados")
    return 1 if sobrou else 0


if __name__ == "__main__":
    sys.exit(main())
