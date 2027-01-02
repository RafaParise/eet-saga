#!/usr/bin/env python3
"""provar_arma_proibida.py - P68, numa COPIA: na classe dupla a arma que a classe nova nao usa fica com o personagem, mas nao entra na mao.

UVT0: guerreiro 8 com espada bastarda na mao e placas no corpo vira mago na tela do jogo; depois o MOUSE tenta por outra espada (nao pode) e uma adaga (pode).
UVT1: guerreiro 8 / mago 9, com a antiga ja de volta: a mesma espada tem de entrar.
Uso: python3 ferramentas/provar_arma_proibida.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--sem-depuracao] [--cheia]   (~1,5 min)
--cheia: so o UVT0, com as 16 vagas da mochila ocupadas: diz para onde foram as placas e a espada (foto mago.png mostra o chao). Saida 0 = nada se perdeu: o que nao coube esta no chao da area salva.
Saida 0 = a espada ficou na mochila do mago novo, a adaga entrou, a espada entrou no que ja recuperou a antiga, e nenhum item sumiu; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

ELMO, CORPO, ARMA, MOCHILA = 0, 1, 9, 21  # lugares da ficha no arquivo; ARMA e a 1a de 4, MOCHILA a 1a de 16
BASTARDA, LONGA, ADAGA, PLACAS = "SW1H01", "SW1H04", "DAGG01", "PLAT01"
ITENS = ({CORPO: PLACAS, ARMA: BASTARDA, MOCHILA: LONGA, MOCHILA + 1: ADAGA}, {MOCHILA: LONGA})
CHEIA = {CORPO: PLACAS, ARMA: BASTARDA, **{MOCHILA + i: ADAGA for i in range(16)}}
# os lugares na tela do inventario, pelo nome que o ui.menu lhes da: armas 1 e 2 (o mago so tem essas) e mochila
TELA = {**{ARMA + i: f"INVENTORY/weapon{i}" for i in range(2)}, **{MOCHILA + i: f"INVENTORY/group{i}" for i in range(16)}}


def com_itens(c, itens):
    """a ficha so com estes itens {lugar: arquivo}, identificados; a 1a arma na mao"""
    c = bytearray(c)
    lugares = [0xFFFF] * 38 + [0, 0]
    lista = b""
    for i, (lugar, nome) in enumerate(itens.items()):
        lugares[lugar] = i
        lista += struct.pack("<8s4HI", nome.encode(), 0, 1, 0, 0, 1)
    struct.pack_into("<3I", c, 0x2B8, len(c), len(c) + 80, len(itens))
    return bytes(c + struct.pack("<40H", *lugares) + lista)


def ler_itens(c):
    """{lugar: arquivo}"""
    so, io, n = struct.unpack_from("<3I", c, 0x2B8)
    return {lugar: c[io + 20 * i:io + 20 * i + 8].split(b"\0")[0].decode().upper()
            for lugar, i in enumerate(struct.unpack_from("<38H", c, so)) if i < n}


def fases():
    salva = r.eval_("SaveGame(1)")
    out = [(6000, salva), (1000, "e:SelectEngine(characterScreen)"), (1500, "Infinity_OnPortraitLClick(1)"),
           (2500, "uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()"), (1000, "createCharScreen:OnMenuButtonClick()"), (1200, f"uvEscolhe({t.MAGO})"),
           (1200, "Infinity_PopMenu() createCharScreen:OnDoneButtonClick() uvPasso('classe')")]
    out += [(1200, "uvAvanca()"), (1200, "uvPronto()")] * t.VOLTAS
    out += [(2500, "createCharScreen:OnDoneButtonClick() uvPasso('saiu')"), (1000, "e:SelectEngine(worldScreen)"), (6000, salva)]
    for i in range(2):
        out += [(1000, "e:SelectEngine(inventoryScreen)"), (16000, f"Infinity_OnPortraitLClick({i + 1})")]
    return out + [(1500, "e:SelectEngine(worldScreen)"), (6000, salva), (1000, "uvLog('fim')")]


def leva(de, para):
    """o mouse pega o item e larga no outro lugar; se o jogo recusar, o clique seguinte devolve ao lugar de origem"""
    return f"clique:{TELA[de]} espera:0.6 clique:{TELA[para]} espera:0.8 "


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    n = len(fases())
    s = 8 + 2 * t.VOLTAS + 2  # o save logo depois de virar mago
    x = v.ABRE + fase(1) + "saves:antes,1 " + fase(s) * 2 + "saves:virou,2 " + fase(s + 2) + "espera:1 foto:mago "
    x += leva(MOCHILA, ARMA + 1) + "foto:espada " + f"clique:{TELA[MOCHILA]} espera:0.6 foto:devolveu "
    x += leva(MOCHILA + 1, ARMA) + "foto:adaga "
    x += fase(s + 4) * 2 + "espera:1 foto:recuperou " + leva(MOCHILA, ARMA + 1) + "foto:espada2 "
    return (x + fase(n - 1) * 2 + "saves:depois,3 foto:fim").split()


def conferir(antes, virou, depois):
    """cada um = [itens de UVT0, itens de UVT1]"""
    ruim = []
    for i in range(2):
        for nome, x in (("ao virar mago", virou), ("depois do mouse", depois)):
            if sorted(x[i].values()) != sorted(antes[i].values()):
                ruim.append(f"UVT{i} {nome}: itens {sorted(antes[i].values())} -> {sorted(x[i].values())}")
    maos = [{x[i].get(ARMA + k) for k in range(4)} for x in (depois,) for i in range(2)]
    if LONGA in maos[0]:
        ruim.append("a espada proibida entrou na mao do mago novo")
    if ADAGA not in maos[0]:
        ruim.append("a adaga permitida nao entrou: o mouse nao funcionou, e a recusa da espada nao prova nada")
    if LONGA not in maos[1]:
        ruim.append("a espada nao entrou em quem ja recuperou a classe antiga")
    return ruim


def itens_do(pasta):
    s = v.ultimo(pasta)
    return [ler_itens(c) for _, c in v.criados(v.gam_de(s).read_bytes())] if s else []


def no_chao(save, nome):
    """quantas vezes o item aparece nas areas guardadas no save (BALDUR.SAV: nome, tamanhos e zlib de cada arquivo)"""
    b = next(p for p in save.iterdir() if p.name.upper() == "BALDUR.SAV").read_bytes()
    o, n = 8, 0
    while o < len(b):
        t = struct.unpack_from("<I", b, o)[0]
        area, c = b[o + 4:o + 4 + t].lower().rstrip(b"\0").endswith(b".are"), struct.unpack_from("<I", b, o + 8 + t)[0]
        o += 12 + t
        n += zlib.decompress(b[o:o + c]).upper().count(nome.encode()) if area else 0
        o += c
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-depuracao", action="store_true")
    ap.add_argument("--cheia", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == t.GUERREIRO)
        fs = (t.pura(ficha, t.GUERREIRO), d.caso(ficha, 7, d.k.GUERREIRO, d.SEM_KIT, (8, 9), 135001))
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, com_itens(c, i)) for c, i in zip(fs, (CHEIA, ITENS[1]) if a.cheia else ITENS)]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(r.MOTOR + t.GASTA + t.AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {**d.GANCHOS, "name 'CHARGEN_DUALCLASS'": "uvTick()"}).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos(), ["--sem-depuracao"] if a.sem_depuracao else [])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lidos = [itens_do(a.destino / "partida" / x) for x in ("antes", "virou", "depois")]
    if min(map(len, lidos)) < 2:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    for nome, x in zip(("antes", "virou", "depois"), lidos):
        print(nome, *x)
    if a.cheia:
        falta = sorted(set(lidos[0][0].values()) - set(lidos[1][0].values()))
        antes, virou = (v.ultimo(a.destino / "partida" / x) for x in ("antes", "virou"))
        sumiu = [x for x in falta if no_chao(virou, x) <= no_chao(antes, x)]
        print(f"mochila cheia: cairam no chao {falta}; sumiram {sumiu}")
        return int(bool(sumiu))
    ruim = conferir(*lidos)
    print(*ruim or ["a arma proibida ficou na mochila; a permitida e a de quem recuperou a classe antiga entraram"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
