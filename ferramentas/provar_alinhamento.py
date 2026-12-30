#!/usr/bin/env python3
"""provar_alinhamento.py - P337, 2290 parte 14, em partida, numa COPIA: as adivinhacoes escrevem o alinhamento certo em quem devem (30/12/2026).

  visao     Visao Verdadeira do sacerdote: nove inimigos, um de cada alinhamento, cada um com o seu; quem e da equipe, quem nao e inimigo e quem segue invisivel (Nao Deteccao) ficam sem
  inimigo   a mesma, lancada por inimigo: ninguem ganha texto
  conhecer  a do mago e a do sacerdote em quem falha na salvaguarda: o texto certo; em quem passa: nada
O texto nao fica no save: na prova, os nove uval11NN.spl trocam o "escrever" (139) por uma marca de 5 min com o mesmo numero. Com --foto a cena roda com os de verdade, so para olhar.
Uso: python3 ferramentas/provar_alinhamento.py COPIA DESTINO [--por] [--foto] [--so-comparar]     ~1 min
  --por: a copia ainda nao tem a parte 14; ela e feita agora pelo WeiDU numa pasta temporaria e entra so durante a prova
Saida 0 = certo; 1 = diferente; 2 = falta prova.
"""
import argparse
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mini_weidu  # noqa: E402
import provar_detectar as d  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = q.E
NOMES = {0x11: 1102, 0x13: 1103, 0x12: 1104, 0x21: 1105, 0x22: 1106, 0x23: 1107, 0x31: 1108, 0x32: 1109, 0x33: 1110}
EQUIPE, NEM_AI, INIMIGO = {0x270: 2}, {0x270: 128}, {0x270: 255}
CLASSE = lambda k, n: {0x273: k, 0x234: n}  # noqa: E731
LADO = lambda a: {0x27B: a}  # noqa: E731
FALHA, PASSA = dict.fromkeys(range(0x54, 0x59), 40), dict.fromkeys(range(0x54, 0x59), 0)
NOVE = {f"uvqe{i}": a for i, a in enumerate(NOMES, 1)}
#       bicho: (ficha, efeitos permanentes)
GENTE = {n: (INIMIGO | LADO(a) | CLASSE(2, 5), ()) for n, a in NOVE.items()}
GENTE |= {"uvqs": (EQUIPE | LADO(0x11) | CLASSE(3, 12), ()), "uvqa": (EQUIPE | LADO(0x33) | CLASSE(1, 12), ()), "uvqn": (NEM_AI | LADO(0x13) | CLASSE(2, 5) | FALHA, ()), "uvqm": (NEM_AI | LADO(0x31) | CLASSE(2, 5) | FALHA, ()),
          "uvqp": (NEM_AI | LADO(0x33) | CLASSE(2, 5) | PASSA, ()), "uvqi": (INIMIGO | LADO(0x33) | CLASSE(2, 5), ((20, 0, 0), (69, 0, 0))), "uvqh": (INIMIGO | LADO(0x11) | CLASSE(3, 12), ()), "uvqz": (INIMIGO | LADO(0x33) | CLASSE(2, 5), ())}
DEPOIS = ("uvqh", "uvqz")  # nascem depois da primeira
SAVES = ("antes", "visao", "inimigo", "conhecer")
SO = dict.fromkeys(("uvqs", "uvqa", "uvqn", "uvqm", "uvqp", "uvqi"), 0)
QUER = {"antes": dict.fromkeys(NOVE, 0) | SO, "visao": {n: NOMES[a] for n, a in NOVE.items()} | SO, "inimigo": {"uvqz": 0, "uvqh": 0, "uvqs": 0, "uvqa": 0}, "conhecer": {"uvqn": 1103, "uvqm": 1108, "uvqp": 0}}
MAGIAS = ("spwi208", "sppr209", "sppr505", "uvba05a6")


def marca(spl):
    """o texto (139) vira a trava da Detectar o Mal (206) com o nome dele, por 5 min: fica no save"""
    b, o = bytearray(spl), len(spl) - 48
    assert struct.unpack_from("<H", b, o)[0] == 139
    s = struct.unpack_from("<I", b, o + 4)[0]
    struct.pack_into("<H", b, o, 206)
    struct.pack_into("<iI", b, o + 4, -1, 0)
    b[o + 0x0C] = 0
    struct.pack_into("<I", b, o + 0x0E, 300)
    b[o + 0x14:o + 0x1C] = f"UVAL{s}".encode()
    return bytes(b)


def feito(copia):
    mini_weidu.COPIA = copia
    l = Leitor(copia)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "a"
        t.mkdir()
        mini_weidu.instalar(t, "magias_alinhamento.tph", [(m, "spl") for m in MAGIAS if l.ler(m, "spl")])
        return {f.name: f.read_bytes() for f in (t / "override").iterdir()}


def fases():
    onde = d.lugares(GENTE)
    nasce = lambda *ns: " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{onde[n][0]}.{onde[n][1]}],0))') for n in ns)  # noqa: E731
    lanca = lambda n, m, alvo="Myself": E(f'ActionOverride("{n}",ReallyForceSpellRES("{m}",{alvo}))')  # noqa: E731
    s = lambda: E("SaveGame(1)")  # noqa: E731
    return [(800, "uvLog('comeca')"), (3000, nasce(*(n for n in GENTE if n not in DEPOIS))), (300, "uvLog('criados')"), (2000, s()), (1200, lanca("uvqs", "sppr505")), (1500, "uvLog('texto')"), (2500, s()),
            (3000, nasce(*DEPOIS)), (3500, lanca("uvqh", "sppr505")), (2500, s()), (2500, lanca("uvqa", "spwi208", '"uvqn"')), (2500, lanca("uvqa", "spwi208", '"uvqp"')), (3000, lanca("uvqs", "sppr209", '"uvqm"')),
            (300, "uvLog('conheceu')"), (2500, s()), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def escritos(f):
    """os textos que a ficha salva mostra ter recebido: o recurso das travas 206"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return sorted(s for s in NOMES.values() for z in range(o, o + 264 * n, 264) if struct.unpack_from("<I", f, z + 8)[0] == 206 and f[z + 0x28:z + 0x30].upper() == f"UVAL{s}".encode())


def presos(f):
    """o que e nosso e ficou na criatura sem ser a marca: o 177 permanente ficava, e a prova nao via"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return [struct.unpack_from("<I", f, z + 8)[0] for z in range(o, o + 264 * n, 264) if f[z + 0x28:z + 0x2C].upper() == b"UVAL" and struct.unpack_from("<I", f, z + 8)[0] != 206]


def julgar(saves):
    out = [(not (p := {n: presos(f) for n, f in vivos.items() if presos(f)}), f"{nome}: preso na criatura {p or 'nada'}") for (_, vivos), nome in zip(saves, SAVES)]
    for (_, vivos), nome in zip(saves, SAVES):
        for n, quer in QUER[nome].items():
            tem = escritos(vivos[n]) if n in vivos else None
            out.append((None if tem is None else tem == [quer] * bool(quer), f"{nome}: {n} {'sumiu' if tem is None else tem}; a regra da {quer or 'nada'}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--por", action="store_true")
    ap.add_argument("--foto", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        l, over, base = Leitor(a.copia), a.copia / "override", a.destino / "base"
        novos = feito(a.copia) if a.por else {}
        effs = {f"uval{s}.spl": novos.get(f"uval{s}.spl") or l.ler(f"uval{s}", "spl") for s in NOMES.values()}
        if not all(effs.values()):
            print("SEM PROVA: a copia nao tem a parte 14 do 2290; instale ou use --por")
            return 2
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
        arq = novos | {f"{n}.cre": bytes(q.bicho(molde, n, ficha, efs, None)) for n, (ficha, efs) in GENTE.items()}
        if not a.foto:
            arq |= {n: marca(b) for n, b in effs.items()}
        vigia = "log:UVREF.texto foto:visao log:UVREF.conheceu foto:conhecer log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
        for y in q.p.rodar(a.copia, a.destino, {"alin": fases()}, {"alin": vigia}, base=base, juntos=1, postos={over / n: b for n, b in arq.items()})["alin"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    if a.foto:
        print("fotos em", a.destino / "alin")
        return 0
    ss = d.ler_saves(a.destino / "alin")
    if len(ss) != len(SAVES):
        print(f"SEM PROVA: {len(ss)} saves de {len(SAVES)}")
        return 2
    fim = julgar(ss)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas de {len(fim)}")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
