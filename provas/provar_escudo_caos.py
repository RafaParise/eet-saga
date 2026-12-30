#!/usr/bin/env python3
"""provar_escudo_caos.py - P205, numa COPIA: Escudo do Caos (SPWI222, +15) e Escudo do Caos Melhorado (SPWI723, +25) na rolagem do surto, na duracao e um sobre o outro. (pc-linux, 25/12/2026)

ROLAGEM: 48 magos de nivel 1 em seis grupos (sem escudo, cada escudo, os dois nas duas ordens, o menor duas vezes) lancam com surto forcado, varias vezes. Na copia, cada linha da WILDMAG.2DA
fica com uma palavra propria e um feitico sem efeito, e a palavra que o jogo escreve na caixa de mensagens diz que linha saiu. Com bonus N, linha ate N+1 nao pode sair.
DURACAO: seis magos lancam o escudo no proprio nivel e, na mesma hora, dois vizinhos de cada um ganham um bonus nosso de prazo conhecido, 5 s mais curto e 5 s mais longo. O save diz quando cada efeito
acaba, e o prazo do escudo sai da diferenca para os vizinhos. No de 30 s, espera-se: um roteiro escreve quando o SURGEMOD muda, e o escudo tem de acabar entre os dois (o motor cumpre o prazo gravado).
AdvanceTime com valor pequeno nao gasta o prazo dos efeitos (medido em 25/12): nao serve de relogio aqui.
Uso: python3 provar_escudo_caos.py COPIA DESTINO [--so-comparar]      2 partidas, uma por vez, ~1 min cada.
Saida 0 = como o texto; 1 = diferente; 2 = falta prova.
"""
import argparse
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import provar_talentos as t

p, mm, E = t.p, t.mm, t.E
MENOR, MAIOR = "SPWI222", "SPWI723"
GRUPOS = [("sem escudo", (), 0), ("Escudo do Caos", (MENOR,), 15), ("Escudo do Caos Melhorado", (MAIOR,), 25), ("o menor e depois o maior", (MENOR, MAIOR), 25), ("o maior e depois o menor", (MAIOR, MENOR), 15),
          ("o menor duas vezes", (MENOR, MENOR), 15)]
FICHA = {}  # {grupo: (nivel, kit)}; os outros sao magos comuns de nivel 1 (o provar_dweomer_nivel.py muda)
POR_GRUPO, RODADAS, MINIMO = 8, 9, 45  # 45 rolagens: a chance de nenhuma cair em 15 linhas de 100 e menor que 1 em 1.400
PRAZOS = [(MENOR, 1, 30), (MENOR, 5, 90), (MENOR, 10, 150), (MENOR, 15, 210), (MENOR, 20, 270), (MAIOR, 14, 600)]  # (feitico, nivel do mago, segundos que o texto promete)
VALE = {MENOR: 15, MAIOR: 25}
FOLGA = 5  # segundos entre o prazo do escudo e o de cada vizinho
CURTO, LONGO = 30, 40  # SURGEMOD dos vizinhos
POR_PRAZO = 3  # o escudo, o vizinho mais curto, o mais longo
ESPERA = 56  # meios segundos olhando o prazo de 30 s acabar, com o jogo acelerado (RAPIDO)
RAPIDO = "Maximum Frame Rate=60"  # o dobro do normal; mais que isto a tela de 60 Hz nao deixa
TIQUES = 15  # por segundo de jogo, no prazo gravado no save
SOBRA = 3  # tiques: cada ficha recebe o feitico num instante um pouco diferente
VALORES = (0, 15, 25, 30, 40, 50)
LUA = r"""
-- a caixa de mensagens tem teto: cheia, a linha nova empurra a mais velha. O novo e o que vem depois do pedaco que ja se leu
uvVelha = {}
function uvCaixa()
  local n, v = #combatLog, #uvVelha
  local s = 0
  while s < v do
    -- o jogo reescreve uma ou outra linha ja posta: 1 em 10 pode diferir (exigir tudo igual fez ler a caixa inteira de novo)
    local ruim, teto = 0, math.floor((v - s) / 10)
    if v - s <= n then
      for i = 1, v - s do if uvVelha[i + s] ~= combatLog[i] then ruim = ruim + 1 if ruim > teto then break end end end
      if ruim <= teto then break end
    end
    s = s + 1
  end
  if v > 0 and s == v then uvLog('PERDEU ' .. n) end
  for i = v - s + 1, n do uvLog('CAIXA ' .. (tostring(combatLog[i]):gsub('[\r\n]+', '; '))) end
  uvVelha = {}
  for i = 1, n do uvVelha[i] = combatLog[i] end
end
"""


def palavras(tlk):
    """({palavra: linha do surto}, {palavra: mago}, {palavra: SURGEMOD}, {palavra: numero da fala})"""
    fala = {}
    for i, z in enumerate(tlk):
        if re.fullmatch(r"[A-Z][a-z]{4,9}", z) and z not in fala:
            fala[z] = i
    lista, magos = list(fala), POR_GRUPO * len(GRUPOS) + POR_PRAZO * len(PRAZOS)
    a, b = lista[:100], lista[100:100 + magos]
    c = lista[100 + magos:101 + magos + len(VALORES)]
    return dict(zip(a, range(1, 101))), dict(zip(b, range(magos))), dict(zip(c, (*VALORES, None))), fala


def tabela(linhas, fala):
    return ("2DA V1.0\n*\n SPELL STRREF\n" + "".join(f"{n} UVXNADA {fala[z]}\n" for z, n in linhas.items())).encode()


def pergunta_baf(valores, fala):
    """responde uma vez, quando perguntam"""
    return "".join(f'IF\n Global("UVASK","LOCALS",1)\n' + (f" CheckStat(Myself,{n},SURGEMOD)\n" if n is not None else "") + f'THEN\n RESPONSE #100\n SetGlobal("UVASK","LOCALS",0)\n DisplayString(Myself,{fala[z]})\nEND\n' for z, n in valores.items())


def mudou_baf(valores, fala):
    """escreve sozinho cada vez que o valor muda"""
    return "".join(f'IF\n CheckStat(Myself,{n},SURGEMOD)\n !Global("UVERA","LOCALS",{n + 1})\nTHEN\n RESPONSE #100\n SetGlobal("UVERA","LOCALS",{n + 1})\n DisplayString(Myself,{fala[z]})\nEND\n' for z, n in valores.items() if n is not None)


def compilar(copia, baf):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "uvxler.baf").write_text(baf)
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--out", pasta, f"{pasta}/uvxler.baf"], cwd=copia, capture_output=True, text=True, timeout=50)
        feito = Path(pasta) / "uvxler.bcs"
        if not feito.is_file():
            sys.exit("o roteiro de prova nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def magia_de_um_efeito(molde, op, p1, p2, prazo=None):
    """a Agitacao de Nahal com um efeito so"""
    b = bytearray(molde)
    o, = struct.unpack_from("<I", b, 0x6A)
    h, = struct.unpack_from("<I", b, 0x64)
    struct.pack_into("<H", b, h + 0x1E, 1)
    b[o:o + 48] = struct.pack("<HBBiIBBIBB", op, 1, 0, p1, p2, 1 if prazo is None else 0, 0, prazo or 0, 100, 0) + bytes(28)
    return bytes(b[:o + 48])


def gente(x, copia, molde):
    """({arquivo: bytes}, [criar])"""
    linhas, magos, valores, fala = palavras(x.tlk)
    nahal = x.ler("spwi124", "spl")
    arq = {"wildmag.2da": tabela(linhas, fala), "uvxler.bcs": compilar(copia, pergunta_baf(valores, fala)), "uvxmud.bcs": compilar(copia, mudou_baf(valores, fala)), "uvxnada.spl": magia_de_um_efeito(nahal, 0, 0, 0), "uvxforca.spl": magia_de_um_efeito(nahal, 280, 0, 1)}
    for k, (_, _, d) in enumerate(PRAZOS):
        arq |= {f"uvx{letra}{k}.spl": magia_de_um_efeito(nahal, 281, n, 1, d + f) for letra, n, f in (("c", CURTO, -FOLGA), ("l", LONGO, FOLGA))}
    cria = []
    for z, i in magos.items():
        n, k = f"uvx{i:02d}", i - POR_GRUPO * len(GRUPOS)
        ficha = {0x271: 1, 0x272: 1, 0x273: 1, 0x234: PRAZOS[k // POR_PRAZO][1] if k >= 0 else 1, **dict(zip(range(0x248, 0x250), b"UVXMUD\0\0" if k >= 0 else b"UVXLER\0\0"))}
        nivel, kit = FICHA.get(i // POR_GRUPO, (1, 0)) if k < 0 else (ficha[0x234], 0)
        ficha[0x234] = nivel
        ficha |= dict(zip(range(0x244, 0x248), struct.pack("<I", kit)))
        b = bytearray(t.bicho(molde, n, [*t.IMORTAL, (188, 1, 1), (189, 10, 0)], ficha))  # sem espera entre dois feiticos
        struct.pack_into("<II", b, 8, fala[z], fala[z])
        arq[n + ".cre"] = bytes(b)
        cria.append(E(f'ActionOverride(Player1,CreateCreature("{n}",[{1000 + 50 * (i % 9)}.{520 + 45 * (i // 9)}],0))'))
    return arq, cria


def fases(cria, parte):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    faz = lambda quem, acao: E(f'ActionOverride("uvx{quem:02d}",{acao})')  # noqa: E731
    rola = range(POR_GRUPO * len(GRUPOS))
    pergunta = lambda quem: [(300, " ".join(faz(i, 'SetGlobal("UVASK","LOCALS",1)') for i in quem)), (900, "uvCaixa()")]  # noqa: E731
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), (300, "uvCaixa()")]
    if parte == "rola":
        for k in range(RODADAS):
            # o escudo do nivel 1 dura 30 s: e renovado antes de cada rolagem
            out += [(150, z) for _, z in junto([faz(i, f'ApplySpellRES("{s}",Myself)') for i in rola for s in GRUPOS[i // POR_GRUPO][1]], 0)]
            if k == 0:
                out += [(700, "uvLog('PERGUNTA rola')"), *pergunta(rola)]
            out += [(150, z) for _, z in junto([faz(i, 'ApplySpellRES("UVXFORCA",Myself)') for i in rola], 0)]
            out += [(150, z) for _, z in junto([faz(i, 'SpellNoDecRES("SPWI102",Myself)') for i in rola], 0)] + [(300, "uvCaixa()")] * 7 + [(50, f"uvLog('rodada {k}.')")]
        return out + [(300, "uvLog('rolou')"), (500, "uvLog('fim')")]
    def lanca(k):
        i, f = POR_GRUPO * len(GRUPOS) + POR_PRAZO * k, PRAZOS[k][0]
        return " ".join(faz(i + z, f'ReallyForceSpellRES("{m}",Myself)') for z, m in enumerate((f, f"UVXC{k}", f"UVXL{k}")))
    out += [(200, " ".join(map(lanca, range(len(PRAZOS))))), (1000, "uvCaixa()"), (1000, "uvCaixa()"), (1000, "uvCaixa()"), (300, "uvLog('lancaram')"), (600, E("SaveGame(1)")), (900, "uvLog('salvo.')")]
    return out + [(500, "uvCaixa()")] * ESPERA + [(500, "uvLog('fim')")]


def gravados(save):
    """{mago de prazo: (SURGEMOD, tique em que acaba)}, do efeito 281 na ficha dele dentro do save"""
    out = {}
    for i in range(POR_GRUPO * len(GRUPOS), POR_GRUPO * len(GRUPOS) + POR_PRAZO * len(PRAZOS)):
        f = save.get(f"uvx{i:02d}")
        if f is None:
            continue
        o, n = struct.unpack_from("<II", f, 0x2C4)
        for z in range(o, o + 264 * n, 264):
            op, _, _, p1, _, _, fim = struct.unpack_from("<7I", f, z + 8)
            if op == 281:
                out[i] = (p1, fim)
    return out


def ler(log, tlk):
    """({mago: [linhas sorteadas]}, {(momento, mago): SURGEMOD}, [(mago, SURGEMOD que passou a valer)] na ordem)"""
    linhas, magos, valores, _ = palavras(tlk)
    rola, mod, muda, momento = {}, {}, [], None
    for z in re.sub(r"\^0x\w{8}|\^-", "", log).splitlines():
        if m := re.search(r"UVREF PERGUNTA (\w+)", z):
            momento = m[1]
        elif m := re.search(r"UVREF CAIXA (\w+)\W.*?(\w+)\W*$", z):
            quem, disse = magos.get(m[1]), m[2]
            if quem is None:
                continue
            if disse in linhas:
                r = rola.setdefault(quem, [])
                if r[-1:] != [linhas[disse]]:  # a mesma linha duas vezes seguidas e quase sempre a caixa relida; descartar so conta a menos
                    r.append(linhas[disse])
            elif disse in valores:
                if quem < POR_GRUPO * len(GRUPOS):
                    mod[momento, quem] = valores[disse]
                else:
                    muda.append((quem, valores[disse]))
    return rola, mod, muda


def julgar(lido):
    """[(certo? ou None, texto)]"""
    rola, mod, muda, prazo = lido
    out = []
    for g, (nome, _, vale) in enumerate(GRUPOS):
        deles = range(g * POR_GRUPO, (g + 1) * POR_GRUPO)
        s = [mod["rola", i] for i in deles if ("rola", i) in mod]
        out.append((None if len(s) < POR_GRUPO // 2 else set(s) == {vale}, f"{nome}: SURGEMOD {sorted(set(s), key=str)} em {len(s)} magos, esperado {vale}"))
        r = [z for i in deles for z in rola.get(i, [])]
        if not MINIMO <= len(r) <= POR_GRUPO * RODADAS * 1.1:  # a linha 46 manda rolar mais duas vezes; muito acima disso e a mesma linha lida de novo
            out.append((None, f"{nome}: {len(r)} rolagens lidas em {POR_GRUPO * RODADAS} lancamentos"))
            continue
        # nada abaixo do bonus, e alguma coisa nas 12 linhas logo acima (senao o bonus seria maior do que o texto diz)
        out.append((min(r) > vale and any(z <= vale + 12 for z in r), f"{nome}: {len(r)} rolagens, da linha {min(r)} a {max(r)}, media {sum(r) / len(r):.0f}; esperado a partir de {vale + 1}"))
    for k, (s, nivel, d) in enumerate(PRAZOS):
        i = POR_GRUPO * len(GRUPOS) + POR_PRAZO * k
        esc, curto, longo = (prazo.get(i + z) for z in range(POR_PRAZO))
        if None in (esc, curto, longo) or abs(longo[1] - curto[1] - 2 * FOLGA * TIQUES) > SOBRA:  # os vizinhos sao a regra: 10 s entre eles
            out.append((None, f"{s} no nivel {nivel}: efeitos no save {esc} {curto} {longo}"))
            continue
        deu = d - FOLGA + (esc[1] - curto[1]) / TIQUES
        out.append((esc[0] == VALE[s] and abs(deu - d) * TIQUES <= SOBRA, f"{s} no nivel {nivel}: +{esc[0]} por {deu:.1f} s; o texto diz +{VALE[s]} por {d} s"))
        if d > 30:
            continue
        # so conta o zero que vem depois do valor: todos comecam em zero
        acabou = [q for n, (q, z) in enumerate(muda) if z == 0 and any(q == a and b for a, b in muda[:n])]
        ordem = [z - i for z in acabou if i <= z < i + POR_PRAZO]
        nomes = {0: "o escudo", 1: f"o de {d - FOLGA} s", 2: f"o de {d + FOLGA} s"}
        out.append((None if sorted(ordem) != [0, 1, 2] else ordem == [1, 0, 2], f"{s} no nivel {nivel}, visto acabar em jogo, na ordem: {', '.join(nomes[z] for z in ordem) or 'nenhum'}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--parte", choices=("rola", "prazo"), help="joga so uma; a outra e lida do registro que ja existe")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    x = mm.gm.Leitor(o.copia)
    if not o.so_comparar:
        arq, cria = gente(x, o.copia, mm.alvo(x, "a"))
        pasta = o.copia / "override"
        if ja := [n for n in arq if n in x.over]:
            sys.exit(f"a copia ja tem {ja}: sobra de prova ou arquivo do jogo; conferir antes")
        try:
            for n, b in arq.items():
                (pasta / n).write_bytes(b)
            passos = {"rola": "log:UVREF.criados foto:magos " + " ".join(f"log:UVREF.rodada.{k}[.]" for k in range(RODADAS)) + " foto:rolou log:UVREF.fim", "prazo": "log:UVREF.lancaram foto:escudos log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}
            quais = [o.parte] if o.parte else list(passos)
            for q in quais:
                for z in p.rodar(o.copia, o.destino, {q: fases(cria if q == "rola" else cria[-POR_PRAZO * len(PRAZOS):], q)}, {q: passos[q]}, juntos=1, extra=LUA, ini=(RAPIDO,) if q == "prazo" else ()).values():
                    print(*(y for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (pasta / n).unlink(missing_ok=True)
    logs = [o.destino / q / "jogo.log" for q in ("rola", "prazo")]
    ss = t.pr.dos_saves(o.destino / "prazo") if PRAZOS else []
    js = julgar((*ler("\n".join(z.read_text(errors="replace") for z in logs if z.exists()), x.tlk), gravados(ss[0]) if len(ss) == 1 else {}))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'ERRO':9} {z}" for ok, z in js), sep="\n")
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in js))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
