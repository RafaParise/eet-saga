#!/usr/bin/env python3
"""provar_biblioteca.py - P322, em partida, numa COPIA com o 2190: os poderes que so a pericias.so sabe fazer (uvpoder.txt), dez pessoas fazendo as mesmas coisas.

Todos curam o Player1, chamam um bicho, lancam Escudo e Misseis Magicos, golpeiam cada um o seu gibberling, mudam de forma feridos e recebem o Horror.
O registro da biblioteca tem de mostrar cada regra em quem tem o poder e em mais ninguem:
  cura (clerigo), chama (conjurador), coragem (guerreiro), preciso (espadachim do 12), caca (patrulheiro do 20), esculpe-dado e esculpe-tempo (mago que escolheu),
  forma (druida: recebe vida ao mudar) e lunar (metamorfo: gasta uma magia decorada, e o save mostra uma a menos)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_biblioteca.py COPIA DESTINO --equipe SAVE [--so-comparar]     (~4 min)
Saida 0 = certo; 1 = regra em quem nao tem, ou faltando em quem tem; 2 = sem prova
"""
import argparse
import collections
import os
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import classes_do_livro as c  # noqa: E402
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_punga as pp  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = pn.E
SEM_KIT, GIBBERLING = 0x4000, 109
# nome: (classe, kit como em KIT.IDS, nivel, regras que tem de aparecer)
GRUPOS = {"um": {"CLERIGO": (3, SEM_KIT, 9, {"cura"}), "SACERDOTE": (3, 0x4015, 9, set()), "CONJURADOR": (1, 0x80, 10, {"chama"}), "MAGO": (1, SEM_KIT, 12, {"esculpe-dado", "esculpe-tempo"}), "GUERREIRO": (2, SEM_KIT, 10, {"coragem"})},
          "dois": {"BERSERKER": (2, 0x4001, 10, set()), "ESPADACHIM": (4, 0x400C, 12, {"preciso"}), "PATRULHEIRO": (12, SEM_KIT, 20, {"caca"}), "DRUIDA": (11, SEM_KIT, 7, {"forma"}), "METAMORFO": (11, 0x4011, 9, {"lunar"})}}
QUEM = {n: x for g in GRUPOS.values() for n, x in g.items()}
REGRAS = {"cura", "chama", "coragem", "preciso", "caca", "esculpe-dado", "esculpe-tempo"}


def decoradas(b):
    """duas Curar Ferimentos Leves decoradas no primeiro circulo de sacerdote"""
    b = bytearray(b)
    info, _, mem, n = struct.unpack_from("<IIII", b, 0x2A8)
    k = next(i for i in range(17) if struct.unpack_from("<H", b, info + 16 * i)[0] == 0 and struct.unpack_from("<H", b, info + 16 * i + 6)[0] == 0)
    struct.pack_into("<HH", b, info + 16 * k + 2, 2, 2)
    struct.pack_into("<II", b, info + 16 * k + 8, n, 2)
    struct.pack_into("<II", b, 0x2B0, len(b), n + 2)
    return bytes(b) + bytes(b[mem:mem + 12 * n]) + (b"SPPR103\0" + struct.pack("<I", 1)) * 2


def prontas(b):
    mem, n = struct.unpack_from("<II", b, 0x2B0)
    return sum(b[mem + 12 * i:mem + 12 * i + 7].upper() == b"SPPR103" and b[mem + 12 * i + 8] & 1 for i in range(n))


def pessoa(reg, molde, nome):
    classe, kit, nivel, _ = QUEM[nome]
    b, r = bytearray(pn.ficha(molde, classe, (nivel, 0))), bytearray(reg)
    struct.pack_into("<I", b, 0x244, kit << 16)
    b[0x241] = GIBBERLING if classe == 12 else 0
    b[0x52], b[0x53] = 256 - 10, 2  # acerta quase sempre
    b = pp.ap_.com_itens(b, {pp.ARMA: "DAGG01"})
    r[0xC0:0xE0] = nome.encode().ljust(32, b"\0")
    return bytes(r), decoradas(b) if nome == "METAMORFO" else bytes(b)


def magias(l):
    """os feiticos do gerador que a prova usa: as duas esculturas, a caca, a forma do metamorfo e a cura lunar do 1o circulo"""
    m = c.montar(l)

    def opcao(res, codigo):
        # o arquivo POSTO: a letra da opcao anda quando nasce feitico depois do 2190 (31/12: o 2745 fez o uvmg03n virar uvmg03o na conta)
        return next(n for n in sorted(l.nomes("spl")) if n.startswith("uvmg") and (b := l.ler(n, "spl")) and any(struct.unpack_from("<H", e)[0] == 328 and struct.unpack_from("<i", e, 8)[0] == codigo and e[20:28].split(b"\0")[0] == res for e in c.so_efeitos(b)))
    lunar = next(n for n, (b, _) in m.spl.items() if n.startswith("uvss") and any(struct.unpack_from("<I", e, 44)[0] == 0x55560101 for e in c.so_efeitos(b)))
    return {"dado": opcao(b"SPWI112", 222), "tempo": opcao(b"SPWI114", 223), "caca": m.titulos["RANGER", "Mestre caçador"], "fera": m.titulos["SHAPESHIFTER", "Lobisomem"], "lunar": lunar}


def fases(nomes, feitico):
    todos = lambda acao: " ".join(E(f'ActionOverride("uvt{i}",{acao})') for i in range(len(nomes)))  # noqa: E731
    um = lambda nome, acao: E(f'ActionOverride("uvt{list(nomes).index(nome)}",{acao})') if nome in nomes else ""  # noqa: E731
    alvos = lambda acao: " ".join(E(f'ActionOverride("uvt{i}",{acao.replace("ALVO", f"uvvit{i}")})') for i in range(len(nomes)))  # noqa: E731
    # os chamados por ultimo: em 29/12 eles acabaram com o alvo antes dos golpes; e o alvo tem nome, porque NearestEnemyOf(Myself) dentro do ActionOverride nao achou ninguem
    return [(800, "uvLog('comeca')"), (1500, " ".join(E(f'ActionOverride(Player1,CreateCreature("uvmp{i}",[{x}],0))') for i, x in enumerate(pp.ONDE[:len(nomes)]))),
            (1500, " ".join([um("MAGO", f'ApplySpellRES("{feitico["dado"]}",Myself)'), um("MAGO", f'ApplySpellRES("{feitico["tempo"]}",Myself)'), um("PATRULHEIRO", f'ApplySpellRES("{feitico["caca"]}",Myself)'), "uvLog('escolhas')"])),
            (3000, todos('ForceSpellRES("SPPR103",Player1)')), (3000, todos('ForceSpellRES("SPWI114",Myself)')), (4000, alvos('ForceSpellRES("SPWI112","ALVO")')), (2500, E("SaveGame(1)")),
            (20000, alvos('AttackReevaluate("ALVO",3000)')), (1500, todos("ClearActions(Myself)")),
            (2000, todos("ApplyDamage(Myself,60,CRUSHING)")), (3000, " ".join([um("DRUIDA", 'ForceSpellRES("SPCL612",Myself)'), um("METAMORFO", f'ForceSpellRES("{feitico["fera"]}",Myself)'), "uvLog('formas')"])),
            (3000, um("METAMORFO", f'ApplySpellRES("{feitico["lunar"]}",Myself)') + " uvLog('lunar')"),
            *[(5000, E(f'ActionOverride("uvvit{i}",ForceSpellRES("SPWI205","uvt{i}"))')) for i in (4, 0)],
            (4000, todos('ForceSpellRES("SPWI309",Myself)')), (3500, E("SaveGame(2)")), (2500, "uvLog('meio')"), (500, "uvLog('fim')")]


def comparar(texto, gastas, perda=60):
    """o registro da biblioteca, {save: magias prontas do metamorfo} e a vida que o druida perdeu -> (saida, linhas)"""
    vistas, valores, s, linhas = collections.defaultdict(set), collections.defaultdict(list), 0, []
    for x in texto.splitlines():
        w = x.split(None, 4)
        if len(w) != 5:
            continue
        nome, regra = w[4].strip(), w[0]
        if regra == "cura-propria":
            regra = "lunar" if int(w[3]) else "forma"
            if regra == "forma" and int(w[2]) <= 0:
                continue
        if regra in REGRAS | {"lunar", "forma"}:
            vistas[nome].add(regra)
            valores[nome, regra].append((int(w[2]), int(w[3])))
    if not texto.strip():
        return 2, ["SEM PROVA: a biblioteca nao anotou nada"]
    for nome, (*_, quer) in QUEM.items():
        certo = vistas[nome] == quer
        s = s if certo else 1
        linhas.append(f"{'certo ' if certo else 'ERRADO'} {nome}: {sorted(vistas[nome])}, esperado {sorted(quer)}  {[(r, valores[nome, r][:3]) for r in sorted(vistas[nome])]}")
    contas = {("CLERIGO", "cura"): lambda a, b: a >= 3, ("CONJURADOR", "chama"): lambda a, b: b - a in (30, 450), ("GUERREIRO", "coragem"): lambda a, b: a == 3, ("MAGO", "esculpe-dado"): lambda a, b: a == 3 and b == 4,
              ("METAMORFO", "lunar"): lambda a, b: b == 1, ("DRUIDA", "forma"): lambda a, b: a in {(perda * d + 9) // 10 for d in range(1, 7)}}
    for q, conta in contas.items():
        if valores[q] and not all(conta(*x) for x in valores[q]):
            s, _ = 1, linhas.append(f"ERRADO {q[0]}: {q[1]} com valores {valores[q]}")
    if gastas != {1: 2, 2: 1}:
        s = 1
        linhas.append(f"ERRADO METAMORFO: magias prontas {gastas}, esperado 2 e depois 1")
    return s, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    log = a.destino / "registro.txt"
    if not a.so_comparar:
        log.unlink(missing_ok=True)
        l = Leitor(a.copia)
        if "uvpoder.txt" not in l.over:
            sys.exit("a copia nao tem o 2190 de hoje")
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases, feitico = {}, magias(l)
        for g, nomes in GRUPOS.items():
            bases[g] = a.destino / f"base-{g}"
            shutil.rmtree(bases[g], ignore_errors=True)
            shutil.copytree(p.BASE, bases[g])
            gam = v.gam_de(bases[g])
            gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [pessoa(reg, molde, n) for n in nomes])))
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log))
        postos = {}
        for i in range(5):
            b = bytearray(pp.vitima(l, i, {}, 400, 1))
            b[0x272] = GIBBERLING
            postos[a.copia / f"override/uvmp{i}.cre"] = bytes(b)
        if any(f.exists() for f in postos):
            sys.exit("outra prova esta com a copia")
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            res = p.rodar(a.copia, a.destino, {g: fases(n, feitico) for g, n in GRUPOS.items()}, {g: "log:UVREF.comeca log:UVREF.meio log:UVREF.meio log:UVREF.meio foto:biblioteca log:UVREF.fim saves:s0,0" for g in GRUPOS}, base=bases, juntos=1)
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
        for g, linhas in res.items():
            print(*(f"{g}: {x}" for x in linhas if x.startswith(("ERRO", "nao"))), sep="\n", end="")
    gastas, vida = {}, 0
    for k in (1, 2):
        save = next(iter((a.destino / "dois/s0").glob(f"00000000{k}-*")), None)
        ficha = next((z[1] for z in v.criados(v.gam_de(save).read_bytes()) if z[1][0x280:0x284].lower() == b"uvt4"), None) if save else None
        if ficha:
            gastas[k] = prontas(ficha)
        if druida := next((z[1] for z in v.criados(v.gam_de(save).read_bytes()) if z[1][0x280:0x284].lower() == b"uvt3"), None) if save else None:
            vida = struct.unpack_from("<H", druida, 0x26)[0] - struct.unpack_from("<H", druida, 0x24)[0]  # a que falta depois da cura
    texto = log.read_text(errors="replace") if log.is_file() else ""
    # os 60 de dano viram 45 na dificuldade da prova (31/12): a conta e em cima do que ele perdeu de fato
    s, linhas = comparar(texto, gastas, vida + sum(int(x.split()[2]) for x in texto.splitlines() if re.fullmatch(r"cura-propria \S+ \d+ 0 DRUIDA\s*", x)))
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
