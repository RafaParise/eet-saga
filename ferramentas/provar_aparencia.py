#!/usr/bin/env python3
"""provar_aparencia.py - P98/P101 a P103, numa COPIA: o boneco e as cores trocados no jogo duram ao gravar, recarregar e trocar de armadura?

Uma partida por caso (CASOS), sobre um save que ja existe (so le): aplica a troca, fotografa, grava, veste, fotografa, grava, recarrega, fotografa e grava.
No fim le a ficha do protagonista em cada save (animacao em 0x28, sete cores em 0x2C). Os arquivos de prova saem do override no fim.
Uso: python3 ferramentas/provar_aparencia.py COPIA_DO_JOGO DESTINO --base PASTA_DO_SAVE [--casos magia,acao...] [--so-comparar]
"""
import argparse
import concurrent.futures
import re
import shutil
import signal
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as rapida  # noqa: E402
import provar_equipe as q  # noqa: E402
import provar_reforma as r  # noqa: E402
from chave_jogo import K  # noqa: E402

CORES = (1, 47, 54, 12, 23, 30, 60)  # metal, menor, maior, pele, couro, armadura, cabelo: numeros da paleta, longe dos do Abdel
# nome: (numero da animacao, acao, armadura que veste depois). A acao usa a magia de prova UVAP<caso> quando nao diz outra.
CASOS = {"magia": (0x6102, None, "PLAT01"), "acao": (0x6102, "Polymorph(FIGHTER_MALE_DWARF)", "PLAT01"),
         "bg1": (0x5600, None, "PLAT01"), "bg1mago": (0x5608, None, "CLCK15"), "capuz": (0x62A0, None, "PLAT01")}


def magia(anim, cores=CORES):
    """SPL de um nivel: efeito 53 (animacao) permanente e sete efeitos 7 (cor), tempo 1"""
    def ef(op, p1, p2):
        return struct.pack("<HBBIIBBIBB8sIIiII", op, 1, 0, p1, p2, 1, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)
    efeitos = [ef(53, anim, 2)] + [ef(7, c, i) for i, c in enumerate(cores)]
    cab = bytearray(0x72)
    cab[:8] = b"SPL V1  "
    struct.pack_into("<IIIIH", cab, 8, 0xFFFFFFFF, 0xFFFFFFFF, 0, 0, 0)
    cab[0x1C] = 4  # inata
    struct.pack_into("<I", cab, 0x34, 1)
    struct.pack_into("<IIIHIHH", cab, 0x50, 0xFFFFFFFF, 0xFFFFFFFF, 0x72, 0, 0, 0, 0)
    struct.pack_into("<IHIHH", cab, 0x64, 0x72, 1, 0x72 + 0x28, 0, 0)
    hab = bytearray(0x28)
    hab[0], hab[2], hab[0xC] = 1, 4, 5
    struct.pack_into("<HHHHHHHHHHHH", hab, 0xE, 0, 1, 1, 0, 0, 0, 0, 0, len(efeitos), 0, 1, 0)
    return bytes(cab + hab + b"".join(efeitos))


def arquivos(jogo):
    """{nome: bytes} da prova: magias, bonecos do BG1 com nome proprio e o manto de nivel 4 fixo"""
    k, out = K(jogo), {}
    for i, (anim, acao, _) in enumerate(CASOS.values()):
        if not acao:
            out[f"UVAP{i}.SPL"] = magia(anim)
    np = Path(jogo) / "NostalgiaPack"
    for anim, velho, novo in ((0x5600, "CHMF", "QHMF"), (0x5608, "CHMS", "QHMS")):
        ini = (np / "bg1_ini" / f"{anim:04x}.ini").read_text(encoding="latin1")
        out[f"{anim:04X}.INI"] = ini.replace(f"resref={velho}", f"resref={novo}").encode("latin1")
        for p in (np / "bg1_bam").iterdir():
            if p.name.upper().startswith(velho):
                out[novo + p.name.upper()[4:]] = p.read_bytes()
    for n in list(out):  # o manto: item 2W, 3W e 4W; no BG1 sao os niveis 5, 6 e 7 do S
        if n.startswith("QHMS") and n[4] in "567":
            out["QHMW" + str(int(n[4]) - 3) + n[5:]] = out[n]
    for novo, velho in (("QHMF", "CHMF"), ("QHMS", "CHMS"), ("QHMW", "CHMW")):  # figura do inventario
        for n in "1234567":
            if (f"{velho}{n}INV", 1000) in k.r or (Path(jogo) / "override" / f"{velho}{n}INV.BAM").is_file():
                out[f"{novo}{n}INV.BAM"] = k.pega(f"{velho}{n}INV", 1000)
    out["62A0.INI"] = re.sub(r"armor_max_code=\d", "armor_max_code=1", k.ler("6200", 0x802).decode("latin1").replace("=CHMW", "=QH4W")).encode("latin1")
    for n, t in k.r:
        if t == 1000 and n.startswith("CHMW4"):
            out["QH4W1" + n[5:] + ".BAM"] = k.ler(n, t)
    return out


def lua():
    t = r.MOTOR + "local n = Infinity_GetINIValue('Program Options', 'UVPARTE', 0)\n"
    foto, salva = "uvLog('pose')", r.eval_("SaveGame(1)")
    for i, (_, acao, veste) in enumerate(CASOS.values()):
        muda = r.eval_(f"ActionOverride(Player1,{acao or f'ApplySpellRES({chr(34)}UVAP{i}{chr(34)},Myself)'})")
        fases = [(2500, foto), (2500, salva), (1500, muda), (3000, foto), (2500, salva),
                 (1200, r.eval_(f'GiveItemCreate("{veste}",Player1,1,0,0)')),
                 (2500, r.eval_(f'ActionOverride(Player1,XEquipItem("{veste}",Player1,SLOT_ARMOR,EQUIP))')), (3000, foto), (3000, salva),
                 (7000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-3')"), (3000, foto), (1000, "uvLog('fim')")]
        t += f"if n == {i} then uvP = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases) + "} end\n"
    return t


def passos():
    def fase(n):
        return f"log:UVREF.fase.{n}[.] espera:1.2 "
    return (f"{f.MENU} clique:390,315 espera:2 clique:886,318 espera:4 clique:LOAD/LOAD_BUTTON espera:4 {fase(1)} foto:1antes {fase(4)} foto:2trocado "
            f"{fase(8)} foto:3vestido {fase(11)} saves:save,3 foto:4recarregado tecla:i espera:2 foto:5inventario").split()


def tintas(cre):
    """{lugar: cores} dos efeitos 7 da lista (o ultimo vale)"""
    out, (eo, en) = {}, struct.unpack_from("<II", cre, 0x2C4)
    for i in range(en):
        p = eo + 264 * i
        op, cor, lugar = struct.unpack_from("<I", cre, p + 8)[0], *struct.unpack_from("<II", cre, p + 0x14)
        if op == 7:
            out.setdefault(lugar, []).append(cor)
    return dict(sorted(out.items()))


def aparencia(cre):
    return f"0x{struct.unpack_from('<I', cre, 0x28)[0]:04X} {tuple(cre[0x2C:0x33])} tinta {tintas(cre)}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--ler", action="store_true", help="so diz a aparencia gravada nos saves de DESTINO")
    a = ap.parse_args(argv)
    if a.ler:
        print(*(aparencia(q.protagonista(g)) for g in q.lidos(a.destino)), sep="\n")
        return 0
    if set(a.casos.split(",")) - set(CASOS):
        ap.error(f"caso que nao existe: {a.casos}. Existem: {','.join(CASOS)}")
    casos = a.casos.split(",")
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        ov = a.copia / "override"
        menu, alvo = ov / "ui.menu", ov / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        tem = {p.name.upper() for p in ov.iterdir()}
        novos = {n: b for n, b in arquivos(a.copia).items() if n.upper() not in tem}
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)

        def joga(nome):
            shutil.rmtree(a.destino / nome, ignore_errors=True)
            with tempfile.TemporaryDirectory(prefix="uvap-", dir=Path.home() / ".cache") as t:
                shutil.copytree(a.base, Path(t) / "save" / a.base.name)
                rapida.jogar([sys.executable, f.__file__, str(a.copia), str(a.destino / nome), "--perfil", t, f"--ini=UVPARTE={list(CASOS).index(nome)}", *passos()], 400)
        try:
            for n, b in novos.items():
                (ov / n).write_bytes(b)
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {"name 'LEFT_SIDEBAR'": "uvTick()"}).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(3) as fila:
                list(fila.map(joga, casos))
        finally:
            devolve(menu, original)
            for p in [alvo, *(ov / n for n in novos)]:
                p.unlink(missing_ok=True)
    ruim = 0
    for nome in casos:
        fichas = [aparencia(q.protagonista(g)) for g in q.lidos(a.destino / nome)]
        print(nome, f"(pedido 0x{CASOS[nome][0]:04X} {CORES}):", *(fichas or ["SEM SAVE"]), sep="\n   ")
        ruim |= not fichas
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
