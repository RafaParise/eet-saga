#!/usr/bin/env python3
"""provar_poderes_lancados.py - P319 e P322, numa COPIA com o componente 2190: cada PODER dos livros, lancado em jogo, poe o efeito certo em quem devia? (univo-core, 29/12/2026)

Um caso por feitico que a pessoa usa (poder nato, cada opcao de menu, cada cor do dragao) e por poder que vale sempre com golpe, aura ou gatilho, no primeiro nivel e no 30.
Em cada caso: a = quem lanca (do nivel do caso, ferido), b = aliado ferido ao lado, c = inimigo ao lado que nunca passa em salvaguarda; nos de area, d e e = aliado e inimigo longe.
O que se espera sai dos BYTES do feitico instalado (forma do nivel, projetil, condicoes 324 e 326, feiticos chamados), e o que houve sai de quatro saves: logo depois, e +5, +10 e +16 s.
  golpe (248, 249, 340)  depois do save 1 o lancador ataca o inimigo: o efeito tem de aparecer nele, e o do "proximo golpe" sai da ficha do lancador
  aura (272)             o efeito tem de aparecer em quem esta perto e nao em quem esta longe
  gatilho (232)          o lancador perde vida depois do save 1; se o gatilho e "ser atingido", o inimigo o ataca (revide)
  arma (111)             a arma tem de estar na ficha de quem a recebe
Nao prova: abrir a janela do menu (214), devolver o uso (171), magia recuperada (261), remocoes (161, 321...) sem o mal posto antes. Sao ditos como "sem leitura".
Com --vida, outra prova: os poderes de pontos de vida com prazo. Quem os recebe tem 40 de 40, perde quase tudo com eles ligados, e o prazo acaba: tem de estar vivo, e com 40 de maximo.
Uso: python3 provar_poderes_lancados.py COPIA DESTINO [--kits BARD,MONK] [--listar] [--lotes 0,1] [--so-comparar]      ~1 min por lote
A lista vem do gerador da EET: com ele em obra, congelar a versao da copia (git archive) e apontar EET_FERRAMENTAS para ela, na partida e na comparacao.
Saida 0 = tudo como o feitico diz; 1 = diferenca; 2 = falta prova.
"""
import argparse
import collections
import re
import struct
import sys
import zlib
from pathlib import Path

TIQUE = 15  # passos do jogo por segundo: a unidade do prazo no save
NIVEL_C, VIDA, CHEIA = 5, 300, 900
VAGAS = [i for i in range(28) if i not in (0, 1, 7)]  # a grade 7 x 4 na rua; nestas tres ha uma casa, e o jogo punha o inimigo atras da parede: ninguem alcancava ninguem (29/12/2026)
POR_LOTE, POR_LOTE_AREA = len(VAGAS), 6
LUGARES_AREA = ((1440, 861), (3477, 808), (4172, 2294), (1290, 2666), (3121, 2877), (2689, 1761))  # onde mora alguem na BG2600: chao livre, longe um do outro
CURA = {161: (24, 0, 0), 162: (175, 0, 2), 46: (45, 0, 0), 116: (20, 0, 0)}  # quem tira o que: a pessoa ja entra com o mal; quem nao devia receber a cura e o controle
DA, TIRA = 171, 172  # poder nato que entra na ficha e que sai dela
CHAMA, PULA, DEVOLVE = {67, 127}, 124, 261  # criatura chamada, teleporte, magia gasta que volta
ILUSAO, CHAMADA = "SPWI212", 6  # a ilusao que o aliado (controle) e o inimigo ja tem quando o poder tira ilusoes; o sexo que marca a criatura chamada
FRACO = 40  # vida do inimigo quando o feitico so pega quem tem pouca
GOLPES, TARDE = {248, 249, 340}, {248, 249, 340, 272, 232}
NA_HORA = {23, 150, 163}  # agem quando chegam e nao ficam na ficha, mesmo com prazo
COM_DADO = {12, 17, 18, 67, 127, 331}  # nos outros os dois numeros do dado sao a faixa de nivel de quem recebe
PRESO = (126, 0, 1)  # quem entra com medo entra tambem de pes presos: solto, fugia 500 pontos antes de a cura sair (Cancao da liberdade 30, leva 10c)
DESENHO = {140, 141, 215}
SORTEIA = {129}  # o jogo grava na ficha o que o dado deu
HOSTIS = {12, 13, 24, 38, 39, 40, 45, 74, 78, 109, 128, 175, 185}  # caiu no aliado: a prova lanca no inimigo
SEM_GOLPE = ("nenhum golpe acertou", "nao aconteceu", "resistiu ao golpe")
SEM_LEITURA = {2, 9, 337, 58, 77, 79, 146, 164, 212, 214, 220, 221, 242, 261, 321, 112, 141, 174, 139, 142, 169, 240, 50, 61, 215, 48, 47, 32, 224, 230, 229, 177, 124}
ANTES = {("DWARVEN_DEFENDER", "Defesa renovada"): ("Defesa sem medo", 81)}  # poder que so vale com outro ligado: (qual, o estado que ele poe)
Efeito = collections.namedtuple("Efeito", "quem op p1 p2 dur fonte quando dado res salva", defaults=("", 0))  # quando: ja, golpe, aura, gatilho, revide; dur None = para sempre, 0 = na hora; salva = o tipo do teste de resistencia
Pessoa = collections.namedtuple("Pessoa", "nivel geral mau aliado estados classe vida bits sexo", defaults=(2, 300, 0, 1))


def pessoas(nivel, estados=(), morto=False, fraco=False, nivel_c=None, sumido=False, bom=False, chamado=False):
    amigo = lambda n, e=(): Pessoa(n, 1, False, True, frozenset(e))  # noqa: E731
    mau = Pessoa(nivel_c or NIVEL_C, 4 if morto else 1, not bom, False, frozenset(), vida=FRACO if fraco else VIDA, bits=16 if sumido else 0, sexo=CHAMADA if chamado else 1)
    return {"a": amigo(nivel, estados), "b": amigo(NIVEL_C), "c": mau, "d": amigo(NIVEL_C), "e": mau}


RELACAO = {0: lambda x, y: x <= y, 1: lambda x, y: x == y, 2: lambda x, y: x < y, 3: lambda x, y: x > y, 4: lambda x, y: x >= y, 5: lambda x, y: x != y}
ATRIBUTO = {36, 38, 39, 40, 41, 42}  # todos 10 na ficha de prova


class Jogo:
    """o que o caso precisa do jogo: ler(nome, tipo), splprot e projetis"""

    def __init__(self, l):
        self.l = l
        self.prot = [x.split() for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.split()]
        self.pro, self.leu_vida, self.leu_tendencia, self.leu_chamada = {}, False, False, False
        for w in (x.split() for x in l.ler("projectl", "ids").decode("latin1").splitlines()):
            if len(w) == 2:
                try:
                    self.pro[int(w[0], 0) + 1] = w[1].lower()
                except ValueError:
                    pass

    def vale(self, linha, n, p):
        """a condicao da splprot vale para a pessoa? None = nao sei"""
        if linha >= len(self.prot):
            return None
        _, stat, valor, rel = self.prot[linha][:4]
        stat = int(stat, 0)
        if stat in (0x103, 0x104):  # uma das duas; nenhuma das duas (183_ENTRIES!=(37||1))
            lados = [self.vale(int(x), n, p) for x in (valor, rel)]
            return None if None in lados else any(lados) if stat == 0x103 else not any(lados)
        if stat == 0x109:
            return False  # so quem tem evasao
        valor, rel = n if valor in ("-1", "*") else int(valor, 0), int(rel) if rel != "*" else 1
        if stat == 0x112:
            return RELACAO[rel](int(valor in p.estados), 1) if rel == 1 else valor not in p.estados if rel == 5 else None
        if stat == 0x110:
            self.leu_tendencia = True
            tem = 0x33 if p.mau else 0x11  # 7 = todos os bits, 8 = algum, 9 = nenhum, 11 = nem todos (33_ALIGNMENTBITS=GOOD e 2, 9)
            return {7: tem & valor == valor, 8: bool(tem & valor), 9: not tem & valor, 11: tem & valor != valor}.get(rel)
        if stat == 0x111:
            return bool(p.bits & valor) if rel == 8 else None
        self.leu_vida |= stat == 0
        self.leu_chamada |= stat == 0x10F
        tem = {34: p.nivel, 0: p.vida, 59: 0, 0x10B: p.geral, 0x10D: p.classe, 0x10F: p.sexo, 0x10A: 4 if p.aliado else 255}.get(stat, 10 if stat in ATRIBUTO else None)
        return None if tem is None or rel not in RELACAO else RELACAO[rel](tem, valor)

    def forma(self, spl, nivel):
        """(alvo, projetil, [48 bytes]) do cabecalho que vale neste nivel; os efeitos globais nao contam"""
        b = self.l.ler(spl.lower(), "spl")
        if len(b) < 0x9A:
            return None
        h, n = struct.unpack_from("<IH", b, 0x64)
        fx, = struct.unpack_from("<I", b, 0x6A)
        cabs = [h + 40 * i for i in range(n)]
        z = ([q for q in cabs if struct.unpack_from("<H", b, q + 16)[0] <= nivel] or cabs[:1])[-1]
        q, i = struct.unpack_from("<HH", b, z + 0x1E)
        return b[z + 12], struct.unpack_from("<H", b, z + 0x26)[0], [b[fx + 48 * k:fx + 48 * k + 48] for k in range(i, i + q)]

    def quem_pega(self, proj, alvo):
        """as letras que o projetil alcanca, lancado do lugar de `a`"""
        nome = self.pro.get(proj)
        b = self.l.ler(nome, "pro") if proj > 1 and nome else b""
        if len(b) < 0x202 or struct.unpack_from("<H", b, 8)[0] != 3:
            return [alvo], False
        marca, = struct.unpack_from("<I", b, 0x200)
        if marca & 0x800:
            return ["c"], True  # leque: sai de `a` para `c`; quem lanca e o aliado ao lado ficam fora dele
        return (["a", "b"] if marca & 0xC0 == 0xC0 else ["c"] if marca & 0x40 else ["a", "b", "c"]), True

    def chama(self, eff):
        b = self.l.ler(eff.lower(), "eff")
        return None if len(b) < 0x38 else (struct.unpack_from("<I", b, 0x10)[0], struct.unpack_from("<ii", b, 0x1C), b[0x30:0x38].split(b"\0")[0].decode("latin1"))

    def auras_de(self, cre):
        """[(op, (p1, p2), feitico)] das auras (272) que os itens da criatura chamada espalham"""
        b = self.l.ler(cre.lower(), "cre")
        o, n = struct.unpack_from("<II", b, 0x2BC) if len(b) > 0x2C4 else (0, 0)
        itens = [self.l.ler(b[z:z + 8].split(b"\0")[0].decode("latin1").lower(), "itm") for z in range(o, o + 20 * n, 20)]
        out = [self.chama(x[20:28].split(b"\0")[0].decode("latin1")) for i in itens if len(i) > 0x72 for x in equipados(i) if struct.unpack_from("<H", x)[0] == 272]
        return [c for c in out if c and c[0] in (146, 326)]


def equipados(b):
    """[48 bytes]: os efeitos que o item da a quem o empunha"""
    fx, = struct.unpack_from("<I", b, 0x6A)
    i, n = struct.unpack_from("<HH", b, 0x6E)
    return [b[fx + 48 * k:fx + 48 * k + 48] for k in range(i, i + n)]


def esperado(j, spl, nivel, gente, lanca="a", alvo=None, quando="ja", direto=False, fundo=0):
    """([Efeito], [o que nao sei ler], usa area?)"""
    f = j.forma(spl, nivel)
    if f is None or fundo > 6:
        return [], [f"{spl} nao abre"], False
    cab, proj, fxs = f
    alvo = alvo or (lanca if cab in (5, 7) else "c")
    pega, area = ([alvo], False) if direto or proj <= 1 else j.quem_pega(proj, alvo)
    out, duvida, origem = [], [], lanca
    for quem in dict.fromkeys(pega):
        for x in fxs:
            op, para, _, p1, p2, tempo, _, dur = struct.unpack_from("<HBBiiBBi", x)
            dado, res = struct.unpack_from("<II", x, 28), x[20:28].split(b"\0")[0].decode("latin1")
            dono = lanca if para == 1 else quem
            if para == 1 and quem != pega[0]:
                continue  # o efeito em quem lanca vem uma vez so
            if op not in COM_DADO and any(dado) and not dado[1] <= gente[dono].nivel <= (dado[0] or 99):
                continue
            if op == PULA:
                out.append(Efeito(dono, op, p1, p2, 0, spl.upper(), quando, dado))
                continue
            if op == 67 or op == 177 and (p1, p2) == (0, 2) and (j.chama(res) or (0,))[0] == 127:  # os sorteados entre si contam como um
                if not any(e.op == 67 and e.fonte == spl.upper() for e in out):
                    out.append(Efeito(dono, 67, p1, p2, 0, spl.upper(), quando, dado, res.upper()))
                    for c in j.auras_de(res) if op == 67 else ():  # a imagem do sacerdote de Mask: quem luta ao lado dela acerta mais
                        e, d, ar = esperado(j, c[2], nivel, gente, dono, dono, "aura", c[0] == 326, fundo + 1)
                        out, duvida, area = out + e, duvida + d, area or ar
                continue
            if op in CURA or op in (DEVOLVE, 68) or op == 220 and p2 == 5 and x[18] - x[19] >= 100:
                out.append(Efeito(dono, op, p1, p2, 0, spl.upper(), quando, dado))
                continue
            if tempo in (3, 4) and dur and op not in (318, 324):
                duvida.append(f"{spl}: efeito {op} so vem depois de {dur} s")
                continue
            if op in (318, 324) and res.upper() != spl.upper():
                continue  # protege contra outro feitico: neste nao vale nada (medido em 29/12/2026, Golpe Sagrado copiado cegou quem lancou)
            if op in (318, 324):
                v = dono == origem if p2 < len(j.prot) and j.prot[p2][1].lower() == "0x100" else j.vale(p2, p1, gente[dono])  # SOURCE: menos quem lancou
                if v is None:
                    duvida.append(f"{spl}: condicao {j.prot[p2][0] if p2 < len(j.prot) else p2}")
                elif v:
                    break
                continue
            if op in (DA, TIRA):
                out.append(Efeito(dono, op, p1, p2, 0, spl.upper(), quando, dado, res.upper()))
                continue
            if op == 210:  # Palavra de Poder: Atordoar: na ficha fica o 45, com o prazo que a vida der
                if gente[dono].vida >= 90:  # o motor nao atordoa quem tem 90 ou mais (SPWI959, 29/12)
                    j.leu_vida = True
                    continue
                out.append(Efeito(dono, 45, p1, p2, None, spl.upper(), quando, dado, "PRAZO"))
                continue
            if op == 209:  # Palavra de Poder: Matar, a de fabrica
                if gente[dono].vida >= 60:
                    continue
                op = 13
            if op in (326, 146):
                v = True if op == 146 else j.vale(p2, p1, gente[dono])
                if v is None:
                    duvida.append(f"{spl}: condicao {j.prot[p2][0]}")
                elif v:
                    e, d, ar = esperado(j, res, nivel, gente, lanca if op == 326 else dono, dono, quando, op == 326, fundo + 1)
                    out, duvida, area = out + e, duvida + d, area or ar
                continue
            if op in SEM_LEITURA or x[18] < 100 or x[19]:
                duvida.append(f"{spl}: efeito {op}" + (f" sai {x[18] - x[19]}% das vezes" if op not in SEM_LEITURA else ""))
                continue
            prazo = 0 if op in NA_HORA or op == 17 else None if tempo == 9 else 0 if tempo in (1, 4) else dur
            out.append(Efeito(dono, op, p1, p2, prazo, spl.upper(), quando, dado, res.upper() if op in (111, 206) else "", struct.unpack_from("<I", x, 36)[0]))
            if op in TARDE:
                c = (326, (0, 0), res) if op == 232 else j.chama(res) if op != 340 else (146, (0, 0), res)
                if c is None:
                    duvida.append(f"{spl}: {res}.eff nao abre")
                    continue
                depois = {272: "aura", 232: "gatilho" if p2 else "revide"}.get(op, "golpe")
                ate = "c" if op not in (272, 232) or op == 232 and p1 in (1, 2) else dono  # 232 com p1 = 1: em quem o atingiu; 2: no inimigo mais perto (o medo do Frenesi)
                if c[0] == 326 and op != 232 and not j.vale(c[1][1], c[1][0], gente[ate]):
                    continue
                e, d, ar = esperado(j, c[2], nivel, gente, dono, ate, depois, c[0] == 326, fundo + 1)
                out, duvida, area = out + e, duvida + d, area or ar
    return out, duvida, area


def efeitos(f):
    """[(op, p1, p2, modo, fim, fonte)] da ficha no save"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    out = []
    for z in range(o, o + 264 * n, 264):
        op, modo, fim = (struct.unpack_from("<I", f, z + t)[0] for t in (8, 0x1C, 0x20))
        out.append((op, *struct.unpack_from("<ii", f, z + 0x14), modo, fim, f[z + 0x8C:z + 0x94].split(b"\0")[0].decode("latin1").upper()))
    return out


def tem_item(f, item):
    """o save troca a primeira letra do recurso por * quando a copia dele vai junto"""
    o, n = struct.unpack_from("<II", f, 0x2BC) if f else (0, 0)
    return any(f[z:z + 8].split(b"\0")[0].decode("latin1").upper()[1:] == item[1:] for z in range(o, o + 20 * n, 20))


def magias(f):
    """[a marca de cada magia decorada: 1 = pronta, 0 = gasta]"""
    o, n = struct.unpack_from("<II", f, 0x2B0)
    return [struct.unpack_from("<I", f, z + 8)[0] & 1 for z in range(o, o + 12 * n, 12)]


def natos(f):
    """{poder nato que a ficha sabe: quantos usos prontos}"""
    o, n, _, _, m, r = struct.unpack_from("<6I", f, 0x2A0)
    nome = lambda z: f[z:z + 8].split(b"\0")[0].decode("latin1").upper()  # noqa: E731
    out = {nome(z): 0 for z in range(o, o + 12 * n, 12) if struct.unpack_from("<H", f, z + 10)[0] == 2}
    for z in range(m, m + 12 * r, 12):
        if nome(z) in out:
            out[nome(z)] += f[z + 8] & 1
    return out


def sabia(lote):
    """{(letra, numero do caso, poder)} que a partida deu antes de lancar: sem isso, o que sai da ficha (172) nao tem prova"""
    log = Path(lote) / "jogo.log"
    return {(q, int(i), r.upper()) for q, i, r in re.findall(r'"uvz([a-e])(\d\d)",AddSpecialAbility\("(\w+)"\)', log.read_text(encoding="utf-8", errors="replace"))} if log.is_file() else set()


def com_magia_gasta(f, tipo):
    """a ficha com uma magia de 1o nivel decorada e ja gasta; tipo 0 = sacerdote, 1 = mago, como a ficha conta"""
    b = bytearray(f)
    info, n = struct.unpack_from("<II", b, 0x2A8)
    struct.pack_into("<II", b, 0x2B0, len(b), 1)
    for z in range(info, info + 16 * n, 16):
        nivel, _, _, t = struct.unpack_from("<4H", b, z)
        meu = (nivel, t) == (0, tipo)
        struct.pack_into("<HHHHII", b, z, nivel, int(meu), int(meu), t, 0, int(meu))
    return bytes(b + (b"SPPR101" if tipo == 0 else b"SPWI112").ljust(8, b"\0") + bytes(4))


def vida(f):
    return struct.unpack_from("<h", f, 0x24)[0]


def lugares(d, save):
    """[(recurso sem a 1a letra, nome, x, y)] de toda criatura das areas do save"""
    out, sav = [], next(z for z in Path(save).iterdir() if z.name.lower() == "baldur.sav").read_bytes()
    for nome, ar in d.r.pi.area(sav).items():
        if nome.endswith(".ARE"):
            o, n = struct.unpack_from("<IH", ar, 0x54)
            for z in range(o, o + 272 * n, 272):
                c, = struct.unpack_from("<I", ar, z + 0x88)
                out.append((ar[z + 0x80:z + 0x88].split(b"\0")[0].decode("latin1").upper()[1:], d.v.c.txt(ar[c + 0x280:c + 0x2A0]).lower(), *struct.unpack_from("<HH", ar, z + 0x20)))
    return out


def quem_mora(are):
    """os recursos de criatura que a area ja traz, com os que ela sorteia"""
    o, n = struct.unpack_from("<IH", are, 0x54)
    q, k = struct.unpack_from("<II", are, 0x60)
    return [are[z + 0x80:z + 0x88] for z in range(o, o + 272 * n, 272)] + [are[z + 0x24 + 8 * i:z + 0x2C + 8 * i] for z in range(q, q + 200 * k, 200) for i in range(10)]


def sem_moradores(sav, area):
    """o BALDUR.SAV com a area sem criatura nenhuma e sem sorteio delas. Guarda de Candlekeep (WATCH) ataca quem e hostil: em 29/12 ele tirou 10 do inimigo da prova, e o Sopro parecia passar do maximo"""
    out, q, achou = bytearray(sav[:8]), 8, False
    while q < len(sav):
        n, = struct.unpack_from("<I", sav, q)
        nome, (_, tam) = sav[q + 4:q + 4 + n], struct.unpack_from("<II", sav, q + 4 + n)
        cab, dado = sav[q + 4 + n:q + 12 + n], sav[q + 12 + n:q + 12 + n + tam]
        if nome.rstrip(b"\0").decode("latin1").upper() == area.upper():
            achou, b = True, bytearray(zlib.decompress(dado))
            struct.pack_into("<H", b, 0x58, 0)
            struct.pack_into("<I", b, 0x64, 0)
            dado = zlib.compress(bytes(b))
            cab = struct.pack("<II", len(b), len(dado))
        out += sav[q:q + 4 + n] + cab + dado
        q += 12 + n + tam
    if not achou:
        raise ValueError(f"o save nao tem a {area}")
    return bytes(out)


def por_base(d, base):
    """a partida de onde a prova sai: a equipe com vida de sobra e o mapa so com a gente da prova"""
    d.r.shutil.rmtree(base, ignore_errors=True)
    d.r.shutil.copytree(d.p.BASE, base)
    gam = d.v.gam_de(base)
    gam.write_bytes(d.mm.forte(gam.read_bytes()))
    sav = next(z for z in base.iterdir() if z.name.lower() == "baldur.sav")
    sav.write_bytes(sem_moradores(sav.read_bytes(), "BG2600.ARE"))


def trilha(pontos):
    """os lugares por onde a pessoa passou de um save ao outro, de 1/8 em 1/8"""
    pontos = [q for q in pontos if q]
    return pontos[:1] + [tuple(a + (b - a) * k // 8 for a, b in zip(p, q)) for p, q in zip(pontos, pontos[1:]) for k in range(1, 9)]


def no_fim(c):
    """os lugares se leem no ultimo save? Teleporte e chamado pelo gatilho; e o chamado no CHAO, que chega depois do primeiro save (31/12: cao, lobo e lobo invernal do jogo original saiam como "ninguem atendeu")"""
    return any(e.op == PULA or e.op == 67 and (e.quando != "ja" or bool(c.get("chao"))) for e in c["quer"])


def anotar(caso, i, onde, moradores, outros=()):
    """poe no caso quem atendeu ao chamado e se quem se teleporta chegou, pelos lugares do primeiro save. outros = os lugares de cada save: quem chama ferido
    pode sair correndo, e os lobos ficam onde ele os chamou (Chamado fiel 30, 29/12)"""
    ponto = {n: (x, y) for _, n, x, y in onde if n.startswith("uvz")}
    perto = lambda p, q, r: p and q and max(abs(p[0] - q[0]), abs(p[1] - q[1])) <= r  # noqa: E731
    eu = ponto.get(f"uvza{i:02}")
    caso["pulou"] = perto(eu, ponto.get(f"uvz{caso.get('alvo')}{i:02}"), 60) if eu else None
    passos = trilha([{n: (x, y) for _, n, x, y in o}.get(f"uvza{i:02}") for o in outros]) or [eu]
    caso["chegou"] = [r for r, n, x, y in onde if not n.startswith("uvz") and r not in moradores and any(perto(e, (x, y), 250) for e in passos)] if eu else None


def julgar(caso, saves):
    """saves = [(passo do jogo, {letra: ficha ou None})]. Devolve ([erros], [sem prova], quantos conferidos)"""
    quer, familia = caso["quer"], caso["spl"][:6].upper()
    erros, falta, certos = [], [], 0
    if len(saves) < 4:
        return [], [f"{len(saves)} saves de 4"], 0
    if saves[0][1].get("a") is None:
        return [], ["quem lanca nao esta no save"], 0
    tem = [{q: efeitos(f) for q, f in g.items() if f} for _, g in saves]
    # nenhum golpe chegou ao inimigo (29/12: o ladrao passou os quatro saves invisivel, sem atacar): o que so vem com o golpe fica sem prova
    sem_golpe = all(f is not None for f in (saves[0][1].get("c"), saves[-1][1].get("c"))) and min(vida(g["c"]) for _, g in saves if g.get("c")) >= vida(saves[0][1]["c"])
    # o golpe pelas costas que se gasta e ainda esta em quem lanca: o primeiro errou, a invisibilidade acabou e os outros foram golpes comuns (Matar, 29/12)
    errou_costas = bool(caso.get("gasta_costas") and any(x[0] == 340 and x[5].startswith(familia) for x in tem[-1].get("a", ())))
    # quem levou um feitico que protege de outro (206) lancado logo depois nao leva o outro: Raio de Dor, 29/12
    barra = {}
    for lugar, e in enumerate(quer):
        if e.op == 206 and e.quando == "ja" and e.res not in ("", e.fonte) and any(x[5] == e.fonte for x in tem[0].get(e.quem, ())):
            barra.setdefault((e.quem, e.res), lugar)
    dano, cura, morre = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: [0, 0]), set()
    for e in quer:
        if e.op == 13:
            morre.add((e.quem, e.quando))
    for lugar, e in enumerate(quer):
        olha = tem[:1] if e.quando == "ja" else tem[1:]
        if e.quando == "ja" and barra.get((e.quem, e.fonte), lugar) < lugar:
            if any(x[5] == e.fonte for x in tem[0].get(e.quem, ())):
                erros.append(f"{e.quem} tem {e.fonte}, de que devia estar protegido")
            continue
        if e.op in (12, 17) and e.dur == 0:
            n, lados = e.dado
            if e.op == 17 and e.p2:
                falta.append(f"{e.quem}: cura do tipo {e.p2} nao medida")
                continue
            q = (dano if e.op == 12 else cura)[e.quem, e.quando]
            q[0] += e.p1 + n
            q[1] += e.p1 + n * lados
            continue
        if e.op == 13:
            f = (saves[0] if e.quando == "ja" else saves[-1])[1].get(e.quem)
            if f is None or vida(f) <= 0 or struct.unpack_from("<I", f, 0x20)[0] & 0x800:
                certos += 1
            elif e.quando == "golpe" and (errou_costas or sem_golpe):
                falta.append(f"{e.quem} devia morrer: o golpe nao aconteceu")
            else:
                erros.append(f"{e.quem} devia morrer e tem {vida(f)} de vida")
            continue
        if e.op == 67:
            certos += bool(caso.get("chegou"))
            if not caso.get("chegou"):
                (falta if caso.get("chegou") is None else erros).append("ninguem atendeu ao chamado" if caso.get("chegou") == [] else "criatura chamada: lugar nao lido")
            continue
        if e.op == PULA:
            perto = caso.get("pulou")
            certos += perto is True
            if not perto:
                (falta if perto is None else erros).append("nao foi para o lugar escolhido" if perto is False else "teleporte: lugar nao lido")
            continue
        if e.op == 68:  # criatura chamada que volta para casa: some do mapa
            f = saves[-1][1].get(e.quem)
            certos += f is None
            if f is not None:
                erros.append(f"{e.quem} e criatura chamada, devia ir embora e continua no mapa")
            continue
        if e.op == 220:
            com = lambda q: any(x[5] == ILUSAO for x in tem[0].get(q, ()))  # noqa: E731
            certos += com("b") and not com(e.quem)
            if not com("b") or saves[0][1].get(e.quem) is None:
                falta.append(f"{e.quem}: ilusao nao foi posta no controle")
            elif com(e.quem):
                erros.append(f"{e.quem} continua com a ilusao {ILUSAO}, que {e.fonte} devia tirar")
            continue
        if e.op == DEVOLVE:
            tem_magia = {q: magias(g) for q, g in saves[0][1].items() if g and q in "ab"}
            if e.quem != "a" or tem_magia.get("b") != [0] or not tem_magia.get("a"):
                falta.append(f"{e.quem}: magia gasta que volta nao medida")
            elif tem_magia["a"] == [1]:
                certos += 1
            else:
                erros.append("a magia gasta nao voltou")
            continue
        if e.op in (DA, TIRA):
            f = (saves[0] if e.quando == "ja" else saves[-1])[1].get(e.quem)
            if e.op == TIRA and any(x.op == DA and (x.quem, x.res) == (e.quem, e.res) for x in quer[lugar + 1:]):
                continue  # tira os velhos e da de novo em seguida (UVDESDAR): quem prova e o 171
            if f is None or e.op == TIRA and (e.quem, e.res) not in caso.get("sabia", ()):
                falta.append(f"{e.quem}: poder {e.res} que sai da ficha: nao foi posto antes" if f else f"{e.quem} nao esta no save")
            elif e.op == TIRA and e.res in natos(f):
                erros.append(f"{e.quem} continua com {e.res}, que {e.fonte} devia tirar")
            elif e.op == DA and not natos(f).get(e.res):
                erros.append(f"{e.quem} nao recebeu {e.res}" if e.res not in natos(f) else f"{e.quem} recebeu {e.res} sem uso pronto")
            else:
                certos += 1
            continue
        if e.op in CURA:
            mal = CURA[e.op][0]
            doente = lambda q: any(x[0] == mal and not x[5].startswith(familia) for x in tem[0].get(q, ()))  # noqa: E731
            if e.quando != "ja" or mal not in caso.get("mal", ()) or e.quem == "a" or not any(doente(q) for q in "bcde" if (q, e.op) not in {(y.quem, y.op) for y in quer}):
                falta.append(f"{e.quem}: cura {e.op} sem o mal posto antes, ou sem controle")
            elif doente(e.quem):
                erros.append(f"{e.quem} continua com o efeito {mal}, que {e.fonte} devia tirar")
            else:
                certos += 1
            continue
        if e.op == 111:
            tinha = any(tem_item(g.get(e.quem), e.res) for _, g in (saves[:1] if e.quando == "ja" else saves[1:]))
            certos += tinha
            if not tinha:
                erros.append(f"{e.quem} sem a arma {e.res}")
            continue
        if e.dur == 0:
            falta.append(f"{e.quem}: efeito {e.op} e na hora, nao fica na ficha")
            continue
        if (e.quem, e.quando) in morre:
            continue
        achados = [x for g in olha for x in g.get(e.quem, ()) if x[0] == e.op and x[5] == e.fonte]
        if not achados and e.quando == "golpe" and errou_costas:
            falta.append(f"{e.quem}: efeito {e.op} de {e.fonte}: o golpe pelas costas nao aconteceu")
            continue
        if not achados and e.quando == "golpe" and sem_golpe:
            falta.append(f"{e.quem}: efeito {e.op} de {e.fonte}: nenhum golpe acertou")
            continue
        da_fonte = any(x[5] == e.fonte for g in olha for x in g.get(e.quem, ()))
        if not achados and e.quando == "golpe" and da_fonte and e.salva:
            falta.append(f"{e.quem}: efeito {e.op} de {e.fonte}: resistiu ao golpe")
            continue
        if not achados and e.quando == "golpe" and not da_fonte and any(x[0] == 340 and x[5].startswith(familia) for x in tem[-1].get("a", ())):  # a marca que nao se gasta (Golpe de mestre): o golpe que feriu foi comum
            falta.append(f"{e.quem}: efeito {e.op} de {e.fonte}: o golpe pelas costas nao aconteceu")
            continue
        if not achados:
            curto = e.dur is not None and (e.dur <= 5 if e.quando != "ja" else e.dur <= 1 and da_fonte)
            (falta if curto else erros).append(f"{e.quem} sem o efeito {e.op} ({e.p1}, {e.p2}) de {e.fonte} [{e.quando}]")
            continue
        if e.quando == "aura" and (n := max(sum(x[0] == e.op and x[5] == e.fonte for x in g.get(e.quem, ())) for g in olha)) > sum((y.quem, y.op, y.fonte, y.quando) == (e.quem, e.op, e.fonte, "aura") for y in quer):
            erros.append(f"{e.quem}: efeito {e.op} de {e.fonte} esta {n} vezes: a aura se soma a cada rodada")
            continue
        if e.res == "PRAZO":
            certos += 1
            continue
        if e.op in SORTEIA:
            achados = [(x[0], x[1], e.p2, *x[3:]) for x in achados]
        if not any(x[1:3] == (e.p1, e.p2) for x in achados):
            erros.append(f"{e.quem}: efeito {e.op} de {e.fonte} com {sorted({x[1:3] for x in achados})}, esperava ({e.p1}, {e.p2})")
            continue
        certos += 1
        if e.quando != "ja":
            continue
        x = next(x for x in achados if x[1:3] == (e.p1, e.p2))
        if e.dur is None:
            if x[3] != 9:
                erros.append(f"{e.quem}: efeito {e.op} de {e.fonte} devia ser para sempre e tem modo {x[3]}")
            continue
        resta = (x[4] - saves[0][0]) / TIQUE
        if not e.dur - 12 <= resta <= e.dur + 1:
            erros.append(f"{e.quem}: efeito {e.op} de {e.fonte} acaba em {resta:.0f} s, esperava ate {e.dur}")
        if e.dur <= 8 and not any(y.quem == e.quem and y.op == e.op and y.quando != "ja" for y in quer) and any(y[0] == e.op and y[5] == e.fonte for y in tem[-1].get(e.quem, ())):
            erros.append(f"{e.quem}: efeito {e.op} de {e.fonte} devia ter saido e ainda esta la")
    for (quem, quando), (de, ate) in {**dano}.items():
        f0, f1 = (None, saves[0][1].get(quem)) if quando == "ja" else (saves[0][1].get(quem), saves[-1][1].get(quem))
        if f1 is None or (quem, quando) in morre:
            continue
        perdeu = (vida(f0) if f0 else caso["vida"][quem]) - vida(f1)
        if quando == "ja" and not de <= perdeu <= ate:
            erros.append(f"{quem} perdeu {perdeu}, esperava de {de} a {ate}")
        elif quando == "golpe" and sem_golpe:
            falta.append(f"{quem}: dano do golpe: nenhum golpe acertou")
        elif quando != "ja" and perdeu < de:
            erros.append(f"{quem} perdeu {perdeu} no golpe, esperava ao menos {de}")
        else:
            certos += 1
    for (quem, quando), (de, ate) in {**cura}.items():
        f1 = saves[0][1].get(quem)
        if quando != "ja" or f1 is None:
            continue
        ganhou = vida(f1) - caso["vida"][quem]
        if de <= ganhou <= ate:
            certos += 1
        else:
            erros.append(f"{quem} recuperou {ganhou}, esperava de {de} a {ate}")
    # em quem nao devia
    pode = {(e.quem, e.op) for e in quer} | {(q, int(m[1])) for x in caso.get("duvida", ()) if (m := re.search(r"efeito (\d+) s[ao]", x)) for q in "abcde"}
    for k, g in enumerate(tem):
        for q, xs in g.items():
            for op in sorted({x[0] for x in xs if x[5].startswith(familia)} - SEM_LEITURA - {318, 324} - {op for qq, op in pode if qq == q}):
                erros.append(f"{q} tem o efeito {op} de {familia}, que nao era para essa pessoa (save {k + 1})")
    # o proximo golpe se gasta
    for e in quer:
        if e.op in (248, 249) and e.dur is not None and caso.get("gasta") and any(y[0] == e.op and y[5] == e.fonte for y in tem[-1].get(e.quem, ())):
            # sem golpe nenhum, a marca fica mesmo: SEM PROVA, ainda que o poder nao tenha efeito a ler no inimigo (Quebra-feitico 30, leva 10c). Efeito do poder no inimigo = o golpe entrou
            errou = sem_golpe and not any(x[5].startswith(familia) for g in tem for x in g.get("c", ()))
            (falta if errou else erros).append(f"o golpe marcado {e.fonte} nao se gastou" + (": nenhum golpe acertou" if errou else ""))
    return list(dict.fromkeys(erros)), list(dict.fromkeys(falta)), certos


def caiu(lote):
    """o jogo morreu nesta partida (rodada antiga tambem: esta no jogo.log). Queda e defeito, nunca falta de prova (29/12: o golpe do monge derrubava o jogo e saia como SEM PROVA)"""
    log = Path(lote) / "jogo.log"
    return log.is_file() and "(o jogo morreu)" in log.read_text(encoding="utf-8", errors="replace")


def saida(conta, fora=()):
    return 1 if conta["ERRO"] or conta["QUEDA"] else 2 if conta["SEM PROVA"] or fora else 0


def veredito(erros, falta, certos):
    """a marca em quem lanca nao prova o golpe: sem o golpe, o poder fica sem prova"""
    return "ERRO" if erros else "ok" if certos and not any(x.endswith(SEM_GOLPE) for x in falta) else "SEM PROVA"


def gasta(j, spl, nivel):
    """o golpe marcado se tira sozinho? (321 com alvo 9 dentro do que ele chama)"""
    for x in j.forma(spl, nivel)[2]:
        if struct.unpack_from("<H", x)[0] in (248, 249):
            c = j.chama(x[20:28].split(b"\0")[0].decode("latin1"))
            f = c and j.forma(c[2], nivel)
            return bool(f) and any(struct.unpack_from("<HB", y) == (321, 9) for y in f[2])
    return False


def gasta_costas(j, spl, nivel):
    """o mesmo no golpe pelas costas: o 340 cita o feitico direto, sem EFF. Fica fora de `gasta` para nao mudar a numeracao dos lotes ja gravados"""
    fs = [j.forma(x[20:28].split(b"\0")[0].decode("latin1"), nivel) for x in j.forma(spl, nivel)[2] if struct.unpack_from("<H", x)[0] == 340]
    return any(f and any(struct.unpack_from("<HB", y) == (321, 9) for y in f[2]) for f in fs)


def caso_de(j, s, nivel, estados=(), morto=False, hostil=False):
    """o caso de um feitico: em quem se lanca e o que se espera, pelos bytes"""
    alvo = "a" if j.forma(s, nivel)[0] in (5, 7) else "c" if j.l.ler(s, "spl")[0x19] & 4 or hostil else "b"  # 0x400 = hostil
    j.leu_vida = j.leu_tendencia = j.leu_chamada = bom = chamado = False
    quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto), alvo=alvo)
    if alvo == "b" and any(e.op in HOSTIS and e.quando == "ja" for e in quer):
        alvo = "c"
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto), alvo=alvo)
    vidas, nivel_c, ops = dict.fromkeys("abcde", VIDA), NIVEL_C, {e.op for e in quer}
    if PULA in ops:
        alvo = "d"
    if alvo == "a" and not quer:  # Ver o invisivel: so mexe em quem esta sumido
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto, sumido=True), alvo=alvo)
    if alvo == "c" and not quer and j.leu_tendencia:  # Destruir o Bem: so fere quem e bom
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto, bom=True), alvo=alvo)
        bom = bool(quer)
    if not quer and j.leu_chamada:  # Mandar embora: so pega criatura chamada
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto, chamado=True), alvo=alvo)
        chamado = bool(quer)
    if alvo == "c" and not any(e.quem == "c" for e in quer) and not j.leu_vida:
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto, nivel_c=1), alvo=alvo)
        nivel_c = 1
    area = area or bool(ops & {67, PULA})  # lugar largo, um longe do outro
    if j.leu_vida and alvo != "a" and not any(e.quem == alvo for e in quer):  # so pega quem tem pouca vida
        alvo = "c"
        quer, duvida, area = esperado(j, s, nivel, pessoas(nivel, estados, morto, True), alvo=alvo)
        vidas["c"] = FRACO
    return {"spl": s, "chao": j.forma(s, nivel)[0] == 4, "nivel": nivel, "bom": bom, "chamado": chamado, "ilusao": any(e.op == 220 for e in quer), "gasta_costas": gasta_costas(j, s, nivel), "alvo": alvo, "quer": quer, "duvida": sorted(set(duvida)), "area": area,
            "quando": {e.quando for e in quer} | {"golpe" for e in quer if e.op in GOLPES}, "costas": any(e.op == 340 for e in quer), "escondido": any("UVVISIVEL" in x for x in duvida), "proj": j.forma(s, nivel)[1], "morto": morto, "nivel_c": nivel_c, "mal": {CURA[e.op][0] for e in quer if e.op in CURA and e.quem != "a"}, "devolve": next((e.p2 for e in quer if e.op == DEVOLVE), None), "longe": any(e.op == 249 for e in quer), "gasta": gasta(j, s, nivel), "vida": vidas}


def so_regra(es):
    """sem o desenho (brilho ao conjurar, luz e figura): os componentes de aparencia o trocam depois, e o poder e o mesmo (leva 10c, 29/12: 26 poderes ficaram sem prova por isto)"""
    return [e for e in es if struct.unpack_from("<H", e)[0] not in DESENHO]


def casos(cl, pl, l, j, kits=None):
    """([caso], [o que a copia nao tem])"""
    m, out, fora, conta = cl.montar(l), [], [], collections.Counter()
    ordem = {k: [p.nome for p in pl.PODERES if p.kit == k] for k in {p.kit for p in pl.PODERES}}
    cores = {}
    for ns in m.menus.values():
        for n in ns if ns and ns[0].startswith("uvds") else ():  # as cores do dragao; o escultor e o totem tambem poem estados
            f = j.forma(n, 1)
            for x in f[2] if f else ():
                if struct.unpack_from("<H", x)[0] == 328 and struct.unpack_from("<i", x, 8)[0] in cl.ESTADOS:
                    cores.setdefault(struct.unpack_from("<i", x, 8)[0], n)
    postos = {x[1].encode() for x in getattr(m, "cantos", ())}

    def limpos(b):
        """como o conferir da EET: sem o efeito que o componente poe nas magias do jogo depois de copia-las"""
        return [e for e in so_regra(cl.so_efeitos(b)) if e[20:28].split(b"\0")[0].lower() not in postos]
    for p in pl.PODERES:
        conta[p.kit] += 1
        base = f"uv{cl.CODIGO[p.kit].lower()}{conta[p.kit]:02d}"
        if kits and p.kit not in kits or p.jeito in ("texto", "usos"):
            continue
        meus = [n for n in m.spl if n.startswith(base)]
        if any(len(l.ler(n, "spl")) < 0x72 or limpos(l.ler(n, "spl")) != limpos(m.spl[n][0]) for n in meus):
            fora.append(f"{p.kit} {p.nome}")
            continue
        opcoes = {n for k, ns in m.menus.items() if k.startswith(base) for n in ns}
        pre, celas = [()], {}
        if p.jeito == "menu":
            spls = sorted(opcoes)
        elif p.jeito == "dado":
            spls = [base]
        elif p.jeito == "estado":
            spls = [n for n in meus if n in m.nomes]
        else:
            celas = {c[3:].lower(): n for li in m.linhas.get(p.kit, ()) for n, c in sorted(li.items(), reverse=True) if c[3:].lower().startswith(base)}
            interessa = lambda n: any(struct.unpack_from("<H", x)[0] in TARDE or struct.unpack_from("<Hxxii", x)[::2] in {(326, i) for i, w in enumerate(j.prot) if w[0].endswith("SPLSTATE=n")} for x in cl.so_efeitos(l.ler(n, "spl")))  # noqa: E731
            ultimo = max(celas, key=lambda n: celas[n]) if celas else None
            spls = [ultimo] if ultimo and interessa(ultimo) else []
            if spls and p.kit == "DRAGON_DISCIPLE":
                pre = [(c, e) for e, c in sorted(cores.items())]
        if (p.kit, p.nome) in ANTES:
            outro, estado = ANTES[p.kit, p.nome]
            pre = [(f"{base[:4]}{ordem[p.kit].index(outro) + 1:02d}", estado)]
        for s in spls:
            primeiro = celas[s] if p.jeito == "sempre" else min(p.niveis)
            for nivel in dict.fromkeys((primeiro, 30)):
                for cor in pre:
                    if nivel == 30 and primeiro != 30 and not cor and j.forma(s, 30) == j.forma(s, primeiro) and p.jeito != "dado":
                        continue
                    out.append({"kit": p.kit, "nome": p.nome, "titulo": m.nomes.get(s, p.nome), "pre": cor[:1], **caso_de(j, s, nivel, cor[1:], p.kit == "UNDEAD_HUNTER" or p.nome == "Comandar morto-vivo", p.hostil)})
    return out, fora


def sem_repetir(cs, pedidos=False):
    """([caso], quantos sairam): o mesmo poder em outro kit (o Foco mental dos oito magos) e o mesmo feitico com outro nome; os bytes de cada um o conferir da EET cobra"""
    if pedidos:
        return cs, 0  # --feiticos: quem escreve o mesmo oito vezes quer oito tentativas (29/12: a Quebra-feitico oito vezes virou uma, calada)
    vistos, out = set(), []
    for c in cs:
        nomes = {}
        troca = lambda n: nomes.setdefault(n, len(nomes))  # noqa: E731
        # o 171, o 172, o que o 206 barra e o teste de resistencia contam como quando nao se liam: a numeracao dos lotes nao anda e os saves antigos continuam legiveis
        quer = [e for e in c["quer"] if e.op not in (DA, TIRA)]
        duvida = sorted({x.split(": ", 1)[-1] for x in c["duvida"] if "arma" not in x} | {f"efeito {e.op}" for e in c["quer"] if e.op in (DA, TIRA)})
        chave = (c["nivel"], c["alvo"], c["area"], c["gasta"], c["pre"], c["proj"], c.get("chao"), tuple(e._replace(fonte=troca(e.fonte), res=e.res if e.op == 67 else bool(e.res) and e.op != 206, salva=0) for e in quer), tuple(duvida))
        if not quer or chave not in vistos:
            out.append(c)
        vistos.add(chave)
    return out, len(cs) - len(out)


def lotes(cs):
    comuns, areas = [c for c in cs if not c["area"]], [c for c in cs if c["area"]]
    return [comuns[i:i + POR_LOTE] for i in range(0, len(comuns), POR_LOTE)] + [areas[i:i + POR_LOTE_AREA] for i in range(0, len(areas), POR_LOTE_AREA)]


def vaga(i):
    """o lugar do caso i na rua"""
    return 900 + 170 * (VAGAS[i] % 7), 520 + 110 * (VAGAS[i] // 7)


def elenco(lote):
    """[(nome, letra, caso, (x, y))]"""
    out = []
    for i, c in enumerate(lote):
        x, y = LUGARES_AREA[i] if c["area"] else vaga(i)
        for q, (dx, dy) in {"a": (0, 0), "b": (55, 0), "c": (0, 45), **({"d": (640, 30), "e": (640, 90)} if c["area"] else {})}.items():
            out.append((f"uvz{q}{i:02}", q, c, (x + dx, y + dy)))
    return out


def no_alvo(c, quem, alvo, onde):
    """a acao que lanca o poder como o jogador: cabeca de alvo 4 se clica no CHAO (a EET, 31/12: 14 companheiros davam certo lancados numa criatura, e no chao nao vinha ninguem)"""
    mira = f'PointRES("{c["spl"]}",[{onde[0]}.{onde[1]}])' if c.get("chao") else f'RES("{c["spl"]}","{alvo}")'
    return f'ActionOverride("{quem}",ReallyForceSpell{mira})'


def fases(E, lote):
    gente = elenco(lote)
    junto = lambda xs, n, ms: [(ms, " ".join(xs[i:i + n])) for i in range(0, len(xs), n)]  # noqa: E731
    alvo = lambda i, c: f"uvz{c['alvo']}{i:02}"  # noqa: E731
    lugar = {n: onde for n, _, _, onde in gente}
    def salva(k): return [(700, E("SaveGame(1)")), (900, f"uvLog('salvo{k}.')"), (1500, f"uvLog('copia{k}')")]  # noqa: E704
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)'))]
    out += junto([E(f'ActionOverride(Player1,CreateCreature("{n}",[{x}.{y}],0))') for n, _, _, (x, y) in gente], 12, 200) + [(2000, "uvLog('criados')")]
    out += junto([E(f'ActionOverride("uvza{i:02}",ReallyForceSpellRES("{c["pre"][0]}","uvza{i:02}"))') for i, c in enumerate(lote) if c["pre"]], 12, 200) + [(1200, "uvLog('prontos')")]
    ilude = [E(f'ActionOverride("uvz{q}{i:02}",ReallyForceSpellRES("{ILUSAO}","uvz{q}{i:02}"))') for i, c in enumerate(lote) if c.get("ilusao") for q in "bc"]
    out += junto(ilude, 12, 200) + [(1500, "uvLog('iludidos')")] if ilude else []
    tirar = [E(f'ActionOverride("uvz{e.quem}{i:02}",AddSpecialAbility("{e.res}"))') for i, c in enumerate(lote) for e in dict.fromkeys(e for e in c["quer"] if e.op == TIRA)]
    out += junto(tirar, 12, 200) + [(1200, "uvLog('sabem')")] if tirar else []
    esconde = [E(f'ActionOverride("uvza{i:02}",ReallyForceSpellRES("SPWI206","uvza{i:02}"))') for i, c in enumerate(lote) if c.get("escondido")]  # poder que so vale para quem nao esta a vista
    out += junto(esconde, 12, 200) + [(1200, "uvLog('escondidos')")] if esconde else []
    out += junto([E(no_alvo(c, f"uvza{i:02}", alvo(i, c), lugar[alvo(i, c)])) for i, c in enumerate(lote)], 14, 100) + [(1500, "uvLog('lancados')")] + salva(1)
    some = [E(f'ActionOverride("uvza{i:02}",ReallyForceSpellRES("SPWI206","uvza{i:02}"))') for i, c in enumerate(lote) if c["costas"]]  # punhalada: invisivel, e o inimigo nasce de costas para `a`
    out += junto(some, 12, 200) + [(1200, "uvLog('sumiram')")] if some else []
    depois = [E(f'ActionOverride("uvza{i:02}",AttackReevaluate("uvzc{i:02}",30))') for i, c in enumerate(lote) if "golpe" in c["quando"]]
    depois += [E(f'ActionOverride("uvzc{i:02}",AttackReevaluate("uvza{i:02}",30))') for i, c in enumerate(lote) if "revide" in c["quando"]]
    depois += [E(f'ApplyDamagePercent("uvza{i:02}",90,0)') for i, c in enumerate(lote) if "gatilho" in c["quando"]]
    out += junto(depois, 14, 100) + [(3000, "uvLog('agora')")]
    return out + salva(2) + [(3000, "uvLog('mais')")] + salva(3) + [(4000, "uvLog('mais')")] + salva(4) + [(400, "uvLog('fim')")]


INTEIRA, SOBRA = 40, 3
ESPERAS = 7  # de 10 s: cada passo do log tem 40 s para chegar, e o maior prazo destes poderes e de 60 s


def de_vida(cs):
    """[(caso, quem recebe, pontos a mais, prazo)]: um por feitico, na forma do nivel 1, de prazo menor"""
    out = {}
    for c in cs:
        for e in c["quer"]:
            if e.op == 18 and e.dur and e.quando == "ja" and (c["spl"] not in out or c["nivel"] < out[c["spl"]][0]["nivel"]):
                quem = "b" if any(x.op == 18 and x.quem == "b" for x in c["quer"]) else e.quem
                out[c["spl"]] = c, quem, INTEIRA * (e.p1 - 100) // 100 if e.p2 == 2 else e.p1, e.dur
    return list(out.values())


def fases_vida(E, lista):
    salva = lambda k: [(700, E("SaveGame(1)")), (900, f"uvLog('salvo{k}.')"), (1500, f"uvLog('copia{k}')")]  # noqa: E731
    n = lambda q, i: f"uvz{q}{i:02}"  # noqa: E731
    cria = [E(f'ActionOverride(Player1,CreateCreature("{n(q, i)}",[{LUGARES_AREA[i][0] + dx}.{LUGARES_AREA[i][1]}],0))') for i in range(len(lista)) for q, dx in (("a", 0), ("b", 55))]
    lanca = [E(no_alvo(c, n("a", i), n(c["alvo"], i), (LUGARES_AREA[i][0] + (55 if c["alvo"] == "b" else 0), LUGARES_AREA[i][1]))) for i, (c, *_) in enumerate(lista)]
    fere = [E(f'ApplyDamage("{n(q, i)}",{INTEIRA + mais - SOBRA},0)') for i, (_, q, mais, _) in enumerate(lista)]
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (800, " ".join(cria)), (2000, "uvLog('criados')"), (300, " ".join(lanca)),
            (1200, "uvLog('lancados')"), *salva(1), (300, " ".join(fere)), (700, "uvLog('feridos')"), *salva(2), *((10000, f"uvLog('espera{k}.')") for k in range(ESPERAS)), *salva(3), *salva(4), (400, "uvLog('fim')")]


def julgar_vida(q, mais, saves):
    """(ok?, o que diz); saves = [{letra: ficha}] em ordem"""
    if len(saves) < 4 or any(g.get(q) is None for g in saves[:2]):
        return None, f"{len(saves)} saves, ou a pessoa sumiu antes da hora"
    cheia = lambda f: struct.unpack_from("<h", f, 0x26)[0]  # noqa: E731
    antes, ferida, fim = saves[0][q], saves[1][q], saves[3].get(q)
    diz = f"ligado {vida(antes)} de {cheia(antes)}; ferida {vida(ferida)}; no fim " + (f"{vida(fim)} de {cheia(fim)}" if fim else "fora do save")
    if not any(x[0] == 18 for x in efeitos(antes)):
        return None, "o efeito nao pegou: " + diz
    if vida(ferida) >= mais + SOBRA:
        return None, "nao foi ferida o bastante: " + diz
    morta = fim is None or vida(fim) <= 0 or struct.unpack_from("<I", fim, 0x20)[0] & 0x800
    return not morta and not any(x[0] == 18 for x in efeitos(fim)) and cheia(fim) == INTEIRA, ("MORREU: " if morta else "") + diz


def atacados(saves):
    """[quem perdeu vida sem ter sido ferido pela prova]: alguem do mapa bateu no grupo, e morte nesta partida nao prova nada. saves = [{nome: ficha}] em ordem; o segundo e logo depois de ferir"""
    if len(saves) < 4:
        return []
    return sorted(n for n, f in saves[1].items() if n.startswith("uvz") and vida(f) >= INTEIRA and (n not in saves[3] or vida(saves[3][n]) < INTEIRA))


PASSOS = "log:UVREF.criados foto:antes " + " ".join(f"log:UVREF.salvo{k}[.] saves:s{k},0" for k in (1, 2, 3, 4)) + " foto:depois log:UVREF.fim"

PASSOS_VIDA = PASSOS.replace(" log:UVREF.salvo3[.]", "".join(f" log:UVREF.espera{k}[.]" for k in range(ESPERAS)) + " log:UVREF.salvo3[.]")


def ficha(pt, molde, nome, q, c):
    n = c["nivel"] if q == "a" else c.get("nivel_c", NIVEL_C) if q in "ce" else NIVEL_C
    f = {0x234: n, 0x235: 0, 0x236: 0, 0x271: 4 if c["morto"] and q in "ce" else 1, 0x272: 1, 0x273: 4 if c["costas"] and q == "a" else (1, 3)[c["devolve"]] if c.get("devolve") is not None and q in "ab" else 2, 0x275: CHAMADA if c.get("chamado") and q in "ce" else 1, 0x27B: 0x33 if q in "ce" and not c.get("bom") else 0x11, 0x52: 0, 0x53: 1, **dict.fromkeys(range(0x54, 0x59), 30), **dict.fromkeys(range(0x59, 0x64), 0),
         **dict.fromkeys((0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E), 10), 0x239: 0, 0x46: 10, 0x47: 0, 0x48: 10, 0x49: 0}
    itens = ((pt.ARMA1, "BOW01"), (13, "AROW01")) if c["longe"] and q == "a" else ((pt.ARMA1, "DAGG01"),) if c["costas"] and q == "a" else ()
    males = [m for m in CURA.values() if m[0] in c.get("mal", ()) and q != "a"]
    males += [PRESO] * any(m[0] == 24 for m in males)
    b = pt.bicho(molde, nome, males, ficha=f, itens=itens, vida=(c["vida"][q], CHEIA), lado=255 if q in "ce" else 4)
    return com_magia_gasta(b, 1 - c["devolve"]) if c.get("devolve") is not None and q in "ab" else b


def main_vida(a, d, lista):
    lista, pior = lista[:len(LUGARES_AREA)], 0
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova"):
            sys.exit("so em copia _prova-*")
        molde, over, base = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), a.copia / "override", a.destino / "base-vida"
        d.r.shutil.rmtree(a.destino / "vida", ignore_errors=True)
        por_base(d, base)
        arq = {}
        for i, (c, *_) in enumerate(lista):
            for q in "ab":
                f = bytearray(ficha(d.pt, molde, f"uvz{q}{i:02}", q, {**c, "nivel": 1, "longe": False, "costas": False}))
                struct.pack_into("<HH", f, 0x24, INTEIRA, INTEIRA)
                arq[f"uvz{q}{i:02}.cre"] = bytes(f)
        for y in d.p.rodar(a.copia, a.destino, {"vida": fases_vida(d.E, lista)}, {"vida": PASSOS_VIDA}, postos={over / n: b for n, b in arq.items()}, base=base, juntos=1)["vida"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    saves = [{d.v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in vivos} for _, _, vivos in d.r.lidos(a.destino / "vida")]
    for i, (c, q, mais, dur) in enumerate(lista):
        batidos = atacados(saves)
        ok, diz = julgar_vida(q, mais, [{q: g.get(f"uvz{q}{i:02}")} for g in saves])
        if ok is False and batidos:
            ok, diz = None, f"alguem do mapa atacou ({', '.join(batidos)}): {diz}"
        print({True: "ok       ", False: "ERRO     ", None: "SEM PROVA"}[ok], c["kit"], c["nome"], f"({c['spl']}, +{mais} por {dur} s):", diz)
        pior = max(pior, {True: 0, None: 1, False: 2}[ok])
    return (0, 2, 1)[pior]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--kits")
    ap.add_argument("--lotes")
    ap.add_argument("--feiticos", help="em vez dos poderes, estes feiticos do jogo: spwi524,spwi806[:nivel]; repetido = tentado de novo")
    ap.add_argument("--vida", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    from lojas_itens import Leitor
    l = Leitor(a.copia)
    j = Jogo(l)
    if a.feiticos:
        cs, fora = [], []
        for x in a.feiticos.lower().split(","):
            nome, _, nivel = x.partition(":")
            if j.forma(nome, 1) is None:
                fora.append(nome)
            else:
                cs.append({"kit": "JOGO", "nome": nome, "titulo": nome, "pre": (), **caso_de(j, nome, int(nivel or 20))})
    else:
        cs, fora = casos(cl, pl, l, j, a.kits and set(a.kits.split(",")))
    if a.vida:
        return main_vida(a, d, de_vida(cs))
    cs, iguais = sem_repetir(cs, bool(a.feiticos))
    ls = lotes(cs)
    quais = [int(x) for x in a.lotes.split(",")] if a.lotes else range(len(ls))
    if a.listar:
        for k, lote in enumerate(ls):
            for c in lote:
                print(k, c["kit"], c["titulo"], c["spl"], c["nivel"], "alvo", c["alvo"], "|", "; ".join(f"{e.quem}:{e.op}({e.p1},{e.p2}){'' if e.dur is None else e.dur}{'' if e.quando == 'ja' else e.quando}" for e in c["quer"])[:200], "|", ", ".join(c["duvida"])[:120])
        print(len(cs), "casos (e", iguais, "iguais a outro) em", len(ls), "lotes; fora desta copia:", len(fora), *fora, sep="\n  ")
        return 0
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova"):
            sys.exit("so em copia _prova-*")
        molde, over = d.mm.alvo(d.mm.gm.Leitor(a.copia), "a"), a.copia / "override"
        for k in quais:
            base = a.destino / f"base{k}"
            d.r.shutil.rmtree(a.destino / f"lote{k}", ignore_errors=True)
            por_base(d, base)
            arq = {f"{n}.cre": ficha(d.pt, molde, n, q, c) for n, q, c, _ in elenco(ls[k])}
            for y in d.p.rodar(a.copia, a.destino, {f"lote{k}": fases(d.E, ls[k])}, {f"lote{k}": PASSOS}, postos={over / n: b for n, b in arq.items()}, base=base, juntos=1)[f"lote{k}"]:
                if y.startswith(("ERRO", "nao")):
                    print(f"lote {k}: {y}")
    conta = collections.Counter()
    for k in quais:
        if caiu(a.destino / f"lote{k}"):
            conta["QUEDA"] += 1
            print(f"QUEDA     lote {k}: o jogo morreu; um destes derruba:", ", ".join(dict.fromkeys(c["spl"] for c in ls[k])))
        lidos = d.r.lidos(a.destino / f"lote{k}")
        moradores = {l_.split(b"\0")[0].decode("latin1").upper()[1:] for l_ in quem_mora(l.ler("bg2600", "are"))}
        antes = sorted((struct.unpack_from("<I", d.v.gam_de(x).read_bytes(), 8)[0], x) for x in (a.destino / f"lote{k}").glob("s*/000000001-*"))
        todos = [lugares(d, x) for _, x in antes]
        onde = [todos[0], todos[-1]] if todos else [[], []]
        antes_sabia = sabia(a.destino / f"lote{k}")
        fichas = [(t * TIQUE, {d.v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in vivos}) for t, _, vivos in lidos]
        for i, c in enumerate(ls[k]):
            saves = [(t, {q: g.get(f"uvz{q}{i:02}") for q in ("abcde" if c["area"] else "abc")}) for t, g in fichas]
            anotar(c, i, onde[no_fim(c)], moradores, todos if any(e.op == 67 and e.quando != "ja" for e in c["quer"]) else ())  # teleporte e chamado pelo gatilho: no ultimo save
            c["sabia"] = {(q, r) for q, z, r in antes_sabia if z == i}
            erros, falta, certos = julgar(c, saves)
            sai = veredito(erros, falta, certos)
            conta[sai] += 1
            print(f"{sai:9} {c['kit']} {c['nome']} ({c['titulo']}, {c['spl']}, nivel {c['nivel']}{', cor ' + c['pre'][0] if c['pre'] else ''}): {certos} certos" + "".join(f"\n            {x}" for x in erros)
                  + (f"\n            sem leitura: {'; '.join([*falta, *c['duvida']])[:300]}" if falta or c["duvida"] else ""))
    print(dict(conta), "| fora desta copia:", len(fora), *([", ".join(fora)] if fora else []))
    return saida(conta, fora)


if __name__ == "__main__":
    sys.exit(main())
