#!/usr/bin/env python3
"""provar_troca.py - P182 e P333, em partida, numa COPIA: a conta de virtude muda o alinhamento do heroi, com a queda do titulo so quando a opcao dela esta ligada, a volta, e a opcao que desliga a troca (30/12/2026)

  paladino      leal e bom, de Carsomyr e Medalhao da Purificacao (este recusa neutro e mau): com a queda desligada vira neutro e NAO cai nem perde poder; ligada, como nasce, cai; volta ao bem e recupera; vira mau e cai; com a troca desligada nada muda; ligada outra vez, volta
  patrulheiro   neutro e bom: com a queda desligada vira neutro sem cair; ligada, cai; volta e recupera
  druida        neutro: vira bom sem perder nada (o jogo original so cobra de paladino e patrulheiro), e volta
Tudo lido no save: alinhamento, marca de caido (0x200 paladino, 0x400 patrulheiro), magias e poderes, itens vestidos. O que os itens fazem e escrito, nao julgado: o motor manda.
Uso: python3 ferramentas/provar_troca.py COPIA DESTINO [--caso paladino,patrulheiro,druida] [--por] [--so-comparar]     (~1 min 40 s por caso)
  --por: a copia tem o 2200 velho (troca desligada): o novo e montado agora com o WeiDU, em pasta temporaria, e entra so durante a prova
Saida 0 = certo; 1 = diferente; 2 = falta prova.
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_equilibrio as eq  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, eu = p.r.eval_, eq.eu
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
ROTEIROS = ("baldur", "baldur25", "bdbaldur")
LB, LN, LM, NB, N = 0x11, 0x12, 0x13, 0x21, 0x22  # leal e bom, leal e neutro, leal e mau, neutro e bom, neutro
TROCA, QUEDA = ("Infinity_SetINIValue('Univo Fala', '%s', %%d)" % x for x in ("Alinhamento Pelos Atos", "Queda do Titulo"))
# caso: (classe, alinhamento, [(item, casa)], [(parada, conta de virtude, opcao na tela, alinhamento esperado, marca de caido esperada)])
CASOS = {
    "paladino": (6, LB, [("sw2h10", "SLOT_WEAPON"), ("z1amulcm", "SLOT_AMULET")],
                 [("antes", None, None, LB, 0), ("semqueda", 12, QUEDA % 0, LN, 0), ("neutro", None, QUEDA % 1, LN, 0x200), ("volta", 16, None, LB, 0), ("mau", 5, None, LM, 0x200), ("desligada", 16, TROCA % 0, LM, 0x200), ("ligada", None, TROCA % 1, LB, 0)]),
    "patrulheiro": (12, NB, [], [("antes", None, None, NB, 0), ("semqueda", 11, QUEDA % 0, N, 0), ("neutro", None, QUEDA % 1, N, 0x400), ("volta", 16, None, NB, 0)]),
    "druida": (11, N, [], [("antes", None, None, N, 0), ("bom", 16, None, NB, 0), ("volta", 11, None, N, 0)]),
}


def heroi(base, classe, alinhamento):
    """o .gam da base com o protagonista nesta classe, nivel 9, e reputacao 12"""
    g = bytearray(v.gam_de(base).read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    r = next(o + 352 * i for i in range(n) if struct.unpack_from("<H", g, o + 352 * i + 2)[0] == 0)
    co, ct = struct.unpack_from("<II", g, r + 4)
    f = bytearray(pn.ficha(bytes(g[co:co + ct]), classe, (9, 0)))
    f[0x27B], f[0x272] = alinhamento, 1  # humano
    struct.pack_into("<I", f, 0x244, 0x40000000)  # sem kit
    struct.pack_into("<I", f, 0x10, struct.unpack_from("<I", f, 0x10)[0] & ~0x600)
    f[0x238:0x23E] = bytes([18, 0, 18, 18, 18, 18])  # forca (e a fracao), inteligencia, sabedoria, destreza, constituicao
    f[0x23E] = 18
    struct.pack_into("<II", g, r + 4, len(g), len(f))
    struct.pack_into("<I", g, 0x54, 120)
    return bytes(g) + bytes(f)


def sem_a_conta(baf):
    """o roteiro sem os blocos gerais do 2200 velho; quem soma na conta junto da reputacao fica"""
    blocos = re.split(r"(?m)(?<=^END\n)", baf.replace("\r\n", "\n"))
    return "".join(b for b in blocos if not ("UVVIRT" in b and "ReputationInc" not in b))


def novo(copia):
    """{arquivo da copia: bytes}: o 2200 de agora por cima da copia, feito pelo WeiDU dela numa pasta temporaria"""
    l = Leitor(copia)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for d in ("override", "lang/pt_BR", "m/lib"):
            (t / d).mkdir(parents=True)
        k = bytearray((copia / "chitin.key").read_bytes())
        struct.pack_into("<II", k, 8, 0, 0)
        (t / "chitin.key").write_bytes(k)
        shutil.copy(copia / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
        (t / "lang/en_US").symlink_to("pt_BR")
        for n in l.nomes("ids"):
            (t / f"override/{n}.ids").write_bytes(l.ler(n, "ids"))
        for n in ROTEIROS:
            (t / f"override/{n}.bcs").write_bytes(l.ler(n, "bcs"))
        (t / "override/xplevel.2da").write_bytes(l.ler("xplevel", "2da"))  # a volta do titulo pergunta por ela
        (t / "override/bddebug.dlg").write_bytes(l.ler("bddebug", "dlg"))  # o 2200 pula esta; sem conversa nenhuma o WeiDU para
        (t / "override/ui.menu").write_text(p.limpo((copia / "override/ui.menu").read_text(encoding="utf-8")), encoding="utf-8")
        w = [str(copia / "weidu"), "--game", ".", "--use-lang", "pt_BR", "--noautoupdate", "--no-exit-pause"]

        def weidu(*args):
            r = subprocess.run([*w, *args], cwd=t, capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=100)
            if r.returncode or "PARSE ERROR" in r.stdout or "FATAL" in r.stdout:
                sys.exit("WeiDU: " + r.stdout[-900:])
            return r.stdout
        (t / "WeiDU.log").touch()
        weidu("--out", "m", *[f"override/{n}.bcs" for n in ROTEIROS])
        for n in ROTEIROS:
            b = t / f"m/{n}.baf"
            b.write_text(sem_a_conta(b.read_text(encoding="utf-8", errors="surrogateescape")), encoding="utf-8", errors="surrogateescape")
        for n in ("virtude.tph", "virtude_troca.lua"):
            shutil.copy(LIB / n, t / "m/lib")
        (t / "m/lib/virtude_atos.tph").write_text("// as conversas ja estao na copia\n")
        (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + "".join(f"COMPILE ~m/{n}.baf~\n" for n in ROTEIROS) + "INCLUDE ~m/lib/virtude.tph~\n")
        assert "SUCCESSFULLY INSTALLED" in weidu("m/m.tp2", "--language", "0", "--skip-at-view", "--force-install", "0")
        out = {copia / f"override/{n}": (t / f"override/{n}").read_bytes() for n in (*(f"{r}.bcs" for r in ROTEIROS), "ui.menu", "m_uvtroc.lua")}
        return out | {copia / "lang/pt_BR/dialog.tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()}


def fases(caso):
    _, _, itens, paradas = CASOS[caso]
    out = [(1500, "uvLog('comeca')"), (13000, "uvLog('entrou')")]
    for i, onde in itens:
        out += [(700, eu(f'GiveItemCreate("{i}",Myself,1,0,0)')), (900, eu(f'XEquipItem("{i}",Myself,{onde},EQUIP)'))]
    for nome, conta, opcao, _, _ in paradas:
        faz = ([opcao] if opcao else []) + ([E(f'SetGlobal("UVVIRT","GLOBAL",{conta})')] if conta else [])
        out += [(3500 if opcao else 300, " ".join(faz[:1])), (9000, " ".join(faz[1:]))]
        out += [(500, f"uvLog('foto {nome} ' .. tostring(Infinity_GetScriptVarInt('UVVIRT')) .. ' ' .. tostring(Infinity_GetScriptVarInt('UVVIRTD')))"), (4000, E("SaveGame(1)")), (500, f"uvLog('salvou {nome}')"), (5000, "")]
    return [*out, (500, "uvLog('fim')")]


def passos(caso):
    return " ".join(f"log:UVREF.foto.{n} foto:{caso}-{n} log:UVREF.salvou.{n} saves:{n},1" for n, *_ in CASOS[caso][3]) + " " + p.FIM


def ler(save):
    f = can.equipe(save)[1]
    x = c.ler_cre(f)
    so, io = struct.unpack_from("<I", f, 0x2B8)[0], struct.unpack_from("<I", f, 0x2BC)[0]
    casas = struct.unpack_from("<38h", f, so)
    usa = {k: f[io + 20 * j:io + 20 * j + 8].split(b"\0")[0].decode("latin1").lower() for k, j in enumerate(casas) if j >= 0}
    return {"alinhamento": f[0x27B], "caido": struct.unpack_from("<I", f, 0x10)[0] & 0x600, "vestidos": {k: n for k, n in usa.items() if not 18 <= k <= 34}, "mochila": sorted(n for k, n in usa.items() if 18 <= k <= 34),
            "poderes": sorted(x["memo"])}


def julgar(caso, lidos):
    """[(certo? ou None, texto)]"""
    out, antes = [], lidos.get("antes")
    for nome, _, _, alinhamento, caido in CASOS[caso][3]:
        x = lidos.get(nome)
        if not x or not antes:
            out.append((None, f"{caso}, {nome}: sem o save"))
            continue
        out.append((x["alinhamento"] == alinhamento, f"{caso}, {nome}: alinhamento {x['alinhamento']:#x}, esperado {alinhamento:#x}"))
        out.append((x["caido"] == caido, f"{caso}, {nome}: marca de caido {x['caido']:#x}, esperada {caido:#x}"))
        perdeu, ganhou = sorted(set(antes["poderes"]) - set(x["poderes"])), sorted(set(x["poderes"]) - set(antes["poderes"]))
        if caso == "druida" or not caido:
            out.append((not perdeu, f"{caso}, {nome}: poderes e magias inteiros" + (f"; FALTAM {perdeu}" if perdeu else "")))
        else:
            print(f"  escrito  {caso}, {nome}: perdeu {perdeu or 'nada'}; ganhou {ganhou or 'nada'}")
        print(f"  escrito  {caso}, {nome}: vestidos {x['vestidos']}, mochila {x['mochila']}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", default=",".join(CASOS))
    ap.add_argument("--por", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.so_comparar and (not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada"):
        ap.error("so em copia _prova-*, nunca na congelada")
    quais, linhas = a.caso.split(","), []
    if not a.so_comparar:
        if not a.por and b"UVVIRTD" not in Leitor(a.copia).ler("baldur", "bcs"):
            print("SEM PROVA: a copia tem o 2200 velho, com a troca desligada; instale o novo ou use --por")
            return 2
        bases = {}
        for k in quais:
            shutil.rmtree(a.destino / k, ignore_errors=True)
            shutil.rmtree(a.destino / f"base-{k}", ignore_errors=True)
            shutil.copytree(can.BASE, a.destino / f"base-{k}")
            v.gam_de(a.destino / f"base-{k}").write_bytes(heroi(can.BASE, *CASOS[k][:2]))
            bases[k] = a.destino / f"base-{k}"
        r = p.rodar(a.copia, a.destino, {k: fases(k) for k in quais}, {k: passos(k) for k in quais}, base=bases, juntos=1, postos=(lambda: novo(a.copia)) if a.por else None)
        print(*(x for k in quais for x in r[k] if "ERRO" in x or "nao veio" in x), sep="\n")
    for k in quais:
        lidos = {n: ler(s) for n, *_ in CASOS[k][3] if (d := a.destino / k / n).is_dir() and (s := v.ultimo(d))}
        linhas += julgar(k, lidos)
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(x is True for x, _ in linhas)} de {len(linhas)}")
    return 1 if any(x is False for x, _ in linhas) else 2 if any(x is None for x, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
