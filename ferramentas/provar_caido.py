#!/usr/bin/env python3
"""provar_caido.py - P401, em partida, numa COPIA: quem perdeu o titulo segue como guerreiro, pela regra do livro (Player's Handbook, 2a edicao: "He is ever after a fighter [...] bound by the rules for fighters")

O heroi entra com a marca de caido ja na ficha, no nivel 9, com 2.500.000 de experiencia, e sobe de nivel pela tela do jogo. Cada caido tem o seu controle em pe, igual em tudo menos na marca:
  paladino, arqueiro          caidos: sobem pela tabela do guerreiro; o arqueiro veste placas, que o kit dele proibia
  paladino-em-pe, arqueiro-em-pe   nada muda: tabela do proprio titulo, e as placas continuam proibidas
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_caido.py COPIA DESTINO [--caso A,B] [--so-comparar]     (~1 min por caso, dois juntos)
Saida 0 = certo; 1 = diferente; 2 = falta prova.
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as au  # noqa: E402
import convidados  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_tela_dupla as td  # noqa: E402
import provar_troca as troca  # noqa: E402
import provar_volta as v  # noqa: E402
import virtude  # noqa: E402

E, eu, XP, HUMANO, PLACAS = p.r.eval_, troca.eu, 2_500_000, 110, "plat01"
# caso: (classe, alinhamento, kit, marca de caido, a linha da xplevel.2da que vale, veste as placas?)
CASOS = {
    "paladino": (6, troca.LN, 0x40000000, 0x200, "FIGHTER", None),
    "paladino-em-pe": (6, troca.LB, 0x40000000, 0, "PALADIN", None),
    "arqueiro": (12, troca.N, 0x40070000, 0x400, "FIGHTER", True),
    "arqueiro-em-pe": (12, troca.NB, 0x40070000, 0, "RANGER", False),
}


def heroi(caso):
    """o .gam da base com o protagonista deste caso"""
    classe, lado, kit, marca, _, _ = CASOS[caso]
    b = bytearray(troca.heroi(can.BASE, classe, lado))
    o, n = struct.unpack_from("<II", b, 0x20)
    r = next(o + 352 * i for i in range(n) if struct.unpack_from("<H", b, o + 352 * i + 2)[0] == 0)
    c = struct.unpack_from("<I", b, r + 4)[0]
    struct.pack_into("<I", b, c + 0x10, struct.unpack_from("<I", b, c + 0x10)[0] | marca)
    struct.pack_into("<I", b, c + 0x18, XP)
    struct.pack_into("<I", b, c + 0x244, kit)
    return bytes(b)


def esperado(x, linha):
    """o heroi e Humano, e a ficha dele mostra 110% da experiencia (componente 2460, aprovado em 31/12): visto na tela, 2.750.000"""
    return max(n for n in range(1, 41) if g.limiar(x, linha, n) <= XP * HUMANO // 100)


def fases(caso):
    out = [(1500, "uvLog('comeca')"), (9000, "uvLog('entrou')")]
    if CASOS[caso][5] is not None:
        out += [(900, eu(f'GiveItemCreate("{PLACAS}",Myself,1,0,0)')), (1500, eu(f'XEquipItem("{PLACAS}",Myself,SLOT_ARMOR,EQUIP)'))]
    return out + [(900, "uvVai(0)"), (900, "uvLog('registro')"), (1500, "characterScreen:OnLevelUpButtonClick()"), (900, "createCharScreen:OnDoneButtonClick()"), (1200, "uvAnda()"), (1200, "uvAnda()"), (900, "uvVai(0)"),
                  (900, "uvLog('subiu')"), (1500, ""), (900, "e:SelectEngine(worldScreen)"), (4000, E("SaveGame(1)")), (5000, "uvLog('salvou')"), (500, "uvLog('fim')")]


def passos(caso):
    return f"log:UVREF.registro foto:{caso}-antes log:UVREF.subiu foto:{caso}-depois log:UVREF.salvou saves:fim,1 " + p.FIM


def julgar(caso, lido, nivel):
    """[(certo? ou None, texto)]; lido: (nivel, marca de caido, itens vestidos) ou None"""
    if not lido:
        return [(None, f"{caso}: sem o save")]
    _, _, _, marca, linha, veste = CASOS[caso]
    out = [(lido[1] == marca, f"{caso}: marca de caido {lido[1]:#x}, esperada {marca:#x}"), (lido[0] == nivel, f"{caso}: nivel {lido[0]}, esperado {nivel} ({linha}, {XP * HUMANO // 100} de experiencia)")]
    if veste is not None:
        out.append(((PLACAS in lido[2]) == veste, f"{caso}: {'veste' if PLACAS in lido[2] else 'nao veste'} a armadura de placas"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino, quais = a.copia.resolve(), a.destino.resolve(), a.caso.split(",")
    x = au.Auditoria(a.copia)
    if not a.so_comparar:
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {virtude.compilar(convidados.SO.with_name('virtude-caido.so'))}", UVVIRTUDE_LOG=str(a.destino) + ".virtude.txt")
        bases = {}
        for k in quais:
            bases[k] = a.destino / f"base-{k}"
            shutil.rmtree(a.destino / k, ignore_errors=True)
            shutil.rmtree(bases[k], ignore_errors=True)
            shutil.copytree(can.BASE, bases[k])
            v.gam_de(bases[k]).write_bytes(heroi(k))
        r = p.rodar(a.copia, a.destino, {k: fases(k) for k in quais}, {k: passos(k) for k in quais}, base=bases, juntos=2, ganchos=g.GANCHOS, extra=d.GASTA + td.AJUDA + pc.AJUDA)
        print(*(f"{k}: {y}" for k in quais for y in r[k] if "ERRO" in y or "nao veio" in y), sep="\n")
    linhas = []
    for k in quais:
        s = v.ultimo(d_) if (d_ := a.destino / k / "fim").is_dir() else None
        y = troca.ler(s) if s else None
        linhas += julgar(k, y and (can.equipe(s)[1][0x234], y["caido"], set(y["vestidos"].values())), esperado(x, CASOS[k][4]))
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(c is True for c, _ in linhas)} de {len(linhas)}")
    return 1 if any(c is False for c, _ in linhas) else 2 if any(c is None for c, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
