#!/usr/bin/env python3
"""sem_versao.py - P178: os defeitos que os autores dos mods ja consertaram no repositorio e ainda nao publicaram, medidos nos arquivos do jogo (univo-core, 26/12/2026)

Uso: python3 sem_versao.py JOGO [--leva 1|2|3|4|5] [--itens | --familiares]     --leva: so o que aquela leva conserta (sem ela, as quatro primeiras; a 5 entra na soma quando estiver instalada). --itens: so os itens que chamariam os Magos Encapuzados (sem prova em jogo). saida 0 = nenhum; 1 = ha defeito, agrupado; ~15 s. So le.
Fontes: EE Fixpack depois da Beta 2, EET depois da 15.0, Tweaks 18, iwdification 11 (commits de 05/2026 a 12/2026).
"""
import re
import struct
import sys
import zlib
from pathlib import Path

import fixpack_vale as f

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
OURO = "GiveGoldForce(500)"
ITENS = """blun02 blun04 blun06 blun08 blun26 blun27 blun29 ax1h01 cattac1 chan20 dagg01 dagg06 dagg07 halb01 hamm01 ohdmask ohdsw03 ohnwand1 ohrbelt2 ohrboot1 ohrclck4 ring27 ring28 ring29 rods06 shld08p
sper01 staf13 staf17 sw1h01 sw1h04 sw1h07 sw1h12 sw1h17 sw1h20 sw1h21 sw1h51 sw2h01b sw2h01 sw2h07 wand16""".split()
SEGUE = """4001lk 4001lmtr bateam1m bateam2m bateam3m bateam4m bavex3 bcescort bchstcmp bcteam1 d3preapp d4eldg d4infmov d4yumage d5yxun eebelhi1 eecycl3 effolpty ehdamien ilentgol kebehfol lddrowcm ldilair ldilmad
ldkramge lwemmrh lwwarew udlich1 udspneff vslysan vsyeti gntrpb1 gntrpb2 gntrpm1 gntrpm1v gntrpm2""".split() + [f"ducelm{i:02}" for i in range(1, 13)] + [f"gnt{i}move" for i in range(1, 10)] + [f"gnteam{i}m" for i in range(1, 10)]
SEGUE2 = """00aatm05 00atb01m 00atb03m 00t00m 00t01m 00t02m 00t03m 00t04m 00t05m 00t06m 00t06mcb 00t07m 00t07mcb 00t07mtr 00t08m 00t09m 00t10m 00t11m 00t12m 00t13m
00t14m 00t15m 00t16m 00t17m 00t18m 00t19m 00t20m 10reig0 31abra2m 31abra3m 31abra4m 31abra9m 40bdawn1 41hporia 41lysars 41t07mpt 51darga0 51t01m 51t02m 51t03m
51t06m 51t07m 51t08m 51t09m 51t10m 51t11m 51t13m 51t14m 61raksha""".split()  # Icewind Dale 2, achados por nos
CORRE = re.compile(r"!See\(\[PC\]\)\s*THEN\s*RESPONSE #100\s*MoveToObject\(Player1\)")
ROTEIROS = {  # nome: (o que e, o trecho que tem o defeito, o que so existe com o conserto)
    "ohngncap": ("BG2, Floresta Selvagem: matar ou dissipar o ettin de ilusao antes da cena prende o jogo", r'!Dead\("OHNETTIN"\)', None),
    "ohnmeret": ("BG2, Distrito da Ponte: matar os magos de longe quebra a cena da Neera", "OHN_MER_INTRO", "OHN_TRIGGER_MER_INTRO|UV_NEERA_CENA"),
    "edwin": ("BG2: Edwin virado mulher segue com a voz de homem ao lancar magia", "TurnedFemale", r"ChangeStat\(Myself,SEX,2,SET\)"),
    # os dragoes e celestiais da lista do autor (gorsal, ohdddolr, ohddixth, ohdpplan, draggre2) ja nao tem o bloco: o SCS reescreveu a inteligencia deles
    "mage10d": ("inimigo nao percebe a Forca Sagrada do filho de Bhaal", r"SpellCastPriest\(\[PC\],CLERIC_BLESS\)", "INNATE_DRAW_UPON_HOLY_MIGHT"),
    **{n: ("inteligencia nao percebe o Horror do filho de Bhaal", r"WIZARD_HORROR", "INNATE_HORROR") for n in ("mazzyx", "minscx", "minvsed", "ohhmaz", "ohhval", "valvsed", "valygx", "gpmage1", "magehigh", "ohrmage1")},
}


def efeitos(d, tipo):
    """[(cabeca, opcode, parametro2, magia)]; cabeca 0 = global. Item e magia tem o mesmo desenho; a cabeca do item tem 0x38 bytes, a da magia 0x28"""
    base, n = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<H", d, 0x68)[0]
    fx, = struct.unpack_from("<I", d, 0x6A)
    i, q = struct.unpack_from("<HH", d, 0x6E)
    faixas = [(0, i, q)]
    tam = 0x38 if tipo == "itm" else 0x28
    for h in range(n):
        q, i = struct.unpack_from("<HH", d, base + h * tam + 0x1E)
        faixas.append((h + 1, i, q))
    return [(c, struct.unpack_from("<H", d, z)[0], struct.unpack_from("<I", d, z + 8)[0], d[z + 0x14:z + 0x1C].split(b"\0")[0].decode("latin1").lower()) for c, i, q in faixas for z in range(fx + 48 * i, fx + 48 * (i + q), 48)]


def acoes(d):
    """[bytes] das acoes de um .dlg"""
    o, n = struct.unpack_from("<II", d, 0x28)
    return [d[a:a + t] for a, t in (struct.unpack_from("<II", d, o + 8 * i) for i in range(n))]


def ferreiro(texto):
    """as falas do TAEROM que pagam 500 pela casca: [numero da fala]. Tem de ser a mesma em todas"""
    out = []
    for m in re.finditer(r"SAY #(\d+)(.*?)(?=^END|\Z)", texto, re.S | re.M):
        if OURO in m[2]:
            out.append(int(m[1]))
    return out


def medir(ler, textos, ferro):
    """gera (nome, defeito). ler(nome, tipo) -> bytes ou None; textos = {roteiro: texto}; ferro = o TAEROM desmontado"""
    if len(set(ferreiro(ferro))) > 1:
        yield "taerom.dlg", "BG1, Beregost: ao vender outra casca de ankheg, Taerom responde com o bom-dia de um mercador"
    for n, (o_que, mau, bom) in ROTEIROS.items():
        t = textos.get(n)
        if t and re.search(mau, t) and not (bom and re.search(bom, t)):
            yield n + ".bcs", o_que
    for n in SEGUE:
        z = f.da_saga(n, "iwdee")
        if CORRE.search(textos.get(z.lower(), "")):
            yield z + ".bcs", "IWD1: o inimigo acha o 1o da equipe no mapa inteiro, mesmo invisivel"
    for n in ("negob01", "negob02", "negob03", "neguard01", "neguard02", "rsgob"):
        d = ler(n, "cre")
        if d and d[0x272] != 161:
            yield n + ".cre", f"goblin com a raca {d[0x272]}: arma e inimigo de raca contra goblins nao pegam"
    d = ler("archstun", "eff")
    if d and struct.unpack_from("<I", d, 0x18)[0]:
        yield "archstun.eff", "o dano a mais do Tiro Certeiro do arqueiro e barrado pelo Globo de Invulnerabilidade"


def medir2(ler):
    """a 2a leva (consertos_sem_versao_2.tph). Fora dela: o Golpe Contra o Mal ja e do 1400 da EET, e o paladino da saga E imune a doenca, pelo livro"""
    for n in [f"cdax2h{i}" for i in range(1, 7)]:
        d = ler(n, "itm")
        if d and not d[0x1F] & 0x10:
            yield n + ".itm", "o guerreiro/druida usa o machado de duas maos"
    d = ler("ad3sklm", "cre")
    if d and d[0x234] == 1:
        yield "ad3sklm.cre", "o esqueleto do Devorador de Almas nasce com 1 dado de vida em vez de 3"
    d = ler("bajant", "dlg")
    if d and any(re.fullmatch(rb"\s*Attack\(\[0\.0\.0\.0\.0\.0\.MASK_EVIL\]\)\s*", x) for x in acoes(d)):
        yield "bajant.dlg", "BG1: Ajantis ataca o companheiro mau, mesmo com 'companheiros nao brigam' instalado"


def medir3(textos):
    """o mesmo da perseguicao, nos roteiros do Icewind Dale 2 (consertos_perseguicao_iwd2.tph)"""
    for n in SEGUE2:
        if CORRE.search(textos.get(n, "")):
            yield n + ".bcs", "IWD2: o inimigo acha o 1o da equipe no mapa inteiro, mesmo invisivel"


ATIRA = "mber mdog mett mghl mgib mogh mogn mspi mtas mxvt mzom".split()
VIDA_FAMILIAR = dict(famcat_=12, famdus25=48, famdust_=12, famfai25=48, famfair=24, famfair_=12, famfer_=12, famimp=18, famimp25=48, famimp_=9, fampsd25=48, fampsd_=12, famqua25=48, famquas_=12, famrab_=12)


def medir4(ler):
    """a 4a leva (consertos_sem_versao_4.tph): aparencia e som"""
    linhas = lambda n: [x.split() for x in (ler(n, "2da") or b"").decode("latin1").splitlines()]  # noqa: E731
    if any(x[:1] == ["45"] and x[1].upper().startswith("ABELA") for x in linhas("itemtype")):
        yield "itemtype.2da", "mexer num corpo feminino na mochila toca uma fala solta da Abela"
    if any(len(x) == 2 and re.fullmatch(r"-?\d+", x[1]) for x in linhas("itemanim")[3:]):
        yield "itemanim.2da", "o motor le o numero pelo caractere: a Semente de Fogo pede uma animacao que nao existe"
    for n in ATIRA:
        for x in ("g2", "g2e"):
            d = ler(n + x, "bam")
            if d and (zlib.decompress(d[12:]) if d[:4] == b"BAMC" else d)[0x0A] == 16:
                yield f"{n}{x}.bam", "o bicho nao tem a animacao de ataque a distancia"


def medir5(ler):
    """a 5a leva (consertos_sem_versao_5.tph): dois defeitos que o proprio EE Fixpack criou (contribuicoes 311 e 313)"""
    d = ler("gtlb", "bcs") or b""
    # ReallyForceSpell (181) mandado ao ajudante com o alvo 17, o LastTrigger, que nele e vazio
    if re.search(rb'181OB\n[^"]*"cdgtlbtr"OB\nOB\n(0 ){7}17 ', d):
        yield "gtlb.bcs", "a armadilha de raio avisa e nao fere (45 na saga)"
    d = ler("spinhumr", "spl")
    if d and ler("spinhums", "eff") and not any(m == "spinhumv" for _, _, _, m in efeitos(d, "spl")):
        yield "spinhumr.spl", "voltar a forma humana deixa o jogo achando que o heroi ainda e o Matador"


def familiares(ler):
    """vida_do_familiar.tph, que espera o sim do Rafael: por isso so com --familiares"""
    for n, v in VIDA_FAMILIAR.items():
        d = ler(n, "cre")
        if d and struct.unpack_from("<H", d, 0x26)[0] > v:
            yield n + ".cre", "o 'vida maxima' do Tweaks inflou o familiar"


def magos(ler):
    """os itens da lista do autor cujo golpe lanca uma magia de mago: ele diz que isso chama os Magos Encapuzados em Athkatla. NAO provado em jogo por nos"""
    for n in ITENS:
        d = ler(n, "itm")
        for c, op, _, m in efeitos(d, "itm") if d else ():
            s = ler(m, "spl") if op in (146, 148, 232) and m else None
            if s and struct.unpack_from("<H", s, 0x1C)[0] == 1:
                yield n + ".itm", "em Athkatla o golpe do item chama os Magos Encapuzados, segundo o autor"
                break


def main(argv=None):
    jogo = Path((argv or sys.argv[1:])[0])
    import chave_jogo
    k = chave_jogo.K(jogo)

    k.EXT.update({0x3F8: "eff", 0x3EF: "bcs"})
    tipos = {e: n for n, e in k.EXT.items()}

    def ler(n, t):
        try:
            return k.pega(n, tipos[t])  # tipo desconhecido estoura: calar seria medir nada e dizer que esta certo
        except KeyError:
            if t not in tipos:
                raise
            return None
    quer = [*ROTEIROS, *(f.da_saga(n, "iwdee") for n in SEGUE)]
    argv = argv or sys.argv[1:]
    leva = argv[argv.index("--leva") + 1] if "--leva" in argv else ""
    if leva not in ("", "1", "2", "3", "4", "5"):
        sys.exit("--leva 1, 2, 3, 4 ou 5")
    achados = []
    if "--itens" in argv:
        achados += magos(ler)
    elif "--familiares" in argv:
        achados += familiares(ler)
    else:
        if leva in ("", "1"):
            achados += medir(ler, f.desmontar(jogo, quer), next(iter(f.desmontar(jogo, ["taerom"], ext="dlg").values()), ""))
        if leva in ("", "2"):
            achados += medir2(ler)
        if leva in ("", "3"):
            achados += medir3(f.desmontar(jogo, SEGUE2))
        if leva in ("", "4"):
            achados += medir4(ler)
        if leva == "5":
            achados += medir5(ler)
    juntos = {}
    for n, o in achados:
        juntos.setdefault(o, []).append(n)
    for o, ns in juntos.items():
        print(f"{o} ({len(ns)}): {' '.join(ns)}")
    print(f"{len(achados)} defeito(s)")
    return int(bool(achados))


if __name__ == "__main__":
    sys.exit(main())
