#!/usr/bin/env python3
"""classes_do_livro.py - P319, P322: os poderes das fichas (poderes_do_livro.py) viram feiticos, linhas de tabela de nivel e texto da classe. Componente 2190.

Uso: python3 ferramentas/classes_do_livro.py montar JOGO DESTINO     grava em DESTINO os .spl, os .2da dos menus e o poe.tph (o JOGO so e lido)
     python3 ferramentas/classes_do_livro.py conferir JOGO           0 = todo poder da lista esta na tabela da classe, com o feitico e o texto certos
Como funciona:
  - poder que vale sempre: um feitico por degrau, dado de novo em TODO nivel, que tira o degrau anterior e poe o total. Recruta e save antigo acertam ao subir, e nada soma duas vezes.
  - poder nato: GA_ em cada nivel que da um uso. Escolha: um menu do proprio motor (efeito 214).
  - classe sem kit (PURAS): as mesmas tabelas valem para o guerreiro/mago; ali o poder passa por uma pergunta de classe (326 com a linha CLASS=n da splprot).
"""
import copy
import json
import re
import struct
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linhas_fixas  # noqa: E402
import poderes_do_livro as pl  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from usos_uma_vez import sem_guarda  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PURAS = {"CLERIC": ("clabpr01", 3), "THIEF": ("clabth01", 4), "FIGHTER": ("clabfi01", 2), "RANGER": ("clabrn01", 12), "DRUID": ("clabdr01", 11), "MAGE": ("clabma01", 1),
         "SORCERER": ("clabma01", 19)}  # o feiticeiro sem kit le a tabela do mago: esta no executavel (GetClassAbilityTable)
CODIGO = {"DIVINER": "DV", "ABJURER": "AB", "CONJURER": "CJ", "ENCHANTER": "EN", "ILLUSIONIST": "IL", "INVOKER": "IV", "NECROMANCER": "NC", "TRANSMUTER": "TR", "TOTEMIC_DRUID": "TD",
          "BEAST_FRIEND": "BF", "RANGER": "RN", "FERALAN": "FE", "STALKER": "ST", "OLD_ORDER": "OO", "BROKEN_ONES": "BO", "CLERIC": "CL", "THIEF": "TH", "FIGHTER": "FI", "DWARVEN_DEFENDER": "DD",
          "KENSAI": "KE", "WIZARD_SLAYER": "WS", "BEASTMASTER": "BM", "SHAPESHIFTER": "SS", "DRAGON_DISCIPLE": "DS", "BARBARIAN": "BB", "BERSERKER": "BK",
          "PALADIN": "PA", "CAVALIER": "CA", "INQUISITOR": "IN", "UNDEAD_HUNTER": "UH", "BLACKGUARD": "BG", "PL_HELM": "PH", "PL_ILMATER": "PI", "PL_MYSTRA": "PM", "BARD": "BA", "BLADE": "BL", "JESTER": "JE",
          "SKALD": "SK", "ASSASIN": "AS", "BOUNTY_HUNTER": "BH", "SWASHBUCKLER": "SW", "SHADOWDANCER": "SH", "MONK": "MO", "DARK_MOON": "DM", "SUN_SOUL": "SU",
          "HELM": "HE", "LATHANDER": "LA", "TALOS": "TA", "OHTYR": "TY", "OHTEMPUS": "TE", "OHMASK": "MA", "OHOGHMA": "OG", "OHSELUNE": "SE", "OHBANE": "BN", "OHILMATER": "IM",
          "DRUID": "DR", "SHAMAN": "XA", "SORCERER": "FT", "MAGE": "MG", "WILDMAGE": "WM"}
LE_OUTRA = {"WILDMAGE": "clabma01"}  # o executavel so conhece CLABMA01 a 09: o desvairado le a do mago, e a clabma10 da kitlist nunca abre (partida de 29/12: nao recebeu nada)
SEM_KIT = {"PALADIN": "clabpa01", "BARD": "clabba01", "MONK": "clabmo01", "SHAMAN": "clabsh01"}  # classe sem multiclasse: a tabela ja e so dela
# projetis nossos: (de qual nasce, {campo: valor}). Raio em 0x204 e 0x206 (510 = 9 m; 448 = a vista); 0x200 = 0xC0 so aliados, 0x40 so inimigos; 0x224 = abertura do cone; 0x21a = 0 sem desenho
AREAS = {"UVMA30": ("invis10", {0x200: 0xC0, 0x204: 510, 0x206: 510, 0x21A: 0}), "UVMI30": ("invis10", {0x200: 0x40, 0x204: 510, 0x206: 510, 0x21A: 0}), "UVMAVIS": ("invis10", {0x200: 0xC0, 0x204: 448, 0x206: 448, 0x21A: 0}),
         "UVMACID": ("abreath", {0x204: 426, 0x206: 426, 0x224: 90}),
         "UVMIC30": ("abreath", {0x200: 0x840, 0x204: 510, 0x206: 510, 0x224: 90}), "UVMIC50": ("abreath", {0x200: 0x840, 0x204: 850, 0x206: 850, 0x224: 90}),
         "UVMIC70": ("abreath", {0x200: 0x840, 0x204: 1190, 0x206: 1190, 0x224: 90}), "UVMIC90": ("abreath", {0x200: 0x840, 0x204: 1530, 0x206: 1530, 0x224: 90}),
         "UVMIC110": ("abreath", {0x200: 0x840, 0x204: 1870, 0x206: 1870, 0x224: 90}), "UVMIVIS": ("invis10", {0x200: 0x40, 0x204: 448, 0x206: 448, 0x21A: 0}),
         "UVMICON": ("abreath", {0x200: 0x840, 0x204: 1020, 0x206: 1020, 0x224: 30})}
ESTADOS = {n: f"UV_DRAGAO_{x}" for n, x in enumerate(("ACIDO_LINHA", "RAIO_LINHA", "ACIDO_CONE", "FOGO_CONE", "FRIO_CONE", "FOGO_LINHA"), 211)}  # splstate livres no jogo: a cor do discipulo de dragao
KIT_DESVAIRADO = 0x80000000 - (1 << 32)  # como o motor guarda: com sinal
ESTADOS.update({234: "UV_FURTIVO"})
ESTADOS.update({218: "UV_FRACO1", 219: "UV_FRACO2", 220: "UV_FRACO3", 221: "UV_FRACO4"})
ESTADOS.update({222: "UV_ESCULPE_DADO", 223: "UV_ESCULPE_TEMPO", 224: "UV_ANIMAL_FORTE", 225: "UV_TOTEM_URSO", 226: "UV_TOTEM_LOBO", 227: "UV_TOTEM_LEAO", 228: "UV_TOTEM_COBRA", 229: "UV_MESTRE_CACA", 230: "UV_FERA"})
ESTADOS.update({231: "UV_TERRENO_CIDADE", 232: "UV_TERRENO_SUBTERRANEO", 233: "UV_TERRENO_MATA"})
ESTADOS[217] = "UV_LIVRO"  # quem entrou na equipe ja no nivel e recebeu os poderes dos niveis passados
LINHAS = {"CIDADE": ("UVCIDADE", "0x106", "8", "8"), "MASMORRA": ("UVMASMORRA", "0x106", "32", "8"), "VISIVEL": ("UVVISIVEL", "0x111", "16", "9"), "PREDILETO=n": ("UVPREDILETO=n", "49", "-1", "1"), "NIVEL2>n": ("UVNIVEL2>n", "68", "-1", "3"), "NIVEL3>n": ("UVNIVEL3>n", "69", "-1", "3"), "NIVEL=n": ("UVNIVEL=n", "34", "-1", "1"), "NIVEL>n": ("UVNIVEL>n", "34", "-1", "3"), "NIVEL<=n": ("UVNIVEL<=n", "34", "-1", "0")}  # splprot: stat 34 = LEVEL
# em que nivel da ficha esta a classe do kit: {classe do kit: {classe da pessoa: 1, 2 ou 3}} (a ordem da ficha e a do nome em CLASS.IDS)
LUGAR = {1: {1: 1, 7: 2, 10: 2, 13: 1, 14: 2, 17: 2}, 2: {x: 1 for x in (2, 7, 8, 9, 10, 16, 17)}, 3: {3: 1, 8: 2, 14: 1, 15: 1, 17: 3, 18: 1}, 4: {4: 1, 9: 2, 10: 3, 13: 2, 15: 2}, 11: {11: 1, 16: 2}, 12: {12: 1, 18: 2}}
RECRUTAS = "uvlv00"
ROTEIRO = "\n".join(f"""IF
  InParty(Player{i})
  !Name("None",Player{i})
  !StateCheck(Player{i},STATE_REALLY_DEAD)
  !CheckSpellState(Player{i},UV_LIVRO)
THEN
  RESPONSE #100
    ApplySpellRES("{RECRUTAS}",Player{i})
    Continue()
END
""" for i in range(2, 7))  # quem o jogador criou ja recebeu tudo na criacao, e se chama None
TITULO = "Poderes dos livros (Univo):"
MAXIMO = 50
DESENHO = {50, 61, 139, 141, 142, 174, 215, 321}  # figura, som e fala: nao vao na copia dos efeitos de uma magia


class Montagem:
    def __init__(self, l):
        self.l, self.spl, self.menus, self.nomes, self.areas, self.linhas = l, {}, {}, {}, set(), {}
        self.vivas = []
        self.tardios = {}  # id da lista: (marca, lista, base)
        self.degraus = {}  # {(kit, poder): [(nivel, feitico que o entrega)]}, para o pl.Passados
        self.portas = {}  # {feitico que so pergunta quem e: o que ele entrega}
        self.refs = {}  # {opcao: a magia que empresta nome e descricao}
        self.copias = {}  # {feitico: a magia do jogo de que ele e copia}
        self.titulos = {}  # {(kit, titulo): feitico}, para um poder usar o de outro
        self.cantos = []  # (cancao do jogo, feitico que ela passa a levar)
        self.dao_uso = set()  # celulas AP_ que dao um uso de poder nato: cada vez conta
        self.eff, self.feitos, self.outros = {}, {}, {}  # outros: {nome.itm ou nome.cre: (bytes, nome na tela)}
        prot = [x.split() for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.split()]
        self.prot = {re.sub(r"^\d+_", "", w[0]): i for i, w in enumerate(prot)}
        self.racas = {w[0]: int(w[1]) for w in (x.split() for x in l.ler("haterace", "2da").decode("latin1").splitlines()[3:]) if len(w) > 2}
        self.novas = []
        for linha in LINHAS.values():
            if linha[0] not in self.prot:
                self.prot[linha[0]] = len(prot) + len(self.novas)
                self.novas.append(linha)
        ids = [x.split() for x in l.ler("projectl", "ids").decode("latin1").splitlines()]
        self.projetil = {w[1].upper(): int(w[0], 0) + 1 for w in ids if len(w) == 2 and re.fullmatch(r"\d+|0x[0-9a-fA-F]+", w[0])}

    def magia(self, nome):
        b = self.l.ler(nome.lower(), "spl")
        if len(b) < 0x9A:
            raise SystemExit(f"falta a magia {nome}")
        return b

    def do_livro(self, livro, figura):
        """a figura grande da magia; os poderes originais (SPCL905, SPCL908) citam uma que o jogo nunca teve: vale a do botao"""
        nome = livro.split(b"\0")[0].decode("latin-1")
        return livro if not nome or self.l.ler(nome.lower(), "bam") else figura

    def efeitos_de(self, spl, dur):
        b = self.magia(spl)
        h, _, e = struct.unpack_from("<IHI", b, 0x64)
        n, i = struct.unpack_from("<HH", b, h + 0x1E)
        out = []
        for k in range(i, i + n):
            x = bytearray(b[e + 48 * k:e + 48 * k + 48])
            if x[12] in (0, 1, 9) and struct.unpack_from("<H", x)[0] not in DESENHO:
                x[2], x[12], x[13] = 2, 9 if dur is None else 0 if dur else 1, 0
                struct.pack_into("<I", x, 14, dur or 0)
                out.append(bytes(x))
        return out

    def efeito(self, e, eu, irmaos, antes, base):
        """[48 bytes] de um Ef"""
        if isinstance(e.op, str) and e.op[0] == "=":
            b, nome = self.magia(e.op[1:]), e.op[1:].upper().encode().ljust(8, b"\0")
            q, i = struct.unpack_from("<HH", b, struct.unpack_from("<I", b, 0x64)[0] + 0x1E)
            o = struct.unpack_from("<I", b, 0x6A)[0]
            fxs = [b[o + 48 * k:o + 48 * k + 48] for k in range(i, i + q)]
            return [x[:20] + eu.upper().encode().ljust(8, b"\0") + x[28:] if x[20:28].upper() == nome and struct.unpack_from("<H", x)[0] not in COM_EFF else x for x in fxs if struct.unpack_from("<H", x)[0] not in (e.p1 if isinstance(e.p1, tuple) else (e.p1,) if e.p1 else ())]
        if isinstance(e.op, str):
            return self.efeitos_de(e.op, e.dur)
        if e.res in ("**", "-"):
            return [y for r in (irmaos if e.res == "**" else antes) for y in self.efeito(e._replace(res=r), eu, irmaos, antes, base)]
        if isinstance(e.res, str) and e.res[:1] == "@" and len(e.res) > 8:  # "@Titulo": o feitico de outro poder do mesmo kit (o "@" * 8 e o nome por preencher)
            e = e._replace(res=self.titulos[self.atual.kit, e.res[1:]])
        res = eu if e.res == "*" else base if e.res == "^" else e.res if isinstance(e.res, str) else self.chamado(e.res, eu, base, e.op, e.op == 232 and e.p1 > 0)
        p2 = self.prot[LINHAS.get(e.p2, (e.p2,))[0]] if isinstance(e.p2, str) else e.p2
        b = bytearray(48)
        tempo = 9 if e.dur is None else 4 if e.dur == pl.FICA or isinstance(e.dur, pl.Depois) else 0 if e.dur else 1
        struct.pack_into("<HBBiiBBi", b, 0, e.op, e.alvo, 0, e.p1, p2, tempo, e.mr, max(0, e.dur or 0))
        b[18:20] = e.prob if isinstance(e.prob, tuple) else (e.prob, 0)
        b[20:28] = res.upper().encode().ljust(8, b"\0")
        struct.pack_into("<IIIiI", b, 28, *e.dado, *e.salva, e.esp)
        return [bytes(b)]

    def chamado(self, r, eu, base, op, longe=False):
        """o nome do que um efeito chama: [efeitos] e Area direta = feitico; Golpe e Area no 272 = .eff"""
        if isinstance(r, pl.Eff):
            if r not in self.feitos:
                b = bytearray(272)
                b[:8] = b[8:16] = b"EFF V2.0"
                struct.pack_into("<II", b, 0x10, r.op, 2)
                struct.pack_into("<iiIIHH", b, 0x1C, r.p1, r.p2, 9, 0, 100, 0)
                struct.pack_into("<I", b, 0x48, r.esp)
                struct.pack_into("<ii", b, 0x58, r.p3, r.p4)
                self.feitos[r] = self.livre(base)
                self.eff[self.feitos[r]] = bytes(b)
            return self.feitos[r]
        if isinstance(r, pl.Copia):
            if r not in self.feitos:
                self.feitos[r] = self.livre(base)
                self.copia(self.feitos[r], base, r.magia, self.atual)
            return self.feitos[r]
        if isinstance(r, pl.Passados):
            return self.tardios.setdefault(r, (f"\1{len(self.tardios):07}", r, base))[0]
        if isinstance(r, pl.Tardio):
            x = r.de()
            return self.tardios.setdefault(id(x), (f"\1{len(self.tardios):07}", x, base))[0]
        if isinstance(r, pl.Escolha):
            return self.escolha(r, base)
        if isinstance(r, pl.Arma):
            return self.arma(r, base)
        if isinstance(r, pl.Bicho):
            return self.bicho(r, base)
        if isinstance(r, pl.Golpe):
            fim = [pl.ef(321, res=eu, dur=0, alvo=9)] if r.uma else []  # 9 = quem bateu
            s = self.sub([*r.efs, *fim], base)
            return s if op == 340 else self.arquivo_eff(326, s, base)  # o 340 (golpe pelas costas) chama o feitico direto
        if isinstance(r, pl.Area):
            s = self.sub(r.efs, base, r.projetil, r.hostil)
            return s if op == 146 else self.arquivo_eff(146, s, base)
        return self.sub(r, base, longe=longe)

    def escolha(self, r, base):
        """uma janela de escolha dentro de outra: a tabela e um feitico por opcao"""
        if id(r) not in self.feitos:
            self.vivas.append(r)  # o endereco e a chave: sem guardar a lista, o Python o daria a outra (29/12)
            tab = self.feitos[id(r)] = next(base + "_" + x for x in "abcdefghijklmnopqrstuvw" if base + "_" + x not in self.menus)
            self.menus[tab] = [self.vazio(base, t) for t, _ in r.opcoes]
            for s, (_, forma) in zip(self.menus[tab], r.opcoes):
                self.feitico(s, base, forma, self.atual._replace(alvo=pl.SI, alcance=1, projetil=1, hostil=False), self.menus[tab])
        return self.feitos[id(r)]

    def guarda(self, chave, ext, b, nome, base):
        if chave not in self.feitos:
            self.feitos[chave] = self.livre(base)
            self.outros[f"{self.feitos[chave]}.{ext}"] = (bytes(b), nome)
        return self.feitos[chave]

    def arma(self, r, base):
        b = bytearray(self.l.ler(r.base.lower(), "itm"))
        h, n, e, eq0, eqn = struct.unpack_from("<IHIHH", b, 0x64)
        assert n == 1 and eq0 == 0, r.base
        struct.pack_into("<I", b, 0x60, r.encanto)
        if r.dado:
            b[h + 0x18], b[h + 0x16] = r.dado
        if r.soma is not None:
            struct.pack_into("<h", b, h + 0x1A, r.soma)
        mao = [b"" if r.so else bytes(b[e:e + 48 * eqn])] + [x[:12] + b"\2" + x[13:] for f in r.mao for x in self.efeito(f, "", (), (), base)]
        bate = bytes(b[e + 48 * struct.unpack_from("<H", b, h + 0x20)[0]:][:48 * struct.unpack_from("<H", b, h + 0x1E)[0]]) + b"".join(x for f in r.golpe for x in self.efeito(f, "", (), (), base))
        mao = b"".join(mao)
        struct.pack_into("<HH", b, 0x6E, 0, len(mao) // 48)
        struct.pack_into("<HH", b, h + 0x1E, len(bate) // 48, len(mao) // 48)
        return self.guarda((base, r.base, bytes(b[:e]), mao, bate), "itm", bytes(b[:e]) + mao + bate, r.nome, base)

    def marca_da_faixa(self, b):
        """a copia tem outro nivel: a marca de dificuldade do 1250 (gerar_dificuldade.py) passa a ser a da faixa nova (29/12: 76 fichas ficavam com a do nivel velho). Devolve as marcas, para quem zera os efeitos da ficha"""
        import gerar_dificuldade as gd
        ids = {w[1].upper(): int(w[0], 0) for w in map(str.split, self.l.ler("splstate", "ids").decode("latin1").splitlines()) if len(w) > 1 and w[0][0].isdigit()}
        est = [ids.get(x) for x in gd.MARCA]
        o, q = struct.unpack_from("<II", b, 0x2C4)
        marcas = b""
        for z in range(o, o + 264 * q, 264):
            if struct.unpack_from("<I", b, z + 8)[0] == 328 and struct.unpack_from("<I", b, z + 0x18)[0] in est:
                struct.pack_into("<I", b, z + 0x18, est[min(b[0x234] // gd.SOBE, gd.FAIXAS - 1)])
                marcas += b[z:z + 264]
        return marcas

    def bicho(self, r, base):
        nome = r.base.lower()
        if nome[0] == "@":
            nome = self.l.ler(nome[1:], "eff")[0x30:0x38].split(b"\0")[0].decode().lower()
        b = bytearray(self.l.ler(nome, "cre"))
        assert b[:8] == b"CRE V1.0" and b[0x33] == 1, nome
        por_dado = max(1, struct.unpack_from("<H", b, 0x26)[0] // max(1, b[0x234]))
        vida = struct.unpack_from("<H", b, 0x26)[0] + por_dado * r.niveis + r.vida
        struct.pack_into("<HH", b, 0x24, vida, vida)
        b[0x234] = min(50, b[0x234] + r.niveis)
        marcas = self.marca_da_faixa(b)
        for o in (0x46, 0x48):
            struct.pack_into("<h", b, o, struct.unpack_from("<h", b, o)[0] - r.ca)
        b[0x52] = (b[0x52] - r.acerto - r.niveis) & 0xFF
        b[0x53] = min(5, b[0x53] + r.ataques) if r.ataques else b[0x53]
        b[0x238], b[0x23C] = min(25, b[0x238] + r.forca), min(25, b[0x23C] + r.destreza)
        if r.dano:  # efeito 73 na propria ficha: a lista de efeitos (V2, 264 bytes) vai para o fim, com um a mais
            o, n = struct.unpack_from("<II", b, 0x2C4)
            x = bytearray(264)
            struct.pack_into("<I", x, 0x08, 73)
            struct.pack_into("<I", x, 0x0C, 1)
            struct.pack_into("<i", x, 0x14, r.dano)
            struct.pack_into("<I", x, 0x1C, 9)
            struct.pack_into("<H", x, 0x24, 100)
            struct.pack_into("<II", b, 0x2C4, len(b), n + 1)
            b += b[o:o + 264 * n] + x
        if r.servo == "parado":
            i = struct.unpack_from("<I", b, 0x2B8)[0]
            b[i:i + 80] = b"\xff" * 76 + bytes(4)  # nada nas maos; a arma dada vai no lugar da primeira
            struct.pack_into("<I", b, 0x2C0, 0)
            struct.pack_into("<II", b, 0x2C4, len(b), len(marcas) // 264)  # so a marca de dificuldade fica (29/12: a Duplicata saia sem ela)
            b += marcas
            b[0x248:0x270] = b"".join(x.ljust(8, b"\0") for x in (b"None",) * 5)
            b[0x2CC:0x2D4] = bytes(8)
        elif r.servo:
            b[0x248:0x270] = b"".join(x.ljust(8, b"\0") for x in (b"None", b"None", b"None", b"None", b"BDSUM00"))
        if r.arma:  # bicho sem garra no jogo: a primeira arma dele
            o, n, s = struct.unpack_from("<I", b, 0x2BC)[0], struct.unpack_from("<I", b, 0x2C0)[0], struct.unpack_from("<I", b, 0x2B8)[0]
            itens = bytes(b[o:o + 20 * n]) + (self.arma(r.arma, base) if isinstance(r.arma, pl.Arma) else r.arma).upper().encode().ljust(8, b"\0") + bytes(12)
            struct.pack_into("<II", b, 0x2BC, len(b), n + 1)
            b += itens
            struct.pack_into("<h", b, s + 2 * 9, n)
        return self.guarda((base, bytes(b), r.nome), "cre", b, r.nome, base)

    def arquivo_eff(self, op, nome, base):
        """EFF V2 que aplica o feitico `nome` em quem o recebe"""
        if (op, nome) not in self.feitos:
            b = bytearray(272)
            b[:8] = b[8:16] = b"EFF V2.0"
            struct.pack_into("<II", b, 0x10, op, 2 if op == 326 else 1)
            struct.pack_into("<iiIIHH", b, 0x1C, 0, 0 if op == 326 else 1, 1, 0, 100, 0)
            b[0x30:0x38] = nome.upper().encode().ljust(8, b"\0")
            n = self.livre(base)
            self.eff[n] = bytes(b)
            self.feitos[op, nome] = n
        return self.feitos[op, nome]

    def sub(self, efs, base, proj=1, hostil=False, longe=False):
        """o feitico que outro chama; o mesmo conteudo da o mesmo nome. longe = o 232 o lanca em outra pessoa: alvo criatura e alcance de tela, como em todo 232 do jogo com p1 = 1"""
        vazio = b"@" * 8
        corpo = b"".join(y for e in efs for y in self.efeito(e, "@" * 8, (), (), base))
        if (base, corpo, proj, longe) not in self.feitos:
            n = self.livre(base)
            self.spl[n] = (cabeca([(1, corpo.replace(vazio, n.upper().encode().ljust(8, b"\0")))], alvo=1 if longe else 5, alcance=1000 if longe else 1, proj=self.numero(n, proj), marcas=0x2004000 | (0x400 if hostil else 0)), base)
            self.feitos[base, corpo, proj, longe] = n
        return self.feitos[base, corpo, proj, longe]

    def numero(self, eu, proj):
        """o numero do projetil; o de area nossa que ainda nao existe entra na instalacao"""
        if isinstance(proj, str) and proj.startswith("UV"):
            self.areas.add((eu, proj))
            return self.projetil.get(proj, 1)
        if isinstance(proj, str):
            b = self.magia(proj)
            return struct.unpack_from("<H", b, struct.unpack_from("<I", b, 0x64)[0] + 0x26)[0]
        return proj

    def livre(self, base):
        letras = "abcdefghijklmnopqrstuvwxyz0123456789"
        return next(base + s for s in [*letras, *(x + y for x in letras for y in letras)] if base + s not in self.spl and base + s not in self.eff and not any(f"{base}{s}.{x}" in self.outros for x in ("itm", "cre")))

    def copia(self, eu, base, nome, p):
        """a magia do jogo como poder nato"""
        b = bytearray(self.magia(nome))
        b[0x1C:0x1E] = b"\4\0"
        struct.pack_into("<I", b, 0x34, 1)
        struct.pack_into("<I", b, 0x18, struct.unpack_from("<I", b, 0x18)[0] | 0x2000000)  # vale em silencio: nao e reza nem formula
        h, n = struct.unpack_from("<IH", b, 0x64)
        for k in range(n):
            b[h + 40 * k + 2] = 4
            struct.pack_into("<H", b, h + 40 * k + 18, p.vel)
        self.spl[eu] = (com_o_proprio_nome(b, nome, eu), base)
        self.copias[eu] = nome.upper()

    def feitico(self, eu, base, forma, p, irmaos=(), alvo=None):
        """o feitico de uma forma(n): um cabecalho por nivel em que algo muda"""
        if isinstance(forma, str):
            self.copia(eu, base, forma, p)
            return
        degraus, ultimo = [], None
        for n in range(1, MAXIMO + 1):
            corpo = b"".join(y for e in forma(n) for y in self.efeito(no_chao(e) if p.projetil == 1 and (p.alvo if alvo is None else alvo) == pl.PONTO else e, eu, irmaos, (), base))
            if corpo != ultimo:
                degraus.append((n, corpo))
                ultimo = corpo
        icone, proj = self.magia(p.icone), self.numero(eu, p.projetil)
        marcas = 0x2004000 | (0x400 if p.hostil else 0)
        figura = icone[struct.unpack_from("<I", icone, 0x64)[0] + 4:][:8]
        self.spl[eu] = (cabeca(degraus, p.alvo if alvo is None else alvo, p.alcance, proj, p.vel, marcas, self.do_livro(icone[0x3A:0x42], figura), figura), base)

    def linha(self, kit, celulas):
        """celulas: {nivel: [celula]}; uma linha da tabela por uso repetido no mesmo nivel"""
        for k in range(max(map(len, celulas.values()))):
            self.linhas.setdefault(kit, []).append({n: c[k] for n, c in celulas.items() if len(c) > k})

    def porta(self, nome, kit, base):
        """o AP_ que so entrega a quem e so daquela classe, quando a tabela dela serve a outros"""
        def pergunta(efs):
            g = self.livre(base)
            self.spl[g] = (cabeca([(1, b"".join(y for e in efs for y in self.efeito(e, g, (), (), base)))]), base)
            self.portas[g] = nome
            return g
        if kit in LE_OUTRA:
            return pergunta([pl.ef(326, KIT_DESVAIRADO, "STAT(KIT)=n", 0, nome)])
        classe = PURAS.get(kit, (0, 0))[1]
        if not classe:
            return nome
        if kit == "MAGE":  # o desvairado le esta mesma tabela
            nome = pergunta([pl.ef(326, k, "STAT(KIT)=n", 0, nome) for k in (0, 0x4000)])
        g = pergunta([pl.ef(326, classe, "CLASS=n", 0, nome)])
        self.portas[g] = self.portas.get(nome, nome)
        return g

    def poder_sempre(self, base, p):
        niveis, todos = sorted(p.niveis), []
        for _ in p.niveis:
            todos.append(self.livre(base))
            self.spl[todos[-1]] = (b"", base)
        # o que um degrau chama com 326 fica na ficha com o nome do chamado: o degrau seguinte tira esses tambem
        dentro = sorted({self.chamado(e.res, "", base, 326) for efs in p.niveis.values() if not isinstance(efs, str) for e in junta(efs) if e.op == 326 and isinstance(e.res, list)}) if len(niveis) >= 1 else []
        self.degraus.setdefault((p.kit, p.nome), []).extend(zip(niveis, todos))
        total, celulas = [], {}
        assert not any(e.op == 18 and e.dur is None for efs in p.niveis.values() if not isinstance(efs, str) for e in efs), f"{p.kit} {p.nome}: vida permanente se escreve com vida()"
        for k, n in enumerate(niveis):
            novo = p.niveis[n]
            novo = [pl.ef(novo)] if isinstance(novo, str) else novo
            total = novo[1:] if novo[0].res == "-" else [*total, *novo]  # "-": o degrau troca o anterior, em vez de somar
            efs = [pl.ef(321, res=t, dur=0) for t in [*todos, *dentro]] + junta(total)
            self.spl[todos[k]] = (cabeca([(1, b"".join(y for e in efs for y in self.efeito(e, todos[k], (), (), base)))]), base)
            g = self.porta(todos[k], p.kit, base)
            for m in range(n, niveis[k + 1] if k + 1 < len(niveis) else MAXIMO + 1):
                celulas[m] = ["AP_" + g.upper()]
        self.linha(p.kit, celulas)

    def titulo(self, x):
        """@RACA = o nome que a criacao de personagem da a raca (haterace); @MAGIA ou MAGIA = o da magia"""
        if x[0] == "@" and x[1:] in self.racas:
            return self.l.txt(self.racas[x[1:]])
        magia = x.lstrip("@")
        return self.l.txt(struct.unpack_from("<i", self.magia(magia), 8)[0])

    def vazio(self, base, titulo):
        n = self.livre(base)
        self.spl[n] = (b"", base)
        if titulo[0] == "@":  # o nome e a descricao da propria magia, sem texto novo
            self.refs[n] = self.magia(titulo[1:])
        else:
            self.nomes[n] = titulo
        return n

    def poder(self, i, p):
        base = eu = f"uv{CODIGO[p.kit].lower()}{i:02d}"
        self.atual = p
        self.titulos[p.kit, p.titulo] = eu
        if p.jeito == "texto" or p.jeito == "biblioteca" and not p.forma:
            return
        if p.jeito == "biblioteca":
            self.feitico(eu, base, p.forma, p)
            return
        if p.jeito == "formas":
            ef, tabela = pl.ef, self.l.ler(tabelas(self.l)[p.kit][0], "2da").decode("latin1")
            mais = [ef(324, min(p.niveis) - 1, "NIVEL<=n", 0, "*"), *p.forma]
            s = self.sub([ef(326, PURAS[p.kit][1], "CLASS=n", 0, [ef(326, k, "STAT(KIT)=n", 0, mais) for k in (0, 0x4000)])], base)
            for n in sorted({x.lower() for x in re.findall(r"GA_(\w+)", tabela)}):
                b = self.l.ler(n, "spl")
                if len(b) > 0x99 and any(e[:2] == b"\x6f\0" or e[:2] == b"\x87\0" for e in so_efeitos(b)):  # 111 e 135: a arma da forma e a mudanca de corpo
                    self.cantos.append((n, s, 0))
            return
        if p.jeito == "estado":  # um poder nato por estado: a tabela pergunta qual a pessoa tem
            portas = []
            for estado, (titulo, forma, mais) in p.forma.items():
                n, da = self.vazio(base, titulo), self.livre(base)
                self.spl[da] = (cabeca([(1, b"".join(self.efeito(pl.ef(171, 0, 0, 0, n), da, (), (), base)))]), base)
                self.feitico(n, base, forma, p._replace(**mais))
                portas.append(pl.ef(326, estado, "SPLSTATE=n", 0, da))
            g = self.livre(base)
            self.spl[g] = (cabeca([(1, b"".join(y for e in portas for y in self.efeito(e, g, (), (), base)))]), base)
            self.linha(p.kit, {n: ["AP_" + g.upper()] for n in p.niveis})
            self.degraus.setdefault((p.kit, p.nome), []).extend((n, g) for n in p.niveis)
            self.dao_uso.add("AP_" + g.upper())
            return
        if p.jeito == "canto":
            self.feitico(eu, base, p.forma, p)
            self.cantos.append((p.troca[0].lower(), eu, 0))
            return
        if p.jeito == "cura":
            ef, classe = pl.ef, PURAS[p.kit][1]
            for c in range(1, 8):
                cura = [ef(324, min(p.niveis) - 1, "NIVEL<=n", 0, "*"), ef(17, 2 + c, 0, 0), ef(206, res="*", dur=1)]  # 206: magia em massa conta uma vez
                volta = self.sub([ef(326, classe, "CLASS=n", 0, [ef(326, k, "STAT(KIT)=n", 0, cura) for k in (0, 0x4000)], alvo=9)], base)  # 9 = quem lancou
                self.cantos += [(n.lower(), volta, self.prot["!SOURCE"]) for n in pl.do_circulo(self.l, "sppr", c) if any(e[2] == 2 and e[:2] == b"\x11\0" and any(e[4:8] + e[28:36]) for e in so_efeitos(self.magia(n)))]
            return
        if p.jeito == "vida":
            n = self.livre(base)
            self.spl[n] = (cabeca([(1, b"".join(self.efeito(pl.ef(18, 1), n, (), (), base)))]), base)
            g = "AP_" + self.porta(n, p.kit, base).upper()
            self.dao_uso.add(g)
            self.linha(p.kit, {n: [g] for n in p.niveis})
            return
        if p.jeito == "usos":
            self.linha(p.kit, {n: ["GA_" + (self.titulos[p.forma] if isinstance(p.forma, tuple) else p.forma).upper()] for n in p.niveis})
            return
        if p.jeito == "sempre":
            self.poder_sempre(base, p)
            return
        self.spl[eu], self.nomes[eu] = (b"", base), p.titulo
        volta = [pl.ef(171, res="*", dur=0, alvo=1)] if p.livre else []  # a vontade: usar devolve o uso
        if p.jeito == "menu":
            if callable(p.forma):
                p = p._replace(forma=p.forma(self.l))
            faixas = p.forma if isinstance(p.forma[0][0], int) else [(1, p.forma)]
            listas = [(k, [self.vazio(base, t if t and t[0] != "@" else self.titulo(t or f)) for t, f, *_ in ops]) for k, ops in faixas]
            todos = [s for _, nomes in listas for s in nomes]
            for (_, nomes), (_, ops) in zip(listas, faixas):
                for s, (_, forma, *mais) in zip(nomes, ops):
                    self.feitico(s, base, forma, p._replace(**(mais[0] if mais else {})), todos)
            for k, (_, nomes) in enumerate(listas):
                self.menus[base + "_" + "xyz0123456"[k]] = nomes
            self.feitico(eu, base, lambda n: [pl.ef(214, 0, 0, 0, base + "_" + "xyz0123456"[max(k for k, (de, _) in enumerate(listas) if n >= de or not k)], alvo=1), *volta],
                         p._replace(projetil=1, hostil=False), alvo=pl.SI)
        else:
            self.feitico(eu, base, p.forma if isinstance(p.forma, str) else lambda n: [*p.forma(n), *volta], p)
        if p.troca and p.troca[1]:  # poder do jogo que cresceu: nome e descricao sao os dele
            velho, b = self.magia(p.troca[0]), bytearray(self.spl[eu][0])
            b[8:12], b[0x50:0x54] = velho[8:12], velho[0x50:0x54]
            self.spl[eu] = (bytes(b), base)
            del self.nomes[eu]
        g = "GA_" + eu.upper()
        if p.kit in PURAS or p.kit in LE_OUTRA:
            da = self.livre(base)
            self.spl[da] = (cabeca([(1, b"".join(self.efeito(pl.ef(171, 0, 0, 0, eu), da, (), (), base)))]), base)
            g = "AP_" + self.porta(da, p.kit, base).upper()
            self.dao_uso.add(g)
        celulas = {}
        for n in p.niveis:
            celulas.setdefault(n, []).append(g)
        self.linha(p.kit, celulas)


NAO_SOMA = {101, 144, 146, 171, 172, 181, 206, 232, 248, 249, 272, 280, 318, 321, 324, 326, 328}  # neles o primeiro numero e condicao ou alvo, nao valor


def recrutas(m, l):
    """o feitico que da a quem entra na equipe, ja no nivel, o que a tabela daria nivel a nivel: o motor so entrega o do nivel que sobe"""
    kits = [x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]]
    b, ef, tab = RECRUTAS, pl.ef, tabelas(l)

    def feitico(efs):
        return m.sub(efs, b)  # o mesmo conteudo da o mesmo nome (P389, 31/12: 806 dos uvlv eram copias, uma por nivel e por classe)
    pede = lambda v, q, r: ef(326, v if v < 1 << 31 else v - (1 << 32), q, 0, r)  # noqa: E731
    todos = [ef(324, 217, "SPLSTATE=n", 0, "*"), ef(328, 0, 217, esp=1)]
    for kit, linhas in m.linhas.items():
        ganhos, trocas = [], [p.troca[0] for p in pl.PODERES if p.kit == kit and p.troca and p.jeito != "canto"]
        for li in linhas:
            antes = None
            for n, cel in sorted(li.items()):
                if cel[:3] == "GA_" or cel in m.dao_uso or cel != antes:  # outro AP repetido em todo nivel e o mesmo poder dado de novo
                    ganhos.append((n, cel))
                antes = cel
        ganhos.sort(key=lambda x: x[0])
        da = {}

        def por_nivel(lugar):
            if lugar not in da:
                q = {1: "NIVEL>n", 2: "NIVEL2>n", 3: "NIVEL3>n"}[lugar]
                efs = [x for t in trocas for x in (ef(172, res=t, dur=0), ef(321, res=t, dur=0))]
                for n, cel in ganhos:
                    r = cel[3:].lower()
                    efs.append(ef(326, n - 1, q, 0, r if cel[:3] == "AP_" else feitico([ef(171, 0, 0, 0, r)])))
                da[lugar] = feitico(efs)
            return da[lugar]
        if kit in PURAS or kit in SEM_KIT:
            classe = PURAS[kit][1] if kit in PURAS else {"PALADIN": 6, "BARD": 5, "MONK": 20, "SHAMAN": 21}[kit]
            dentro = [pede(classe, "CLASS=n", por_nivel(1))]
            valores = [0, 0x4000]
        else:
            linha = [w for w in kits if len(w) > 9 and (w[1] == kit or kit not in LE_OUTRA and w[5].lower() == tab[kit][0]) and w[8].isdigit()]
            classe = int(linha[0][8])
            dentro = [pede(c, "CLASS=n", por_nivel(lugar)) for c, lugar in LUGAR.get(classe, {classe: 1}).items()]
            valores = sorted({0x4000 | int(w[0]) if 0x4000 < int(w[9], 0) < 0x8000 else int(w[9], 0) for w in linha})
        s = feitico(dentro)
        todos += [pede(v, "STAT(KIT)=n", s) for v in valores]
    m.spl[b] = (cabeca([(1, b"".join(y for e in todos for y in m.efeito(e, b, (), (), b)))]), b)


COM_EFF = {177, 248, 249, 272, 283}  # o recurso destes e um arquivo .eff, nao um feitico


def com_o_proprio_nome(b, velho, novo):
    """a copia de uma magia protege contra ELA mesma: o 318, o 324 e o 206 que citam a original passam a citar a copia (29/12: o Golpe Sagrado copiado cegava os aliados).
    O 321 fica com os dois nomes: a copia tambem troca a original que estava valendo.
    O arquivo .eff de mesmo nome fica: com o nome da copia ele nao existe, e o motor cai no 248 (nucleo, 29/12, Golpe Estonteante)"""
    b = bytearray(b)
    h, n, e, g0, gn = struct.unpack_from("<IHIHH", b, 0x64)
    velho, novo = (x.upper().encode().ljust(8, b"\0") for x in (velho, novo))
    fxs = []

    def lista(i, q):
        ini = len(fxs)
        for k in range(i, i + q):
            x = bytes(b[e + 48 * k:e + 48 * k + 48])
            cita = x[20:28].split(b"\0")[0].upper().ljust(8, b"\0") == velho and int.from_bytes(x[:2], "little") not in COM_EFF
            if cita:
                fxs.append(x[:20] + novo + x[28:])
            if not cita or x[:2] == b"\x41\x01":
                fxs.append(x)
        return ini, len(fxs) - ini
    struct.pack_into("<HH", b, 0x6E, *lista(g0, gn))
    for k in range(n):
        q, i = struct.unpack_from("<HH", b, h + 40 * k + 0x1E)
        i, q = lista(i, q)
        struct.pack_into("<HH", b, h + 40 * k + 0x1E, q, i)
    assert e == h + 40 * n, "a tabela de efeitos nao vem logo depois das formas"
    return bytes(b[:e]) + b"".join(fxs)


def junta(efs):
    """efeitos iguais, fora o valor, viram um so: +1 e +1 = +2"""
    out = []
    for e in efs:
        k = next((i for i, x in enumerate(out) if e.op not in NAO_SOMA and x._replace(p1=0) == e._replace(p1=0)), None)
        if k is None:
            out.append(e)
        elif e.op == 1:  # ataques por rodada: 6 = meio, 7 = um e meio...
            meios = [2 * x.p1 if x.p1 < 6 else 2 * (x.p1 - 6) + 1 for x in (out[k], e)]
            out[k] = out[k]._replace(p1=sum(meios) // 2 + 6 * (sum(meios) % 2))
        else:
            out[k] = out[k]._replace(p1=out[k].p1 + e.p1)
    return out


def protecao_no_fim(corpo, alvo=0):
    """o 206 contra o proprio feitico corta os efeitos que vem depois dele no mesmo lancamento (nucleo, em partida, 29/12: Sofrimento Sagrado, Eminencia e Frenesi): vai para o fim.
    O motor aplica antes os de alvo 1: no feitico em si mesmo (alvo 5) um 206 de alvo 1 barrava os de alvo 2, mesmo no fim da lista (nucleo, Frenesi, 29/12)"""
    efs = [corpo[i:i + 48] for i in range(0, len(corpo), 48)]
    if alvo == 5:
        efs = [e[:2] + b"\2" + e[3:] if e[:3] == b"\xce\0\1" else e for e in efs]
    return b"".join(sorted(efs, key=lambda e: e[:2] == b"\xce\0"))


def cabeca(degraus, alvo=5, alcance=1, proj=1, vel=0, marcas=0x2004000, livro=b"\0" * 8, icone=b"\0" * 8):
    """um .spl nato: degraus = [(nivel minimo, efeitos em bytes)]"""
    degraus = [(nivel, protecao_no_fim(corpo, alvo)) for nivel, corpo in degraus]
    s = bytearray(0x72)
    s[:8] = b"SPL V1  "
    struct.pack_into("<II", s, 8, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IH", s, 0x18, marcas, 4)
    struct.pack_into("<I", s, 0x34, 1)
    s[0x3A:0x42] = livro
    struct.pack_into("<II", s, 0x50, 0xFFFFFFFF, 0xFFFFFFFF)
    struct.pack_into("<IHI", s, 0x64, 0x72, len(degraus), 0x72 + 40 * len(degraus))
    n = 0
    for nivel, corpo in degraus:
        h = bytearray(40)
        h[0], h[2], h[12] = 1, 4, alvo
        h[4:12] = icone
        struct.pack_into("<HHH", h, 14, alcance, nivel, vel)
        struct.pack_into("<HH", h, 0x1E, len(corpo) // 48, n)
        struct.pack_into("<H", h, 0x26, proj)
        n += len(corpo) // 48
        s += h
    return bytes(s + b"".join(c for _, c in degraus))


def sem_os_da_classe(nomes, nivel):
    """os poderes prontos de uma ficha menos os que a classe dela ja tem NESTE nivel; poder de nivel que ela nao alcancou fica na lista e reprova quem compara (30/12: o de 21 numa ficha de 1)"""
    kit_de = {c: k for k, c in CODIGO.items()}
    out, dados = [], {}
    for n in nomes:
        kit = kit_de.get(n[2:4]) if re.fullmatch(r"UV..\d\d", n) else None
        meus = [p.niveis for p in pl.PODERES if p.kit == kit] if kit else []
        i = int(n[4:6]) - 1 if meus else -1
        dados[n] = dados.get(n, 0) + 1
        if not (0 <= i < len(meus)) or dados[n] > sum(x <= nivel for x in meus[i]):
            out.append(n)
    return out


def tabelas(l):
    """{kit: (tabela, strref da descricao)}, da kitlist e da clastext do jogo"""
    out = {k: [t, None] for k, t in ({k: t for k, (t, _) in PURAS.items()} | SEM_KIT).items()}
    for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]:
        w = x.split()
        if len(w) > 5 and w[4].isdigit() and w[1] not in out:
            out[w[1]] = [LE_OUTRA.get(w[1], w[5].lower()), int(w[4])]
    for x in l.ler("clastext", "2da").decode("latin1").splitlines()[3:]:
        w = x.split()
        if w and (w[0] in PURAS or w[0] in SEM_KIT) and out[w[0]][1] is None:
            out[w[0]][1] = int(w[4])
    return {k: tuple(v) for k, v in out.items()}


def quem_a_vista(l):
    """uvavista.txt: classe, numero do kit e nivel de quem se esconde com inimigo olhando"""
    kits = {w[1]: (int(w[8]), int(w[0])) for w in (x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]) if len(w) > 8 and w[8].isdigit()}
    return "".join("{} {} {}\n".format(*(kits[k] if k not in PURAS else (PURAS[k][1], 0)), n) for k, n in pl.A_VISTA)


def quem_na_biblioteca(m):
    """uvpoder.txt: regra, classe, numero do kit, nivel, em qual dos tres niveis da ficha esta a classe, e a magia que a regra lanca"""
    kits = {w[1]: (int(w[8]), int(w[9], 0) & ~0x4000) for w in (x.split() for x in m.l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]) if len(w) > 9 and w[8].isdigit()}
    out = []
    for regra, kit, nivel, titulo in pl.BIBLIOTECA:
        classe, numero = (PURAS[kit][1], 0) if kit in PURAS else kits[kit]
        out += [f"{regra} {c} {numero} {nivel} {lugar} {m.titulos[kit, titulo].upper() if titulo else '-'}\n" for c, lugar in LUGAR.get(classe, {classe: 1}).items()]
    return "".join(out)


def fichas():
    return json.loads((RAIZ / "docs/fichas-classes.json").read_text(encoding="utf-8"))["classes"]


def da_ficha(f, kit, nome):
    return next((x for x in f[kit]["poderes"] if x["nome"] == nome), None) or next(x for x in f["DIVINER"]["poderes"] if x["nome"] == nome)  # Foco mental: a ficha do adivinho vale para todo mago


def regra(f, kit, nome):
    return da_ficha(f, kit, nome)["regra"].replace(" Vale para todo mago.", "")


def texto(f, kit):
    nomes = dict.fromkeys((da_ficha(f, kit, p.nome)["nivel"], p.nome) for p in pl.PODERES if p.kit == kit)  # um poder pode ter mais de uma linha na lista
    linhas = [f"- Nível {n}: {nome}. {regra(f, kit, nome)}" for n, nome in sorted(nomes, key=lambda x: x[0])]
    if any(p.troca and not p.troca[1] for p in pl.PODERES if p.kit == kit) and any(d.startswith("Não tem") for d in f[kit]["desvantagens"]):  # o que saiu para o poder novo entrar
        linhas += ["Em troca:"] + ["- " + re.sub(r" \([^()]*C\d+\)", "", d) for d in f[kit]["desvantagens"] if d.startswith("Não tem")]
    return TITULO + "\n" + "\n".join(linhas)


def montar(l):
    m, conta = Montagem(l), {}
    for p in pl.PODERES:
        conta[p.kit] = conta.get(p.kit, 0) + 1
        m.poder(conta[p.kit], p)
    for marca, x, base in list(m.tardios.values()):
        antes, passados = len(m.spl), isinstance(x, pl.Passados)
        if passados:
            x = [pl.ef(326, n - 1, "NIVEL>n", 0, s) for nome in x.nomes for n, s in m.degraus[x.kit, nome]]
        nome = m.sub(x, base)
        if len(m.spl) != antes and not passados:
            raise ValueError(f"{base}: feitico citado que ninguem lanca")
        for n, (b, dono) in m.spl.items():
            m.spl[n] = (b.replace(marca.encode(), nome.upper().encode().ljust(8, b"\0")), dono)
    recrutas(m, l)
    for n, de in m.refs.items():
        b = bytearray(m.spl[n][0])
        b[8:12], b[0x50:0x54] = de[8:12], de[0x50:0x54]
        m.spl[n] = (bytes(b), m.spl[n][1])
    for n, (b, base) in m.spl.items():
        if n not in m.nomes and b[8:12] == b"\xff" * 4:
            m.spl[n] = (barreira_muda(b), base)
    return m


def barreira_muda(b):
    """o 324 vira 318 no feitico sem nome: a mesma barreira, sem o aviso que derruba o jogo quando quem o lancou nao e criatura, como na aura do 272 (barreira_muda.py; 29/12, UVTD06V)"""
    b, oe = bytearray(b), struct.unpack_from("<I", b, 0x6A)[0]
    for o in range(oe, len(b) - 47, 48):
        if b[o:o + 2] == b"\x44\x01":
            b[o] = 0x3E
    return bytes(b)


def tph(m, l, pasta):
    f, t = fichas(), tabelas(l)
    out = ["// gerado por ferramentas/classes_do_livro.py montar: nao editar"]
    out.append(linhas_fixas.com_reserva("\n".join(f"APPEND ~splprot.2da~ ~{m.prot[n[0]]}_{' '.join(n)}~ UNLESS ~{n[0]}~" for n in m.novas)))
    if m.spl:
        out += [f"APPEND ~splstate.ids~ ~{n} {x}~ UNLESS ~{x}~" for n, x in ESTADOS.items()]
    for pro, (mae, campos) in AREAS.items():
        if pro not in m.projetil:
            arq = f"{pasta}/{pro.lower()}.pro"
            out.append(f"COPY_EXISTING ~{mae}.pro~ ~{arq}~\n" + "\n".join(f"  WRITE_{'LONG' if o == 0x200 else 'SHORT'} {o} {x}" for o, x in campos.items()) + f"\nADD_PROJECTILE ~{arq}~")
    kit_de = {c.lower(): k for k, c in CODIGO.items()}
    for n, (_, base) in m.spl.items():
        x = f"COPY ~{pasta}/{n}.spl~ ~override~"
        if n in m.nomes:
            kit = kit_de[base[2:4]]
            nome = [p.nome for p in pl.PODERES if p.kit == kit][int(base[4:6]) - 1]
            x += f"\n  SAY NAME1 ~{m.nomes[n]}~\n  SAY UNIDENTIFIED_DESC ~{nome.upper()}\n\n{regra(f, kit, nome)}~"
        for eu, pro in m.areas:
            if eu == n and pro not in m.projetil:
                x += f"\n  READ_SHORT 0x68 uv_n\n  FOR (uv_i = 0; uv_i < uv_n; ++uv_i) BEGIN WRITE_SHORT (0x72 + 0x28 * uv_i + 0x26) {pro.lower()} END"
        out.append(x)
    for n, (_, nome) in m.outros.items():
        out.append(f"COPY ~{pasta}/{n}~ ~override~" + (f"\n  SAY NAME1 ~{nome}~" + ("\n  SAY NAME2" if n.endswith("cre") else "\n  SAY NAME2") + f" ~{nome}~" if nome else ""))
    out += [f"COPY ~{pasta}/{x}.txt~ ~override~" for x in ("uvavista", "uvpoder")]
    out += [f"COPY_EXISTING ~{musica}.spl~ ~override~\n  LPF ADD_SPELL_EFFECT INT_VAR opcode = 326 target = 2 parameter1 = 0 parameter2 = {quem} timing = 1 resist_dispel = 2 probability1 = 100 STR_VAR resource = EVAL ~{eu.upper()}~ END" for musica, eu, quem in m.cantos]
    # os numeros que a cancao do jogo dava saem dela, e as linhas da descricao que os diziam tambem: quem os da e diz e o canto
    out += [f"COPY_EXISTING ~{musica.lower()}.spl~ ~override~\n" + "\n".join(f"  LPF DELETE_EFFECT INT_VAR silent = 1 match_opcode = {op} END" for op in ops) for musica, ops in pl.NUMEROS_DA_CANCAO.items()]
    out.append(f"""ACTION_FOR_EACH uv_s IN ~baldur~ ~baldur25~ ~bdbaldur~ BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_s%.bcs~ BEGIN EXTEND_TOP ~%uv_s%.bcs~ ~{pasta}/recrutas.baf~ END
END""")
    out += [f"COPY ~{pasta}/{n}.2da~ ~override~" for n in m.menus] + [f"COPY ~{pasta}/{n}.eff~ ~override~" for n in m.eff]
    for kit, linhas in m.linhas.items():
        tab, ref = t[kit]
        cols = max(len(x.split()) for x in l.ler(tab, "2da").decode("latin1").splitlines()[3:])
        x = f"COPY_EXISTING ~{tab}.2da~ ~override~\n  COUNT_2DA_COLS uv_col\n  PATCH_IF uv_col != {cols} BEGIN PATCH_FAIL ~classes_do_livro: {tab} com %uv_col% colunas, esperava {cols}~ END"
        for p in pl.PODERES:
            if p.kit == kit and p.troca and p.jeito != "canto":
                x += f"\n  REPLACE_TEXTUALLY CASE_INSENSITIVE ~[GA][AP]_{p.troca[0]}~ ~****~"
        for i, li in enumerate(linhas):
            x += f"\n  COUNT_2DA_ROWS uv_col uv_lin\n  INSERT_2DA_ROW uv_lin uv_col ~UVLIVRO{i} " + " ".join(li.get(n, "****") for n in range(1, cols)) + "~"
        out.append(x)
        velho = "".join("OUTER_PATCH_SAVE uv_antes ~%uv_antes%~ BEGIN REPLACE_TEXTUALLY ~{}~ ~{}~ END\n".format(*x) for x in pl.SAI_DO_TEXTO.get(kit, ()))
        out.append(f"""ACTION_GET_STRREF {ref} uv_antes
OUTER_PATCH ~%uv_antes%~ BEGIN
  uv_p = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~{TITULO}~)
  PATCH_IF uv_p > 0 BEGIN READ_ASCII 0 uv_antes (uv_p) END
END
OUTER_PATCH ~%uv_antes%~ BEGIN
  uv_p = BUFFER_LENGTH
  WHILE uv_p > 0 AND (BYTE_AT (uv_p - 1) = 10 OR BYTE_AT (uv_p - 1) = 13 OR BYTE_AT (uv_p - 1) = 32) BEGIN uv_p -= 1 END
  READ_ASCII 0 uv_antes (uv_p)
END
{velho}STRING_SET_EVALUATE {ref} ~%uv_antes%

{texto(f, kit)}~""")
    return "\n\n".join(out) + "\n"


def instalado(l):
    """o 2190 esta neste jogo? A uvpoder.txt so ele escreve"""
    return "uvpoder.txt" in l.over


def dono(celula):
    """o poder da lista de onde saiu uma celula nossa (GA_UVMO04 -> o 4o do monge), ou None se ela nao e do 2190"""
    v = celula[3:].upper()
    kit = next((k for k, c in CODIGO.items() if v[:2] == "UV" and v[2:4] == c), None)
    da_classe = [p for p in pl.PODERES if p.kit == kit]
    return da_classe[int(v[4:6]) - 1] if v[4:6].isdigit() and 0 < int(v[4:6]) <= len(da_classe) else None


def fontes(m):
    """{celula: linha de docs/classes-fontes.json} de todo poder novo: a fonte e a da ficha. So o que este programa poe hoje; que esteja igual no jogo, quem confere e conferir()"""
    f, out = fichas(), {}
    for linhas in m.linhas.values():
        for cel in {v.upper() for li in linhas for v in li.values()}:
            if p := dono(cel):
                x = da_ficha(f, p.kit, p.nome)
                if x["fonte"] and x["regra"]:
                    out[cel] = {"o_que": p.nome, "livro": f"ficha {p.kit}, {x['edicao']}: {x['fonte']}"}
    return out


def no_lugar(l):
    """{tabela: {MAGIA DO JOGO: (poder novo, niveis em que vem)}}: o que saiu da tabela porque o poder da ficha entrou no lugar (troca)"""
    t, out = tabelas(l), {}
    for p in pl.PODERES:
        if p.troca and p.jeito != "canto":
            out.setdefault(t[p.kit][0], {})[p.troca[0].upper()] = (p, sorted(p.niveis))
    return out


def motivos(l):
    """{tabela: {magia do jogo: por que ela mudou}}: trocada, com mais usos ou com efeito a mais da ficha"""
    t, f, out = tabelas(l), fichas(), {}
    for p in pl.PODERES:
        como = {"usos": "mais usos", "canto": "efeito a mais"}.get(p.jeito, "no lugar entrou" if p.troca else "")
        qual = p.forma if p.jeito == "usos" else p.troca[0] if p.troca else ""
        if como and isinstance(qual, str) and qual:  # tupla = mais usos de um poder nosso, que o jogo original nao tem
            out.setdefault(t[p.kit][0], {})[re.sub("(?i)(?<=^spcl...)a$", "", qual).lower()] = f"{como}: {p.nome} ({da_ficha(f, p.kit, p.nome)['fonte']}; docs/fichas-classes.json, {p.kit})"
    return out


def gravar(jogo, destino):
    l = Leitor(jogo)
    m = montar(l)
    destino.mkdir(parents=True, exist_ok=True)
    ja = set(l.nomes("spl")) & set(m.spl)
    if ja:
        raise SystemExit(f"nomes ja usados no jogo: {sorted(ja)[:8]}")
    for n, (b, _) in m.spl.items():
        (destino / f"{n}.spl").write_bytes(b)
    for n, b in m.eff.items():
        (destino / f"{n}.eff").write_bytes(b)
    for n, (b, _) in m.outros.items():
        (destino / n).write_bytes(b)
    for n, irmaos in m.menus.items():
        (destino / f"{n}.2da").write_text("2DA V1.0\n****\n ResRef Type\n" + "".join(f"{i} {s.upper()} 3\n" for i, s in enumerate(irmaos)), encoding="ascii")
    (destino / "uvavista.txt").write_text(quem_a_vista(l), encoding="ascii")
    (destino / "uvpoder.txt").write_text(quem_na_biblioteca(m), encoding="ascii")
    (destino / "recrutas.baf").write_text(ROTEIRO, encoding="ascii")
    (destino / "poe.tph").write_text(tph(m, l, "univo_eet/classes"), encoding="utf-8")
    return m


def so_efeitos(b):
    e = struct.unpack_from("<I", b, 0x6A)[0]
    return [b[i:i + 20] + b[i + 20:i + 28].upper() + b[i + 28:i + 48] for i in range(e, len(b), 48)]  # o motor nao separa maiuscula de minuscula no nome do recurso: o WeiDU grava como lhe vem


def sem_a_loba(b):
    """o item sem o 177 (UVLOBA*) que a aparencia, posta depois do 2190, acrescenta a toda transformacao em lobo (31/12: 22 itens reprovados a toa)"""
    if b[:4] != b"ITM ":
        return b
    b, (e, _, n) = bytearray(b), struct.unpack_from("<IHH", b, 0x6A)
    for k in reversed(range((len(b) - e) // 48)):
        q = e + 48 * k
        if b[q:q + 2] == b"\xb1\0" and b[q + 20:q + 26].upper() == b"UVLOBA":
            del b[q:q + 48]
            n -= 1
            for j in range(struct.unpack_from("<H", b, 0x68)[0]):
                c = struct.unpack_from("<I", b, 0x64)[0] + 56 * j + 0x20
                i, = struct.unpack_from("<H", b, c)
                struct.pack_into("<H", b, c, i - (i > k))
    struct.pack_into("<H", b, 0x70, n)
    return bytes(b)


def por_cabeca(b):
    """os efeitos de cada cabecalho"""
    h, n, e = struct.unpack_from("<IHI", b, 0x64)
    return [[b[e + 48 * k:e + 48 * k + 48] for k in range(i, i + q)] for q, i in (struct.unpack_from("<HH", b, h + 40 * j + 0x1E) for j in range(n))]


# as magias so de fogo e frio e as copias delas (o 321 cita a original): o 2290, que vem depois, muda nelas estes efeitos, e quem os confere e o conferir_magias_que_valem.py
FOGO_E_FRIO = {b"sppr210", b"sppr223", b"spwi232", b"sppr749", b"spwi731", b"sppr306", b"spwi319", b"spwi320"}
DESENHO_DEPOIS = {140, 141, 215}  # o que os componentes seguintes mudam no desenho. Outro nome de proposito: chamado DESENHO, apagava o de cima, e a Evasao anunciava "Ganhou Habilidade Passiva" a cada nivel (30/12)
SO_CITA_OU_MOSTRA = DESENHO | DESENHO_DEPOIS | {172, 206, 318, 321, 324}  # dois feiticos juntados pelo 2750 podem diferir no aviso e em quem citam
SO_CALA = {169, 267}  # o icone e a mensagem do mal que a imunidade ja barra: o 2870 juntou UVDR05A a uma magia comprada que tambem os cala
DO_ORC = b"uvrporm"  # o 2460 o poe embaixo de cada efeito que mata: derruba o orc que o vigor segurava (poderes_racas.MATA_ORC)
DO_2290 = {28, 30, 84, 85, 206, 321, 326}


def como_era(l, jogo, componente=2190):
    """o jogo como estava quando este componente entrou, pelas copias de seguranca do WeiDU: a conta do gerador sai igual a da instalacao.
    31/12: o feitico novo do 2745 andava uma letra na lista do Escultor, e as linhas do mago saiam "falta" com o jogo certo"""
    log = Path(jogo) / "WeiDU.log"
    ordem = re.findall(r"^~UNIVO_EET/UNIVO_EET\.TP2~ #\d+ #(\d+)", log.read_text(encoding="utf-8", errors="replace"), re.M | re.I) if log.exists() else []
    if str(componente) not in ordem:
        return l
    antes = copy.copy(l)
    antes.over = dict(l.over)
    for n in reversed(ordem[ordem.index(str(componente)) + 1:]):
        pasta = Path(jogo) / "univo_eet/backup" / n
        guardados = {x.name.lower(): x for x in pasta.iterdir()} if pasta.is_dir() else {}
        lista = guardados.get(f"uninstall.{n}")
        for f in lista.read_text(encoding="utf-8", errors="replace").lower().split("\n") if lista else ():
            lugar, _, nome = f.strip().replace("\\", "/").rpartition("/")
            if lugar == "override":
                antes.over.pop(nome, None)
                if nome in guardados:
                    antes.over[nome] = guardados[nome]
    return antes


def sem_o_posto_depois(efs, postos):
    """sem o que os componentes seguintes poem nos feiticos: o que chama um feitico de `postos`, e o desenho"""
    return [e for e in efs if e[20:28].split(b"\0")[0].lower() not in postos and int.from_bytes(e[:2], "little") not in DESENHO_DEPOIS]


def no_chao(e):
    """lancado num ponto do chao e sem projetil de area, nao ha alvo escolhido: o efeito de alvo 2 nunca age (31/12, em partida: o Servo do abismo e mais tres nao traziam ninguem). Como nas invocacoes do jogo, vai em quem lanca, e a criatura nasce no ponto"""
    return e._replace(alvo=1) if e.alvo == 2 else e


class DepoisDoEnxuga:
    """o que o 2750 (feiticos) e o 2770 (itens) juntaram neste jogo, para comparar o que a ficha manda com o que ficou. Sem eles, nada muda"""

    def __init__(self, jogo):
        import enxuga
        from itens_repetidos import DE_ITEM
        self.e, self.de_item = enxuga, DE_ITEM
        self.troca, self.tirados = (enxuga.trocados(jogo), enxuga.sairam(jogo)) if jogo else ({}, set())
        if jogo:
            from acertos_da_zero import de_hoje
            novo = de_hoje(jogo)
            self.troca, self.tirados = {novo(a): novo(b) for a, b in self.troca.items()}, {novo(a) for a in self.tirados}
        self.itens, self.itens_fora = (enxuga.trocados(jogo, "enxuga_itens", 2770), enxuga.sairam(jogo, "enxuga_itens", 2770)) if jogo else ({}, set())
        self.eff_fora = enxuga.sairam(jogo, "enxuga_efeitos", 2780) if jogo else set()  # .eff que ninguem chamava
        self.vagas = enxuga.vagas(jogo) if jogo else {}

    def celula(self, c):
        """GA_UVBM10 -> GA_UVRN15, quando o 2750 juntou os dois"""
        return c[:3] + self.troca.get(c[3:].lower(), c[3:]).upper() if c[:3].upper() in ("GA_", "AP_") else c

    def sem_porta(self, efs):
        """P390: o 2870 deu as vagas de escolha um pacote so. A vaga agora abre fechando as portas das outras, e o pacote chama a UVPORTAS no lugar de tirar o menu pelo nome.
        Para comparar com a ficha: fora o que e so porta, e tirar o menu de QUALQUER vaga vale o mesmo que chamar as portas (que so o menu certo sai, quem confere e o soma_pacotes.py)"""
        if not self.vagas:
            return efs
        out, vagas, portas = [], {v.encode() for v in self.vagas}, {p.encode() for p in self.vagas.values()}
        for e in efs:
            op, n = int.from_bytes(e[:2], "little"), e[20:28].split(b"\0")[0].lower()
            if op == 321 and n in vagas or op == 206 and n in portas:
                continue
            out.append(b"porta" if op == 172 and n in vagas or op == 146 and n == b"uvportas" else e)
        return out

    def arquivo(self, b, ext):
        """o arquivo com os nomes que ficaram"""
        if not self.troca and not self.tirados and not self.itens or len(b) < 0x72:
            return b
        if ext == "eff":
            return self.e.eff(b, self.troca)
        if ext == "cre":
            return self.e.ficha(b, self.troca)
        b = bytearray(self.e.com_efeitos(b, 0x28 if ext == "spl" else 0x38, self.troca, self.tirados - self.troca.keys()))
        for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
            n = bytes(b[o + 20:o + 28]).split(b"\0")[0].decode("latin1").lower()
            if int.from_bytes(b[o:o + 2], "little") in self.de_item and n in self.itens:
                b[o + 20:o + 28] = self.itens[n].upper().encode("latin1").ljust(8, b"\0")
        return bytes(b)


def conferir(l, jogo=None):
    """a lista do que nao esta como a ficha manda. jogo = a pasta, para saber que nomes o 2750 juntou"""
    l = sem_guarda(l)  # o 2970 poe uma marca entre a tabela e o poder; quem a confere e o usos_uma_vez.py
    antes = como_era(l, jogo) if jogo else l
    m, t, f, ruim = montar(antes), tabelas(l), fichas(), []
    contas = [m] if antes is l else [m, montar(l)]  # o que um componente posterior muda no molde E no que saiu dele so bate com a conta de hoje
    for n, mae in m.copias.items() if antes is not l else ():  # a letra da copia pode ter andado: aqui, a mesma mae de hoje com o nome da instalacao
        if len(l.ler(mae, "spl")) >= 0x72:
            contas[1].copia(n, m.spl[n][1], mae.lower(), SimpleNamespace(vel=0))
    enx = DepoisDoEnxuga(jogo)
    for kit, linhas in m.linhas.items():
        tab = l.ler(t[kit][0], "2da").decode("latin1").upper()
        vistas = {tuple(x.split()[1:1 + MAXIMO]) for x in tab.splitlines()}
        ruim += [f"{kit}: falta a linha de {next(iter(li.values()))} em {t[kit][0]}" for li in linhas if tuple(enx.celula(li.get(n, "****")) for n in range(1, MAXIMO + 1))[:max(map(len, vistas))] not in vistas]
        ruim += [f"{kit}: {p.troca[0]} continua na tabela" for p in pl.PODERES if p.kit == kit and p.troca and p.jeito != "canto" and f"_{p.troca[0].upper()}" in tab]
        if texto(f, kit) not in l.txt(t[kit][1]):
            ruim.append(f"{kit}: a descricao nao tem os poderes dos livros")
        if any(re.search(velho, l.txt(t[kit][1])) for velho, _ in pl.SAI_DO_TEXTO.get(kit, ())):
            ruim.append(f"{kit}: a descricao ainda diz os numeros velhos")
    postos = {eu.encode() for _, eu, _ in m.cantos} | {DO_ORC}

    def limpos(b):
        """sem o efeito que o componente poe nas magias do jogo: a copia de uma delas foi feita antes de ele entrar. O 324 e o 318 contam como um: o 2250, que vem depois, cala o que a aura repete. Desenho nao conta: o 2320 e o 2340, que vem depois, trocam o das magias copiadas e tem conferidor proprio"""
        efs = [b"\x3e\1" + e[2:] if e[:2] == b"\x44\1" else e for e in sem_o_posto_depois(so_efeitos(b), postos)]
        return [e for e in efs if int.from_bytes(e[:2], "little") not in DO_2290] if any(e[:2] == b"\x41\1" and e[20:28].split(b"\0")[0].lower() in FOGO_E_FRIO for e in efs) else efs
    for n in m.spl:
        if n in enx.tirados and n not in enx.troca:  # ninguem usava: saiu de vez
            continue
        no, junto = l.ler(enx.troca.get(n, n), "spl"), n in enx.troca

        def faz(b):
            """o que ficou no lugar foi julgado igual pela cadeia inteira (feiticos_repetidos.py), com outros nomes por dentro: ali basta que faca os mesmos efeitos"""
            efs = enx.sem_porta(limpos(enx.arquivo(b, "spl")))
            return sorted(e[:2] for e in efs if int.from_bytes(e[:2], "little") not in SO_CITA_OU_MOSTRA | SO_CALA) if junto else efs
        if len(no) < 0x72 or faz(no) not in (faz(x.spl[n][0]) for x in contas if n in x.spl):
            ruim.append(f"{n}.spl: falta ou e outro")
    ruim += [f"{musica}: a magia nao leva {eu}" for musica, eu, _ in m.cantos if not all(any(e[20:28].split(b"\0")[0].lower() == eu.encode() for e in h) for h in por_cabeca(l.ler(musica, "spl")))]
    ruim += [f"{musica}: ainda da os numeros do jogo ({op})" for musica, ops in pl.NUMEROS_DA_CANCAO.items() for h in por_cabeca(l.ler(musica.lower(), "spl")) for op in ops if any(e[:2] == op.to_bytes(2, "little") for e in h)]
    for arq, certo in (("uvavista.txt", quem_a_vista(l)), ("uvpoder.txt", quem_na_biblioteca(m))):
        v = l.over.get(arq)
        if not v or v.read_text(encoding="ascii") != certo:
            ruim.append(f"{arq}: falta ou e outro")
    ruim += [f"{n}.eff: falta ou e outro" for n in m.eff if n not in enx.eff_fora and enx.arquivo(l.ler(n, "eff"), "eff") not in (enx.arquivo(x.eff[n], "eff") for x in contas if n in x.eff)]
    for n in m.outros:
        nome, ext = n.split(".")
        if ext == "itm" and nome in enx.itens_fora | enx.itens.keys():  # juntado a um igual: basta que o igual exista
            certo = nome not in enx.itens or bool(l.ler(enx.itens[nome], ext))
        else:
            certo = sem_a_loba(enx.arquivo(l.ler(nome, ext), ext))[0x20:] in (sem_a_loba(enx.arquivo(x.outros[n][0], ext))[0x20:] for x in contas if n in x.outros)
        if not certo:
            ruim.append(f"{n}: falta ou e outro")
    return ruim


def main(a):
    if len(a) == 3 and a[0] == "montar":
        cheia = linhas_fixas.inchada(Leitor(Path(a[1])).ler("splprot", "2da").decode("latin1"))
        if cheia:  # com a aparencia por baixo o primeiro numero nasceria 12 linhas adiante e a tabela estouraria la no 2280 (31/12)
            print("splprot.2da:", *cheia, "Tire a aparencia antes: refazer_aparencia.sh COPIA --so-tirar")
            return 1
        m = gravar(Path(a[1]), Path(a[2]))
        print(len(pl.PODERES), "poderes,", len(m.spl), "feiticos,", len(m.menus), "menus,", len(m.linhas), "classes e kits")
        return 0
    if len(a) == 2 and a[0] == "conferir":
        ruim = conferir(Leitor(Path(a[1])), Path(a[1]))
        print(*ruim or [f"{len(pl.PODERES)} poderes no lugar"], sep="\n")
        return int(bool(ruim))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
