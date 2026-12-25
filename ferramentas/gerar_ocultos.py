#!/usr/bin/env python3
"""gerar_ocultos.py - P155 e P156: feitico pronto que ninguem alcancava vira escolha na criacao e na subida de nivel, com pergaminho a venda.

A tela de escolha so mostra SPWInXX e SPPRnXX com XX de 1 a 50 e fora da HIDESPL.2DA. Quem tem outro nome (marw201, spin825...) ganha uma COPIA num numero livre;
o original fica intacto para as criaturas e cenas que o usam. Roda na hora de instalar o componente 977 do univo_eet, com ele ja tirado e o 975 ja posto.
Uso: python3 ferramentas/gerar_ocultos.py JOGO | JOGO --doc docs/FEITICOS-OCULTOS.md | JOGO --conferir (depois de instalado: 0 = cada um se escolhe, tem texto, e o de mago tem pergaminho a venda em cada jogo)
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import magias_novas as mn  # noqa: E402
from lojas_itens import Leitor, ler_sto, res  # noqa: E402

COM_RECURSO = {146, 174, 177, 215}  # nos outros efeitos destes arquivos o campo do recurso e lixo do editor original
DIAS5 = 36000  # segundos: 300 por hora de jogo, 5 dias


def drow(_formas):
    """so a aparencia (EFF udman/udgirl: 135 com tipo 1). No original o corpo ficava para sempre e a cor durava 5 dias: aqui, tudo 5 dias e dissipavel"""
    fx = [mn.e(141, 0, 36), mn.e(174, res="DROWCHNG", resiste=2), mn.brilho("SPANISUM"),
          mn.e(177, 1, 7, dur=DIAS5, res="udman"), mn.e(177, 2, 7, dur=DIAS5, res="udgirl"), mn.e(7, 83, 3, dur=DIAS5), mn.e(7, 222, 6, dur=DIAS5)]
    return [(1, 1, 40, 1, 1, [gm.efeito(x, 1, "") for x in fx])]


def nevoa(formas):
    """o iwd1_eet trouxe 1d8; no Icewind Dale (SPWI904) sao 3d8 por rodada"""
    return [(*f[:5], [troca_dados(e, 3) if struct.unpack_from("<H", e)[0] == 12 else e for e in f[5]]) for f in formas]


def troca_dados(e, n):
    return e[:0x1C] + struct.pack("<i", n) + e[0x20:]


def ferir(_formas):
    """A do Icewind Dale (SPPR608 de la): toque, salvamento contra feitico, deixa com 1d4 de vida. Imunes: os de la menos o tiefling, como as outras magias de ferimento da saga
    (aqui ele e raca de jogador). Os numeros 1, 169... sao RACE.IDS; a linha 55 da SPLPROT = morto-vivo ou construto. O `@` vira o arquivo da propria magia."""
    fx = [mn.e(324, r, 0x68, res="@", resiste=2) for r in (169, 159, 158, 157, 156, 147, 145, 139, 121)] + [mn.e(324, 0, 0x37, res="@", resiste=2)]
    fx += [mn.e(12, k + 1, 0x400001, prob=p, salva=1, resiste=1) for k, p in enumerate(((0, 25), (26, 50), (51, 75), (76, 100)))]
    fx += [mn.e(215, res="harmh", salva=1, resiste=1), mn.e(61, 65280, 0x1E0000, salva=1, resiste=1), mn.e(174, res="#ff_p103", salva=1, resiste=1)]
    return [(1, 1, 1, 9, 1, [gm.efeito(x, 6, "@") for x in fx])]


QUEDA = "uvoqueda"  # so o desenho e o som da vaca caindo, sem efeito nenhum


def vaca(formas):
    """O projetil 189 (CProjectileFall) acerta todos num raio que o motor nunca inicializa: matou inocentes a dez metros (25/12/2026, visto em jogo e no executavel, campo 0x3bc).
    Aqui a queda e so enfeite e o dano vai direto ao alvo, um segundo depois. Sai tambem o efeito 152 (passar o filme `wyvern`, que nao existe)."""
    out = []
    for f in formas:
        dano = [e[:0xC] + b"\4" + e[0xD:0xE] + struct.pack("<I", 1) + e[0x12:] for e in f[5] if struct.unpack_from("<H", e)[0] == 12]
        if not dano:
            raise ValueError("a vaca mudou: sem o dano")
        out.append((*f[:4], 1, [gm.efeito(mn.e(146, 1, 1, res=QUEDA, resiste=0), 2, ""), *dano]))
    return out


def refeita(d, fs):
    """o mesmo arquivo (cabecalho, nome, texto) com as formas novas; so para quem nao tem efeito geral"""
    ho, hn, eo, _, gn = struct.unpack_from("<IHIHH", d, 0x64)
    if ho != 0x72 or gn or hn != len(fs):
        raise ValueError("arquivo fora do molde")
    cab, es, n = bytearray(d[:ho + 40 * hn]), b"", 0
    for k, f in enumerate(fs):
        struct.pack_into("<HH", cab, ho + 40 * k + 0x1E, len(f[5]), n)
        struct.pack_into("<H", cab, ho + 40 * k + 0x26, f[4])
        es += b"".join(f[5])
        n += len(f[5])
    struct.pack_into("<I", cab, 0x6A, len(cab))
    return bytes(cab) + es


# de: arquivo de origem; escola do texto; muda: o que se conserta nas formas. Os numeros do texto sao os do arquivo.
O = [
    dict(de="spin825", tipo=1, nivel=1, escola=8, pt="Transformação Drow", muda=drow, seg=0, alcance="12 metros", dur="5 dias", area="Uma criatura", salva="Nenhuma",
         texto="Este feitiço dá à criatura a aparência de um drow: o corpo esguio, a pele escura e os cabelos brancos dos elfos do Subterrâneo. Uma criatura do sexo feminino fica com a aparência de uma sacerdotisa de Lolth.\n\n"
               "Só a aparência muda. Atributos, raça, classe, equipamento e habilidades continuam os mesmos, e a criatura não ganha a resistência à magia nem os poderes dos drow. Dissipar Magia desfaz a transformação antes do prazo."),
    dict(de="marw201", tipo=1, nivel=2, escola=8, pt="Agilidade Mental de Daer'Ragh", seg=0, alcance="0", dur="2 rodadas; 7 no nível 12, 9 no nível 16 e 11 no nível 20", area="O lançador", salva="Nenhuma",
         texto="Este feitiço acelera os processos mentais do lançador, permitindo que ele lance feitiços mais rápido que o normal.\n\nO tempo de lançamento dos feitiços diminui em 1. A redução passa a 2 no nível 12, 3 no nível 16 e 4 no nível 20."),
    dict(de="marw301", tipo=1, nivel=3, escola=8, pt="Agilidade Física de Daer'Ragh", seg=0, alcance="0", dur="2 rodadas; 7 no nível 12, 9 no nível 16 e 11 no nível 20", area="O lançador", salva="Nenhuma",
         texto="Este feitiço acelera os reflexos do lançador, permitindo um combate mais rápido e mais eficiente.\n\nO fator de velocidade da arma melhora em 1 e a Destreza aumenta em 1. A melhora da arma passa a 2 no nível 12, 3 no nível 16 e 4 no nível 20; "
               "no nível 20, a Destreza aumenta em 2."),
    dict(de="marw401", tipo=1, nivel=4, escola=8, pt="Purificação da Alma de Daer'Ragh", seg=0, alcance="0", dur="2 rodadas; 5 no nível 8, 7 no nível 12, 9 no nível 16 e 11 no nível 20", area="O lançador", salva="Nenhuma",
         texto="O uso da magia faz com que resíduos mágicos se acumulem em torno do lançador, que impedem até o lançador mais habilidoso de lançar feitiços em sucessão rápida. A Purificação da Alma de Daer'Ragh remove esses resíduos.\n\n"
               "Enquanto o feitiço durar, o lançador não precisa esperar a rodada seguinte: assim que termina de lançar um feitiço, já pode começar outro."),
    dict(de="idwi904", tipo=1, nivel=9, escola=6, pt="Névoa Corrosiva de Malavon", muda=nevoa, seg=10, alcance="12 metros", dur="1 turno", area="Raio de 4,5 metros", salva="Nenhuma",
         texto="Criada pelo mago drow Malavon, esta névoa ácida é a forma mais violenta da Névoa da Morte. Toda criatura que estiver dentro dela, aliada ou inimiga, sofre 3d8 pontos de dano de ácido por rodada."),
    dict(de="spwi299", tipo=1, nivel=2, escola=2, pt="Invocar Vaca", muda=vaca, seg=10, alcance="18 metros", dur="Instantânea", area="Uma criatura", salva="Nenhuma",
         texto="Este feitiço fala por si, baby!\n\nUma vaca despenca do céu sobre o alvo e causa 3d10+3 pontos de dano de contusão."),
    dict(de="ohprgd10", tipo=2, nivel=4, escola=1, pt="Proteção contra o Bem, Raio de 3 metros", projetil_de="sppr408", seg=2, alcance="0", dur="1 turno/nível, no mínimo 7 turnos e no máximo 20", area="Raio de 3 metros", salva="Nenhuma", esfera="Proteção",
         texto="Quando este feitiço é lançado, os aliados do lançador num raio de 3 metros são afetados pela Proteção contra o Bem. A barreira mágica se move com cada um deles e tem dois efeitos: os ataques feitos por criaturas bondosas recebem "
               "uma penalidade de -2 na jogada de ataque, e os solares não podem atacar as criaturas protegidas."),
    # nao e oculto: e a do BG2 que da lugar a do Icewind Dale 1 (pedido do Rafael: cura e ferimento de la). O arquivo velho fica para os inimigos, que o lancam em si mesmos.
    dict(de="sppr608", tipo=2, nivel=6, escola=7, pt="Ferir", muda=ferir, marcas=0x600, marca="UVM_SPPR611_D1", aviso="harm", seg=10, alcance="Toque", dur="Instantânea", area="1 criatura",
         salva="Contra Feitiço anula", esfera="Cura",
         texto="Quando o sacerdote consegue tocar a criatura, o feitiço reduz os pontos de vida dela a 1d4. Uma jogada de salvamento contra Feitiço bem-sucedida anula o efeito.\n\n"
               "Este feitiço não afeta mortos-vivos, construtos nem criaturas extraplanares (demônios, gênios, elementais, mephits, salamandras, solares e planetares)."),
]
TROCAS = {"sppr608"}  # estes trocam de lugar com a copia: some da escolha (ocultos.tpa), e o recrutavel que o sabia passa a saber a nova
PERGAMINHO_DE_LANCAR = {"sppr611z": "sppr608"}  # pergaminho de sacerdote ja a venda: passa a lancar a nova, em quem se tocar
# ja tem numero, texto e pergaminho: so falta sair da HIDESPL.2DA (a do 402 sai no ocultos.tpa; as outras, no 610) e ir para a loja
PRONTOS = [dict(spl="spwi402", nivel=4, pt="Porta Dimensional", perg="scrl1v_"), dict(spl="spwi228", nivel=2, pt="Escuridão, Raio de 4,5 metros", perg="bdscrl2a"), dict(spl="spwi126", nivel=1, pt="Luzes Dançantes", perg="bdscrl1a")]
# lojas de pergaminho de cada jogo da saga (o nome na instalacao); cada pergaminho tem de estar em pelo menos uma de cada
JOGOS = {"BG1": ("highhedg", "sto0703", "ulgoth"), "SoD": ("bdsorcsc", "bdbeleg3", "bdonoro"), "BG2": ("ribald", "ribald2", "ribald3", "scrolls", "uddrow25"), "ToB": ("25spell", "25spell2"),
         "IWD1": ("kuork1", "edion", "kieran2"), "IWD2": ("11elytha", "50suoma", "60spells", "53malavo")}


def formas(d):
    """[(nivel minimo, alvo, alcance, velocidade, projetil, [efeito em bytes])] do arquivo"""
    ho, hn, eo = struct.unpack_from("<IHI", d, 0x64)
    out = []
    for b in range(ho, ho + 40 * hn, 40):
        alc, minimo, vel = struct.unpack_from("<HHH", d, b + 0xE)
        q, i = struct.unpack_from("<HH", d, b + 0x1E)
        efs = [d[eo + 48 * k:eo + 48 * k + 48] for k in range(i, i + q)]
        out.append((minimo, d[b + 0xC], alc, vel, struct.unpack_from("<H", d, b + 0x26)[0], [e if struct.unpack_from("<H", e)[0] in COM_RECURSO else e[:0x14] + bytes(8) + e[0x1C:] for e in efs]))
    return out


class Ocultos(gm.Gerador):
    def __init__(self, jogo):
        self.jogo, self.l = jogo, Leitor(jogo)
        self.saida = jogo / "univo_eet" / "ocultos"
        self.arq, self.dados, self.feitas = {}, ["// Gerado por gerar_ocultos.py; vale so para a instalacao lida. Nao editar."], []

    def copias(self):
        ids, usados = self.l.ler("spell", "ids").decode("latin-1"), set(self.l.nomes("spl"))
        if "UVO_" in ids:
            raise ValueError("o componente 977 ja esta instalado: tirar antes de gerar")
        anim, icones = collections.defaultdict(collections.Counter), set(self.l.nomes("bam"))
        for n in usados:
            if re.fullmatch(r"sp(wi[1-9]|pr[1-7])[0-4]\d", n) and (d := self.l.ler(n, "spl"))[:4] == b"SPL ":
                anim[(d[0x1C], d[0x25])][(struct.unpack_from("<I", d, 0x1E)[0], struct.unpack_from("<H", d, 0x22)[0])] += 1
        for m in O:
            d, t, nv = self.ler1(m["de"], "spl"), m["tipo"], m["nivel"]
            vaga = gm.livres(usados, ids, t, nv, range(49, 0, -1))  # de cima para baixo: o 975 pega de baixo para cima, e os numeros nao se mexem se ele voltar
            if not vaga:
                raise ValueError(f"sem numero livre para {m['pt']} ({'mago' if t == 1 else 'divina'} {nv})")
            eu = f"{'spwi' if t == 1 else 'sppr'}{nv}{vaga[0]:02d}"
            usados.add(eu)
            fs = m.get("muda", lambda x: x)(formas(d))
            if m.get("projetil_de"):  # o dela tem raio de 4,5 m; o da irma contra o Mal ja foi acertado para os 3 m do texto
                irma = self.ler1(m["projetil_de"], "spl")
                pro = struct.unpack_from("<H", irma, struct.unpack_from("<I", irma, 0x64)[0] + 0x26)[0]
                fs = [(*f[:4], pro, f[5]) for f in fs]
            if m.get("aviso"):  # a fala que sobe no texto do jogo, no numero desta instalacao
                w = self.ler1(m["aviso"], "itm")
                o = struct.unpack_from("<I", w, 0x6A)[0]
                ref = next(struct.unpack_from("<i", w, p + 4)[0] for p in range(o, len(w) - 47, 48) if struct.unpack_from("<H", w, p)[0] == 139)
                fs = [(*f[:5], [*f[5], gm.efeito(mn.e(139, ref, salva=1, resiste=1), nv, "")]) for f in fs]
            fs = [(*f[:5], [x[:0x14] + eu.encode().ljust(8, b"\0") + x[0x1C:] if x[0x14:0x1C] == b"@".ljust(8, b"\0") else x for x in f[5]]) for f in fs]
            icone = res(d[0x3A:0x42]).lower()
            livro, perg = icone[:-1] + "b", icone[:-1] + "a"
            if faltam := {icone, livro, *([perg] if t == 1 else [])} - icones:
                raise ValueError(f"{m['pt']}: a instalacao nao tem {sorted(faltam)}")
            proibe, an = anim[(t, m["escola"])].most_common(1)[0][0]
            if t == 2:
                proibe = struct.unpack_from("<I", d, 0x1E)[0]
            if any(len(x) != 48 for f in fs for x in f[5]):
                raise ValueError(f"{m['pt']}: efeito fora dos 48 bytes")
            b = bytearray(gm.spl(t, m["escola"], nv, icone, fs, m.get("marcas", struct.unpack_from("<I", d, 0x18)[0]), an, proibe, m["seg"]))
            for k in range(len(fs)):
                b[0x72 + 40 * k + 4:0x72 + 40 * k + 12] = livro.encode().ljust(8, b"\0")
            texto = gm.descricao(m, m["escola"], nv, fs[0][3])
            if m.get("esfera"):
                texto = texto.replace(f"Nível: {nv}\n", f"Nível: {nv}\nEsfera: {m['esfera']}\n", 1)
            self.por(eu + ".spl", bytes(b))
            self.fala(eu + ".spl", [("NAME1", m["pt"]), ("UNIDENTIFIED_DESC", texto)])
            marca = m.get("marca") or f"UVO_{m['de'].upper()}"
            self.dados.append(f"APPEND ~spell.ids~ ~{(2000 if t == 1 else 1000) + 100 * nv + vaga[0]} {marca}~ UNLESS ~{marca}~")
            self.feitas.append({"de": m["de"], "pt": m["pt"], "spl": eu, "tipo": t, "nivel": nv})
            if t == 1:
                self.feitas[-1]["perg"] = self.pergaminho(m, eu, m["escola"], nv, perg, bytes(b), texto)
        self.por(QUEDA + ".spl", gm.spl(4, 2, 1, "", [(1, 1, 100, 0, 189, [])]))
        for n in ("spwi299", "spwm188"):  # o original e o surto da magia selvagem tem o mesmo defeito
            d = self.ler1(n, "spl")
            self.por(n + ".spl", refeita(d, vaca(formas(d))))
        self.feitas += [dict(x, de=x["spl"], tipo=1) for x in PRONTOS]

    def imunes(self):
        """item que protege do original protege da copia"""
        novo = {f["de"]: f["spl"] for f in self.feitas if f["de"] != f["spl"]}
        for n in self.l.nomes("itm"):
            d = self.l.ler(n, "itm")
            if len(d) >= 0x72:
                fx = struct.unpack_from("<I", d, 0x6A)[0]
                for op, r in {(struct.unpack_from("<H", d, p)[0], res(d[p + 0x14:p + 0x1C])) for p in range(fx, len(d) - 47, 48)}:
                    if op in (206, 318) and r in novo:
                        self.dados.append(f"COPY_EXISTING ~{n}.itm~ ~override~\n  LPF CLONE_EFFECT INT_VAR match_opcode = {op} STR_VAR match_resource = ~{r}~ resource = ~{novo[r]}~ END\nBUT_ONLY")


    def trocadas(self):
        """quem o jogador recruta e sabia a versao velha passa a saber a nova; o pergaminho de lancar tambem"""
        novo = {f["de"]: f["spl"] for f in self.feitas if f["de"] in TROCAS}
        entram = quem_entra(self.l)
        for n in self.l.nomes("cre"):
            d = self.l.ler(n, "cre")
            if d[:4] == b"CRE " and dv(d) in entram:
                self.dados += [f"COPY_EXISTING ~{n}.cre~ ~override~\n  LPF uvo_troca STR_VAR de = ~{de}~ para = ~{para}~ END\nBUT_ONLY" for de, para in novo.items() if de in livro(d)]
        for n, de in PERGAMINHO_DE_LANCAR.items():
            self.dados.append(f"COPY_EXISTING ~{n}.itm~ ~override~\n  LPF uvo_lanca STR_VAR de = ~{de}~ para = ~{novo[de]}~ END\nBUT_ONLY")


def dv(d):
    return d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower()


def quem_entra(l):
    """nomes de script de quem pode entrar na equipe (PDIALOG.2DA)"""
    return {x.split()[0].lower() for x in l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:] if x.split()}


def livro(d):
    """{magias que a criatura sabe ou tem memorizadas}"""
    (o, n), (p, q) = struct.unpack_from("<II", d, 0x2A0), struct.unpack_from("<II", d, 0x2B0)
    return {res(d[b + 12 * k:b + 12 * k + 8]).lower() for b, c in ((o, n), (p, q)) for k in range(c)}


def conferir(jogo):
    l, erros = Leitor(jogo), []
    fs = json.loads((jogo / "univo_eet/ocultos/feitas.json").read_text(encoding="utf-8"))
    esconde = {x.split()[0].lower() for x in l.ler("hidespl", "2da").decode("latin-1").splitlines()[3:] if "1" in x.split()[1:]}
    vende = {n: {i for i, _, _ in ler_sto(d)[2]} for n in l.nomes("sto") if (d := l.ler(n, "sto"))[:8] == b"STORV1.0"}
    entram = quem_entra(l)
    for de in TROCAS:
        if de not in esconde:
            erros.append(f"{de}: a versao velha ainda se escolhe")
        erros += [f"{n}.cre: recrutavel ainda sabe {de}" for n in l.nomes("cre") if (d := l.ler(n, "cre"))[:4] == b"CRE " and dv(d) in entram and de in livro(d)]
    nova = {f["de"]: f["spl"] for f in fs}
    for n, de in PERGAMINHO_DE_LANCAR.items():
        d = l.ler(n, "itm")
        o, fx = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        if res(d[fx + 0x14:fx + 0x1C]).lower() != nova.get(de) or d[o + 0xC] != 1 or d[0x54:0x58] != l.ler(nova[de], "spl")[0x50:0x54]:
            erros.append(f"{n}: ainda lanca a versao velha")
    for f in fs:
        n, d = f["spl"], l.ler(f["spl"], "spl")
        if not d:
            erros.append(f"{n} ({f['pt']}): nao instalado")
            continue
        ho, hn, fx, _, gn = struct.unpack_from("<IHIHH", d, 0x64)
        if fx + 48 * (gn + sum(struct.unpack_from("<H", d, ho + 40 * k + 0x1E)[0] for k in range(hn))) > len(d):
            erros.append(f"{n} ({f['pt']}): arquivo truncado")
        if n in esconde or not 1 <= int(n[5:]) <= 50 or struct.unpack_from("<I", d, 0x34)[0] != f["nivel"] or int(n[4]) != f["nivel"]:
            erros.append(f"{n} ({f['pt']}): nao aparece na escolha")
        nome, desc = l.txt(struct.unpack_from("<i", d, 8)[0]), l.txt(struct.unpack_from("<i", d, 0x50)[0])
        if nome != f["pt"] or not desc.startswith(nome) or f"Nível: {f['nivel']}" not in desc:
            erros.append(f"{n} ({f['pt']}): nome ou descricao errados: {nome!r}")
        if f["tipo"] != 1:
            continue
        i = l.ler(f["perg"], "itm")
        fx = struct.unpack_from("<I", i, 0x6A)[0] if len(i) > 0x72 else 0
        ensina = [res(i[p + 0x14:p + 0x1C]) for p in range(fx, len(i) - 47, 48) if struct.unpack_from("<H", i, p)[0] == 147] if fx else []
        if ensina != [n] or not struct.unpack_from("<I", i, 0x34)[0]:
            erros.append(f"{f['perg']} ({f['pt']}): ensina {ensina}")
        erros += [f"{f['perg']} ({f['pt']}): sem loja no {j}" for j, ls in JOGOS.items() if not any(f["perg"] in vende.get(s, ()) for s in ls)]
    return fs, erros


def documento(jogo, arq):
    """escreve a lista de TODO feitico com nome e descricao que o jogador nao alcanca, cada um com o destino; devolve os sem destino"""
    sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
    import feiticos_iguais as fi  # noqa: PLC0415  a triagem e do univo-core (VEREDITO)
    l, m, tem, esconde, _, _ = fi.carregar(jogo)
    esc, alcancados, total = fi.escondidos(l, m, tem, esconde)
    livre = {f["de"]: f["spl"] for f in json.loads((jogo / "univo_eet/ocultos/feitas.json").read_text(encoding="utf-8"))}
    do975 = {"iw" + f["iwd"][2:]: f for f in json.loads((jogo / "univo_eet/magias_iwd2/feitas.json").read_text(encoding="utf-8"))}
    porque = {"cópia": "repete o nome de um que já se alcança: versão de criatura, item ou cena", "poder": "poder de criatura, item ou cena; não é feitiço de livro"}
    linhas, sem = collections.defaultdict(list), []
    for n, nome, _t, nv, c, motivo in esc:
        if n in livre:
            linhas["Liberados (componente 977)"].append(f"| {nome} (`{n}`) | {nv} | escolhe-se como `{livre[n]}` |")
        elif c in porque:
            linhas["Cópias e poderes"].append(f"| {nome} (`{n}`) | {nv} | {porque[c]} |")
        elif c == "P93" and (novo := do975.get(n)):
            linhas["Do Icewind Dale 2, refeitos pelo componente 975"].append(f"| {nome} (`{n}`) | {nv} | escolhe-se como {novo['pt']} (`{novo['spl']}`) |")
        elif c == "peça" and motivo:
            linhas["Peças internas"].append(f"| {nome} (`{n}`) | {nv} | {motivo} |")
        else:
            sem.append((n, nome, c))
    t = ["# Feitiços que ninguém alcançava (P155)", "", f"Gerado por `ferramentas/gerar_ocultos.py JOGO --doc`. De {total} arquivos com nome e descrição fora das listas de aprender, {alcancados} já se alcançam por classe, "
         f"kit, alto nível, domínio ou outro feitiço. Os outros {len(esc)} estão abaixo, um por um; sem destino: {len(sem)}.", "",
         "Já tinham número e só faltava aparecer ou vender: " + ", ".join(f"{x['pt']} (`{x['spl']}`)" for x in PRONTOS) + ".", ""]
    for k in ("Liberados (componente 977)", "Do Icewind Dale 2, refeitos pelo componente 975", "Peças internas", "Cópias e poderes"):
        t += [f"## {k}: {len(linhas[k])}", "", "| Feitiço | Nível no arquivo | Destino |", "|---|---|---|", *linhas[k], ""]
    arq.write_text("\n".join(t), encoding="utf-8")
    print({k: len(v) for k, v in linhas.items()}, "sem destino:", sem)
    return sem


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--doc", type=Path)
    a = ap.parse_args(argv)
    if a.doc:
        return int(bool(documento(a.jogo, a.doc)))
    if a.conferir:
        fs, erros = conferir(a.jogo)
        print(f"{len(fs)} feiticos liberados; erros: {len(erros)}", *erros, sep="\n  ")
        return int(bool(erros) or not fs)
    try:
        g = Ocultos(a.jogo)
        g.copias()
        g.imunes()
        g.trocadas()
        lojas = g.lojas()
    except ValueError as e:
        print("nada gravado:", e)
        return 2
    g.gravar()
    print(f"{len(g.feitas)} feiticos ({', '.join(f['spl'] for f in g.feitas)}), {lojas} lojas, em {g.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
