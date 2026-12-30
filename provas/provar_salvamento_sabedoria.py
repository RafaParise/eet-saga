#!/usr/bin/env python3
"""provar_salvamento_sabedoria.py - P276, numa COPIA: o salvamento_sabedoria.tph (componente 2090) da em jogo o que o livro manda?

Os arquivos saem do proprio .tph, instalado num jogo de rascunho com as tabelas da copia; entram na copia so enquanto a partida dura. Cinco criados sem itens, com Sabedoria 10, 18, 3, 15 e 16:
  s1: cada um com o bonus do livro (tabela 5) na escola do Encantamento, um so; ao lado da equipe, um bicho criado com Sabedoria 18 nasce com +4 e outro com 9, sem nada
      um terceiro, de Sabedoria 18, nasce longe (28/12: la o efeito que se renova ficou 50 s sem disparar); so conta de s3 em diante, depois de vir para perto
  s2: salvamento posto em 5 e 120 magias de Encantamento e 30 de Evocacao (9 renovacoes no meio: com 30, o instante sem bonus so aparecia por sorte): com 18 o Encantamento nunca pega (1 + 4 = 5) e a Evocacao pega em alguma; com 10 o Encantamento pega em alguma
      (o controle erra por acaso 1 vez em mil: 0,8 elevado a 30; uma magia por vez em cada um, porque no mesmo instante o motor reusa a rolagem; e o 1 nao falha sozinho: medir_regras_sorte.py)
  s3: a Sabedoria do 1o vai a 17 e a do 2o a 8, e o UVSABR e posto de novo em todos: o bonus acompanha e nada soma
  s4: recarregado o s3, com o efeito ativo: tudo igual (uma marca posta depois de salvar tem de sumir, senao nao recarregou)
  s5 e s6: o 5o veste um amuleto que poe a Sabedoria em 3 (o +2 vira -3) e depois o tira (volta ao +2); o save diz se vestiu e se tirou
Uso: python3 provar_salvamento_sabedoria.py COPIA DESTINO [--so-comparar] [--instalado]   (~4 min)   Saida 0 = como o livro; 1 = defeito; 2 = sem prova
  --instalado: usa o componente que ja esta na copia; so entram as magias e os dois bichos de prova
"""
import argparse
import contextlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

import medir_regras_vida as mv
import provar_classes as pc
from chave_jogo import K

des, p, r, v = mv.des, mv.p, mv.r, mv.v
MOD = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/mods/univo_eet/lib"
CONSERTO = Path(__file__).with_name("salvamento_sabedoria.tph")
LIVRO = {1: -6, 2: -4, 3: -3, 4: -2, 5: -1, 6: -1, 7: -1, **{n: 0 for n in range(8, 15)}, 15: 1, 16: 2, 17: 3, **{n: 4 for n in range(18, 26)}}  # PHB, tabela 5
SAB = {"UVT0": 10, "UVT1": 18, "UVT2": 3, "UVT3": 15, "UVT4": 16}
MUDA = {**SAB, "UVT0": 17, "UVT1": 8}
LONGE = "UVRLONGE"
BICHOS = {"UVRSAB18": 18, "UVRSAB09": 9, LONGE: 18}
LUGAR = {"UVRSAB18": (1180, 700), "UVRSAB09": (1040, 700), LONGE: (1110, 720)}  # ao lado da equipe
PASSO = 220  # ms entre uma magia e outra
VEZES, GOTAS, PARADAS, SUJO, AMULETO = 120, 150, ("s1", "s2", "s3", "s4", "s5", "s6"), "UVRSUJO", "UVRAMUL"
ENCANTO, EVOCACAO = 4, 6  # MSCHOOL.IDS


def bicho(ogro, nome, sab):
    """um ogro parado, sem roteiro, com a Sabedoria dada"""
    b = bytearray(ogro)
    b[0x23B], b[0x270] = sab, 128
    for o in (0x248, 0x250, 0x258, 0x260, 0x268):
        b[o:o + 8] = b"NONE".ljust(8, b"\0")
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    return bytes(b)


def montar(copia, d, vezes=1, extra=None):
    """instala o .tph `vezes` vezes num jogo de rascunho em `d`, com as tabelas da copia; devolve o override depois de cada vez, {nome: bytes}"""
    (d / "override").mkdir()
    (d / "lang/en_US").mkdir(parents=True)
    shutil.copy(copia / "chitin.key", d)
    shutil.copy(copia / "lang/en_US/dialog.tlk", d / "lang/en_US")
    (d / "data").symlink_to(copia / "data")
    for z in (copia / "override").iterdir():
        if z.suffix.lower() in (".ids", ".2da"):
            shutil.copy(z, d / "override" / z.name.lower())
    for n, b in (extra or {}).items():
        (d / "override" / n.lower()).write_bytes(b)
    (d / "univo_eet/lib").mkdir(parents=True)
    shutil.copy(MOD / "feitico.tpa", d / "univo_eet/lib")
    fotos = []
    for i in range(vezes):
        mod = f"vez{i}"
        (d / mod).mkdir()
        shutil.copy(CONSERTO, d / mod)
        (d / mod / f"{mod}.tp2").write_text(f"BACKUP ~{mod}/backup~\nAUTHOR ~univo~\nBEGIN ~{mod}~\nINCLUDE ~{mod}/{CONSERTO.name}~\n")
        x = subprocess.run(["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view", f"{mod}/{mod}.tp2", "--force-install", "0"],
                           cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=200)
        if "SUCCESSFULLY INSTALLED" not in x.stdout:
            raise RuntimeError(x.stdout[-1500:])
        fotos.append({z.name.lower(): z.read_bytes() for z in (d / "override").iterdir()})
    return fotos


def testa(escola):
    """uma marca (+1 em achar armadilhas) que o salvamento contra magia evita, da escola dada"""
    b = bytearray(des.magia(91, 1, 0))
    b[0x25] = escola
    struct.pack_into("<I", b, 0x9A + 0x24, 1)
    return bytes(b)


def amuleto(base):
    """um amuleto do jogo, com um efeito so: Sabedoria 3 enquanto vestido"""
    b = bytearray(base)
    onde, primeiro, quantos = struct.unpack_from("<IHH", b, 0x6A)
    if struct.unpack_from("<H", b, 0x68)[0] or primeiro or quantos != 1:
        raise ValueError("o amuleto de base mudou: esperava um efeito e nenhuma habilidade")
    struct.pack_into("<I", b, 0x1E, 0)  # todos podem usar
    b[onde:onde + 48] = bytes(48)
    struct.pack_into("<HBBiiBB", b, onde, 49, 1, 0, 3, 1, 2, 0)
    b[onde + 0x12] = 100
    return bytes(b)


def magias():
    return {"UVRENCA": testa(ENCANTO), "UVREVOC": testa(EVOCACAO), SUJO: des.magia(91, 1, 0), "UVRSAB17": des.magia(49, 17, 1), "UVRSAB8": des.magia(49, 8, 1),
            **{f"UVRSAL{i}": des.magia(op, 5, 1) for i, op in enumerate((33, 34, 35, 36, 37))}}


def fases():
    ev = r.eval_
    salva = (12000, ev("SaveGame(1)"))

    def em(quem, *spl):
        return " ".join(ev(f'ActionOverride("{q}",ApplySpellRES("{s}",Myself))') for q in quem for s in spl)

    def perto(*quem):
        return " ".join(ev(f'ActionOverride("{q}",JumpToPoint([{LUGAR[q][0]}.{LUGAR[q][1]}]))') for q in quem)
    cria = " ".join(f"C:CreateCreature('{n}')" for n in BICHOS) + " " + perto("UVRSAB18", "UVRSAB09")
    return [(9000, cria + " " + em(SAB, "UVSABR")), salva,  # 1 2
            (2000, em(SAB, *(f"UVRSAL{i}" for i in range(5)))), (GOTAS * PASSO + 8000, f"uvGota = {GOTAS}"), salva,  # 3 a 5
            (9000, em(["UVT0"], "UVRSAB17") + " " + em(["UVT1"], "UVRSAB8") + " " + em(SAB, "UVSABR") + " " + perto(LONGE)), salva,  # 6 7
            (2000, em(["UVT0"], SUJO)), (14000, "loadScreen:LoadGame(uvNovo())"), salva,  # 8 a 10
            (1500, ev(f'ActionOverride("UVT4",GiveItemCreate("{AMULETO}",Myself,1,0,0))')), (9000, ev(f'ActionOverride("UVT4",XEquipItem("{AMULETO}",Myself,SLOT_AMULET,EQUIP))')), salva,  # 11 a 13
            (1500, ev(f'ActionOverride("UVT4",XEquipItem("{AMULETO}",Myself,SLOT_AMULET,UNEQUIP))')), (9000, ev(f'ActionOverride("UVT4",DestroyItem("{AMULETO}"))')), salva, (1000, "uvLog('fim')")]  # 14 a 17


GOTA = """
uvTickGota = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvGota and uvGota > 0 and t > (uvGotaT or 0) and e:GetActiveEngine() == worldScreen then
    uvGotaT = t + %d
    uvGota = uvGota - 1
    for i = 0, 4 do uvC:Eval('ActionOverride("UVT' .. i .. '",ApplySpellRES("' .. (uvGota %% 5 == 0 and 'UVREVOC' or 'UVRENCA') .. '",Myself))') end
    if uvGota == 0 then uvLog('GOTAS todas') end
  end
  return uvTickGota()
end
""" % PASSO


def lua():
    return (r.MOTOR + GOTA + "function uvNovo() return '000000001-(Abdel)-Gravação-Rápida-3' end\nuvP = {\n"
            + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n")


def passos():
    onde = [i for i, (_, x) in enumerate(fases(), 1) if "SaveGame" in x]
    return (v.ABRE + " ".join((f"log:UVREF.fase.{i - 1}[.] espera:25 " if nome == "s2" else "") + f"log:UVREF.fase.{i}[.] espera:3 saves:{nome},{min(n, 4)}" for n, (nome, i) in enumerate(zip(PARADAS, onde), 1)) + " foto:fim").split()


def ficha(f):
    """{sab, bonus: [(valor, modo, escola)], marcas: {magia: quantas}, amuleto: vestido?} de uma ficha do save"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    v2 = f[0x33]
    passo, op, p1, pai, especial = (264, 8, 0x14, 0x8C, 0x40) if v2 else (48, 0, 4, 0x14, 0x2C)
    vaga, (itens, quantos) = struct.unpack_from("<h", f, struct.unpack_from("<I", f, 0x2B8)[0] + 2 * 6)[0], struct.unpack_from("<II", f, 0x2BC)  # 6 = pescoco
    x = {"sab": f[0x23B], "bonus": [], "marcas": {}, "amuleto": 0 <= vaga < quantos and f[itens + 20 * vaga:itens + 20 * vaga + 8].split(b"\0")[0] == AMULETO.encode()}
    for e in range(o, o + n * passo, passo):
        qual = struct.unpack_from("<H", f, e + op)[0]
        if qual == 346:
            x["bonus"].append((*struct.unpack_from("<ii", f, e + p1), *struct.unpack_from("<I", f, e + especial)))
        elif qual == 91:
            m = f[e + pai:e + pai + 8].split(b"\0")[0].decode("latin-1").upper()
            x["marcas"][m] = x["marcas"].get(m, 0) + 1
    return x


def ler(save):
    """{nome: ficha()} da equipe e dos bichos de prova, em qualquer area do save"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    fichas = [g[a:a + t] for a, t in (struct.unpack_from("<II", g, e + 4) for e in range(o, o + 352 * n, 352))]
    sav, k = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes(), 8
    while k < len(sav):
        t, = struct.unpack_from("<I", sav, k)
        nome, c = sav[k + 4:k + 4 + t].split(b"\0")[0].upper(), struct.unpack_from("<I", sav, k + 8 + t)[0]
        k += 12 + t
        if nome.endswith(b".ARE"):
            a = zlib.decompress(sav[k:k + c])
            o, n = struct.unpack_from("<I", a, 0x54)[0], struct.unpack_from("<H", a, 0x58)[0]
            fichas += [a[x:x + y] for x, y in (struct.unpack_from("<II", a, e + 0x88) for e in range(o, o + 0x110 * n, 0x110)) if y]
        k += c
    nomes = {f[0x280:0x2A0].split(b"\0")[0].decode("latin-1").upper(): f for f in fichas}
    return {q: ficha(nomes[q]) for q in (*SAB, *BICHOS) if q in nomes}


def comparar(s):
    """(saida, linhas): s = {parada: ler(save)}"""
    ruim, sem = [], []

    def bonus(parada, quem):
        for q, sab in quem.items():
            x = s[parada].get(q)
            if not x:
                sem.append(f"{parada}: {q} nao esta no save")
                continue
            certo = [(LIVRO[sab], 0, ENCANTO)] if LIVRO[sab] else []
            if x["bonus"] != certo:
                ruim.append(f"{parada}: {q} com Sabedoria {sab}: {x['bonus']}, o livro manda {certo}")
    for parada in PARADAS:
        if not s.get(parada):
            return 2, [f"SEM PROVA: a partida nao chegou a {parada}"]
        bonus(parada, {**(SAB if parada in ("s1", "s2") else MUDA), **({"UVT4": 3} if parada == "s5" else {}), **{q: n for q, n in BICHOS.items() if q != LONGE or parada not in ("s1", "s2")}})
    if sem:
        return 2, [f"SEM PROVA: {x}" for x in sem]
    if (vestiu := [s[x]["UVT4"]["amuleto"] for x in ("s4", "s5", "s6")]) != [False, True, False]:
        return 2, [f"SEM PROVA: o amuleto devia estar fora, vestido e fora em s4, s5 e s6: {vestiu}"]
    m = {q: s["s2"][q]["marcas"] for q in SAB}
    conta = {q: (x.get("UVRENCA", 0), x.get("UVREVOC", 0)) for q, x in m.items()}
    if not conta["UVT0"][0] or not conta["UVT1"][1]:
        return 2, [f"SEM PROVA: os controles nao pegaram nenhuma vez (encanto, evocacao): {conta}"]
    if conta["UVT1"][0]:
        ruim.append(f"com Sabedoria 18 o encanto pegou {conta['UVT1'][0]} de {VEZES} vezes; com salvamento 5 e +4 nunca devia")
    if s["s4"]["UVT0"]["marcas"].get(SUJO):
        return 2, ["SEM PROVA: a marca posta depois de salvar continua la: nao recarregou"]
    return (1 if ruim else 0), [*ruim, f"pegou (encanto de {VEZES}, evocacao de {GOTAS - VEZES}): " + ", ".join(f"Sabedoria {SAB[q]} {c}" for q, c in conta.items())]


@contextlib.contextmanager
def com_prova(copia, arquivos):
    """as fichas de prova no lugar dos criados e os arquivos no override; na saida tudo volta"""
    normal, ov, velhos = v.criados, copia / "override", {}

    def com_sab(i, b):
        f = bytearray(pc.nua(b, 2, 0, (1, 0)))  # guerreiro 1
        f[0x23B] = SAB[f"UVT{i}"]
        return bytes(f)
    try:
        v.criados = lambda gam: [(reg, com_sab(i, f)) if f"UVT{i}" in SAB else (reg, f) for i, (reg, f) in enumerate(normal(gam))]
        for n, b in arquivos.items():
            alvo = ov / n.upper()
            velhos[alvo] = None
            alvo.write_bytes(b)
        yield
    finally:
        v.criados = normal
        for z in velhos:
            z.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--instalado", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        nomes = {z.name.lower() for z in (a.copia / "override").iterdir()}
        if ("uvsabr.spl" in nomes) != a.instalado:
            print("SEM PROVA: o componente", "nao esta na copia" if a.instalado else "ja esta na copia: use --instalado")
            return 2
        ogro = K(a.copia).pega("OGRE01", 0x3F1)
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
            feito = montar(a.copia, Path(t), extra={f"{n}.cre": bicho(ogro, n, s) for n, s in BICHOS.items()})[0]
        arquivos = {f"{AMULETO}.itm": amuleto(K(a.copia).pega("AMUL25", 0x3ED))} | {n: b for n, b in feito.items() if n.split(".")[0].upper() in BICHOS or n.startswith("uvsab") and not a.instalado}
        if usados := {n for n in arquivos if n in nomes}:
            print("SEM PROVA: ja ha arquivo de prova no override:", *usados)
            return 2
        with com_prova(a.copia, arquivos):
            if not mv.jogar(a, magias(), lua(), passos()):
                return 2
    arq = a.destino / "partida/jogo.log"
    print(*re.findall(r"UVREF ERRO.*", arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else ""), sep="\n")
    if not re.search(r"GOTAS todas.*UVREF fase 5[.]", arq.read_text(encoding="utf-8", errors="replace") if arq.exists() else "", re.S):
        print("SEM PROVA: as magias uma a uma nao acabaram antes do save s2")
        return 2
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        s[nome] = ler(x) if x else {}
        print(nome, {q: (z["sab"], z["bonus"], z["marcas"]) for q, z in s[nome].items()})
    saida, linhas = comparar(s)
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
