#!/usr/bin/env python3
"""medir_arma_vigiada.py - P342 (EET): uma arma pode dar um bonus que depende de quem a segura? Numa COPIA _prova-*. (univo-core, 29/12/2026)

A arma leva, ao vestir, um 272 que a cada volta lanca um feitico; ele pergunta pela ficha (326 com a SPLPROT) e so entao da o bonus, por pouco tempo.
  forca  dardo com a marca 0x8 (a Forca so no acerto) e, no dano, no maximo +3 (o dado do dardo), pelo 286, que entra no dano que sai do alvo (conferido no registro). Le a cada segundo o bonus de dano a distancia (MISSILE_DAMAGE_BONUS)
         e a Forca, e de cada golpe a conta que o motor escreve ("Extra Feedback"). No meio da luta um troca de arma e outro perde o cinto de Forca.
  funda  +1/2 ataque so para quem tem 2 pontos ou mais em funda, de dois jeitos: "fica em 1 1/2" (modo 1, valor 7) e soma (modo 0, valor 6).
Volta longa = a cada 6 s, dura 7; curta = a cada 1 s, dura 2.
Uso: ~/.cache/eet-vaga.sh python3 medir_arma_vigiada.py COPIA DESTINO [forca|funda] [--so-comparar]      Saida 0 = tudo medido; 2 = falta medida
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import criaturas, fases as cena_de, salva

NOMES = (1079, 1080, 6309, 6627, 6629, 8765, 9410, 12837, 12839, 15977, 25153, 25173)  # nome na tela de cada um, para separar os golpes no registro
VOLTAS = {"longa": (6, 7), "curta": (1, 2)}  # (a cada, dura)
DARDO, FUNDA, BALA = "DART01", "SLNG01", "BULL01"
CINTO = "BELT06"  # Forca 19
# (o que e, arma, Forca, Forca excepcional, o que acontece no meio da luta, dano a distancia certo antes, e depois). A marca 0x1 da a Forca toda no dano, fora do 286
FORCA = (("dardo de hoje", DARDO, 19, 0, "", 0, 0), ("so a marca 0x8", "UVDAR0", 19, 0, "", 0, 0), ("longa", "UVDARL", 10, 0, "", 0, 0), ("longa", "UVDARL", 16, 0, "", 1, 1), ("longa", "UVDARL", 18, 0, "", 2, 2),
         ("longa", "UVDARL", 18, 50, "", 3, 3), ("longa", "UVDARL", 25, 0, "", 3, 3), ("curta", "UVDARC", 19, 0, "troca", 3, 0), ("longa", "UVDARL", 19, 0, "troca", 3, 0),
         ("longa, cinto", "UVDARL", 10, 0, "cinto", 3, 0), ("curta, cinto", "UVDARC", 10, 0, "cinto", 3, 0), ("arco, longa", "UVARCL", 19, 0, "", 3, 3))
# (o que e, arma, nivel, pontos, a mais, ataques certos com a funda). A wspatck da ao guerreiro com 2 pontos +1/2, +1 no 7 e +3/2 no 13
FUNDAS = (("funda de hoje", FUNDA, 1, 1, "", 1), ("funda de hoje", FUNDA, 1, 2, "", 1.5), ("funda de hoje", FUNDA, 13, 2, "", 2.5), ("fica em 1 1/2", "UVFUNF", 1, 1, "", 1), ("fica em 1 1/2", "UVFUNF", 1, 2, "", 2),
          ("fica em 1 1/2", "UVFUNF", 7, 2, "", 2.5), ("fica em 1 1/2", "UVFUNF", 13, 2, "", 3), ("fica em 1 1/2", "UVFUNF", 13, 2, "+1 ataque", 4), ("fica em 1 1/2, longa", "UVFUNL", 1, 2, "", 2),
          ("soma 1/2", "UVFUNS", 1, 2, "", 2), ("soma 1/2", "UVFUNS", 13, 2, "", 3), ("soma 1/2", "UVFUNS", 13, 2, "+1 ataque", 4))
LEITURAS, SEGUNDO = 10, 1000  # depois da troca, uma leitura por segundo
LUTA = 3
P_FUNDA, P_DARDO = 107, 106
MEIO = -20  # o que se soma ao numero lido, para nunca ser 0 (0 = o roteiro nao leu)


def efeito(op, p1=0, p2=0, res="", modo=1, dur=0, alvo=2):
    return struct.pack("<HBBiiBBIBB8s", op, alvo, 0, p1, p2, modo, 0, dur, 100, 0, res.encode()) + bytes(20)


def ao_vestir(b, *efs, marca=None):
    """o item com estes efeitos de vestir a mais, no fim; marca = o que fica na habilidade (0x26) no lugar de 0x1, 0x4 e 0x8"""
    b = bytearray(b)
    ha, fo, fi, n = (*struct.unpack_from("<I", b, 0x64), *struct.unpack_from("<IHH", b, 0x6A))
    if fo + 48 * (fi + n) != len(b):
        raise ValueError("os efeitos de vestir nao sao os ultimos do arquivo")
    struct.pack_into("<H", b, 0x70, n + len(efs))
    if marca is not None:
        z, = struct.unpack_from("<I", b, ha + 0x26)
        struct.pack_into("<I", b, ha + 0x26, z & ~0xD | marca)
    return bytes(b) + b"".join(efs)


def condicoes(tabela):
    """(splprot com tres linhas a mais, {nome: linha}); -1 = o valor vem do 326. 4 = maior ou igual"""
    linhas = tabela.rstrip().splitlines()
    n = len(linhas) - 3
    novas = (("FORCA", 36), ("EXCEPCIONAL", 37), ("FUNDA", P_FUNDA))
    return "\n".join([*linhas, *(f"UV_{a} {s} -1 4" for a, s in novas)]) + "\n", {a: n + i for i, (a, _) in enumerate(novas)}


def arquivos(ler, eff, magia):
    """{arquivo: bytes}; eff e magia = os construtores da provar_talentos"""
    tabela, linha = condicoes(ler("splprot", "2da").decode("latin1"))
    out = {"splprot.2da": tabela.encode("latin1"), "uvdar0.itm": ao_vestir(ler(DARDO.lower(), "itm"), marca=8)}

    def feitico(nome, *efs):
        b = magia([])
        b = bytearray(b)
        struct.pack_into("<H", b, 0x72 + 0x1E, len(efs))
        out[nome.lower() + ".spl"] = bytes(b) + b"".join(efs)

    def vigia(item, base, letra, volta, *perguntas, marca=None):
        """o item, o .eff que o 272 chama (146 do feitico) e o feitico que pergunta"""
        cada, _ = VOLTAS[volta]
        out[item.lower() + ".itm"] = ao_vestir(ler(base.lower(), "itm"), efeito(272, cada, 3, "UVVIE" + letra, modo=2, alvo=1), marca=marca)
        out[f"uvvie{letra.lower()}.eff"] = eff(146, 0, 1, modo=1, alvo=2, rec="UVVIV" + letra)
        feitico("UVVIV" + letra, *perguntas)

    for letra, volta in (("L", "longa"), ("C", "curta")):
        dura = VOLTAS[volta][1]
        graus = [f"UVVI{k}{letra}" for k in (1, 2, 3)]
        for g in graus:  # cada grau tira so a si mesmo: 18/50 e 19 dao o terceiro uma vez so
            feitico(g, efeito(321, res=g), efeito(286, 1, 0, modo=0, dur=dura))
        pergunta = [efeito(321, res=g) for g in graus] + [efeito(326, 16, linha["FORCA"], graus[0]), efeito(326, 18, linha["FORCA"], graus[1]), efeito(326, 19, linha["FORCA"], graus[2]), efeito(326, 1, linha["EXCEPCIONAL"], graus[2])]
        vigia("UVDAR" + letra, DARDO, letra, volta, *pergunta, marca=8)
    out["uvarcl.itm"] = ao_vestir(ler("bow01", "itm"), efeito(272, VOLTAS["longa"][0], 3, "UVVIEL", modo=2, alvo=1))
    for item, letra, volta, (valor, modo) in (("UVFUNF", "F", "curta", (7, 1)), ("UVFUNL", "G", "longa", (7, 1)), ("UVFUNS", "S", "curta", (6, 0))):
        nome = "UVVI1" + letra
        feitico(nome, efeito(321, res=nome), efeito(1, valor, modo, modo=0, dur=VOLTAS[volta][1]))
        vigia(item, FUNDA, letra, volta, efeito(326, 2, linha["FUNDA"], nome))
    return out


def roteiro():
    def le(letra, stat, valores):
        return "".join(f"""IF
  !Global("UVN{letra}XX","GLOBAL",{x - MEIO})
  CheckStat(Myself,{x},{stat})
THEN
  RESPONSE #100
    SetGlobal("UVN{letra}XX","GLOBAL",{x - MEIO})
    Continue()
END
""" for x in valores)
    return le("A", "NUMBEROFATTACKS", range(11)) + le("B", "MISSILE_DAMAGE_BONUS", range(-8, 16)) + le("F", "STR", range(3, 26))


def com_pilha(f, qual, quantos):
    b = bytearray(f)
    o, n = struct.unpack_from("<II", b, 0x2BC)
    for z in range(o, o + 20 * n, 20):
        if b[z:z + 8].split(b"\0")[0] == qual.encode():
            struct.pack_into("<H", b, z + 10, quantos)
    return bytes(b)


def fases(E, cria, casos, nome):
    n = len(casos)
    junto = lambda xs, ms=100: [(ms, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    le = lambda k, ms=100: [(ms, "".join(f"uvLog('le{g} {k} '" + "".join(f"..Infinity_GetScriptVarInt('UVN{g}{i:02}')..' '" for i in range(n)) + "..'.') " for g in "ABF"))]  # noqa: E731
    guarda = lambda k: [(z, x or E("SaveGame(1)")) for z, x in salva(k)]  # noqa: E731
    todos = lambda acao: junto([f'ActionOverride("uvza{i:02}",{acao})' for i in range(n)])  # noqa: E731
    luta = [f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))' for i in range(n)]
    seguidas = lambda de: [y for k in range(LEITURAS) for y in le(de + k, SEGUNDO)]  # noqa: E731
    muda = [f'ActionOverride("uvza{i:02}",{a})' for i in range(n) for a in (("ClearActions(Myself)", "SelectWeaponAbility(SLOT_WEAPON1,0)") if nome == "funda" or casos[i][4] == "troca" else (f'DestroyItem("{CINTO}")',) if casos[i][4] == "cinto" else ())]
    volta = [f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON0,0))' for i in range(n) if nome == "funda" or casos[i][4] == "troca"]
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *todos("SelectWeaponAbility(SLOT_WEAPON0,0)"), (9000, "uvLog('armados')"), *le(0), *junto(luta), (7000, "uvLog('atiram')"), *guarda(1), *((16000, f"uvLog('espera{k}.')") for k in range(LUTA)), *guarda(2), *le(1), (1000, "uvLog('ultima')"), *le(2),
            *junto(muda), (100, "uvLog('mudou')"), *seguidas(10), *junto(volta), *seguidas(30), fim]


def leituras(linhas, n):
    """{leitura: {letra: [valor de cada um, ou None]}}"""
    out = {}
    for x in linhas:
        if z := re.match(r"le([ABF]) (\d+) (.*?) ?\.$", x):
            v = [int(float(y)) for y in z[3].split()]
            if len(v) == n:
                out.setdefault(int(z[2]), {})[z[1]] = [y + MEIO if y else None for y in v]
    return out


def golpes(log, quem):
    """{nome: [{parte: valor} da conta do dano]} de quem esta em `quem`, ate a hora da mudanca"""
    out = {}
    for x in log.split("UVREF mudou")[0].splitlines():
        if z := re.search(r"UVREF REG (.*)", x):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", z[1]).split("//"):
                nome, _, resto = y.strip().partition(": ")
                if nome in quem and resto.startswith("Roll:") and "DamageMod" in resto:
                    out.setdefault(nome, []).append({k.strip(): int(v) for k, v in re.findall(r"([A-Z][A-Za-z ]*?) ?:?([+-]?\d+)", resto)})
    return out


def quando(por, letra, i, de, certo):
    """em quantos segundos o numero ficou no certo e nao saiu mais; None = nao ficou"""
    v = [por.get(k, {}).get(letra, {i: None})[i] for k in range(de, de + LEITURAS)]
    if v[-1] != certo:
        return None
    k = LEITURAS
    while k and v[k - 1] == certo:
        k -= 1
    return k + 1


def nome_na_tela(copia, i):
    b = (copia / "lang/pt_BR/dialog.tlk").read_bytes()
    o, = struct.unpack_from("<I", b, 14)
    a, n = struct.unpack_from("<II", b, 18 + 26 * i + 18)
    return b[o + a:o + a + n].decode("utf-8")


def pessoas(d, l, nome, bcs):
    """(arquivos, [(quem, lugar)])"""
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, c in enumerate(FORCA if nome == "forca" else FUNDAS):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        if nome == "forca":
            _, arma, forca, extra, meio, *_ = c
            ficha |= {0x238: forca, 0x239: extra}
            efs = [(54, 40, 0), (233, 2, P_DARDO), (233, 2, m.P_ARCO)]
            itens = [(d.pt.ARMA1, arma), (d.pt.ARMA2, m.ESPADA)] + ([(7, CINTO)] if meio == "cinto" else []) + ([(z, m.FLECHA) for z in m.ALJAVAS] if arma == "UVARCL" else [])
            tiro = m.FLECHA if arma == "UVARCL" else arma
        else:
            _, arma, nivel, pontos, mais, _ = c
            ficha |= {0x234: nivel, 0x238: 10, 0x239: 0}
            efs, itens, tiro = [(233, pontos, P_FUNDA), *m.MAIS[mais]], [(d.pt.ARMA1, arma), (d.pt.ARMA2, m.ESPADA), *((z, BALA) for z in m.ALJAVAS)], BALA
        f = bytearray(com_pilha(d.pt.bicho(molde, f"uvza{i:02}", efs, ficha=ficha, itens=itens), tiro, m.PILHA))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        struct.pack_into("<II", f, 8, NOMES[i], NOMES[i])
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL)}
        b = bcs
        for g in "ABF":
            b = b.replace(f"UVN{g}XX".encode(), f"UVN{g}{i:02}".encode())
        arq[f"uvna{i:02}.bcs"] = b
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def relata_forca(por, log, copia):
    """(linhas, faltas, erros)"""
    out, falta, erro = [], 0, 0
    vistos = golpes(log, {nome_na_tela(copia, NOMES[i]) for i in range(len(FORCA))})
    for i, (que, _, forca, extra, meio, antes, depois) in enumerate(FORCA):
        b, f = ([por.get(k, {}).get(g, {i: None})[i] for k in (0, 1, 2)] for g in "BF")
        g = vistos.get(nome_na_tela(copia, NOMES[i]), [])
        seg = quando(por, "B", i, 10, depois) if meio else 0
        volta = quando(por, "B", i, 30, antes) if meio == "troca" else 0
        sem = None in b or len(g) < 5 or seg is None or volta is None
        certo = set(b) == {antes} and all(x.get("Missile") == antes for x in g)
        falta, erro = falta + sem, erro + (not certo and not sem)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if certo else 'DIFERENTE '} {que}, Forca {forca}{'/' + str(extra) if extra else ''}: bonus lido {b} (certo {antes}), Forca lida {f}; {len(g)} golpes: dado {sorted({x['Roll'] for x in g})}, "
                   f"Missile {sorted({x.get('Missile') for x in g}, key=str)}, Strength {sorted({x.get('Strength') for x in g}, key=str)}" + (f"; {meio}: fica em {depois} apos {seg} s" if meio else "") + (f", volta em {volta} s" if meio == "troca" else ""))
    return out, falta, erro


def relata_funda(por, fichas, tempo):
    out, falta, erro = [], 0, 0
    for i, (que, _, nivel, pontos, mais, certo) in enumerate(FUNDAS):
        a = [m.ATAQUES.get(por.get(k, {}).get("A", {i: None})[i]) for k in (0, 1, 2)]
        gasta = m.por_rodada(*(z.get(f"uvza{i:02}") for z in fichas), tempo, BALA) if len(fichas) == 2 else None
        espada = m.ATAQUES.get(por.get(10 + LEITURAS - 1, {}).get("A", {i: None})[i])
        cru = [por.get(10 + k, {}).get("A", {i: None})[i] for k in range(LEITURAS)]
        sem = None in a or gasta is None or espada is None
        bom = set(a) == {certo}
        falta, erro = falta + sem, erro + (not bom and not sem)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if bom else 'DIFERENTE '} {que}, nivel {nivel}, {pontos} pontos{', ' + mais if mais else ''}: motor {a} (certo {certo}), balas por rodada {gasta}; com a espada, segundo a segundo {[m.ATAQUES.get(z) for z in cru]}")
    return out, falta, erro


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=("forca", "funda"))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    l, over, falta, erro = d.mm.gm.Leitor(a.copia), a.copia / "override", 0, 0
    a.destino.mkdir(parents=True, exist_ok=True)
    for nome in [a.qual] if a.qual else ["forca", "funda"]:
        aqui, casos = a.destino / nome, FORCA if nome == "forca" else FUNDAS
        if not a.so_comparar:
            arq = arquivos(l.ler, d.pt.eff, d.pr.magia)
            gente, cria = pessoas(d, l, nome, d.compilar(a.copia, roteiro))
            arq |= gente
            base = a.destino / f"base-{nome}"
            t.por_base(d, base)
            existe = {z.name.lower(): z for z in over.iterdir()}
            velho = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
            try:
                for n, z in arq.items():
                    existe.get(n, over / n).write_bytes(z)
                linhas = d.p.rodar(a.copia, a.destino, {nome: fases(d.E, cria, casos, nome)}, {nome: m.PASSOS.replace("log:UVREF.fim", "log:UVREF.mudou log:UVREF.fim")}, base=base, juntos=1, extra=mc.OUVE)[nome]
            finally:
                for z, b in velho.items():
                    z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
            (aqui / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
            print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        arq = aqui / "linhas.txt"
        por = leituras(arq.read_text(encoding="utf-8").splitlines() if arq.is_file() else [], len(casos))
        saves = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in aqui.glob("s*/000000001-*")}.items())
        print(f"== {nome}: {len(por)} leituras, {len(saves)} saves")
        if nome == "forca":
            log = aqui / "jogo.log"
            linhas, f, e = relata_forca(por, log.read_text(encoding="utf-8", errors="replace") if log.is_file() else "", a.copia)
        else:
            linhas, f, e = relata_funda(por, [{n: g for _, n, _, _, g in criaturas(d, s)} for _, s in saves], saves[-1][0] - saves[0][0] if len(saves) == 2 else 0)
        print(*linhas, sep="\n")
        falta, erro = falta + f, erro + e
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
