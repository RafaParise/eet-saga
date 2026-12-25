#!/usr/bin/env python3
"""provar_dominios_jogo.py - P95 e P96, numa COPIA com os componentes 970 e 980: os 15 kits de classe do IWD2 na CRIACAO e a magia de dominio em jogo.

(1) criacao: os 15 kits escolhidos na tela (humano), do genero ate a aparencia, em tres partidas ao mesmo tempo; foto do resumo de cada um;
(2) jogo: um clerigo de Ilmater criado do zero comeca o BG1; o save tem de trazer o dominio do 1o nivel, uma vez por dia; fotos do botao e da escolha;
(3) nivel: uma clerica posta no nivel 11 lanca a copia de sacerdote e a de mago da mesma magia: a copia dura o que o nivel 11 da, a de mago dura o do nivel 1.
Uso: python3 ferramentas/provar_dominios_jogo.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar] [--partes criacao,jogo,nivel]   (~2 min)
Saida 0 = tudo certo; 1 = algo errado; 2 = alguma partida nao acabou.
"""
import argparse
import concurrent.futures
import re
import shutil
import signal
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import kits_iwd2 as k  # noqa: E402
import prova_rapida as rapida  # noqa: E402
import provar_equipe as q  # noqa: E402
import provar_racas as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

HUMANO, CLERIGO = 1, 3
CLASSE = {"CLERIC": CLERIGO, "PALADIN": 6, "MONK": 20}
PARTES, NIVEL = 3, 11
DIFERENCA = 90  # segundos entre o nivel 1 e o NIVEL: menos que isso se confunde com o tempo da partida
MENU1 = "UVG11"
E_ = r.eval_


def numeros(tabela):
    """{KIT: linha do kitlist.2da}, que e o numero do kit na tela de criacao"""
    return {x[1].upper(): int(x[0]) for x in (y.split() for y in tabela.splitlines()) if len(x) > 8 and x[0].isdigit()}


def casos(tabela):
    n = numeros(tabela)
    return [(kit, HUMANO, CLASSE[k.KITS[kit][0].split("_")[0]], n[kit]) for kit in k.KITS]


def lua(todos):
    base = p.lua()
    base = base[:base.index("uvP = {")]
    base += "function uvMundo() if e:GetActiveEngine() ~= worldScreen then uvN = uvN - 1 end end\nlocal n = Infinity_GetINIValue('Program Options', 'UVPARTE', 0)\n"
    for parte in range(PARTES):
        fases = [(400, f"uvLog('parte {parte}')")]
        for i, (_, raca, classe, kit) in enumerate(todos):
            if i % PARTES == parte:
                fases += [(500, f"uvCria({i}, {raca}, {classe}, {kit})"), (2500, f"uvLog('foto {i}')"), (300, "uvVolta()")]
        base += f"if n == {parte} then uvP = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in [*fases, (500, "uvLog('fim')")]) + "} end\n"
    i = next(i for i, x in enumerate(todos) if x[0] == "OHILMATER")
    fases = [(500, f"uvCria({i}, {HUMANO}, {CLERIGO}, {todos[i][3]})"), (800, "uvLog('fim')"), (9000, "uvMundo()"), (1500, E_("SaveGame(1)")), (500, "uvLog('gravou')")]
    return base + f"if n == {PARTES} then uvP = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases) + "} end\n"


def passos(parte, total):
    entra = f"{f.MENU} clique:390,315 espera:2 clique:390,315 espera:2.5 "
    if parte < PARTES:
        for i in range(parte, total, PARTES):
            entra += f"log:UVREF.(foto.{i}$|PRESO) " + f"espera:1 foto:kit{i:02} "
        return (entra + "log:UVREF.(fim|PRESO)").split()
    return (f"{entra} log:UVREF.(fim|PRESO) {f.APARENCIA} texto:Prova espera:1 {f.JOGAR} tecla:Escape log:UVREF.gravou saves:save,1 foto:mundo "
            "clique:731,556 espera:2 foto:poderes clique:387,556 espera:2 foto:escolha clique:191,556 espera:2 foto:mira clique:667,424 espera:5 foto:lancou").split()


def criar(copia, destino, todos, quais):
    menu, alvo = copia / "override/ui.menu", copia / "override" / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    original = menu.read_bytes()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))

    def joga(i):
        shutil.rmtree(destino / f"parte{i}", ignore_errors=True)
        subprocess.run([sys.executable, f.__file__, str(copia), str(destino / f"parte{i}"), "--sem-depuracao", f"--ini=UVPARTE={i}", *passos(i, len(todos))],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=400)
    try:
        alvo.write_text(lua(todos), encoding="utf-8")
        menu.write_bytes(r.gancho(original.decode("utf-8"), {"name 'CHARGEN'": "uvTick()", "name 'LEFT_SIDEBAR'": "uvTick()"}).encode("utf-8"))
        with concurrent.futures.ThreadPoolExecutor(3) as fila:
            list(fila.map(joga, quais))
    finally:
        menu.write_bytes(original)
        alvo.unlink(missing_ok=True)


def conferir_criacao(todos, logs):
    """[(kit, erro ou None)]"""
    out = []
    for i, (nome, _, classe, kit) in enumerate(todos):
        log = logs[i % PARTES]
        recusou = [f"{x} {n}" for x, n in (("classe", classe), ("kit", kit)) if not re.search(rf"UVREF OFERECE {i} {x} {n} sim:", log)]
        out.append((nome, "nao ofereceu " + ", ".join(recusou) if recusou else None if re.search(rf"UVREF CRIADO {i} <<", log) else "nao chegou ao fim da criacao"))
    return out


def par(solto):
    """(copia de sacerdote, original de mago) da magia em si mesmo cujo prazo mais cresce ate o NIVEL; o numero muda a cada instalacao, por isso sai dos arquivos"""
    achados = []
    for nome, arq in solto.items():
        if not re.fullmatch(r"uvw\d{3}\.spl", nome):
            continue
        b = arq.read_bytes()
        if struct.unpack_from("<I", b, 0x18)[0] & 0x400 or b[struct.unpack_from("<I", b, 0x64)[0] + 0xC] not in (1, 5):  # hostil, ou de area
            continue
        try:
            cresce = prazo(b, NIVEL) - prazo(b, 1)
        except ValueError:  # forma sem efeito com prazo
            continue
        if cresce >= DIFERENCA:
            achados.append((-cresce, nome[3:6]))
    return (f"UVW{min(achados)[1]}", f"SPWI{min(achados)[1]}") if achados else None


def duracoes(ficha, agora, duas):
    """{magia: segundos que faltam} dos efeitos com prazo da ficha (formato v2)"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    out = {}
    for i in range(o, o + 264 * n, 264):
        fonte = ficha[i + 0x8C:i + 0x94].split(b"\0")[0].decode("latin1").upper()
        if fonte in duas:
            out[fonte] = max(out.get(fonte, 0), struct.unpack_from("<I", ficha, i + 0x20)[0] / 15 - agora)
    return out


def prazo(spl, nivel):
    """segundos do maior efeito da forma daquele nivel"""
    ho, nh, eo = struct.unpack_from("<IHI", spl, 0x64)
    h = max((ho + 40 * i for i in range(nh) if struct.unpack_from("<H", spl, ho + 40 * i + 0x10)[0] <= nivel), key=lambda x: struct.unpack_from("<H", spl, x + 0x10)[0])
    n, j = struct.unpack_from("<HH", spl, h + 0x1E)
    return max(struct.unpack_from("<I", spl, eo + 48 * i + 0xE)[0] for i in range(j, j + n))


def nivel(copia, destino, base, equipe, duas):
    pasta = destino / "base"
    shutil.rmtree(pasta, ignore_errors=True)
    shutil.copytree(base, pasta)
    gam = v.gam_de(pasta)
    resref, ficha = next(x for x in v.criados(v.gam_de(equipe).read_bytes()) if x[1][0x273] == CLERIGO)
    b = bytearray(ficha)
    b[0x234] = NIVEL
    gam.write_bytes(v.montar(gam.read_bytes(), [(resref, bytes(b))]))
    quem = f"{v.MARCA}0"
    # cada uma na sua partida: a segunda tira a primeira
    fases = {m: [(2500, E_(f'ActionOverride("{quem}",ReallyForceSpellRES("{m}",Myself))')), (4000, "uvLog('magias') " + E_("SaveGame(1)")), (500, "uvLog('fim')")] for m in duas}
    x = rapida.rodar(copia, destino, fases, dict.fromkeys(duas, "log:UVREF.fim saves:fim,1 foto:fim"), base=pasta)
    print(*(y for z in x.values() for y in z if y.startswith("ERRO")), sep="\n", end="")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--partes", default="criacao,jogo,nivel")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, partes = a.copia.resolve(), a.partes.split(",")
    if not a.copia.name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    solto = {x.name.lower(): x for x in (a.copia / "override").iterdir()}
    if f"{MENU1}.spl".lower() not in solto:
        print("falta o componente 980")
        return 2
    duas = par(solto)
    if "nivel" in partes and not duas:
        print("SEM PROVA: nenhuma copia de sacerdote dura mais a cada nivel nesta instalacao")
        return 2
    todos = casos(solto["kitlist.2da"].read_text(encoding="latin1"))
    if not a.so_comparar:
        if quais := ([*range(PARTES)] if "criacao" in partes else []) + ([PARTES] if "jogo" in partes else []):
            criar(a.copia, a.destino, todos, quais)
        if "nivel" in partes:
            nivel(a.copia, a.destino, a.base, a.equipe, duas)
    ruim = 0
    if "criacao" in partes:
        logs = [(a.destino / f"parte{i}/jogo.log").read_text(encoding="utf-8", errors="replace") for i in range(PARTES)]
        for nome, erro in conferir_criacao(todos, logs):
            print(f"{nome}: {erro or 'criado'}")
            ruim |= bool(erro)
        if any("UVREF fim" not in x for x in logs):
            print("SEM PROVA: uma partida da criacao nao chegou ao fim")
            ruim = 2
    if "jogo" in partes:
        gams = q.lidos(a.destino / f"parte{PARTES}")
        memo = c.ler_cre(q.protagonista(max(gams, key=lambda g: struct.unpack_from("<I", g, 8)[0])))["memo"] if gams else {}
        print("Ilmater nivel 1 no jogo:", f"{memo[MENU1]} vez(es) por dia" if memo.get(MENU1) else "SEM o dominio" if gams else "SEM SAVE")
        ruim = 2 if not gams else ruim or int(memo.get(MENU1) != 1)
    if "nivel" in partes:
        dur = {}
        for m in duas:
            if not (s := next((a.destino / m / "fim").glob("000000001-*"), None)):
                print(f"SEM PROVA: a partida da {m} nao gravou")
                return 2
            g = v.gam_de(s).read_bytes()
            dur |= duracoes(next(x for _, x in v.criados(g) if x[0x273] == CLERIGO), struct.unpack_from("<I", g, 8)[0], duas)
        spl = solto[f"{duas[0]}.spl".lower()].read_bytes()
        quer = {duas[0]: prazo(spl, NIVEL), duas[1]: prazo(spl, 1)}
        print("prazo que falta:", {x: round(y) for x, y in dur.items()}, "| esperado:", quer)
        ruim = ruim or int(any(not quer[x] - 30 <= dur.get(x, -99) <= quer[x] for x in quer))
    return ruim


if __name__ == "__main__":
    sys.exit(main())
