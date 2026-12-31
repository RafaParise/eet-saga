#!/usr/bin/env python3
"""provar_algoz.py - P19 (EET), componente 2630 em partida: o +2 de ataque das armas Algoz e do DONO, e so contra o tipo certo; quem apanha nao ganha nada. Numa COPIA _prova-*. (parise-linux, 30/12/2026)

Seis duplas se batem 45 s, ninguem morre. De cada golpe o registro do motor escreve a conta: "Special Target" e o bonus contra o tipo; a soma da jogada de quem apanha tem de ser a mesma do comeco ao fim
e igual em todas as duplas, porque os seis sao a mesma ficha com outra raca. Quem apanha e imune a corte, pancada, fogo, frio...: o dano que aparece e so o da magia propria da arma, um por acerto.
Sem o 2630 o conversor da +2 a quem APANHA, e soma a cada golpe (+12 em sete, visto em 30/12/2026): a prova tem de sair 1.
Uso: ~/.cache/eet-vaga.sh python3 provar_algoz.py COPIA DESTINO [--tph algoz_iwd2.tph] [--so-comparar]      ~2 min
     --tph: monta os arquivos do componente fora da copia (WeiDU numa miniatura) e so os empresta durante a partida; sem ele vale o que ja esta na copia
Saida 0 = tudo certo; 1 = diferente (e o que se espera numa copia sem o 2630); 2 = falta golpe
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as w
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import fases as cena_de

GERAL, RACA = 0x271, 0x272
HUMANO = {GERAL: 1, RACA: 1}
# (o que e, arma, ficha de quem apanha, bonus certo do dono, dano da magia propria (menor, maior) ou None)
CASOS = (("Algoz de troll contra troll", "ZZG6CT", {GERAL: 3, RACA: 129}, 2, (4, 14)), ("Algoz de troll contra humano", "ZZG6CT", HUMANO, 0, None),
         ("Algoz de morto-vivo contra morto-vivo", "ZZZ6BS", {GERAL: 4, RACA: 108}, 2, (4, 14)), ("Algoz de goblin contra goblin", "ZZL6MA", {GERAL: 3, RACA: 161}, 2, (4, 14)),
         ("mata-gigantes contra gigante", "ZZH6DH", {GERAL: 3, RACA: 142}, 2, (3, 8)), ("mata-gigantes contra humano", "ZZH6DH", HUMANO, 0, None))
ARMAS = sorted({c[1].lower() for c in CASOS})
PONTOS = (115, 95, 93, 101, 97)
IMUNE = {0x59 + i: 100 for i in range(11) if i != 4}  # tudo menos a magia (0x5D), que e o tipo do dano das Algoz
COMUM = "SW1H01"  # o que quem apanha usa para responder
FORA = ("Roll", "Attack of Opportunity")  # mudam de golpe para golpe sem ninguem ter ganhado nada
MINIMO, LUTA = 6, 45000
PASSOS = "log:UVREF.batem foto:luta log:UVREF.lutou log:UVREF.fim"


def pessoas(d, l):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, (_, arma, contra, *_) in enumerate(CASOS):
        x, y = m.LUGARES[2 * i]
        ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: 10, 0x239: 0, 0x23C: 10, 0x273: 2, 0x275: 1}
        dono = d.pt.bicho(molde, f"uvza{i:02}", [*d.pt.IMORTAL, *((233, 1, p) for p in PONTOS)], ficha={**ficha, **HUMANO}, itens=[(d.pt.ARMA1, arma)])
        alvo = d.pt.bicho(molde, f"uvzc{i:02}", [*d.pt.IMORTAL, (233, 1, 89)], ficha={**ficha, **contra, **IMUNE}, itens=[(d.pt.ARMA1, COMUM)])
        for nome, f, z in ((f"uvza{i:02}", dono, 2 * i), (f"uvzc{i:02}", alvo, 2 * i + 1)):
            f = bytearray(f)
            struct.pack_into("<II", f, 8, *[w.NOMES[z]] * 2)
            arq[nome + ".cre"] = bytes(f)
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def fases(E, cria):
    *antes, fim = cena_de(E, cria, [])
    todos = lambda f: (100, " ".join(E(f(i)) for i in range(len(CASOS))))  # noqa: E731
    return [*antes, todos(lambda i: f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON0,0))'), (3000, "uvLog('armados')"), todos(lambda i: f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))'),
            todos(lambda i: f'ActionOverride("uvzc{i:02}",Attack("uvza{i:02}"))'), (4000, "uvLog('batem')"), (LUTA, "uvLog('lutou')"), fim]


def jogadas(log, quem):
    """{nome: [(soma da jogada, bonus contra o tipo)]} de cada golpe; {(autor, alvo): [danos]}, sem os zeros; {nome: quantos acertos}"""
    joga, dano, acerto = {}, {}, {}
    for z in re.findall(r"UVREF REG (.*)", log):
        for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", z).split("//"):
            nome, _, resto = y.strip().partition(": ")
            if nome in quem and resto.startswith("Roll:") and "DamageMod" not in resto:
                x = {k.strip(): int(v) for k, v in re.findall(r"([A-Z][A-Za-z ]*?) ?:([+-]?\d+)", re.sub(r"\([^)]*\)", "", resto))}
                joga.setdefault(nome, []).append((sum(v for k, v in x.items() if k not in FORA), x.get("Special Target", 0)))
            elif nome in quem and "DamageMod" in resto:
                acerto[nome] = acerto.get(nome, 0) + 1
            elif (g := re.match(r"(.+?) causou (\d+) de dano em (.+)", resto)) and int(g[2]):
                dano.setdefault((g[1], g[3].strip()), []).append(int(g[2]))
    return joga, dano, acerto


def relata(joga, dano, acerto, nomes):
    """(linhas, falta, erro)"""
    out, falta, erro = [], 0, 0
    certo = {s for s, _ in joga.get(nomes[2 * 1 + 1], [])}  # quem apanha do dono errado de proposito: ninguem lhe da nada, nem com o defeito
    for i, (que, arma, _, bonus, magia) in enumerate(CASOS):
        a, b = nomes[2 * i], nomes[2 * i + 1]
        dono, alvo = joga.get(a, []), joga.get(b, [])
        do_dono, do_alvo = sorted({x for _, x in dono}), [s for s, _ in alvo]
        feriu, bateu = dano.get((a, b), []), acerto.get(a, 0)
        fere = len(feriu) == bateu and all(magia[0] <= x <= magia[1] for x in feriu) if magia else not feriu
        sem = min(len(dono), len(alvo)) < MINIMO or not bateu or len(certo) != 1
        bom = do_dono == [bonus] and set(do_alvo) == certo and fere
        falta, erro = falta + sem, erro + (not sem and not bom)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if bom else 'DIFERENTE '} {que} ({arma.lower()}): dono {len(dono)} golpes, bonus contra o tipo {do_dono} (certo {bonus}); "
                   f"quem apanha {len(alvo)} golpes, soma da jogada {do_alvo} (certo sempre {sorted(certo)}); {bateu} acertos, dano da magia {feriu} (certo {f'um por acerto, de {magia[0]} a {magia[1]}' if magia else 'nenhum'})")
    return out, falta, erro


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--tph", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        arq, cria = pessoas(d, d.mm.gm.Leitor(a.copia))
        if a.tph:
            import roteiro_consertado as rc
            itens = [f"{n}.itm" for n in ARMAS]
            arq |= {n: b[0] for n, b in rc.consertar(a.copia, a.tph, (), juntos=["effuhc1.spl"], outros=[*itens, "uvalg1.spl", "uvalg2.spl"]).items()}
        base, over = a.destino / "base", a.copia / "override"
        nomes_la = {x.name.lower(): x.name for x in over.iterdir()}  # a copia tem ZZG6CT.ITM ou zzg6ct.itm: emprestar por cima do que existe
        t.por_base(d, base)
        d.p.rodar(a.copia, a.destino, {"algoz": fases(d.E, cria)}, {"algoz": PASSOS}, postos={over / nomes_la.get(n, n): b for n, b in arq.items()}, base=base, juntos=1, extra=mc.OUVE)
        d.r.shutil.rmtree(base, ignore_errors=True)
    nomes = [w.nome_na_tela(a.copia, z) for z in w.NOMES]
    linhas, falta, erro = relata(*jogadas((a.destino / "algoz" / "jogo.log").read_text(encoding="utf-8", errors="replace"), set(nomes)), nomes)
    print(*linhas, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
