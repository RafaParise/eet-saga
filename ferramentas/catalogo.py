#!/usr/bin/env python3
"""catalogo.py - P107 do EET: um lugar só para achar qualquer código do jogo (só lê o jogo)

Junta criaturas, itens, magias, animações, kits, raças e classes: código, nome em português, jogo de origem, tipo e modelo.
Quem não tem nome no jogo (ajudante de cena, golpe de monstro, efeito interno) ganha uma DESCRIÇÃO tirada da ficha, marcada como descrição.
Confere também o que o EEKeeper mostra: ele lê o KITLIST.2DA (nome do kit) e o ANIMATE.IDS (símbolo da animação) do próprio jogo.
Uso: python3 catalogo.py JOGO [--guardar] [--conferir] [--md ARQ] [--ferramentas PASTA] [--originais NOME=PASTA ...]
     python3 catalogo.py --buscar "palavras" [--dados ARQ.json]     procura no que já foi guardado (sem acento e sem ligar para maiúscula)
  --guardar: escreve ~/.cache/catalogo-saga/CATALOGO.html (página com busca, sem internet) e catalogo.json. Têm os nomes do jogo
  comprado: ficam no PC, não vão para repositório. O --md só tem números e códigos.
  --conferir: saída 1 se sobrar código sem nome nem descrição, ou nome ruim numa lista do EEKeeper sem linha em catalogo-motivos.json
"""
import argparse
import collections
import json
import re
import struct
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PT = next((p for p in (AQUI / "catalogo-pt.json", AQUI.parent / "docs/catalogo-pt.json") if p.exists()), AQUI / "catalogo-pt.json")
MOTIVOS = PT.with_name("catalogo-motivos.json")
CASA = Path.home() / ".cache/catalogo-saga"
COMPRADOS = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"  # 25/12/2026: era a pasta do Kodak, que hoje é só cópia de segurança com outro nome
ORIGINAIS = [f"BG1={COMPRADOS / 'Baldur\'s Gate Enhanced Edition'}", f"SoD={Path.home() / 'Jogos/EET/bgee'}", f"BG2={COMPRADOS / 'Baldur\'s Gate II Enhanced Edition'}"]
FERRAMENTAS = next((p for p in (AQUI, Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas") if (p / "lojas_itens.py").exists()), AQUI)
CAMPOS = ("grupo", "codigo", "nome", "tem_nome", "origem", "tipo", "modelo", "extra")
CLASSE = {"CLERIC": ("Clérigo", "Clériga"), "FIGHTER": ("Guerreiro", "Guerreira"), "MAGE": ("Mago", "Maga"), "THIEF": ("Ladrão", "Ladra"), "MONK": ("Monge", "Monja")}
RACA = {"HUMAN": ("humano", "humana"), "ELF": ("elfo", "elfa"), "DWARF": ("anão", "anã"), "HALFLING": ("halfling", "halfling"), "GNOME": ("gnomo", "gnoma"), "HALFORC": ("meio-orc", "meia-orc")}
SUFIXO = {None: "", "LOW": ", corpo simples (não muda com a armadura)", "BG1": ", corpo do BG1"}
PESSOA = re.compile(r"(CLERIC|FIGHTER|MAGE|THIEF|MONK)_(MALE|FEMALE)_(HUMAN|ELF|DWARF|HALFLING|GNOME|HALFORC)(?:_(LOW|BG1))?$")
OPACO = re.compile(r"^UV_APARENCIA_[0-9A-F]{4}$")
TIPO_ITEM = {0: "Diversos", 1: "Amuleto", 2: "Armadura", 3: "Cinto", 4: "Botas", 5: "Flecha", 6: "Braçais ou luvas", 7: "Elmo ou chapéu", 8: "Chave", 9: "Poção ou frasco",
             10: "Anel", 11: "Pergaminho", 12: "Escudo", 13: "Comida", 14: "Bala de funda", 15: "Arco", 16: "Adaga", 17: "Maça ou clava", 18: "Funda", 19: "Espada curta",
             20: "Espada grande", 21: "Martelo", 22: "Maça-estrela", 23: "Mangual", 24: "Dardo", 25: "Machado", 26: "Cajado", 27: "Besta", 28: "Arma de mão vazia",
             29: "Lança", 30: "Alabarda", 31: "Seta", 32: "Capa ou manto", 33: "Moeda", 34: "Pedra preciosa", 35: "Varinha", 36: "Bolsa ou recipiente", 37: "Livro",
             38: "Familiar", 39: "Tatuagem ou troféu", 45: "Corpo", 48: "Corpo", 50: "Pergaminho especial", 51: "Cetro", 54: "Parte de criatura", 55: "Espelho",
             56: "Bebida", 59: "Pele", 72: "Chapéu ou pedra iônica"}
TIPO_MAGIA = {0: "Especial", 1: "Magia de mago", 2: "Magia de sacerdote", 3: "Poder psiônico", 4: "Habilidade inata", 5: "Canção de bardo"}
ESCOLA = {0: "", 1: "abjuração", 2: "conjuração", 3: "adivinhação", 4: "encantamento", 5: "ilusão", 6: "invocação", 7: "necromancia", 8: "alteração", 9: "geral", 10: "magia selvagem"}
DANO = {0: "sem dano", 1: "perfurante", 2: "contusão", 3: "cortante", 4: "de projétil", 5: "de punho", 6: "perfurante ou contusão", 7: "perfurante ou cortante", 8: "contusão ou cortante", 9: "de projétil"}
LANCA = {146, 147, 148, 171, 232, 326, 333}  # efeitos que lançam ou ensinam a magia do campo recurso
POR_EFF = {177, 183, 248, 249, 272, 283}  # efeitos que chamam um arquivo .eff
LIGA = {206, 318, 321, 324}  # efeitos que barram ou tiram a magia: ligação fraca, só para descrever
TINTA = re.compile(r"uvk([mnpslah])([0-9a-f]{2})$")  # as magias de cor da nossa janela de aparência (gerar_aparencias.py)
PARTE = {"m": "metal", "n": "detalhe da roupa", "p": "roupa", "s": "pele", "l": "couro", "a": "armadura", "h": "cabelo"}
SEM_DESENHO = {0x4001, 0xE284, 0xE285, 0xE286, 0xE287, 0xD300}  # ajudantes de cena
MOD = {"eet": "EET (junção dos jogos)", "eet_end": "EET (junção dos jogos)", "iwd1_eet": "Icewind Dale 1", "iwd2_eet": "Icewind Dale 2", "stratagems": "mod SCS (Stratagems)",
       "iwdification": "mod IWDification", "univo_eet": "nosso (univo_eet)", "univo_aparencia": "nosso (univo_aparencia)", "univo_continuidade": "nosso (univo_continuidade)",
       "itens_iwd": "nosso (itens_iwd)", "iwd2_ui": "nosso (iwd2_ui)", "ub": "mod Unfinished Business", "cdtweaks": "mod Tweaks Anthology"}

ATRIBUTO = {44: "Força", 15: "Destreza", 10: "Constituição", 19: "Inteligência", 49: "Sabedoria", 6: "Carisma"}
AJUSTE = re.compile(r"uvn[1-6]\d\d$")  # atributo da raça nova (gerar_racas.py)
PERICIA = re.compile(r"uv(dc|pe)(\d{2,3})(\d)$")  # estrelas devolvidas depois da classe dupla ou da perícia (duplatela.tpa e pericias.tpa)


def res(b):
    return b.split(b"\0")[0].decode("latin1").strip().lower()


def u32(d, p):
    return struct.unpack_from("<I", d, p)[0]


def i32(d, p):
    return struct.unpack_from("<i", d, p)[0]


def u16(d, p):
    return struct.unpack_from("<H", d, p)[0]


def ids(b):
    """{numero: [simbolos]} de um arquivo .ids"""
    out = collections.defaultdict(list)
    for x in b.decode("latin1").splitlines():
        m = re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\S+)", x)
        if m:
            out[int(m[1], 0)].append(m[2])
    return dict(out)


def tabela(b):
    """linhas de um .2da: [(rotulo, {coluna: valor})]"""
    linhas = [x.split() for x in b.decode("latin1").splitlines() if x.strip()]
    return [(x[0], dict(zip(linhas[2], x[1:]))) for x in linhas[3:]] if len(linhas) > 2 else []


NO_PASSO = re.compile(r"UV_PASSO_(.+?)(?:__(\d+)_(\d+)_(\d+))?$")

def nome_animacao(simbolo, pt):
    """nome em português do símbolo do ANIMATE.IDS, ou vazio"""
    s = simbolo.upper()
    m = PESSOA.match(s)
    if m:
        f = m[2] == "FEMALE"
        return f"{CLASSE[m[1]][f]} {RACA[m[3]][f]}{SUFIXO[m[4]]}"
    if s.startswith("UV_OLHOS_"):  # o corpo com a cor dos olhos de cada um da equipe
        return f"Corpo com os olhos de {s[9:].capitalize()}"
    m = NO_PASSO.match(s)  # 2650: o desenho do Baldur's Gate no passo e no porte que a criatura tinha
    if m and m[1] in pt["animacoes"]:
        return pt["animacoes"][m[1]] + (f", passo {m[2]} e porte {m[4]}" if m[2] else ", no passo do outro jogo")
    return pt["animacoes"].get(s, "")


def nome_simbolo(simbolo, pt, onde):
    """nome em português de raça ou classe; classe composta junta as partes"""
    for mapa in (pt[onde], pt["racas"], pt["classes"], pt["animacoes"]):
        if simbolo.upper() in mapa:
            return mapa[simbolo.upper()]
    partes = simbolo.upper().split("_")
    if partes[-1] == "ALL" and partes[0] in pt["classes"]:
        return f"{pt['classes'][partes[0]]} (qualquer)"
    if len(partes) > 1 and all(p in pt["classes"] for p in partes):
        return " / ".join(pt["classes"][p] for p in partes)
    return ""


def nossos_modelos(l):
    """{numero da animação: nome} da nossa janela de aparência (M_UVAPAD.LUA)"""
    p = l.over.get("m_uvapad.lua")
    t = p.read_text(encoding="utf-8") if p else ""
    return {**{0x7E10: "Lobisomem fêmea", 0x7E20: "Lobisomem maior fêmea"},  # estas duas não entram na janela (lobas, em gerar_aparencias.py)
            **{int(n): s for n, s in re.findall(r"id = (\d+),.*?nome = '((?:[^'\\]|\\.)*)'", t)}} if t else {}


def simbolo_de(nome):
    """'Maga elfa, clássico do BG1' -> 'UV_MAGA_ELFA_CLASSICO_DO_BG1': o que o EEKeeper pode mostrar no lugar do número"""
    limpo = unicodedata.normalize("NFD", nome).encode("ascii", "ignore").decode()
    return "UV_" + re.sub(r"[^A-Z0-9]+", "_", limpo.upper()).strip("_")


def simbolos(modelos):
    """{numero: simbolo}, sem repetir: o segundo igual leva o número no fim"""
    out, vistos = {}, set()
    for n, nome in sorted(modelos.items()):
        s = simbolo_de(nome)
        s = f"{s}_{n:04X}" if s in vistos else s
        vistos.add(s)
        out[n] = s
    return out


class Origem:
    """de que jogo comprado veio o arquivo; se de nenhum, qual foi o primeiro mod que o escreveu"""

    def __init__(self, originais, jogo=None, pacote=lambda nome, ext: ""):
        self.pacote = pacote  # em que .bif o arquivo está: o mod que faz pacote só declara o .bif
        self.nos = {j: set(v) for j, v in originais.items()}
        self.mods = {}
        for mod, arquivos in instalados(jogo) if jogo else ():
            for a in arquivos:
                self.mods.setdefault(a, mod)

    def __call__(self, nome, ext):
        a = f"{nome}.{ext}".lower()
        la = [j for j, v in self.nos.items() if a in v]
        if "BG1" in la and "SoD" in la:  # as duas pastas compradas trazem os dois jogos; o Dragonspear começa tudo por "bd"
            la.remove("BG1" if a.startswith("bd") else "SoD")
        if la:
            return " e ".join(la)
        m = self.mods.get(a) or self.mods.get(self.pacote(nome, ext))
        return MOD.get(m, f"mod {m}") if m else "não identificada"


def instalados(jogo):
    """[(mod, {arquivos})] na ordem do WeiDU.log, pelos UNINSTALL.N que cada componente deixa"""
    listas = collections.defaultdict(list)
    for p in Path(jogo).rglob("UNINSTALL.*"):
        n = p.suffix[1:]
        if n.isdigit():
            listas[n].append(([x.lower() for x in p.relative_to(jogo).parts], p))
    log = Path(jogo) / "WeiDU.log"
    out = []
    for m in re.finditer(r"^~([^~/\\]+)[^~]*~\s+#\d+\s+#(\d+)", log.read_text(encoding="latin1") if log.exists() else "", re.M):
        mod = m[1].lower()
        for partes, p in listas[m[2]]:
            if mod in partes:
                linhas = p.read_text(encoding="latin1").splitlines()
                out.append((mod, {x.strip().replace("\\", "/").rsplit("/", 1)[-1].lower() for x in linhas if x.strip()}))
    return out


def efeitos(d):
    """[(efeito, recurso)] de um .itm ou .spl"""
    if d[:4] not in (b"ITM ", b"SPL ") or len(d) < 0x6E:
        return []
    return [(u16(d, p), res(d[p + 0x14:p + 0x1C])) for p in range(u32(d, 0x6A), len(d) - 0x2F, 0x30)]


def chamadas(d, eff):
    """códigos das magias que esta ficha lança; eff(nome) devolve o .eff"""
    for op, r in efeitos(d):
        if op in LANCA:
            yield r
        elif op in POR_EFF:
            e = eff(r)
            if len(e) >= 0x38 and u32(e, 0x10) in LANCA:
                yield res(e[0x30:0x38])


def da_criatura(d):
    """códigos das magias que a criatura conhece ou carrega como efeito"""
    if d[:4] != b"CRE " or len(d) < 0x2CC:
        return
    o, n = u32(d, 0xA0), u32(d, 0xA4)
    for p in range(o, min(o + 12 * n, len(d) - 11), 12):
        yield res(d[p:p + 8])
    o, n, (passo, op, r) = u32(d, 0x2C4), u32(d, 0x2C8), (0x108, 8, 0x28) if d[0x33] else (0x30, 0, 0x14)
    for p in range(o, min(o + passo * n, len(d) - passo + 1), passo):
        if u16(d, p + op) in LANCA:
            yield res(d[p + r:p + r + 8])


def outros_donos(l, faltam, criaturas):
    """{magia: descrição} para as que nenhuma magia ou item lança: criatura, tabela, tela, roteiro, nome no SPELL.IDS"""
    out = {}

    def poe(alvo, frase):
        if alvo in faltam:
            out.setdefault(alvo, frase)

    for n, (d, nome) in criaturas.items():
        for alvo in da_criatura(d):
            poe(alvo, f"Poder de criatura: «{nome}» ({n})")
    for n in l.nomes("2da"):
        for x in set(re.findall(r"[^\s]+", l.ler(n, "2da").decode("latin1").lower())):
            poe(re.sub(r"^(ap|ga)_", "", x), f"Poder ou efeito da tabela {n}.2da")
    for n, p in sorted(l.over.items()):
        if n.endswith((".lua", ".menu")):
            for x in set(re.findall(r"[a-z0-9#_!-]{3,8}", p.read_text(encoding="latin1").lower())):
                poe(x, f"Usada pela tela do jogo ({n})")
    for ext, frase in (("bcs", "Lançada pelo roteiro"), ("dlg", "Lançada pela conversa")):
        for n in l.nomes(ext):
            for x in set(re.findall(rb'"([^"\s]{3,8})"', l.ler(n, ext).lower())):
                poe(x.decode("latin1"), f"{frase} {n}.{ext}")
    for n, s in ids(l.ler("spell", "ids")).items():
        poe(f"{ {1: 'sppr', 2: 'spwi', 3: 'spin', 4: 'spcl'}.get(n // 1000, '?') }{n % 1000:03d}", f"No SPELL.IDS: {s[0]}")
    return out


def golpe(d):
    """'1d6+2 cortante' do primeiro golpe do item, ou vazio"""
    if len(d) < 0x6A or not u16(d, 0x68):
        return ""
    p = u32(d, 0x64)
    if len(d) < p + 0x38:
        return ""
    lados, dados, bonus, tipo = d[p + 0x16], d[p + 0x18], struct.unpack_from("<h", d, p + 0x1A)[0], u16(d, p + 0x1C)
    if not lados * dados and not bonus:
        return "sem dano"
    return f"{dados}d{lados}{f'{bonus:+d}' if bonus else ''} {DANO.get(tipo, '')}".strip()


def escolhe(l, *nums):
    """o primeiro texto que existe entre os números"""
    return next((t for t in (l.txt(n) for n in nums) if t and t.upper() != "<NO TEXT>"), "")


def monta(l, origem, pt):
    """todas as linhas do catálogo, na ordem de CAMPOS"""
    linhas = []

    def poe(grupo, codigo, nome, descricao, orig, tipo, modelo="", extra=""):
        linhas.append((grupo, codigo, nome or descricao, bool(nome), orig, tipo, modelo, extra))

    anim, racas, classes = (ids(l.ler(n, "ids")) for n in ("animate", "race", "class"))
    nossos = nossos_modelos(l)
    pt_anim = {n: nossos.get(n) or nome_animacao(s[0], pt) for n, s in anim.items()}
    pt_raca = {n: nome_simbolo(s[0], pt, "racas") for n, s in racas.items()}
    pt_classe = {n: nome_simbolo(s[0], pt, "classes") for n, s in classes.items()}
    kits = tabela(l.ler("kitlist", "2da"))
    num = lambda x: int(x, 0) if re.fullmatch(r"-?\d+|0x[0-9a-fA-F]+", x or "") else -1  # noqa: E731
    pt_kit = {num(c.get("KITIDS")): escolhe(l, num(c.get("MIXED")), num(c.get("LOWER"))) for _, c in kits if num(c.get("KITIDS")) > 0}
    uso, exemplo, criaturas = collections.Counter(), {}, {}

    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:4] != b"CRE " or len(d) < 0x274:
            poe("Criatura", n, "", "Arquivo que não é ficha de criatura", origem(n, "cre"), "")
            continue
        a, r, c = u32(d, 0x28), d[0x272], d[0x273]
        nome, k = escolhe(l, i32(d, 8), i32(d, 0xC)), u32(d, 0x244)
        kit = pt_kit.get(k >> 16 | (k & 0xFFFF) << 16, "")
        uso[a] += 1
        if nome:
            exemplo.setdefault(a, nome)
        raca, classe = pt_raca.get(r) or f"raça {r}, fora da lista", pt_classe.get(c) or f"classe {c}, fora da lista"
        tipo = f"{raca}, {kit or classe}" if raca != classe else raca
        niveis = "/".join(str(x) for x in d[0x234:0x237] if x) or "0"
        modelo = pt_anim.get(a) or f"animação 0x{a:04X} sem símbolo"
        desc = f"Ajudante de cena, sem desenho ({raca})" if a in SEM_DESENHO else f"{modelo}, sem nome no jogo"
        poe("Criatura", n, nome, desc, origem(n, "cre"), tipo, f"0x{a:04X} {modelo}", f"nível {niveis}, {u32(d, 0x14)} XP")

        criaturas[n] = (d, nome or desc)

    fichas = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] != b"ITM " or len(d) < 0x72:
            poe("Item", n, "", "Arquivo que não é ficha de item", origem(n, "itm"), "")
            continue
        nome, tipo, bate = escolhe(l, i32(d, 0xC), i32(d, 8)), TIPO_ITEM.get(u16(d, 0x1C), f"Tipo {u16(d, 0x1C)}"), golpe(d)
        desc = f"{'Item' if u32(d, 0x18) & 4 else 'Arma ou poder de criatura'}, sem nome no jogo: {bate or tipo.lower()}"
        fichas["itm", n] = (d, nome or desc)
        letras = d[0x22:0x24].decode("latin1").strip(" \0")
        poe("Item", n, nome, desc, origem(n, "itm"), tipo, f"boneco {letras}" if letras else "sem boneco", ", ".join(x for x in (bate, f"ícone {res(d[0x3A:0x42])}" if res(d[0x3A:0x42]) else "") if x))

    magias = {}
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        magias[n] = (d, escolhe(l, i32(d, 8), i32(d, 0xC)) if d[:4] == b"SPL " else "")
    donos, fila = {}, collections.deque([(q[1], *v) for q, v in fichas.items()] + [(n, d, t) for n, (d, t) in magias.items() if t])
    eff = lambda n: l.ler(n, "eff") if n else b""  # noqa: E731
    while fila:  # quem tem nome dá nome a quem ele lança, e assim por diante
        n, d, t = fila.popleft()
        for alvo in chamadas(d, eff):
            if alvo in magias and not magias[alvo][1] and alvo not in donos:
                donos[alvo] = (t, n)
                fila.append((alvo, magias[alvo][0], t))
    soltas = {n for n, (d, t) in magias.items() if not t and n not in donos and not TINTA.match(n)}
    outros = outros_donos(l, soltas, criaturas)
    for n, (d, t) in magias.items():
        for op, alvo in efeitos(d):
            if op in LIGA and t and alvo in soltas and alvo != n:
                outros.setdefault(alvo, f"Efeito interno ligado a «{t}» ({n})")

    pericias = {c.get("ID"): escolhe(l, num(c.get("NAME_REF"))) for _, c in tabela(l.ler("weapprof", "2da"))}

    def descreve(n, o):
        if AJUSTE.match(n) and efeitos(magias[n][0]) and efeitos(magias[n][0])[0][0] in ATRIBUTO:
            return f"Raça nova: {ATRIBUTO[efeitos(magias[n][0])[0][0]]} vira {int(n[4:])}"
        m = PERICIA.match(n)
        if m and pericias.get(m[2]):
            return f"{'Classe dupla' if m[1] == 'dc' else 'Subida de nível'}: devolve {m[3]} estrela(s) em {pericias[m[2]]}"
        if TINTA.match(n):
            parte, cor = TINTA.match(n).groups()
            return f"Tinta da janela de aparência: {PARTE[parte]}, cor {int(cor, 16)}"
        if n in donos:
            return f"Efeito interno de «{donos[n][0]}» ({donos[n][1]})"
        pai = next((n[:i] for i in range(len(n) - 1, 6, -1) if n[:i] in magias and magias[n[:i]][1]), "")
        if n not in outros and ("itm", n) in fichas:
            return f"Efeito do item «{fichas['itm', n][1]}», de mesmo código"
        return outros.get(n) or (f"Parte de «{magias[pai][1]}» ({pai}), pelo código" if pai else f"Efeito interno sem dono achado (veio de: {o})")

    for n, (d, nome) in magias.items():
        if d[:4] != b"SPL " or len(d) < 0x72:
            poe("Magia", n, "", "Arquivo que não é ficha de magia", origem(n, "spl"), "")
            continue
        o, t, e = origem(n, "spl"), TIPO_MAGIA.get(u16(d, 0x1C), f"Tipo {u16(d, 0x1C)}"), ESCOLA.get(d[0x25], "")
        icone = res(d[0x3A:0x42])
        poe("Magia", n, nome, descreve(n, o), o, f"{t}{f', nível {u32(d, 0x34)}' if u16(d, 0x1C) in (1, 2) else ''}{f', {e}' if e else ''}", f"ícone {icone}" if icone else "sem ícone")

    for n, s in sorted(anim.items()):
        quantas = f"{uso[n]} criatura(s){f', ex.: {exemplo[n]}' if n in exemplo else ''}" if uso[n] else "nenhuma criatura usa"
        poe("Animação", f"0x{n:04X}", pt_anim[n], "", "nosso (univo_aparencia)" if n in nossos and OPACO.match(s[0]) else "", quantas, f"no EEKeeper: {s[0]}")
    for n in sorted(set(uso) - set(anim)):
        poe("Animação", f"0x{n:04X}", "", "", "", f"{uso[n]} criatura(s)", "fora do ANIMATE.IDS")
    for rot, c in kits:
        if num(c.get("MIXED")) >= 0:
            poe("Kit", c.get("ROWNAME", rot).lower(), escolhe(l, num(c["MIXED"])), "", "", pt_classe.get(num(c.get("CLASS")), ""), f"KITIDS {c.get('KITIDS', '')}", f"linha {rot}")
    for grupo, dados, nomes in (("Raça", racas, pt_raca), ("Classe", classes, pt_classe)):
        for n, s in sorted(dados.items()):
            poe(grupo, str(n), nomes[n], "", "", "símbolo " + " e ".join(s))
    return linhas


def do_eekeeper(l, pt):
    """o que as listas do EEKeeper mostram de ruim: [(lista, codigo, problema)]"""
    out = []
    anim, racas = ids(l.ler("animate", "ids")), ids(l.ler("race", "ids"))
    novos = simbolos(nossos_modelos(l))
    for n, s in sorted(anim.items()):
        if OPACO.match(s[0]):
            out.append(("animação", f"0x{n:04X}", f"{s[0]} não diz o que é" + (f"; proposto {novos[n]}" if n in novos else "")))
    vistos = collections.defaultdict(list)
    for rot, c in tabela(l.ler("kitlist", "2da")):
        m = c.get("MIXED", "*")
        if m.isdigit():
            t = escolhe(l, int(m))
            vistos[t.lower()].append((c.get("ROWNAME", rot), c.get("CLASS")))
            if not t:
                out.append(("kit", c.get("ROWNAME", rot), "sem nome"))
    out += [("kit", " e ".join(x for x, _ in v), f"mesmo nome: {t}") for t, v in vistos.items() if t and len(v) > 1]
    for lista, dados in (("animação", anim), ("raça", racas)):
        junto = collections.defaultdict(list)
        for n, s in dados.items():
            junto[s[0].upper()].append(n)
        out += [(lista, " e ".join(f"0x{n:04X}" if lista == "animação" else str(n) for n in sorted(v)), f"mesmo símbolo: {s}") for s, v in junto.items() if len(v) > 1]
    return out


def chapa(t):
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()


def busca(linhas, pedido):
    """linhas que têm todas as palavras, em qualquer campo de texto; código igual vem primeiro"""
    palavras = chapa(pedido).split()
    achou = [x for x in linhas if all(p in chapa(" ".join(str(c) for c in x if not isinstance(c, bool))) for p in palavras)]
    return sorted(achou, key=lambda x: (chapa(x[1]) != chapa(pedido), chapa(x[2]) != chapa(pedido)))


def sem_motivo(ruins, mot):
    return [x for x in ruins if f"{x[0]}:{x[1]}" not in mot]


def relatorio(linhas, ruins, mot):
    """números do catálogo, sem nome de jogo comprado além dos códigos"""
    grupos = list(dict.fromkeys(x[0] for x in linhas))
    out = ["# Catálogo da saga (P107)", "", "Gerado por `catalogo.py`. A página com busca fica só no PC, porque traz os nomes do jogo comprado.", "",
           "| Grupo | Códigos | Com nome no jogo | Com descrição nossa | Sem nada |", "|---|---|---|---|---|"]
    for g in grupos:
        v = [x for x in linhas if x[0] == g]
        com, nada = sum(x[3] for x in v), sum(not x[2] for x in v)
        out.append(f"| {g} | {len(v)} | {com} | {len(v) - com - nada} | {nada} |")
    out += ["", "## De onde vieram", "", "| Origem | " + " | ".join(("Criatura", "Item", "Magia")) + " |", "|---|---|---|---|"]
    conta = collections.Counter((x[4], x[0]) for x in linhas if x[0] in ("Criatura", "Item", "Magia"))
    for o in sorted({o for o, _ in conta}, key=lambda o: -sum(conta[o, g] for g in ("Criatura", "Item", "Magia"))):
        out.append(f"| {o} | " + " | ".join(str(conta[o, g]) for g in ("Criatura", "Item", "Magia")) + " |")
    aberto = sem_motivo(ruins, mot)
    out += ["", "## Listas do EEKeeper", "", f"{len(ruins)} nome(s) ruim(ns); {len(ruins) - len(aberto)} com motivo escrito; {len(aberto)} por resolver.", ""]
    out += [f"- {a} {b}: {c}" for a, b, c in aberto]
    return "\n".join(out) + "\n"


PAGINA = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Catálogo da saga</title>
<style>body{margin:0;background:#000;color:#eee;font:15px/1.4 system-ui,sans-serif}header{position:sticky;top:0;background:#000;padding:12px 16px;border-bottom:2px solid #0078D4}
input,select{font:inherit;background:#111;color:#fff;border:1px solid #0078D4;padding:8px;margin:4px 8px 4px 0}#q{width:min(34em,90%)}table{border-collapse:collapse;width:100%}
td,th{padding:6px 10px;border-bottom:1px solid #333;text-align:left;vertical-align:top}th{color:#6bb8f5}td:nth-child(2){font-family:monospace;color:#6bb8f5;cursor:pointer}
.d{font-style:italic;color:#bbb}main{overflow-x:auto;padding:0 8px 24px}</style>
<header><label for="q">Procurar por código, nome, raça, classe, tipo ou modelo</label><br><input id="q" type="search" autofocus>
<select id="g" aria-label="Grupo"></select><select id="o" aria-label="Origem"></select><div id="n" role="status"></div></header>
<main><table><thead><tr><th>Grupo<th>Código<th>Nome<th>Origem<th>Tipo<th>Modelo<th>Mais</thead><tbody id="t"></tbody></table></main>
<script>const D=__DADOS__,LIM=300,$=i=>document.getElementById(i),lisa=t=>t.normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase();
const I=D.map(x=>lisa(x.filter(c=>typeof c=="string").join(" ")));
for(const[i,c,r]of[["g",0,"Todos os grupos"],["o",4,"Todas as origens"]]){$(i).add(new Option(r,""));[...new Set(D.map(x=>x[c]))].filter(Boolean).sort().forEach(v=>$(i).add(new Option(v,v)))}
function mostra(){const p=lisa($("q").value).split(/\\s+/).filter(Boolean),g=$("g").value,o=$("o").value,v=[];let n=0;const eu=p.join(" ");
D.forEach((x,i)=>{if((!g||x[0]==g)&&(!o||x[4]==o)&&p.every(w=>I[i].includes(w))){n++;const k=lisa(x[1])==eu?0:lisa(x[2])==eu?1:2;if(k<2)v.unshift(x);else if(v.length<LIM)v.push(x)}});
$("n").textContent=n+" achado(s)"+(n>LIM?"; mostrando os primeiros "+LIM+", escreva mais para apertar":"")+". Texto inclinado é descrição nossa: o jogo não dá nome. Clique no código para copiar.";
const t=$("t");t.textContent="";for(const x of v.slice(0,LIM)){const r=t.insertRow();[0,1,2,4,5,6,7].forEach(c=>{const d=r.insertCell();d.textContent=x[c];if(c==2&&!x[3])d.className="d"})}}
$("t").onclick=e=>{if(e.target.cellIndex==1)navigator.clipboard?.writeText(e.target.textContent)};let z;$("q").oninput=()=>{clearTimeout(z);z=setTimeout(mostra,120)};$("g").onchange=$("o").onchange=mostra;mostra()</script></html>"""


def pagina(linhas):
    return PAGINA.replace("__DADOS__", json.dumps(linhas, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--ferramentas", type=Path, default=FERRAMENTAS, help="onde está o lojas_itens.py do EET")
    ap.add_argument("--originais", nargs="*", default=ORIGINAIS, metavar="NOME=PASTA")
    ap.add_argument("--guardar", action="store_true")
    for x in ("--md", "--dados"):
        ap.add_argument(x, type=Path)
    ap.add_argument("--buscar")
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    if a.buscar is not None and not a.jogo:
        a.dados = a.dados or CASA / "catalogo.json"
        if not a.dados.exists():
            ap.error(f"não há {a.dados}: monte antes, com catalogo.py JOGO --guardar")
    if a.dados:
        linhas, ruins = [tuple(x) for x in json.loads(a.dados.read_text(encoding="utf-8"))["linhas"]], None
    elif a.jogo:
        sys.path.insert(0, str(a.ferramentas))
        from lojas_itens import Leitor
        from origem_override import TIPOS, Jogo
        nome_do_tipo = {TIPOS[e]: e for e in ("cre", "itm", "spl")}
        originais = {}
        for x in a.originais:
            j, _, pasta = x.partition("=")
            if not (Path(pasta) / "chitin.key").is_file():
                ap.error(f"falta o original {j} em {pasta} (disco Kodak montado?)")
            originais[j] = {f"{n}.{nome_do_tipo[t]}".lower() for n, t in Jogo(Path(pasta)).recursos if t in nome_do_tipo}
        l, pt = Leitor(a.jogo), json.loads(PT.read_text(encoding="utf-8"))

        def pacote(nome, ext):
            loc = l.jogo.recursos.get((nome, TIPOS[ext]))
            p = l.jogo.bifs[loc >> 20] if loc is not None else None
            return p.name.lower() if p else ""

        linhas, ruins = monta(l, Origem(originais, a.jogo, pacote), pt), do_eekeeper(l, pt)
    else:
        ap.error("diga o JOGO ou --dados")
    if a.buscar is not None:
        achou = busca(linhas, a.buscar)
        for x in achou[:40]:
            print(" | ".join(str(c) for c in x if not isinstance(c, bool) and c))
        print(f"{len(achou)} achado(s)" + ("; mostrei 40" if len(achou) > 40 else ""))
        return int(not achou)
    if ruins is None:
        ap.error("--dados só serve com --buscar")
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    nada, aberto = [x for x in linhas if not x[2]], sem_motivo(ruins, mot)
    for g, n in collections.Counter(x[0] for x in linhas).items():
        print(f"{g}: {n}; com nome {sum(x[3] for x in linhas if x[0] == g)}; sem nada {sum(x[0] == g for x in nada)}")
    print("origem não identificada:", sum(x[4] == "não identificada" for x in linhas))
    print(f"listas do EEKeeper: {len(ruins)} nome(s) ruim(ns), {len(aberto)} sem motivo")
    for x in nada[:40]:
        print("  SEM NADA", *x[:2], x[5], x[6])
    for x in aberto[:400]:
        print("  EEKEEPER", *x)
    if a.guardar:
        CASA.mkdir(parents=True, exist_ok=True)
        (CASA / "CATALOGO.html").write_text(pagina(linhas), encoding="utf-8")
        (CASA / "catalogo.json").write_text(json.dumps({"campos": CAMPOS, "linhas": linhas, "eekeeper": ruins}, ensure_ascii=False), encoding="utf-8")
    if a.md:
        a.md.write_text(relatorio(linhas, ruins, mot), encoding="utf-8")
    return int(a.conferir and bool(nada or aberto))


if __name__ == "__main__":
    sys.exit(main())
