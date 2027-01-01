#!/usr/bin/env python3
"""provar_falha_e_pergaminho.py - P355 e P357, numa COPIA com o 2380: o furto que FALHA (pessoa e animal) e o pergaminho por SACERDOTE e LADRAO. (parise-linux, 01/01/2027)

Casca da provar_gestos.py da EET, que ja mostrou o furto que da certo e o pergaminho do mago: troca so a pericia, a vitima, a classe e o pergaminho. Nada da EET e editado.
  falha      ladrao com 0 de Punga contra vitimas com 200 de defesa: o dado e o do motor (UVPERICIAS_DADO so manda na punga em combate, da pericias.so)
  falha-antigo   o mesmo com um corpo do Baldur's Gate 1 (0x5600): ele nao tem pose de joelhos, so se curva
  cura       sacerdote, Curar Ferimentos Serios (scrl56, brilho 9): o diario diz que o pergaminho flutua, mas o anel amarelo o tapa (01/01/2027)
  sacerdote  sppr203c, com o mesmo brilho 14 da Armadura do mago: duas direcoes do pergaminho e depois da memoria
  ladrao     uvliber, que o proprio item libera ao ladrao e que tem conjuracao. Os de protecao (scrl07, 08, 09) saem na hora, sem conjurar: neles nao ha onde flutuar
  brilhos    um leitor e um pergaminho de cada brilho (0x22 da magia, 9 a 16), de lado: em qual deles o pergaminho se ve?
PC_GESTOS_SO=arquivo prova uma gestos.so de outro ramo no lugar da do lancador. Nunca compilar o ramo pelo caminho normal: a biblioteca de ~/.cache/eet-convidados e a do jogo do Rafael.
Uso: ~/.cache/eet-vaga.sh python3 provar_falha_e_pergaminho.py COPIA DESTINO PARTE[,PARTE...]     (~1 min cada, uma depois da outra)
Saida 0 = o diario da biblioteca viu o que devia; 1 = viu outra coisa; 2 = sem prova. O diario NAO sabe se o brilho tapou o pergaminho: isso so a folha.png diz
"""
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
BASE = Path.home() / ".cache/eet-prova-volta/base"
EQUIPE = Path.home() / "Jogos/_saves-do-windows/Baldur's Gate - Enhanced Edition/save/1 - Capítulo 1 - Morte De Gorion/000000007-(Rafael Parise)-Prólogo Começo"
DIRECOES = 2
# parte: (classe, corpo, pergaminho, magia dele)
LEITURAS = {"cura": (3, 0x6000, "scrl56", "sppr401"), "sacerdote": (3, 0x6000, "sppr203c", "sppr203"), "ladrao": (4, 0x6300, "uvliber", "spwi917")}
BRILHOS = [int(x) for x in os.environ.get("UV_BRILHOS", "9,10,11,12,13,14,15,16").split(",")]  # UV_BRILHOS=15 repete um so: a magia do brilho anterior pode deixar gente no lugar do pergaminho
COPIA_DE_SI = {"spwi703"}  # Projetar Imagem passa o comando a copia: os brilhos seguintes sairam sem ninguem lendo (01/01/2027)
FALHAS = {"falha": "0x6300", "falha-antigo": "0x5600"}
PARTES = (*FALHAS, *LEITURAS, "brilhos")
FURTOS = ("furta", "furta animal")


def leitura(pg, item, magia):
    """as fases do pergaminho da EET, com outro item, a mesma magia na memoria e so DIRECOES direcoes"""
    out, passos, ls = pg.pergaminho()
    sobra = [f"perg{d}" for d in range(DIRECOES, 4)]
    i = next(k for k, (_, x) in enumerate(out) if "'perg0 0.'" in x) - 2
    out = out[:i + 4 * DIRECOES] + out[i + 16:]
    out = [(ms, x.replace("scrl67", item).replace("ForceSpell(Myself,WIZARD_ARMOR)", f'ForceSpellRES("{magia}",Myself)')) for ms, x in out]
    ls = [l for l in ls if l[0][:-1] not in sobra]
    partes = re.split(r"(?=log:UVREF\.)", passos)
    return out, "".join(x for x in partes if not any(x.startswith(f"log:UVREF.{s}.") for s in sobra)), ls


def de_cada_brilho(l):
    """{brilho: (item, magia)}: o primeiro pergaminho de cada brilho com conjuracao de 5 ou mais, de preferencia dos que so valem em quem le"""
    achados = {}
    for n in sorted(l.nomes("itm")):
        b = l.ler(n, "itm")
        if not b or b[:4] != b"ITM " or struct.unpack_from("<H", b, 0x1C)[0] != 11 or not struct.unpack_from("<H", b, 0x68)[0]:
            continue
        h, fx = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<I", b, 0x6A)[0]
        quantos, primeiro = struct.unpack_from("<HH", b, h + 0x1E)
        for e in range(fx + 0x30 * primeiro, fx + 0x30 * (primeiro + quantos), 0x30):
            if struct.unpack_from("<H", b, e)[0] != 146 or struct.unpack_from("<I", b, e + 8)[0]:
                continue
            magia = b[e + 0x14:e + 0x1C].split(b"\0")[0].decode("latin1").lower()
            s = l.ler(magia, "spl")
            if s and magia not in COPIA_DE_SI and struct.unpack_from("<H", s, struct.unpack_from("<I", s, 0x64)[0] + 0x12)[0] >= 5 and b[h + 0xC] in (1, 5):
                achados.setdefault(struct.unpack_from("<H", s, 0x22)[0], []).append((b[h + 0xC] != 5, n.lower(), magia))
    return {g: min(achados[g])[1:] for g in BRILHOS if g in achados}


def brilhos(pg, itens):
    """uma leitura por brilho, de lado, onde o brilho fica longe do corpo"""
    out, ls = pg.COMECO + pg.equipa("staf01"), []
    for g, (item, _) in itens.items():
        out += [(500, pg.eu(f'GiveItemCreate("{item}",Myself,1,1,1)')), (300, pg.eu("Face(4)") + pg.VE), (1300, pg.eu(f'UseItem("{item}",Myself)')), (5900, f"uvLog('br{g}x 0.')"), (300, pg.eu("ClearActions()"))]
        ls.append([f"br{g}x{j}" for j in range(8)])
    passos = " ".join(f"log:UVREF.{x[0][:-1]}.0[.] " + " ".join(f"foto:{n} espera:.3" for n in x) for x in ls)
    return out + [(500, "uvLog('fim')")], passos + " log:UVREF.fim", ls


def folha_dos_brilhos(itens):
    def folha(pasta, destino, ls=None, **_):
        from PIL import Image, ImageDraw
        o, falta = Image.new("RGB", (8 * 300, len(ls) * 300)), 0
        for y, (l, (g, (item, magia))) in enumerate(zip(ls, itens.items())):
            for x, n in enumerate(l):
                f = Path(pasta) / f"{n}.png"
                if not f.is_file():
                    falta += 1
                    continue
                o.paste(Image.open(f).convert("RGB").crop((575, 295, 675, 395)).resize((300, 300), 0), (300 * x, 300 * y))
            ImageDraw.Draw(o).text((4, 300 * y + 4), f"brilho {g}: {item} ({magia})", fill="yellow")
        o.save(destino)
        return falta
    return folha


def julgar_brilhos(diario, quantos):
    do = sum("conjura do pergaminho" in x for x in diario)
    return (0 if do == quantos else 1 if do else 2), f"conjuracoes de pergaminho: {do} de {quantos}; se aparece, so a folha diz"


def julgar_leitura(diario):
    """diario = linhas do gestos.log. Certo: DIRECOES conjuracoes do pergaminho, que some em todas, e a da memoria sem ele"""
    do, some = sum("conjura do pergaminho" in x for x in diario), sum("some o pergaminho" in x for x in diario)
    sem = sum(bool(re.search(r" conjura, acao", x)) for x in diario)
    if not do and not sem:
        return 2, "SEM PROVA: ninguem conjurou"
    return int((do, some) != (DIRECOES, DIRECOES) or not sem), f"do pergaminho {do} de {DIRECOES}, sumiu {some}, da memoria sem pergaminho {sem}"


def julgar_falha(diario, virtude):
    """o gesto tem de sair nos dois furtos, e a virtude.so, que so conta furto que deu certo, nao pode ter contado nenhum"""
    if any(x.startswith("carteira") for x in virtude):
        return 2, "SEM PROVA: um furto deu certo"
    fez = {o: sum(x.endswith(f"oficio {o}") for x in diario) for o in FURTOS}
    return int(any(n != 1 for n in fez.values())), f"gesto no furto que falhou: {fez}"


def troca_biblioteca(lista, so):
    """a lista do LD_PRELOAD com a nossa no lugar da de mesmo nome"""
    novo = " ".join(so if Path(x).name == Path(so).name else x for x in lista.split())
    if so not in novo.split():
        raise SystemExit(f"{so}: o lancador nao liga nenhuma {Path(so).name} nesta copia")
    return novo


def outra_gestos(crash_eet, so):
    original = crash_eet.com_convidados

    def com_convidados(*a, **k):
        amb = original(*a, **k)
        return {**amb, "LD_PRELOAD": troca_biblioteca(amb.get("LD_PRELOAD", ""), so)}

    crash_eet.com_convidados = com_convidados


def preparar_falha(pg):
    gente, oficio, ficha = pg.gente, pg.oficio, pg.pericias

    def duros(l):
        out = {}
        for nome, b in gente(l).items():
            b = bytearray(b)
            b[0x6A] = 200
            out[nome] = bytes(b)
        return out

    def sem_punga(f, quem):
        b = bytearray(ficha(f, quem))
        b[0x6A] = 0
        return bytes(b)

    pg.gente, pg.pericias = duros, sem_punga
    pg.OFICIOS["falha"] = (4, pg.OFICIOS["ladrao"][1][:2])
    return oficio


def jogar(copia, destino, parte):
    import provar_gestos as pg
    if so := os.environ.get("PC_GESTOS_SO"):
        outra_gestos(pg.crash_eet, str(Path(so).resolve(strict=True)))
    destino = destino / parte
    comum = [str(copia), str(destino), "--base", str(BASE), "--equipe", str(EQUIPE), "--juntos", "1"]
    if parte in FALHAS:
        preparar_falha(pg)
        feito = pg.main([*comum, "--corpo", FALHAS[parte], "--oficios", "falha"])
    elif parte == "brilhos":
        itens = de_cada_brilho(pg.g.gm.Leitor(copia))
        novas = brilhos(pg, itens)
        pg.pergaminho, pg.folha = lambda: novas, folha_dos_brilhos(itens)
        feito = pg.main([*comum, "--corpo", "0x6200", "--pergaminho"])
    else:
        classe, corpo, item, magia = LEITURAS[parte]
        novas, ficha = leitura(pg, item, magia), pg.pn.ficha
        pg.pergaminho = lambda: novas
        pg.pn.ficha = lambda molde, c, niveis: ficha(molde, classe if c == 1 else c, niveis)
        feito = pg.main([*comum, "--corpo", hex(corpo), "--pergaminho"])
    diario = [x for f in destino.glob("gestos.log.*") for x in f.read_text(errors="replace").splitlines()]
    if not diario:
        print("SEM PROVA: a biblioteca nao entrou")
        return 2
    v = destino / "UVVIRTUDE_LOG.txt"
    if parte in FALHAS:
        s, linha = julgar_falha(diario, v.read_text(errors="replace").splitlines() if v.is_file() else [])
    else:
        s, linha = julgar_brilhos(diario, len(itens)) if parte == "brilhos" else julgar_leitura(diario)
    print(f"{parte}: {linha}")
    return s or (2 if feito and parte not in FALHAS else 0)


def main(argv=None):
    a = argv or sys.argv[1:]
    partes = a[2].split(",") if len(a) == 3 else []
    if not partes or set(partes) - set(PARTES):
        print(__doc__)
        return 2
    if len(partes) == 1:
        sys.path.insert(0, str(EET))
        return jogar(Path(a[0]).resolve(), Path(a[1]).resolve(), partes[0])
    # cada parte troca pecas da provar_gestos: processo novo para uma nao herdar as da outra
    saidas = {x: subprocess.run([sys.executable, __file__, a[0], a[1], x], check=False).returncode for x in partes}
    print("saidas:", saidas)
    return max(saidas.values())


if __name__ == "__main__":
    sys.exit(main())
