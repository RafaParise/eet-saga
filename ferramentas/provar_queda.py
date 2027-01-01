#!/usr/bin/env python3
"""provar_queda.py - P401, em partida, numa COPIA: cair, pedir o titulo cedo demais, pagar e recuperar, pela regra da 2a edicao (o nivel fica, a experiencia se ajusta a do guerreiro daquele nivel)

  paladino     nivel 16: cai (RemovePaladinHood), segue no 16 com a experiencia cortada; pede o titulo (RegainPaladinHood, o das conversas) e ele espera; ganha experiencia e o titulo volta sozinho
  sobe         cai no 16, sobe ao 18 pela tabela do guerreiro, pede o titulo e ele espera (o 18 do paladino custa mais)
  ja-pode      nivel 9: cai sem perder nada, pois nao ha o que ajustar, e o pedido devolve o titulo na hora
  reputacao    patrulheiro no 16: a reputacao 2 o derruba; perdoado com ela baixa, o titulo espera; pagou, volta
  reputacao-p  o mesmo com o paladino: o motor original subia a reputacao e esquecia o titulo
O 2200 desta pasta e montado agora e entra so durante a prova; com --instalado a prova joga o que esta NA copia, sem por nada (2920, 01/01/2027). Tudo lido no save.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_queda.py COPIA DESTINO [--caso A,B] [--instalado] [--so-comparar]     (~1 min 30 s por caso, dois juntos)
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

E, eu, HUMANO = p.r.eval_, troca.eu, 110
PAL, PAT, SOBE = (6, troca.LB, 0x200, "Paladin"), (12, troca.NB, 0x400, "Ranger"), "SOBE"
XP = "AddXPObject(Player1,%d)"
# caso: (quem, nivel, experiencia da ficha, [(parada, acao, caido?, nivel, UVVIRTP, experiencia cortada?)])
CASOS = {
    "paladino": (PAL, 16, 2_200_000, [("antes", None, 0, 16, 0, 0), ("caiu", "Remove", 1, 16, 0, 1), ("cedo", "Regain", 1, 16, 1, 1), ("paga", XP % 200_000, 0, 16, 0, None)]),
    "sobe": (PAL, 16, 2_200_000, [("caiu", "Remove", 1, 16, 0, 1), ("dezoito", SOBE, 1, 18, 0, None), ("cedo", "Regain", 1, 18, 1, None)]),
    "ja-pode": (PAL, 9, 400_000, [("caiu", "Remove", 1, 9, 0, 0), ("volta", "Regain", 0, 9, 0, 0)]),
    "reputacao": (PAT, 16, 2_200_000, [("caiu", "ReputationSet(2)", 1, 16, 0, 1), ("cedo", "Regain", 1, 16, 2, 1), ("paga", XP % 200_000, 0, 16, 0, None)]),
    "reputacao-p": (PAL, 16, 2_200_000, [("caiu", "ReputationSet(2)", 1, 16, 0, 1), ("cedo", "Regain", 1, 16, 1, 1), ("paga", XP % 200_000, 0, 16, 0, None)]),
}


def heroi(caso):
    (classe, lado, _, _), nivel, xp, _ = CASOS[caso]
    b = bytearray(troca.heroi(can.BASE, classe, lado))
    o, n = struct.unpack_from("<II", b, 0x20)
    r = next(o + 352 * i for i in range(n) if struct.unpack_from("<H", b, o + 352 * i + 2)[0] == 0)
    c = struct.unpack_from("<I", b, r + 4)[0]
    struct.pack_into("<I", b, c + 0x18, xp)
    b[c + 0x234] = nivel
    return bytes(b)


def cortada(xp, proximo):
    """a da ficha, quando a que vale (110%) passa da do guerreiro daquele nivel"""
    vale = xp * HUMANO // 100
    return xp if vale < proximo else xp * (proximo - 1) // vale


def fases(caso):
    (_, _, _, hood), _, _, paradas = CASOS[caso]
    out = [(1500, "uvLog('comeca')"), (13000, "uvLog('entrou')")]
    for nome, acao, *_ in paradas:
        if acao == SOBE:
            out += [(1500, eu(XP % 250_000)), (900, "uvVai(0)"), (1500, "characterScreen:OnLevelUpButtonClick()"), (900, "createCharScreen:OnDoneButtonClick()"), (1200, "uvAnda()"), (1200, "uvAnda()"), (900, "uvVai(0)"), (1500, ""), (900, "e:SelectEngine(worldScreen)")]
        elif acao:
            out += [(300, eu(f"{acao}{hood}Hood()" if acao in ("Remove", "Regain") else acao))]
        out += [(9000, ""), (500, f"uvLog('foto {nome}')"), (4000, E("SaveGame(1)")), (500, f"uvLog('salvou {nome}')"), (5000, "")]
    return [*out, (500, "uvLog('fim')")]


def passos(caso):
    return " ".join(f"log:UVREF.foto.{n} foto:{caso}-{n} log:UVREF.salvou.{n} saves:{n},1" for n, *_ in CASOS[caso][3]) + " " + p.FIM


def ler(save):
    b, f = v.gam_de(save).read_bytes(), can.equipe(save)[1]
    o, n = struct.unpack_from("<II", b, 0x38)
    nomes = {b[o + 84 * i:o + 84 * i + 32].split(b"\0")[0].decode("latin1").upper(): struct.unpack_from("<i", b, o + 84 * i + 0x28)[0] for i in range(n)}
    return {"marca": struct.unpack_from("<I", f, 0x10)[0] & 0x600, "nivel": f[0x234], "xp": struct.unpack_from("<I", f, 0x18)[0], "p": nomes.get("UVVIRTP"), "reputacao": struct.unpack_from("<I", b, 0x54)[0] // 10}


def julgar(caso, lidos, proximo):
    """[(certo? ou None, texto)]; proximo(n): a experiencia do nivel n + 1 do guerreiro"""
    (_, _, marca, _), nivel, xp, paradas = CASOS[caso]
    out = []
    for nome, _, caido, quer, pede, corta in paradas:
        x = lidos.get(nome)
        if not x:
            out.append((None, f"{caso}, {nome}: sem o save"))
            continue
        out += [(x["marca"] == marca * caido, f"{caso}, {nome}: marca {x['marca']:#x}, esperada {marca * caido:#x} (reputacao {x['reputacao']})"), (x["nivel"] == quer, f"{caso}, {nome}: nivel {x['nivel']}, esperado {quer}"),
                (x["p"] == pede, f"{caso}, {nome}: perdao a espera {x['p']}, esperado {pede}")]
        if corta is not None:
            certa = cortada(xp, proximo(nivel)) if corta else xp
            out.append((x["xp"] == certa, f"{caso}, {nome}: experiencia {x['xp']}, esperada {certa}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--caso", default=",".join(CASOS))
    ap.add_argument("--instalado", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino, quais = a.copia.resolve(), a.destino.resolve(), a.caso.split(",")
    x = au.Auditoria(a.copia)
    if not a.so_comparar:
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {virtude.compilar(convidados.SO.with_name('virtude-queda.so'))}", UVVIRTUDE_LOG=str(a.destino) + ".virtude.txt")
        bases = {k: a.destino / f"base-{k}" for k in quais}
        for k in quais:
            shutil.rmtree(a.destino / k, ignore_errors=True)
            shutil.rmtree(bases[k], ignore_errors=True)
            shutil.copytree(can.BASE, bases[k])
            v.gam_de(bases[k]).write_bytes(heroi(k))
        r = p.rodar(a.copia, a.destino, {k: fases(k) for k in quais}, {k: passos(k) for k in quais}, base=bases, juntos=2, ganchos=g.GANCHOS, extra=d.GASTA + td.AJUDA + pc.AJUDA, postos=None if a.instalado else lambda: troca.novo(a.copia))
        print(*(f"{k}: {y}" for k in quais for y in r[k] if "ERRO" in y or "nao veio" in y), sep="\n")
    linhas = []
    for k in quais:
        lidos = {n: ler(s) for n, *_ in CASOS[k][3] if (q := a.destino / k / n).is_dir() and (s := v.ultimo(q))}
        linhas += julgar(k, lidos, lambda n: g.limiar(x, "FIGHTER", n + 1))
    for certo, texto in linhas:
        print({True: "certo    ", False: "ERRADO   ", None: "SEM PROVA"}[certo], texto)
    print(f"{sum(c is True for c, _ in linhas)} de {len(linhas)}")
    return 1 if any(c is False for c, _ in linhas) else 2 if any(c is None for c, _ in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
