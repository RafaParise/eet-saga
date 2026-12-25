#!/usr/bin/env python3
"""icones_certos.py - P121 da EET: tinge o ícone dos itens cujo texto diz uma cor que o desenho não mostra, e escreve o remendo que os liga.

O desenho é o do jogo: só a cor da parte citada muda, com a mesma luz e sombra. O ícone original fica como está (outros itens podem usá-lo); cada item ganha um nome novo.
A figura vestida acompanha: a tinta trocada é a do jogo mais perto da cor nova do ícone. Forma nova (espinhos, duas cabeças) não é daqui: é o P130, na versão 2.
Antes disso, devolve a tinta que outros mods apagaram: o "escudos mágicos brilham" do cdtweaks (10 #160) troca a tinta da face pelo brilho, e o NostalgiaPack (50) deixa partes sem tinta;
sem ela a parte sai branca e nem a janela de cores a pinta (visto em jogo em 25/12/2026: escudo vermelho com painéis brancos). O valor vem da cópia de antes do #160 ou do jogo comprado; o brilho fica.
O PLAT24 não é tingido: recebe de volta o ícone vermelho que tem no Baldur's Gate 1 comprado.
Uso: python3 icones_certos.py JOGO SAIDA --originais BG1 BG2 IWD [--folha PNG]    escreve SAIDA/*.BAM (arte comprada: fora do git) e o icones_certos.tph em SAIDA/../lib (ou em SAIDA)
Saída 0 = todos gerados; 1 = faltou item, ícone ou a parte a tingir; 2 = uso errado"""
import argparse
import struct
import sys
from collections import Counter
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from estocada_antiga import Bam, escrever  # noqa: E402  (põe a pasta ferramentas da EET no caminho)

import cobertura_bonecos as cob  # noqa: E402
import cor_e_figura as cf  # noqa: E402
import texto_e_desenho as te  # noqa: E402

# escuro, meio, claro
FERRO_VERMELHO = (40, 6, 6), (150, 28, 24), (240, 130, 110)
OURO_VERMELHO = (62, 26, 8), (205, 135, 45), (255, 215, 130)
ACO_PRETO = (6, 6, 9), (36, 36, 42), (120, 120, 132)
FERRO_PRETO = (8, 8, 10), (42, 42, 46), (122, 122, 128)
FERRUGEM_PRETA = (8, 7, 7), (44, 38, 36), (124, 104, 92)
LAPIS_LAZULI = (10, 16, 60), (38, 70, 170), (150, 185, 250)
GELO = (34, 66, 100), (135, 190, 225), (236, 250, 255)
BRANCO_LUAR = (84, 94, 112), (208, 216, 228), (255, 255, 255)
BRANCO_OSSO = (70, 66, 58), (214, 209, 196), (255, 254, 246)
# partes da figura: 5 é a lâmina ou a cabeça da arma (80% da espada) e a face do escudo; 0 é o metal da guarda.
# item: (ícone novo, por quê, onde tinge, cores, partes da figura que recebem a tinta). u vai de 0 (canto de baixo à esquerda) a 1 (de cima à direita)
TABELA = {
    "Z0SHLDRF": ("IUVPRESA", "escudo de ferro vermelho, a cabeça do dragão do mesmo metal", lambda p: p["l"] >= 0, FERRO_VERMELHO, (0, 2, 5)),  # com a tinta 94 (do vermelho ao creme) o escudo saía branco em jogo (EET, 25/12)
    "Z0SWDBRC": ("IUVCAOS", "lâmina de ouro vermelho com bordas de prata", lambda p: (p["u"] < 0.68) & (p["l"] < 82), OURO_VERMELHO, (5,)),
    "Z5DAGGLT": ("IUVLAMIA", "lâmina de aço preto", lambda p: p["u"] > 0.47, ACO_PRETO, (5,)),
    "Z0MACEAR": ("IUVLAPIS", "esfera de lápis-lazúli", lambda p: p["u"] > 0.62, LAPIS_LAZULI, (5,)),
    "Z0AX2HBD": ("IUVMORTE", "enorme lâmina de ferro preto", lambda p: (p["u"] > 0.4) & (p["c"] < 16), FERRO_PRETO, (0, 5)),
    "IDREAVER": ("IUVNEVE", "arma de gelo, só o cabo é de metal", lambda p: p["u"] < 0.68, GELO, ()),
    "Z0AX1H79": ("IUVGELO", "machado de gelo", lambda p: (p["c"] > 14) & (p["h"] > 65) & (p["h"] < 115) & (p["l"] > 18), GELO, (0, 5)),
    "Z0SHLDBU": ("IUVOURIC", "ferro preto enferrujado", lambda p: p["l"] >= 0, FERRUGEM_PRETA, (0, 2, 5)),
    "Z0SPER93": ("IUVLANCA", "lança de gelo", lambda p: (p["c"] > 9) & (p["h"] > 140) & (p["h"] < 260), GELO, (5,)),
    "Z4AX1HAI": ("IUVAURIL", "feito inteiramente de gelo", lambda p: p["l"] >= 0, GELO, (0, 4, 5)),
    "Z0SWDL09": ("IUVLUA", "lâmina de um material branco pálido", lambda p: p["u"] < 0.74, BRANCO_LUAR, (5,)),
    "Z1SHLDKD": ("IUVPEIXE", "escudo de cor branca, da cabeça de um peixe gigante", lambda p: p["l"] >= 0, BRANCO_OSSO, (0, 2, 5)),
}
# o ícone está certo e a figura não: {lugar: tinta}
SO_TINTA = {
    "BLUN23": ("clava de osso: a tinta do Baldur's Gate II", {0x10: 223, 0x14: 222, 0x15: 222}),
    "Z5HAMMDA": ("martelo de aço cinzento, como no ícone", {0x15: 30}),
    "Z5SHLDFO": ("escudo de aço cinzento, como no ícone", {0x20: 30, 0x22: 30, 0x25: 30}),
}
DE_VOLTA = {"PLAT24": ("CDUNB116", "armadura vermelha e preta: o ícone do Baldur's Gate 1")}
LONGE = 25  # os extremos da figura contra os da cor pedida: as tintas boas ficam até 20, a do escudo que saía branco dava 34
ACEITO = {"Z0MACEAR": "o claro da tinta 122 é azul mais forte que o do ícone, da mesma cor; as outras tintas azuis erram o meio"}  # 27,5
MINIMO = 0.12  # fatia do desenho abaixo da qual a escolha da parte falhou


def medidas(rgb, ys, xs):
    lab = np.array([cf.lab(tuple(int(v) for v in x)) for x in rgb])
    y, x = (ys - ys.min()) / max(np.ptp(ys), 1), (xs - xs.min()) / max(np.ptp(xs), 1)
    return {"l": lab[:, 0], "c": np.hypot(lab[:, 1], lab[:, 2]), "h": np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360, "u": (x + 1 - y) / 2}


def tinge(d, onde, cores):
    """(BAM novo, fatia tingida, cor média da parte): a luz de cada ponto escolhe o lugar dele entre o escuro e o claro da cor nova"""
    b = Bam(d)
    pal = np.frombuffer(b.paleta, np.uint8).reshape(-1, 4)[:, 2::-1]
    novos, tudo, meios, fatia = [], [], [], []
    for q, cx, cy in b.quadros:
        ys, xs = np.nonzero((q != b.transp) & (q != 1) & (pal[q].astype(int).sum(2) > 36))  # fora o contorno e a sombra, que em alguns é quase preta
        im = pal[q].copy()
        if len(ys):
            m = medidas(im[ys, xs], ys, xs)
            s = onde(m)
            fatia.append(s.mean())
            if s.any():
                a, z = np.percentile(m["l"][s], (3, 97))
                t = ((m["l"][s] - a) / max(z - a, 1)).clip(0, 1)
                cor = np.stack([np.interp(t, (0, 0.5, 1), [c[i] for c in cores]) for i in range(3)], 1).round().astype(np.uint8)
                im[ys[s], xs[s]] = cor
                meios.append(cor.mean(0))
        novos.append((im, q == b.transp, q == 1, cx, cy))
        tudo.append(im[(q != b.transp) & (q != 1)])
    unicas, conta = np.unique(np.concatenate(tudo), axis=0, return_counts=True)
    if len(unicas) > 254:
        unicas = unicas[np.argsort(-conta)[:254]]
    paleta = np.zeros((256, 4), np.uint8)
    paleta[0] = (0, 255, 0, 0)  # 0 = transparente, 1 = sombra: a convenção dos ícones do jogo
    paleta[2:2 + len(unicas), :3] = unicas[:, ::-1]
    qs = []
    for im, vazio, sombra, cx, cy in novos:
        i = np.abs(im[:, :, None].astype(int) - unicas[None, None].astype(int)).sum(3).argmin(2).astype(np.uint8) + 2
        i[sombra], i[vazio] = 1, 0
        qs.append((i, cx, cy))
    return escrever(qs, b.ciclos, paleta.tobytes(), 0), float(max(fatia or [0])), tuple(np.mean(meios, 0)) if meios else None


def tinta_perto(graus, cor):
    """a tinta do jogo cujo tom do meio fica mais perto da cor; a 255 fica fora: item nenhum a usa e o motor trata 0xFF como 'tudo'"""
    alvo = cf.lab(cor)
    return min(range(min(len(graus), 255)), key=lambda k: sum((a - b) ** 2 for a, b in zip(cf.lab(tuple(np.mean(graus[k][3:9], 0))), alvo)))


def extremos(cores, figura, graus, tintas):
    """(quanto, "claros" ou "escuros") entre a cor pedida (escuro, meio, claro) e o que a tinta põe nas partes 0, 2 e 5 da figura; None = nada a comparar.
    A média engana: uma tinta que vai do vermelho ao creme tem o meio certo e o claro branco"""
    pedida = Counter(tuple(int(np.interp(x / 11, (0, 0.5, 1), [c[i] for c in cores])) for i in range(3)) for x in range(12))
    posta = Counter()
    for (parte, tom), n in figura.items():
        if parte in (0, 2, 5) and parte in tintas:
            posta[tuple(graus[tintas[parte] % len(graus)][tom])] += n
    return cf.tons(cf.resume(pedida), cf.resume(posta))


APAGA = "weidu_external/cdtweaks/backup/160"  # a cópia do WeiDU de antes do "escudos mágicos brilham"
MEU = "univo_eet/backup/1110"  # a de antes deste remendo: tingir o ícone já tingido muda a cor e pode não achar a parte
VISIVEL = 0.1  # fatia da figura abaixo da qual a parte não conta


def com_tintas(b, novas, op=7):
    """o item com um efeito 7 (ou o 9, do brilho) por lugar de `novas`, na frente dos que valem com ele vestido, o último primeiro; é onde o WeiDU põe"""
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    ps = [of + 48 * i for i in range(ini, ini + n)]
    fica = [b[p:p + 48] for p in ps if not (struct.unpack_from("<H", b, p)[0] == op and struct.unpack_from("<I", b, p + 8)[0] in novas)]
    fica[:0] = [struct.pack("<HBBIIBBIBB", op, 1, 0, t, lugar, 2, 0, 0, 100, 0) + bytes(28) for lugar, t in sorted(novas.items(), reverse=True)]
    c = bytearray(b[:of + 48 * ini] + b"".join(fica) + b[of + 48 * (ini + n):])
    struct.pack_into("<H", c, 0x70, len(fica))
    for h in range(struct.unpack_from("<H", b, 0x68)[0]):  # os efeitos de cada ataque vêm depois: o índice anda junto
        p = struct.unpack_from("<I", b, 0x64)[0] + 56 * h + 0x20
        i = struct.unpack_from("<H", b, p)[0]
        if i >= ini + n:
            struct.pack_into("<H", c, p, i + len(fica) - n)
    return bytes(c)


def cor_do_brilho(graus, tinta):
    """o valor do efeito 9 que o "escudos mágicos brilham" dá a uma tinta: o quinto tom dela"""
    r, g, b = graus[tinta % len(graus)][4]
    return r << 8 | g << 16 | b << 24


def brilhos_novos(b, tintas, graus):
    """{lugar com a velocidade: cor} do brilho que ainda pulsa na cor velha do lugar que muda de tinta. O escudo vermelho pulsava para o creme (foto de 25/12/2026).
    Só o brilho calculado da tinta velha; o que o autor do item escolheu fica"""
    velhas = cf.tintas(b)
    return {onde: cor_do_brilho(graus, tintas[k]) for op, v, onde, _a, _d in cf.brilhos(b)
            if op == 9 and (k := onde & 0xFF) in tintas and velhas.get(k) not in (None, tintas[k]) and v & 0xFFFFFFFF == cor_do_brilho(graus, velhas[k])}


def faltantes(j, originais, antes, visivel=VISIVEL):
    """{item: {lugar: tinta}} da tinta que algum mod apagou de uma parte que se vê. `antes` = {ITEM: arquivo de antes do #160}.
    Escudo com brilho e sem tinta no mesmo lugar: apagada, venha de que mod vier. Fora isso, só a parte que o comprado pinta, se nenhum comprado for igual ao item de hoje"""
    out = {}
    for n in sorted(j.itens):
        v = j.item(n)
        if not v["letras"] or v["tudo"] or not (fig := j.arte.desenho(f"WPL{v['letras']}INV", None)):
            continue
        b = j.j.pega(n, cob.ITM)
        lugar = cf.LUGAR[cf.classe(int.from_bytes(b[0x1C:0x1E], "little"))] << 4
        soma, por = sum(fig[0].values()), Counter()
        for (q, _tom), k in fig[0].items():
            por[q] += k
        vazias = {q for q, k in por.items() if q not in v["partes"] and k >= visivel * soma}
        if not vazias:
            continue
        la = [w for o in originais if n in o.itens and (w := o.item(n))["letras"] == v["letras"]]
        novas = {}
        for q in sorted(vazias):
            if any(op == 9 and onde & 0xFF == lugar | q for op, _v, onde, _a, _d in cf.brilhos(b)):
                de_antes = cf.tintas(antes[n]).get(lugar | q) if n in antes else None
                valores = [de_antes, *(w["partes"].get(q) for w in la)]
            elif any(w["partes"] == v["partes"] for w in la):
                continue
            else:
                valores = [w["partes"].get(q) for w in la]
            if (t := next((x for x in valores if x is not None), None)) is not None:
                novas[lugar | q] = t
        if novas:
            out[n] = novas
    return out


def guardados(pasta):
    return {p.stem.upper(): p.read_bytes() for p in pasta.glob("*") if p.suffix.lower() == ".itm"}


def faces(novas):
    """WeiDU: tira antes de pôr, para aplicar duas vezes não dobrar o efeito"""
    t = ["// A tinta que outros mods apagaram; o brilho fica. Vem primeiro: as trocas de baixo contam com ela."]
    for n, cores in sorted(novas.items()):
        t.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{n}.itm~ BEGIN\n  COPY_EXISTING ~{n}.itm~ ~override~" + "".join(
            f"\n    LPF DELETE_EFFECT INT_VAR check_globals = 1 check_headers = 0 match_opcode = 7 match_parameter2 = {k} END" for k in sorted(cores)) + "".join(
            f"\n    LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 probability1 = 100 parameter1 = {v} parameter2 = {k} END" for k, v in sorted(cores.items())) + "\n  BUT_ONLY\nEND")
    return "\n".join(t) + "\n"


def remendo(trocas, novas=()):
    """WeiDU: [(item, ícone, motivo, {lugar: tinta}[, {lugar com a velocidade: cor do brilho}])]"""
    t = ["// Gerado por icones_certos.py; não editar à mão. O ícone (e a tinta da figura) mostra a cor que o texto do item diz (P121).",
         "// Antes de instalar: python3 icones_certos.py JOGO PASTA_DO_MOD/icones --originais BG1 BG2 IWD   (os BAM são arte comprada: fora do git)",
         "ACTION_IF !DIRECTORY_EXISTS ~%MOD_FOLDER%/icones~ BEGIN\n  FAIL ~icones_certos: rode antes o icones_certos.py; falta a pasta %MOD_FOLDER%/icones~\nEND"]
    for item, ic, porque, tintas, *brilho in trocas:
        linhas = "".join(f"\n    LPF ALTER_EFFECT INT_VAR check_globals = 1 check_headers = 0 match_opcode = 7 match_parameter2 = {k} parameter1 = {v} END" for k, v in sorted(tintas.items()))
        linhas += "".join(f"\n    LPF DELETE_EFFECT INT_VAR check_globals = 1 check_headers = 0 match_opcode = 9 match_parameter2 = {k} END"
                          f"\n    LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 9 target = 1 timing = 2 probability1 = 100 parameter1 = {v if v < 1 << 31 else f'(0 - {(1 << 32) - v})'} parameter2 = {k} END"
                          for b in brilho for k, v in sorted(b.items()))  # não com ALTER_EFFECT: ele ignora valor negativo sem avisar
        copia, liga = (f"  COPY ~%MOD_FOLDER%/icones/{ic}.BAM~ ~override~\n", f"\n    WRITE_ASCII 0x3a ~{ic}~ #8") if ic else ("", "")
        t.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{item}.itm~ BEGIN // {porque}\n{copia}  COPY_EXISTING ~{item}.itm~ ~override~{liga}{linhas}\n  BUT_ONLY\nEND")
    return "\n".join(t[:3]) + "\n" + (faces(novas) if novas else "") + "\n".join(t[3:]) + "\n"


def gerar(pasta, originais, ferramentas):
    """({ícone: BAM}, trocas, falhas, tintas devolvidas)"""
    lidos, trocas, falhas = {}, [], []
    from lojas_itens import Leitor
    l, l1 = Leitor(pasta), Leitor(originais[0])
    jogo = te.Jogo(cob.Jogo(pasta, ferramentas))
    arte, graus = jogo.arte, jogo.arte.graus
    meus = guardados(pasta / MEU)  # com este remendo já instalado, tudo se decide pelo item de antes dele; senão as faces pareciam prontas e saíam do remendo
    pega = jogo.j.pega
    jogo.j.pega = lambda n, t: meus[n] if t == cob.ITM and n in meus else pega(n, t)
    novas = faltantes(jogo, [te.Jogo(cob.Jogo(p, ferramentas)) for p in originais], guardados(pasta / APAGA))
    print(f"{len(novas)} itens recebem de volta a tinta apagada")
    for item, (ic, porque, onde, cores, partes) in TABELA.items():
        b = meus.get(item) or l.ler(item.lower(), "itm")
        if b and b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper() == ic:
            b = None
        d = b and l.ler(b[0x3A:0x42].split(b"\0")[0].decode("latin1").lower(), "bam")
        if not d:
            falhas.append(f"{item}: sem item ou ícone (ou já remendado, sem a cópia de antes em {MEU})")
            continue
        b = com_tintas(b, novas.get(item, {}))
        lidos[ic], fatia, cor = tinge(d, onde, cores)
        if fatia < MINIMO:
            falhas.append(f"{item}: só {fatia:.0%} do desenho foi tingido")
        classe = cf.classe(int.from_bytes(b[0x1C:0x1E], "little"))
        lugar = cf.LUGAR[classe] << 4
        tintas = {lugar | p: tinta_perto(graus, cor) for p in partes if lugar | p in cf.tintas(b)}
        figura = arte.desenho(f"WPL{cob.pedidos(b)[1]}INV", None)
        if figura and (e := extremos(cores, figura[0], graus, cf.das_partes({**cf.tintas(b), **tintas}, classe))) and e[0] > LONGE and item not in ACEITO:
            falhas.append(f"{item}: os tons {e[1]} da figura são de outra cor ({e[0]}, limite {LONGE})")
        trocas.append((item, ic, porque, tintas, brilhos_novos(b, tintas, graus)))
        print(f"{item:9} {ic:9} {fatia:4.0%} tingido, tinta da figura {({hex(k): v for k, v in tintas.items()}) or 'a de hoje'}")
    for item, (ic, porque) in DE_VOLTA.items():
        d = l1.ler(ic.lower(), "bam")
        if not d or not l.ler(item.lower(), "itm"):
            falhas.append(f"{item}: sem item ou sem o ícone {ic} no BG1")
            continue
        lidos[ic] = d
        trocas.append((item, ic, porque, {}))
        print(f"{item:9} {ic:9} de volta do BG1")
    for item, (porque, tintas) in SO_TINTA.items():
        b = meus.get(item) or l.ler(item.lower(), "itm")
        b = b and com_tintas(b, novas.get(item, {}))
        if not b or not set(tintas) <= set(cf.tintas(b)):
            falhas.append(f"{item}: sem item ou sem a tinta a trocar")
            continue
        trocas.append((item, "", porque, tintas, brilhos_novos(b, tintas, graus)))
        print(f"{item:9} só a tinta da figura")
    return lidos, trocas, falhas, novas


def desenha(b, k=None):
    from PIL import Image
    k = max(range(len(b.quadros)), key=lambda i: b.quadros[i][0].size) if k is None else k
    q = b.quadros[k][0]
    pal = np.frombuffer(b.paleta, np.uint8).reshape(-1, 4)[:, 2::-1]
    im = pal[q].copy()
    im[q == b.transp] = (120, 120, 130)
    return Image.fromarray(im)


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--originais", type=Path, nargs=3, required=True, metavar=("BG1", "BG2", "IWD"))
    ap.add_argument("--ferramentas", type=Path, default=AQUI)
    ap.add_argument("--folha", type=Path)
    a = ap.parse_args(argv)
    for p in (a.jogo, *a.originais):
        if not (p / "chitin.key").is_file():
            ap.error(f"{p} não tem chitin.key")
    feitos, trocas, falhas, novas = gerar(a.jogo, a.originais, a.ferramentas)
    a.saida.mkdir(parents=True, exist_ok=True)
    for n, d in feitos.items():
        (a.saida / f"{n}.BAM").write_bytes(d)
    lib = a.saida.resolve().parent / "lib"  # dentro de JOGO/univo_eet o remendo vai para a lib dele; fora, ao lado dos BAM
    ((lib if lib.is_dir() else a.saida) / "icones_certos.tph").write_text(remendo(trocas, novas), encoding="utf-8")
    if a.folha:
        from PIL import Image, ImageDraw
        from lojas_itens import Leitor
        trocas = [x for x in trocas if x[1]]
        l, im = Leitor(a.jogo), Image.new("RGB", (560, 200 * len(trocas)), (120, 120, 130))
        for i, (item, ic, porque, _t) in enumerate(trocas):
            velho = l.ler(l.ler(item.lower(), "itm")[0x3A:0x42].split(b"\0")[0].decode("latin1").lower(), "bam")
            for j, d in enumerate((velho, feitos[ic])):
                x = desenha(Bam(d))
                im.paste(x.resize((x.width * 170 // max(x.size), x.height * 170 // max(x.size)), Image.NEAREST), (10 + 280 * j, 200 * i + 22))
            ImageDraw.Draw(im).text((4, 200 * i + 4), f"{item}: {porque}", fill=(255, 255, 0))
        im.save(a.folha)
    print(f"{len(feitos)} ícones, {len(falhas)} falhas", *falhas, sep="\n")
    return int(bool(falhas))


if __name__ == "__main__":
    sys.exit(main())
