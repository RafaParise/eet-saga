#!/usr/bin/env python3
"""provar_furtividade.py - P328 (EET), numa COPIA: quanto valem Esconder-se e Silencio no MOTOR, contados dado a dado? (univo-core, 29/12/2026)

Cinco ladroes iguais (mesma ficha, humano, Destreza 15, sem item), no mesmo lugar e na mesma hora; so as duas pericias mudam. Uma criatura neutra
manda esconder quem nao esta escondido e manda dois deles andar enquanto escondidos. contar_furtividade.c anota cada dado, sem mudar nenhum.
  uvt0 Silencio 80 e Esconder-se 30, parado     uvt1 o mesmo, andando
  uvt2 Silencio 30 e Esconder-se 80, parado     uvt3 o mesmo, andando      uvt4 os dois em 30: o CONTROLE, que tem de sair diferente dos outros
Conta a parte o ato de esconder e a conferencia de quem ja esta escondido. O desfecho e o modo na jogada SEGUINTE da pessoa, comparado com a conta de cada dado.
  --regra motor (o de fabrica): (Silencio + Esconder-se) / 2, menos a claridade
  --regra livro (com a biblioteca pericias.so da EET, que a prova liga): no ato e parado, Esconder-se menos a claridade; andando, Silencio, sem claridade
Uso: python3 provar_furtividade.py COPIA DESTINO [--regra motor|livro] [--quantas 200] [--segundos 900] [--quadros 120] [--so-comparar]
Saida 0 = como a regra; 1 = o motor fez outra coisa; 2 = falta prova.
"""
import argparse
import math
import os
import signal
import struct
import sys
import threading
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CASOS = {"uvt0": (80, 30, False), "uvt1": (80, 30, True), "uvt2": (30, 80, False), "uvt3": (30, 80, True), "uvt4": (30, 30, False)}  # Silencio, Esconder-se, anda?
RACA = (25, 20)  # o que o jogo soma a ficha, MEDIDO em 29/12/2026: 10 e 5 do humano (SKILLRAC.2DA) e mais 15 em cada, de origem nao achada; a conta usa o valor final, lido na hora do dado
LADOS = ("1000.600", "1200.600")
SIGMAS = 3
DIFERE = 5  # rodada em que o andante nao saiu do lugar, no maximo, por cento


def ler(texto):
    """({nome: [jogada]}, entrou?). jogada = dict com o que valia na hora do dado"""
    out, entrou = {}, False
    for linha in texto.splitlines():
        c = linha.split()
        if c == ["entrou"]:
            entrou = True
        elif len(c) == 11 and c[0] in ("ato", "confere"):
            j = dict(zip(("x", "y", "claridade", "silencio", "sombras", "sorte", "modo", "dado", "relogio"), map(int, c[2:])), tipo=c[0])
            out.setdefault(c[1].lower(), []).append(j)
    return out, entrou


def chance(j, anda, regra):
    """o numero contra o qual o d100 joga"""
    if regra == "motor":
        return (j["silencio"] + j["sombras"]) // 2 * (100 - j["claridade"]) // 100
    return j["sombras"] * (100 - j["claridade"]) // 100  # a pericias.so poe nas duas pericias a que vale naquela hora, e claridade 0 para quem andou


def ficha_errada(js, silencio, sombras, regra):
    """[(Silencio, Esconder-se, sorte)] que nao sao os do caso. Na regra do livro as duas leem o valor em uso: Esconder-se no ato e em quem esta parado, Silencio em quem andou (claridade 0)"""
    certo = (lambda j: (silencio, sombras, 0)) if regra == "motor" else lambda j: (silencio, silencio, 0) if andou(j) else (sombras, sombras, 0)
    return sorted({z for j in js for z in [(j["silencio"], j["sombras"], j["sorte"])] if z != certo(j)})


def andou(j):
    return j["tipo"] == "confere" and j["claridade"] == 0


def medir(js, anda, regra):
    """{tipo: numeros}. A ultima jogada nao tem desfecho; conferencia fora do modo 3 nao e furtividade"""
    out = {}
    for tipo in ("ato", "confere"):
        pares = [(a, b) for a, b in zip(js, js[1:]) if a["tipo"] == tipo and (tipo == "ato" or a["modo"] == 3)]
        n = len(pares)
        certas = [chance(a, anda, regra) for a, _ in pares]
        soltos = [c >= a["dado"] and a["dado"] < 100 and revelado(a, b) for (a, b), c in zip(pares, certas)]
        passou = [b["modo"] == 3 or solto for (_, b), solto in zip(pares, soltos)]
        out[tipo] = {"n": n, "revelados": sum(soltos), "passou": sum(passou), "taxa": 100 * sum(passou) / n if n else 0, "esperada": sum(min(max(c, 0), 99) for c in certas) / n if n else 0,
                     "fora_da_conta": sum(p != (a["dado"] < 100 and c >= a["dado"]) for (a, _), c, p in zip(pares, certas, passou)),
                     "claridade": (min(a["claridade"] for a, _ in pares), max(a["claridade"] for a, _ in pares)) if n else (0, 0),
                     "mexeu": sum(andou(a) for a, _ in pares) if regra == "livro" and tipo == "confere" else sum((a["x"], a["y"]) != (b["x"], b["y"]) for a, b in zip(js, js[1:]) if b["tipo"] == tipo and (tipo == "ato" or b["modo"] == 3))}
    return out


def revelado(a, b):
    """o dado passou e a pessoa apareceu DEPOIS por outra razao? Medido em 2.962 jogadas (29/12/2026): quem falha tenta de novo em menos de 20 passos no ato e em ate 160 na conferencia; as 3 que
    passaram e apareceram levaram 32, 272 e 228. A causa nao foi achada: conta como passou e sai escrito a parte"""
    return b["tipo"] == "ato" and b["modo"] != 3 and b["relogio"] - a["relogio"] >= (20 if a["tipo"] == "ato" else 200)


def pede_confere(quantas):
    """a conferencia so roda 1 vez a cada 300 passos do jogo: pede 3 em 10. Quem decide e a conta de cada dado (fora_da_conta), nao a taxa"""
    return max(1, quantas * 3 // 10)


def margem(p, n):
    return 100 * math.sqrt(max(p, 1) / 100 * (1 - min(p, 99) / 100) / n) if n else 100


def julgar(texto, regra, quantas):
    """[(True certo, False errado, None falta prova; o que diz)]"""
    gente, entrou = ler(texto)
    if not entrou:
        yield None, "o contador nao entrou no jogo"
        return
    taxas = {}
    for nome, (silencio, sombras, anda) in CASOS.items():
        js = gente.get(nome, [])
        quem = f"{nome} Silencio {silencio}, Esconder-se {sombras}, {'andando' if anda else 'parado'}"
        errado = ficha_errada(js, silencio, sombras, regra)
        if errado or not js:
            yield False if js and regra == "livro" else None, f"{quem}: ficha com {errado[:3]} (Silencio, Esconder-se, sorte)" if js else f"{quem}: nenhum dado"  # no livro, valor errado e a biblioteca fora da regra
            continue
        for tipo, m in medir(js, anda, regra).items():
            taxas[nome, tipo] = m
            erro = margem(m["esperada"], m["n"])
            diz = (f"{quem}, {'ato de esconder' if tipo == 'ato' else 'continuar escondido'}: {m['taxa']:.1f}% ({m['passou']} de {m['n']}), esperado {m['esperada']:.1f}% (erro {erro:.1f}), "
                   f"claridade {m['claridade'][0]} a {m['claridade'][1]}, mudou de lugar em {m['mexeu']}, fora da conta {m['fora_da_conta']}" + (f", {m['revelados']} passou no dado e apareceu depois por causa nao achada" if m["revelados"] else ""))
            pede = quantas if tipo == "ato" else pede_confere(quantas)
            if m["n"] < pede:
                yield None, diz + f": faltam {pede - m['n']}"
            elif tipo == "confere" and (m["mexeu"] < m["n"] * (100 - DIFERE) / 100 if anda else m["mexeu"] > m["n"] * DIFERE / 100):
                yield None, diz + (": nao andou" if anda else ": nao ficou parado")
            else:
                yield m["fora_da_conta"] == 0 and m["revelados"] <= max(1, m["n"] / 50) and abs(m["taxa"] - m["esperada"]) <= SIGMAS * erro, diz
    if regra == "motor":
        a, b = taxas.get(("uvt0", "ato")), taxas.get(("uvt4", "ato"))  # o ato rende muito mais dados que a conferencia
        if a and b and min(a["n"], b["n"]) >= quantas:
            yield (True if a["taxa"] - b["taxa"] > SIGMAS * math.hypot(margem(a["taxa"], a["n"]), margem(b["taxa"], b["n"])) else None), \
                f"controle: {b['taxa']:.1f}% contra {a['taxa']:.1f}%: o contador enxerga pericia menor"


def ladrao(ficha, silencio, sombras):
    b = bytearray(ficha)
    struct.pack_into("<I", b, 0x10, struct.unpack_from("<I", b, 0x10)[0] & ~0x1F8)  # sem marca de classe dupla
    struct.pack_into("<I", b, 0x18, 160000)
    struct.pack_into("<HH", b, 0x24, 400, 400)
    struct.pack_into("<I", b, 0x244, 0x40000000)
    b[0x234:0x237] = bytes((10, 1, 1))
    b[0x272], b[0x273], b[0x23D] = 1, 4, 15
    b[0x68], b[0x45] = silencio - RACA[0], sombras - RACA[1]
    for o in range(0x248, 0x270, 8):
        b[o:o + 8] = b"NONE".ljust(8, b"\0")
    struct.pack_into("<I", b, 0x2C8, 0)  # nenhum efeito, nenhum item
    struct.pack_into("<I", b, 0x2C0, 0)
    slots, = struct.unpack_from("<I", b, 0x2B8)
    b[slots:slots + 76] = b"\xff" * 76
    return bytes(b)


def roteiro(bloco):
    t = ""
    for n, (_, _, anda) in CASOS.items():
        n = n.upper()
        t += bloco(['Global("UVQPRON","GLOBAL",1)', f'!ModalStateObject("{n}",STEALTH)', f'ObjectActionListEmpty("{n}")'], [f'ActionOverride("{n}",Hide())'])
        if anda:
            t += bloco(['Global("UVQPRON","GLOBAL",1)', f'ModalStateObject("{n}",STEALTH)', f'ObjectActionListEmpty("{n}")'], [f'ActionOverride("{n}",MoveToPoint([{x}]))' for x in LADOS])
    return t


def biblioteca(convidados):
    so = Path.home() / ".cache/nucleo-medidas/contar_furtividade.so"
    if not convidados.compilar(so, AQUI / "contar_furtividade.c"):
        sys.exit("sem gcc")
    return so


def vigia(log, fim, parado=90, passo=10):
    """relogio do jogo parado ha `parado` segundos: conversa, pausa ou tela aberta. Encerra o jogo DESTA prova (o que tem o UVFURTO_LOG dela)"""
    visto, desde = -1, time.monotonic()
    while not fim.wait(passo):
        tam = log.stat().st_size if log.is_file() else -1
        if tam != visto or tam < 0:
            visto, desde = tam, time.monotonic()
        elif time.monotonic() - desde > parado:
            print("PAROU: o relogio do jogo nao anda; ver a foto", flush=True)
            for p in Path("/proc").glob("[0-9]*"):
                try:
                    if (p / "comm").read_text().strip() == "BaldursGateII" and f"UVFURTO_LOG={log}".encode() in (p / "environ").read_bytes().split(b"\0"):
                        pai = int((p / "stat").read_text().rsplit(")", 1)[1].split()[1])
                        os.kill(int(p.name), signal.SIGKILL)
                        if Path(f"/proc/{pai}/comm").read_text().strip() == "sh":  # o roteiro da partida, que dormiria ate o fim do prazo e seguraria a fila
                            os.kill(pai, signal.SIGKILL)
                except (OSError, ValueError):
                    pass
            return


def jogar(copia, destino, segundos, quadros, com_pericias=False):
    import provar_talentos_dados as d
    import provas_da_final
    import convidados
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    v, p, over = d.v, d.p, copia / "override"
    arq = {"uvqleit.cre": d.pt.bicho(d.mm.alvo(d.mm.gm.Leitor(copia), "a"), "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLER"))),
           "uvqler.bcs": d.compilar(copia, lambda: roteiro(d.g.bloco))}
    if [n for n in arq if (over / n).exists()]:
        sys.exit("a copia ja tem o elenco desta prova: tirar antes")
    destino.mkdir(parents=True, exist_ok=True)
    base = destino / "base"
    d.r.shutil.rmtree(base, ignore_errors=True)
    d.r.shutil.copytree(p.BASE, base)
    reg, ficha = next(x for x in v.criados(v.gam_de(Path.home() / ".cache/eet-p89-seis/000000007-Seis").read_bytes()) if x[1][0x273] == 9)
    gam = v.gam_de(base)
    gam.write_bytes(v.montar(d.mm.forte(gam.read_bytes()), [(reg, ladrao(ficha, s, e)) for s, e, _ in CASOS.values()]))
    log = destino / "dados.txt"
    log.unlink(missing_ok=True)
    amb = provas_da_final.ambiente(copia)
    if com_pericias and "pericias.so" not in amb.get("UVABRIU_SO", ""):  # copia sem o 2150: liga a biblioteca a mao
        import pericias
        if not pericias.compilar():
            sys.exit("sem a pericias.so")
        amb["UVABRIU_SO"] = " ".join(x for x in (amb.get("UVABRIU_SO"), str(pericias.SO)) if x)
    os.environ.update(UVFURTO_LOG=str(log), UVABRIU_SO=" ".join(x for x in (amb.get("UVABRIU_SO"), str(biblioteca(convidados))) if x))
    E = d.E
    # o nome de roteiro dela e imoen2, em todas as fichas. Sem tirar a Imoen de Candlekeep, ela puxa conversa e o relogio do jogo para (29/12, 01h38: 784 passos em 90 s)
    # Tethtoril fala quando vence o relogio de 60 s que a BG2600 arma no jogo novo, se TalkedToGorion for 0 (tethtorl.bcs; foto de 29/12, 03h21). Tirar toda gente neutra por roteiro travou quem lia o roteiro
    fases = [(800, "uvLog('comeca')"), (2500, E('ActionOverride(Player1,CreateCreature("uvqleit",[1110.700],0))')), (2500, E('ActionOverride("imoen2",DestroySelf())')), (2500, E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('SetGlobal("UVQPRON","GLOBAL",1)')), (1000 * segundos, "uvLog('contando')"), (400, "uvLog('fim')")]
    fim = threading.Event()
    threading.Thread(target=vigia, args=(log, fim), daemon=True).start()
    try:
        for n, b in arq.items():
            (over / n).write_bytes(b)
        for y in p.rodar(copia, destino, {"furto": fases}, {"furto": f"log:UVREF.contando espera:20 foto:cedo espera:{max(segundos - 25, 1)} foto:tarde log:UVREF.fim"}, base=base, juntos=1,
                         ini=(f"Maximum Frame Rate={quadros}",), prazo=segundos + 400)["furto"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    finally:
        fim.set()
        for n in arq:
            (over / n).unlink(missing_ok=True)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--regra", choices=("motor", "livro"), default="motor")
    a.add_argument("--quantas", type=int, default=200)
    a.add_argument("--segundos", type=int, default=900)
    a.add_argument("--quadros", type=int, default=120)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        jogar(a.copia.resolve(), a.destino.resolve(), a.segundos, a.quadros, a.regra == "livro")
    log = a.destino / "dados.txt"
    texto = log.read_text(errors="replace") if log.is_file() else ""
    r = [j["relogio"] for js in ler(texto)[0].values() for j in js]
    print(f"{len(r)} dados em {max(r) - min(r) if r else 0} passos do jogo")
    pior = 0
    for ok, diz in julgar(texto, a.regra, a.quantas):
        print({True: "certo ", False: "ERRADO", None: "FALTA "}[ok], diz)
        pior = max(pior, {True: 0, None: 1, False: 2}[ok])
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    sys.exit(main())
