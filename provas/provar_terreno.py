#!/usr/bin/env python3
"""provar_terreno.py - P334 (EET) e P100: o terreno predileto do componente 2190, numa COPIA _prova-*, nos quatro patrulheiros. (univo-core, 29/12/2026)

O kit e dado pelo proprio jogo (acao AddKit), entao a prova cobre tambem a tabela de poderes. O patrulheiro sem kit nao tem o que dar: recebe os feiticos da tabela dele, pela porta da classe.
  nivel 8   sem escolha: cheio na natureza, metade na cidade; escolhe cidade: +10 na rua e na casa, metade na masmorra; escolhe subterraneo: +10; floresta sem escolha: cheio; os tres do 13: +10
  nivel 18  os tres ja dados: +20 em toda parte, sobre o cheio medido no nivel 8
"Cheio" = o que a ficha mostra ao ar livre, bonus do kit dentro (Perseguidor +20, Mestre das Feras +15). No fim, pela ficha do save: UMA aura, a rapidez certa e nenhuma escolha sobrando.
Antes de abrir o jogo le a tabela do kit: aura no 1, escolhas no 1 e no 8, os tres no 13. A furtividade e lida por provar_furtividade_area.py.
Uso: EET_FERRAMENTAS=gerador do mesmo hash python3 provar_terreno.py COPIA DESTINO [RANGER|FERALAN|STALKER|BEASTMASTER]      Saida 0 = certo; 1 = diferenca; 2 = falta prova
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

import provar_furtividade_area as f
import provar_poderes_lancados as t
from provar_menu_duplo import heroi

KITS = {"RANGER": (None, "clabrn01"), "FERALAN": (0x4007, "clabrn02"), "STALKER": (0x4008, "clabrn03"), "BEASTMASTER": (0x4009, "clabrn04")}
NOME_IDS = {"FERALAN": "FERALAN", "STALKER": "STALKER", "BEASTMASTER": "BEASTMASTER"}
BONUS = {"STALKER": 20, "BEASTMASTER": 15}
MENOS = {"RANGER": 0, "FERALAN": 0, "STALKER": 10, "BEASTMASTER": 7}
FIXO = (5, 10)  # o que a pessoa da prova soma por conta propria
RUA, CASA, MASMORRA, FLORESTA, CAMPO = ("BG0700", (222, 522)), ("BG0110", (1265, 674)), ("BG5201", (2256, 1673)), ("BG1900", (1465, 669)), ("BG2600", None)
# (lugar, o que ganha ao chegar, quanto sobre o cheio: None = metade)
PARADAS = {8: ((CAMPO, "", 0), (RUA, "", None), ((RUA[0], None), "cidade", 10), (CASA, "", 10), (MASMORRA, "", None), ((MASMORRA[0], None), "subterraneo", 10), (FLORESTA, "", 0), ((FLORESTA[0], None), "tres", 10)),
           18: ((CAMPO, "", 20), (RUA, "", 20), (CASA, "", 20), (MASMORRA, "", 20), (FLORESTA, "", 20))}
RAPIDEZ = {8: 1, 18: 2}


def bases(poderes, codigo, kit):
    """{'aura', 'escolha1', 'escolha2', 'tres': raiz do nome do feitico}: o gerador numera os poderes de cada kit pela ordem"""
    conta, out = collections.Counter(), {}
    for p in poderes:
        conta[p.kit] += 1
        if p.kit != kit:
            continue
        raiz = f"uv{codigo[kit].lower()}{conta[kit]:02d}".upper()
        if p.nome == "Longe da mata":
            out["aura"] = raiz
        elif p.nome == "Terreno predileto":
            out["tres" if p.jeito == "sempre" else "escolha2" if "escolha1" in out else "escolha1"] = raiz
    return out


def tabela(texto):
    """{nivel: {celula}} da tabela de poderes do kit"""
    out = collections.defaultdict(set)
    for linha in texto.splitlines()[3:]:
        for n, c in enumerate(linha.split()[1:], 1):
            if c.strip("*"):
                out[n].add(c.upper())
    return out


def julgar_tabela(tab, b, porta):
    """[erros]. porta = as letras do feitico que a tabela do patrulheiro sem kit chama (so vale na classe dele)"""
    quer = {1: {f"AP_{b['aura']}{'J' if porta else 'A'}", f"AP_{b['escolha1']}E" if porta else f"GA_{b['escolha1']}"}, 8: {f"AP_{b['escolha2']}E" if porta else f"GA_{b['escolha2']}"}, 13: {f"AP_{b['tres']}{'B' if porta else 'A'}"}}
    erros = [f"tabela, nivel {n}: falta {sorted(x - tab[n])}" for n, x in quer.items() if x - tab[n]]
    # o que vale sempre (AP_) se renova a cada nivel dali em diante; a escolha (GA_, ou a porta E) e uma so
    primeiro = {c: n for n, x in quer.items() for c in x}
    return erros + [f"tabela: {c} tambem no nivel {n}" for c, z in primeiro.items() for n in sorted(tab) if c in tab[n] and (n < z or n > z and (c.startswith("GA_") or c.endswith("E")))]


def ganha(b, porta, nivel):
    """[feiticos] que o patrulheiro sem kit recebe da tabela ate o nivel"""
    return [b["aura"] + "J", b["escolha1"] + "E", *([b["escolha2"] + "E"] if nivel >= 8 else []), *([b["tres"] + "B"] if nivel >= 13 else [])] if porta else []


def fases(E, kit, nivel, b):
    le = lambda k, n: "uvLog('le " + f"{k} {n} '" + "".join(f"..Infinity_GetScriptVarInt('{g}')..' '" for g in f.LIDOS) + "..'.')"  # noqa: E731
    da = lambda s: E(f'ActionOverride(Player1,ApplySpellRES("{s}",Myself))')  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('ActionOverride(Player1,ChangeAIScript("UVTERR",OVERRIDE))'))]
    porta = kit == "RANGER"
    out += [(400, da(s)) for s in ganha(b, porta, nivel)] if porta else [(2000, E(f"ActionOverride(Player1,AddKit({NOME_IDS[kit]}))"))]
    out += [(6500, "uvLog('x')"), (700, E("SaveGame(1)")), (900, "uvLog('salvo1.')"), (1500, "uvLog('copia1')")]
    poder = {"cidade": b["escolha1"] + "A", "subterraneo": b["escolha2"] + "B", "tres": b["tres"] + "A"}
    for k, ((area, onde), qual, _) in enumerate(PARADAS[nivel]):
        if onde:
            out += [(2000, E(f'ActionOverride(Player1,LeaveAreaLUA("{area}","",[{onde[0]}.{onde[1]}],0))')), (1500, "game:SelectAll() game:CenterOnGroupLeader()")]
        if qual:
            out.append((6500, da(poder[qual])))
        out += [(ms, "uvLog('x')") if i % 2 == 0 else (100, le(k, i // 2)) for i, ms in enumerate(x for y in f.ESPERAS for x in (y, y))]
    return out + [(1200, E("SaveGame(1)")), (900, "uvLog('salvo2.')"), (1500, "uvLog('fim')")]


def ler_log(linhas):
    """{(parada, leitura): (esconder-se, silencio)}: em patrulheiro o numero do motor ja traz o bonus do kit; o MTPBONUS nao se soma (29/12)"""
    return {(int(a), int(b)): (int(c), int(e)) for x in linhas for a, b, c, e in f.re.findall(r"^le (\d+) (\d) (-?\d+) (-?\d+) ", x)}


def quer(cheio, mais, kit="RANGER"):
    """a metade tira 40 dos 80 da ficha e a metade do bonus do kit; o bonus fixo da pessoa (5 e 10 nesta) o motor nao corta"""
    return cheio - f.CHEIO // 2 - MENOS[kit] if mais is None else cheio + mais


def julgar(lidos, nivel, cheio, kit="RANGER"):
    """([erros], [sem prova]). A primeira leitura de cada parada nao vale: a aura pode nao ter passado"""
    paradas, ultima = PARADAS[nivel], len(f.ESPERAS) - 1
    falta = [f"parada {k + 1} ({x[0][0]}): sem leitura {n + 1}" for k, x in enumerate(paradas) for n in range(len(f.ESPERAS)) if (k, n) not in lidos]
    if falta:
        return [], falta
    if not cheio or min(cheio) < f.CHEIO // 2:
        return [], [f"o valor cheio saiu {cheio}: nao ha com que comparar"]
    return [f"parada {k + 1} ({x[0][0]}{', ' + x[1] if x[1] else ''}), leitura {n + 1}: {lidos[k, n]}, esperava {tuple(quer(c, x[2], kit) for c in cheio)}"
            for k, x in enumerate(paradas) for n in range(1, ultima + 1) if any(abs(a - quer(c, x[2], kit)) > 1 for a, c in zip(lidos[k, n], cheio))], []


def julgar_ficha(antes, depois, nivel, b):
    """[erros]: antes = ficha logo depois de ganhar o kit; depois = no fim"""
    erros, natos = [], t.natos(antes)
    escolhas = [b["escolha1"], b["escolha2"]]
    erros += [f"{x} nao entrou nas habilidades" for x in escolhas if x not in natos]
    auras = [e for e in t.efeitos(depois) if e[0] == 272 and e[5].startswith(b["aura"])]
    if len(auras) != 1:
        erros.append(f"{len(auras)} auras na ficha, esperava 1")
    rapidez = sum(e[1] for e in t.efeitos(depois) if e[0] == 190 and e[5].startswith(b["aura"]))
    if rapidez != RAPIDEZ[nivel]:
        erros.append(f"rapidez {rapidez}, esperava {RAPIDEZ[nivel]}")
    if nivel == 8:
        erros += [f"{x} continua nas habilidades depois da escolha" for x in escolhas if x in t.natos(depois)]
    return erros


def patrulheiro(gam, nivel):
    """o heroi vira patrulheiro sem kit, deste nivel, com 80 de Esconder-se e de Silencio"""
    g = bytearray(gam)
    p, = struct.unpack_from("<I", g, 0x20)
    c, = struct.unpack_from("<I", g, p + 4)
    g[c + 0x45] = g[c + 0x68] = f.CHEIO
    g[c + 0x273] = 12
    g[c + 0x234:c + 0x237] = bytes((nivel, 0, 0))
    struct.pack_into("<I", g, c + 0x244, 0)
    return bytes(g)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("kit", nargs="?", choices=tuple(KITS))
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import classes_do_livro as cl
    import poderes_do_livro as pl
    from lojas_itens import Leitor
    l, o, pior = Leitor(a.copia), a.copia / "override", 0
    lugares = [x for x in (RUA, CASA, MASMORRA, FLORESTA)]
    novos = {"uvterr.bcs": d.compilar(a.copia, f.roteiro), **{f"{x.lower()}.are": f.vazia(l.ler(x.lower(), "are")) for x, _ in lugares}}
    nomes = {p.name.lower(): p for p in o.iterdir()}
    antes = {n: (nomes.get(n, o / n), nomes[n].read_bytes() if n in nomes else None) for n in novos}
    try:
        for n, b in novos.items():
            antes[n][0].write_bytes(b)
        for kit in [a.kit] if a.kit else KITS:
            b, cheio = bases(pl.PODERES, cl.CODIGO, kit), None
            if len(b) < 4 or not l.ler(b["aura"].lower() + "a", "spl"):
                print(f"SEM PROVA {kit}: a copia ou o gerador nao tem o terreno predileto ({b})")
                pior = max(pior, 1)
                continue
            erros = julgar_tabela(tabela(l.ler(KITS[kit][1], "2da").decode("latin1")), b, kit == "RANGER")
            print(f"== {kit}, tabela: {'ERRO' if erros else 'ok'}", *(f"\n   {x}" for x in erros))
            pior = max(pior, 2 if erros else 0)
            a.destino.mkdir(parents=True, exist_ok=True)
            nome = {n: f"{kit.lower()}{n}" for n in PARADAS}
            base = {x: a.destino / f"base-{x}" for x in nome.values()}
            for nivel, x in nome.items():
                d.r.shutil.rmtree(a.destino / x, ignore_errors=True)
                t.por_base(d, base[x])
                gam = d.v.gam_de(base[x])
                gam.write_bytes(patrulheiro(gam.read_bytes(), nivel))
            passos = {x: "log:UVREF.salvo1[.] saves:s1,0 " + " ".join(f"log:UVREF.le.{k}.{len(f.ESPERAS) - 1}" for k in range(len(PARADAS[n]))) + " log:UVREF.salvo2[.] saves:s2,0 log:UVREF.fim" for n, x in nome.items()}
            todas = d.p.rodar(a.copia, a.destino, {x: fases(d.E, kit, n, b) for n, x in nome.items()}, passos, base=base, juntos=2)  # os dois niveis ao mesmo tempo
            for nivel, x in nome.items():
                lidos = ler_log(todas[x])
                cheio = lidos.get((0, len(f.ESPERAS) - 1)) if nivel == 8 else cheio
                erros, falta = julgar(lidos, nivel, cheio, kit)
                if nivel == 8 and cheio and any(y != f.CHEIO + z + BONUS.get(kit, 0) for y, z in zip(cheio, FIXO)):
                    falta.append(f"cheio {cheio}: o bonus do kit ({BONUS.get(kit, 0)}) nao entrou ou veio outro")
                horas = {struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0]: s for s in (a.destino / x).glob("s*/000000001-*")}
                fichas = [heroi(d.v.gam_de(horas[h]).read_bytes()) for h in sorted(horas)]
                if len(fichas) == 2:
                    erros += julgar_ficha(*fichas, nivel, b)
                else:
                    falta.append(f"{len(fichas)} saves de 2")
                print(f"== {kit} nivel {nivel}: {'ERRO' if erros else 'SEM PROVA' if falta else 'ok'}; cheio {cheio}", *(f"\n   {y}" for y in [*erros, *falta][:12]))
                for k, ((area, _), qual, mais) in enumerate(PARADAS[nivel]):
                    print(f"   {area} {qual or '-':11} quer {'metade' if mais is None else f'+{mais}':6}", *(lidos.get((k, n), "-") for n in range(len(f.ESPERAS))))
                print(*(f"   {y}" for y in todas[x] if y.startswith(("ERRO", "nao"))), sep="\n")
                pior = max(pior, 2 if erros else 1 if falta else 0)
    finally:
        for n, (onde, b) in antes.items():
            onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
