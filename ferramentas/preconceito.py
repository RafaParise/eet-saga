#!/usr/bin/env python3
"""preconceito.py - P301 e P305 da EET: quem encontra alguem de raca malvista solta um comentario DEPOIS da conversa, sem tocar em nenhuma conversa.

A pessoa ganha, num lugar vazio de roteiro da ficha dela, o roteiro uvprec: acabada a conversa com alguem da equipe (protagonista ou companheiro, vale quem falou), se a raca de quem
falou e malvista pelo povo dela, sai UMA fala acima da cabeca, uma vez por pessoa e por raca. O tom segue a tendencia: gente boa desconfia, gente comum maltrata, gente ma ameaca.
Nenhum .dlg muda: registro de diario, missao, loja e recrutamento ficam como estavam (P305). Cada par povo x raca vem de uma fala do jogo original (FONTE); sem fala original, nao entra.
Uso: python3 preconceito.py JOGO --gerar PASTA_LIB   escreve preconceito.baf, preconceito.tra e preconceito.tph na pasta
     python3 preconceito.py JOGO --documento          escreve docs/PRECONCEITO.md
     python3 preconceito.py JOGO --conferir [--antes COPIA]  depois de instalado: quem devia ter o roteiro tem, e nenhuma conversa mudou da COPIA para ca (sem COPIA, so o roteiro)
Saida 0 = certo; 1 = falta; 2 = nao deu para medir
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from historia_intacta import Jogo  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "docs"
BASE = 9000  # numero da 1a fala no preconceito.tra
LUGARES = (("general", 0x260), ("race", 0x258), ("class", 0x250), ("override", 0x248), ("default", 0x268))  # o default por ultimo: e nele que costuma morar o passeio da pessoa
# quem fala: como o roteiro reconhece a raca. "sub" = variavel SUBRACE na ficha de quem fala, a mesma que as conversas do Icewind Dale 2 leem
VITIMAS = {
    "drow": ("drow", ("sub 3", "DROW")), "duergar": ("duergar", ("sub 6", "DUERGAR")), "svirf": ("gnomo das profundezas", ("sub 9", "163", "189")),
    "meioorc": ("meio-orc e orc", ("HALFORC", "ORC")), "goblin": ("goblin, hobgoblin, bugbear, kobold e gnoll", ("GOBLIN", "HOBGOBLIN", "BUGBEAR", "KOBOLD", "GNOLL")),
    "ogro": ("ogro, meio-ogro e ogro mago", ("OGRE", "HALF_OGRE", "OGRE_MAGE")), "tiefling": ("tiefling", ("sub 2", "TIEFLING")), "meiodrow": ("meio-elfo drow", ("sub 20",)),
    "elfo": ("elfo da superfície", ("ELF",)), "meioelfo": ("meio-elfo", ("HALF_ELF",)), "anao": ("anão", ("DWARF",)), "halfling": ("halfling", ("HALFLING",)), "gnomo": ("gnomo", ("GNOME",))}
# a sub-raca tem de ser olhada antes da raca comum dela: o drow e ELF, o duergar e DWARF. E a ordem deste dicionario
POVOS = {"humano": ("humano", (1,)), "elfo": ("elfo", (2,)), "meioelfo": ("meio-elfo", (3,)), "anao": ("anão", (4,)), "halfling": ("halfling", (5,)), "gnomo": ("gnomo", (6,)), "meioorc": ("meio-orc", (7,)),
         "duergar": ("duergar", (138,)), "svirf": ("gnomo das profundezas", (163, 189))}
# (povos, vitima, fontes [(conversa, estado)], {tom: falas}); fala sem genero, porque o jogo so troca o texto pelo sexo do protagonista
FALAS = [
    (("humano", "meioelfo"), "drow", [("VICFAN1", 0), ("VICTOWN1", 3), ("SEVBAR01", 2), ("VICONIJ", 599)], {
        "comum": ["Drow à luz do dia. Hoje eu durmo com a porta trancada.", "Pele de noite, coração de noite. Já conversei demais.", "Em Athkatla queimaram gente como você por bem menos que isso.",
                  "Se faltar uma criança nesta rua, eu já sei quem vou apontar."],
        "bom": ["Que os deuses me perdoem, mas eu não consigo dar as costas para drow.", "Você falou com educação. Mesmo assim, minha mão não parou de tremer."],
        "mau": ["Orelha de drow vale ouro em Águas Profundas. Durma com um olho aberto.", "Lenha seca não falta por aqui, drow."]}),
    (("humano", "meioelfo", "halfling", "gnomo", "elfo"), "meiodrow", [("SPPAIN", 15), ("60CONLA2", 28)], {
        "comum": ["Metade drow ainda é drow demais para mim.", "Essa sua pele conta de onde veio o seu sangue."],
        "bom": ["Não é culpa sua o sangue que tem. Só não mostre muito o rosto por aqui."],
        "mau": ["Eu cortaria fora a metade drow. Pena que não dá para saber qual é."]}),
    (("humano", "meioelfo"), "duergar", [("12OLAP", 21), ("BPNAJIM", 15)], {
        "comum": ["Duergar aqui em cima? Isso é mau sinal.", "Anão cinzento só sobe à superfície atrás de escravo. Tranquem as crianças.", "Com esses olhos sem cor me encarando, eu até esqueci o que ia dizer."],
        "bom": ["Nunca imaginei falar com alguém da sua gente. Ainda não sei se gostei."],
        "mau": ["Volte para o seu buraco, cinzento, antes que eu tampe a entrada com você dentro."]}),
    (("humano", "meioelfo", "halfling"), "svirf", [("12OLAP", 24), ("60GERBA2", 4)], {
        "comum": ["Gnomo das profundezas? Achei que era história para assustar criança.", "O que vem lá de baixo devia ficar lá embaixo."],
        "bom": ["Gente da sua terra por aqui... O que será que está fugindo de lá?"],
        "mau": ["Parece uma pedra que aprendeu a falar. E a pedir."]}),
    (("humano", "meioelfo"), "meioorc", [("BDOTILDA", 11), ("BDOTILDA", 13), ("60JERMS2", 1)], {
        "comum": ["Meio-orc... O problema é sempre qual das metades acorda primeiro.", "Contem os talheres depois que essa gente sair.", "Não é nada com você. É com o que os seus fazem quando chegam numa aldeia.",
                  "Fala direitinho, para quem tem presa."],
        "bom": ["Você não é como os outros da sua gente. Digo isso como elogio.", "Desculpe o olhar. Orcs passaram pela minha família uma vez."],
        "mau": ["Sangue mestiço. Nem os orcs quiseram ficar com você.", "Cachorro de duas raças não entra na minha casa."]}),
    (("humano", "meioelfo", "halfling", "gnomo"), "goblin", [("BDJEGG", 75), ("BDVALIS", 5), ("DHERMIT", 9), ("GANDOL", 24)], {
        "comum": ["Essa coisa fala? E ainda por cima querem que eu responda?", "Não se confia em bicho desses. Nunca.", "O cheiro ficou. Vou ter de lavar até a parede.", "Onde tem um, tem vinte. Alguém chame a guarda."],
        "bom": ["Nunca conversei com alguém da sua laia sem ser aos gritos. Estranho."],
        "mau": ["Aqui pagam por cabeça. A sua é pequena, mas serve.", "O único que presta é o que já parou de respirar."]}),
    (("humano", "meioelfo", "halfling", "gnomo"), "ogro", [("UHFEM02", 2), ("UHFEM02", 19), ("BDCRUS", 62), ("BDCRUS", 30)], {
        "comum": ["Ogro matando gente é o que ogro faz. O resto é conversa.", "Se vier mais perto eu grito.", "Já vi o que sobra de uma carroça depois de um desses passar."],
        "bom": ["Dizem que um da sua gente já defendeu uma aldeia. Eu queria acreditar."],
        "mau": ["Tanta carne e tão pouca cabeça. Alguém devia pôr uma coleira nisso."]}),
    (("humano", "meioelfo", "elfo", "halfling", "gnomo", "anao"), "tiefling", [("41SHERI", 6), ("63GLABS1", 16)], {
        "comum": ["Esse cheiro de enxofre... é você, não é?", "Um avô demônio. E a gente ainda tem de dar bom-dia.", "Não me olhe com esses olhos. Dá azar."],
        "bom": ["Ninguém escolhe o avô que tem. Mas eu vou rezar assim que você sair."],
        "mau": ["Gente com chifre no sangue se manda de volta para o Abismo. A pé ou em pedaços."]}),
    (("humano",), "elfo", [("SEVBAR01", 6), ("DTOWNGEN", 61)], {
        "comum": ["Elfo saltita na floresta, canta para a lua e acha que é melhor que a gente.", "Vocês vivem séculos e mesmo assim nunca têm tempo para dizer obrigado."],
        "mau": ["Orelha pontuda, nariz empinado. Um dia alguém corta um dos dois."]}),
    (("humano",), "anao", [("DTOWNGEN", 3)], {
        "comum": ["Anão só aparece onde tem ouro para levar.", "Não precisa bancar o inocente. Eu sei bem o que anão vem procurar."],
        "mau": ["Essa barba daria um ótimo pano de chão."]}),
    (("elfo",), "drow", [("SUELF6", 1), ("C6ELHAN2", 85), ("AERIEJ", 114)], {
        "comum": ["Há mortos da minha família que reconheceriam essa pele.", "Se fosse por mim, você andaria de olhos vendados entre nós."],
        "bom": ["A queda da sua gente ainda é a nossa vergonha. Não me peça para esquecer.", "Eilistraee aceita vocês. Eu ainda estou aprendendo."],
        "mau": ["Outros arrancariam os seus olhos. Eu só acho que demoraria."]}),
    (("elfo",), "meioelfo", [("BDTELERI", 20)], {
        "comum": ["Meio-elfo. Metade do tempo, metade da memória."],
        "mau": ["A sua existência é uma ofensa. Alguém devia ter vergonha dela."]}),
    (("anao",), "drow", [("10JORUN", 32), ("BDPFAUG", 9)], {
        "comum": ["Drow. Meu avô tinha um machado só para isso.", "Aperto a mão de um kobold antes de apertar a sua."],
        "bom": ["Moradin me dê paciência. Drow, e na minha frente."],
        "mau": ["Eu teria muito gosto em enterrar esse coração preto."]}),
    (("anao",), "duergar", [("10JORUN", 31), ("51BARUD", 23)], {
        "comum": ["Cinzento. Barba de anão, alma de feitor de escravo.", "O seu povo vendeu o próprio nome aos devoradores de mentes. Eu não esqueci."],
        "bom": ["Fomos irmãos um dia. É por isso que dói mais."],
        "mau": ["Prefiro dividir a cerveja com um orc. Ele pelo menos nasceu assim."]}),
    (("anao",), "meioorc", [("60GERBA2", 3)], {
        "comum": ["Sangue de orc é sangue de orc. Não interessa a outra metade.", "Os orcs tomaram as casas dos meus avós. Adivinhe o que eu vejo quando olho para você."],
        "bom": ["Talvez não seja o rosto, e sim o coração. Ainda estou pensando nisso."],
        "mau": ["Esse sangue já basta para condenar você."]}),
    (("anao",), "goblin", [("10JORUN", 0), ("10JORUN", 29)], {
        "comum": ["Em qualquer canto do mundo, lá estão esses malditos.", "Meu martelo coçou a conversa inteira."],
        "mau": ["Foi para rachar bicho desses que inventaram o machado."]}),
    (("anao",), "elfo", [("60GERBA2", 5)], {
        "comum": ["De todo o povo do mundo, tinha de ser logo elfo.", "Elfo. Muito cabelo, pouca força no braço."]}),
    (("anao",), "gnomo", [("60GERBA2", 7)], {"comum": ["Até que você não é tão idiota, para um gnomo."]}),
    (("halfling", "gnomo"), "drow", [("GNOBLEM1", 7)], {
        "comum": ["Gente como você a guarda devia deixar nas favelas. Pense no preço das casas!", "Drow no bairro. Lá se vai a vizinhança."],
        "bom": ["Eu sou pequeno, você é drow. Entenda por que eu fico perto da porta."],
        "mau": ["Conheço quem pague bem por uma pele dessas."]}),
    (("gnomo",), "halfling", [("GNOBLEM1", 7)], {"comum": ["Halfling devia ficar no bairro de halfling. Os bolsos agradecem."], "mau": ["Tire as mãos de perto da minha bolsa, pé peludo."]}),
    (("gnomo",), "anao", [("GNOBLEM1", 7)], {"comum": ["Anões no bairro bom. Daqui a pouco abrem uma mina na praça."]}),
    (("meioorc",), "elfo", [("BDKAVA", 3), ("BDKAVA", 12)], {
        "comum": ["Você é elfo e eu não confio em elfo. Nada mais a dizer.", "Achei que elfo não tinha coragem de falar com a minha gente."],
        "mau": ["Macio por fora, crocante por dentro. É o que dizem de elfo."]}),
    (("svirf",), "drow", [("UDSVIR08", 7), ("UDSVIR03", 4)], {
        "comum": ["Drow sempre matam a nossa gente. Sempre. Agradeço por hoje não.", "Já se derramou sangue svirfneblin demais por causa da sua gente."],
        "mau": ["Um dia as pedras vão cair em cima da sua cidade. Eu vou estar escutando."]}),
    (("duergar",), "drow", [("BPDINGUE", 3), ("BPMAGDA", 1)], {
        "comum": ["Drow. Já tivemos um como dono. Não teremos dois.", "Um da sua laia trouxe monstros para dentro da nossa casa."],
        "mau": ["Eu ainda vou ter a minha vingança. Contra um de vocês, tanto faz qual."]}),
    (("duergar",), "anao", [("51BARUD", 23)], {"comum": ["Primo da superfície. Mole de sol e de cerveja.", "Os nossos parentes covardes resolveram fazer visita."]}),
]
SEM_PAR = [  # pares que ficaram fora, com o motivo
    ("quem é drow", "todos", "Nas cidades drow a equipe anda disfarçada, e a fala de quem descobre já existe na conversa original; comentário por fora entregaria o disfarce."),
    ("qualquer povo", "aasimar", "As falas originais só estranham o cheiro (Glabrezu, Icewind Dale 2); nenhuma pessoa comum maltrata aasimar no jogo."),
    ("qualquer povo", "humano", "O humano é a régua: quem o maltrata já o faz na conversa original (duergar do Black Pits)."),
    ("elfo", "goblin, ogro e meio-orc", "Não achei fala original de elfo comum contra eles; sem fonte, não entra."),
]
ESCONDE = {"ELF": 3, "DWARF": 6, "GNOME": 9, "HALF_ELF": 20}
TOM = {"mau": "Alignment(Myself,MASK_EVIL)", "bom": "Alignment(Myself,MASK_GOOD)", "comum": None}
CRIANCA = re.compile(r"KID|BOY|GIRL|CHILD|GAROT")
DROW = re.compile(r"^(UD|DA(DROW|SLAVE)|BDDROW|C6DRIZZ|DRIZZT|VICON|BVICON|SOLA|53|66MOR)")


def txt(b, o, n=8):
    return b[o:o + n].split(b"\0")[0].decode("latin1").upper()


def tlk(p):
    b = Path(p).read_bytes()
    n, o = struct.unpack_from("<II", b, 10)

    def t(i):
        if not 0 <= i < n:
            return ""
        de, tam = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        return b[o + de:o + de + tam].decode("utf-8", "replace")
    return t


def fala_original(j, t, conversa, estado):
    b = j.dado(conversa + ".DLG")
    if not b:
        return None
    n, o = struct.unpack_from("<2I", b, 8)
    return None if estado >= n else (r := struct.unpack_from("<I", b, o + 16 * estado)[0], t(r))


def tabela():
    """{(povo, vitima, tom): [numero da fala]} e as falas em ordem; par com os tons vazios fica so no documento"""
    falas, onde = [], collections.defaultdict(list)
    for povos, vit, _, tons in FALAS:
        for tom, xs in tons.items():
            ns = [BASE + len(falas) + i for i in range(len(xs))]
            falas += xs
            for p in povos:
                onde[p, vit, tom] += ns
    return onde, falas


def olha(como):
    """as condicoes que dizem que quem falou e desta raca; NextTriggerObject faz a variavel ser lida na ficha de quem falou"""
    sub = 'NextTriggerObject(LastTalkedToBy(Myself))\n  %sGlobal("SUBRACE","LOCALS",{})'
    if como.startswith("sub "):
        return [(sub % "").format(como[4:])]
    # drow, duergar, svirfneblin e meio-elfo drow tem a raca comum na ficha: nao podem ouvir tambem a fala do elfo, do anao, do gnomo e do meio-elfo
    return [f"Race(LastTalkedToBy(Myself),{como})", *([(sub % "!").format(ESCONDE[como])] if como in ESCONDE else [])]


def baf():
    onde, _ = tabela()
    l = ["// preconceito.baf - gerado por ferramentas/preconceito.py; nao editar"]
    for vit, (_, comos) in VITIMAS.items():
        for como in comos:
            for p, (_, racas) in POVOS.items():
                if not any(k[:2] == (p, vit) for k in onde):
                    continue
                for tom in ("mau", "bom", "comum"):  # o comum vale para quem sobrou
                    ns = onde.get((p, vit, tom))
                    if not ns:
                        continue
                    for r in racas:
                        l += ["IF", f'  Global("uvprec{vit}","LOCALS",0)', f"  Race(Myself,{r})", "  InParty(LastTalkedToBy(Myself))", *("  " + x for x in olha(como)),
                              *([f"  {TOM[tom]}"] if TOM[tom] else []), "  Allegiance(Myself,NEUTRAL)", "  ActionListEmpty()", "  !StateCheck(Myself,STATE_REALLY_DEAD)", "  Range(LastTalkedToBy(Myself),25)", "THEN"]
                        for n in ns:
                            l += ["  RESPONSE #100", f'    SetGlobal("uvprec{vit}","LOCALS",1)', f"    DisplayStringHead(Myself,@{n})"]
                        l += ["END", ""]
    return "\n".join(l) + "\n"


def pessoas(j):
    """[(ficha, povo, lugar do roteiro)] e {motivo: quantas} de quem conversa e fica de fora"""
    por_raca = {r: p for p, (_, rs) in POVOS.items() for r in rs}
    casa = set()  # Candlekeep: quem viu o protagonista crescer nao estranha a raca dele
    usados = collections.defaultdict(set)  # ficha -> lugares que a area preenche por cima
    for n in j.nomes("ARE"):
        b = j.dado(n)
        o, q = struct.unpack_from("<IH", b, 0x54)
        for i in range(q):
            a = o + 0x110 * i
            c = txt(b, a + 0x80)
            for k, de in (("override", 0x50), ("general", 0x58), ("class", 0x60), ("race", 0x68), ("default", 0x70)):
                if txt(b, a + de) not in ("", "NONE"):
                    usados[c].add(k)
            if re.match(r"AR26\d\d", n):
                casa.add(c)
    entra, fora = [], collections.Counter()
    for n in j.nomes("CRE"):
        b = j.dado(n)
        if not b or b[:8] != b"CRE V1.0" or txt(b, 0x2CC) in ("", "NONE") or f"{txt(b, 0x2CC)}.DLG" not in dlgs(j):
            continue
        ea, ger, raca, f, d = b[0x270], b[0x271], b[0x272], n[:-4].upper(), txt(b, 0x2CC)
        if ea != 128 or raca not in por_raca:
            continue
        anim = struct.unpack_from("<I", b, 0x28)[0]
        motivo = ("nao e humanoide" if ger != 1 else "drow, ou gente dos lugares drow" if DROW.match(f) or DROW.match(d) and raca != 163 else
                  "elfo de corpo drow ou de estatua" if raca == 2 and (anim & 0xF00F) not in (0x5001, 0x6001) and not 0xC000 <= anim < 0xD000 else
                  "crianca" if CRIANCA.search(f) else "Candlekeep, onde o protagonista cresceu" if f in casa else "recrutavel ou companheiro" if d in recrutas(j) else None)
        livre = next((k for k, o in LUGARES if txt(b, o) in ("", "NONE", "UVPREC") and k not in usados[f]), None)
        motivo = motivo or (None if livre else "nenhum lugar de roteiro vazio")
        if motivo:
            fora[motivo] += 1
        else:
            entra.append((f, por_raca[raca], livre))
    return entra, fora


def dlgs(j):
    if not hasattr(j, "_dlgs"):
        j._dlgs = set(j.nomes("DLG"))
    return j._dlgs


def recrutas(j):
    """as conversas dos que podem entrar na equipe: as citadas no PDIALOG.2DA e no INTERDIA.2DA"""
    if not hasattr(j, "_rec"):
        j._rec = {x.upper() for t in ("PDIALOG.2DA", "INTERDIA.2DA") if (b := j.dado(t)) for l in b.decode("latin1").splitlines()[3:] for x in l.split()[1:]}
    return j._rec


def gerar(j, pasta):
    onde, falas = tabela()
    entra, fora = pessoas(j)
    (pasta / "preconceito.baf").write_text(baf(), encoding="latin1")
    (pasta / "preconceito.tra").write_text("".join(f"@{BASE + i} = ~{f}~\n" for i, f in enumerate(falas)), encoding="utf-8")
    l = ["// preconceito.tph - gerado por ferramentas/preconceito.py; nao editar. So a ficha de quem conversa ganha um roteiro num lugar vazio; nenhuma conversa muda.",
         "LOAD_TRA ~univo_eet/lib/preconceito.tra~", "COMPILE EVALUATE_BUFFER ~univo_eet/lib/preconceito.baf~ USING ~univo_eet/lib/preconceito.tra~",
         "COPY ~override/preconceito.bcs~ ~override/uvprec.bcs~"]
    for k, o in LUGARES:
        fs = [f for f, _, q in entra if q == k]
        for i in range(0, len(fs), 200):
            l += ["ACTION_FOR_EACH f IN " + " ".join(f"~{x}~" for x in fs[i:i + 200]) + " BEGIN", "  ACTION_IF FILE_EXISTS_IN_GAME ~%f%.cre~ THEN BEGIN",
                  f"    COPY_EXISTING ~%f%.cre~ ~override~ WRITE_ASCII {o:#x} ~uvprec~ #8 BUT_ONLY", "  END", "END"]
    (pasta / "preconceito.tph").write_text("\n".join(l) + "\n", encoding="utf-8")
    return entra, fora, falas


def documento(j, t):
    entra, fora = pessoas(j)
    q = collections.Counter(p for _, p, _ in entra)
    l = ["# Preconceito de raça (P301 e P305)", "", "Gerado por `ferramentas/preconceito.py --documento`. Acabada a conversa, quem torce o nariz para a raça de quem falou (o protagonista ou o companheiro que puxou a conversa) solta um "
         "comentário acima da cabeça, uma vez por pessoa e por raça. Nenhuma conversa, loja, missão ou registro de diário muda: o comentário mora num roteiro à parte.", "",
         "Tom pela tendência de quem fala: boa desconfia, má ameaça, o resto maltrata. Todo par tem uma fala do jogo original como fonte.", "",
         f"**{len(entra)} pessoas** ganham a reação: " + ", ".join(f"{POVOS[p][0]} {n}" for p, n in q.most_common()) + ".", "Ficam de fora: " + "; ".join(f"{m} ({n})" for m, n in fora.most_common()) + ".", "",
         "| Quem estranha | Quem é estranhado | Fonte (fala original) | Falas acrescentadas |", "|---|---|---|---|"]
    falta = []
    for povos, vit, fontes, tons in FALAS:
        fs = []
        for c, e in fontes:
            x = fala_original(j, t, c, e)
            if not x or not x[1]:
                falta.append((c, e))
                continue
            y = re.sub(r"\s+", " ", x[1])
            fs.append(f"{c} {e} (texto {x[0]}): \"{y[:110]}{'...' if len(y) > 110 else ''}\"")
        l.append(f"| {', '.join(POVOS[p][0] for p in povos)} | {VITIMAS[vit][0]} | {'<br>'.join(fs)} | " + "<br>".join(f"*{tom}*: {f}" for tom, xs in tons.items() for f in xs) + " |")
    l += ["", "## O que ficou de fora, e por quê", "", "| Quem estranharia | Quem | Motivo |", "|---|---|---|", *(f"| {a} | {b} | {c} |" for a, b, c in SEM_PAR)]
    (DOCS / "PRECONCEITO.md").write_text("\n".join(l) + "\n", encoding="utf-8")
    return falta


def conferir(j, antes):
    ruim = []
    b = j.dado("UVPREC.BCS")
    if not b:
        return ["uvprec.bcs nao esta no jogo"]
    fichas = 0
    for n in j.nomes("CRE"):
        d = j.dado(n)
        if d and d[:8] == b"CRE V1.0" and any(txt(d, o) == "UVPREC" for _, o in LUGARES):
            fichas += 1
    entra, _ = pessoas(j)
    ruim += [f"{f}: sem o roteiro" for f, _, k in entra if txt(j.dado(f + ".CRE"), dict(LUGARES)[k]) != "UVPREC"]
    print(fichas, "fichas com o roteiro;", len(entra), "deviam ter")
    if antes:
        a = Jogo(antes)
        mudou = [n for n in a.nomes("DLG") if a.dado(n) != j.dado(n)]
        print(len(a.nomes("DLG")), "conversas comparadas;", len(mudou), "diferentes")
        ruim += [f"{n}: a conversa mudou" for n in mudou]
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--gerar", type=Path)
    ap.add_argument("--documento", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--antes")
    a = ap.parse_args(argv)
    j = Jogo(a.jogo)
    if a.gerar:
        entra, fora, falas = gerar(j, a.gerar)
        print(len(entra), "pessoas;", len(falas), "falas; fora:", dict(fora))
        return int(not entra)
    if a.documento:
        falta = documento(j, tlk(Path(a.jogo) / "lang/pt_BR/dialog.tlk"))
        print("fontes que nao existem no jogo:", falta)
        return int(bool(falta))
    if a.conferir:
        ruim = conferir(j, a.antes)
        print("\n".join(ruim[:20]) or "certo")
        return int(bool(ruim))
    ap.error("diga --gerar, --documento ou --conferir")


if __name__ == "__main__":
    sys.exit(main())
