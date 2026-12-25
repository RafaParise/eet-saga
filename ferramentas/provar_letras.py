#!/usr/bin/env python3
"""provar_letras.py - P119/P120, numa COPIA: o motor aceita arma com letras que nao conhece (Z1) e corpo com altura de armas nossa (WZS)?

Tres partidas ao mesmo tempo sobre um save que ja existe (so le): controle (espada comum), letras (a mesma espada, 70% maior, com as letras Z1)
e corpo (Polymorph num modelo nosso: humano a 74x66, com espada, escudo e elmo na mesma escala). Os arquivos de prova saem do override no fim.
Uso: python3 ferramentas/provar_letras.py COPIA_DO_JOGO DESTINO --base PASTA_DO_SAVE        (~90 s; fotos e folha.png em DESTINO)
"""
import argparse
import concurrent.futures
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bam_foto  # noqa: E402
import foto_jogo as f  # noqa: E402
import gerar_aparencias as g  # noqa: E402
import provar_reforma as r  # noqa: E402

NUM = 0x62A0  # 0x56F0 nao serve: o motor desenha outro corpo (24/12/2026)
GNOMO = (.74, .66)
CASOS = {"controle": (None, ["SW1H01"]), "letras": (None, ["UVZ1"]), "corpo": (f"Polymorph({NUM})", ["SW1H01", "SHLD01", "HELM01"])}
LUGAR = {"SW1H01": "SLOT_WEAPON", "UVZ1": "SLOT_WEAPON", "SHLD01": "SLOT_SHIELD", "HELM01": "SLOT_HELMET"}


def bam_na_escala(b, sx, sy):
    """o mesmo BAM V1 com cada quadro na escala nova em volta do centro dele; paleta e ciclos iguais"""
    b = bam_foto.abre(b)
    nf, nc, rle, of, op, ol = struct.unpack_from("<HBBIII", b, 8)
    n_lista = max((sum(struct.unpack_from("<HH", b, of + 12 * nf + 4 * i)) for i in range(nc)), default=0)
    p_pal = 24 + 12 * nf + 4 * nc
    p_lista = p_pal + 1024
    inicio = p_lista + 2 * n_lista
    quadros, dados = bytearray(), bytearray()
    for n in range(nf):
        w, h, cx, cy, _ = struct.unpack_from("<HHhhI", b, of + 12 * n)
        nw, nh, px = w, h, b""
        if w and h:
            _, px, _ = bam_foto.cru(b, n)
            nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
            px = Image.frombytes("L", (w, h), px).resize((nw, nh), Image.Resampling.NEAREST).tobytes()
        quadros += struct.pack("<HHhhI", nw, nh, round(cx * sx), round(cy * sy), (inicio + len(dados)) | 0x80000000)
        dados += px
    return (b"BAM V1  " + struct.pack("<HBBIII", nf, nc, rle, 24, p_pal, p_lista) + bytes(quadros) + b[of + 12 * nf:of + 12 * nf + 4 * nc]
            + b[op:op + 1024] + b[ol:ol + 2 * n_lista] + bytes(dados))


def arquivos(jogo):
    fonte, out = g.Fonte(jogo), {}
    k = fonte.k
    bams = {n for n, t in k.r if t == g.BAM} | {n[:-4] for n in k.ov if n.endswith(".BAM")}

    def leva(de, para, sx, sy):
        achou = [n for n in bams if n.startswith(de) and not n.endswith("INV")]
        assert achou, de
        for n in achou:
            out[f"{para}{n[len(de):]}.BAM"] = g.aperta(bam_na_escala(k.pega(n, g.BAM), sx, sy))
    leva("WQLS0", "WQLZ1", 1.7, 1.7)
    leva("CHMB1", "ZGMB1", *GNOMO)
    for x in ("S0", "C0", "H0"):
        leva("WQL" + x, "WZS" + x, *GNOMO)
    for de, para in (("WPLS0INV", "WPLZ1INV"), ("CHMF1INV", "ZGMB1INV")):  # a figura do inventario segue as letras da arma e o resref_paperdoll do corpo
        out[f"{para}.BAM"] = fonte.figura(de)
    item = bytearray(k.pega("SW1H01", 0x3ED))
    item[0x22:0x24] = b"Z1"
    out["UVZ1.ITM"] = bytes(item)
    ini = g.troca(fonte.ini(0x6100), resref="ZGMB", resref_paperdoll="ZGMB", armor_max_code=1, height_code="WZS", height_code_helmet="WZS")
    out[f"{NUM:04X}.INI"] = g.troca(ini, height_code_shield="WZS").encode("latin1")
    return out


def fases(nome):
    acao, itens = CASOS[nome]
    foto = "uvLog('pose')"
    out = [(2500, foto)]
    if acao:
        out.append((1500, r.eval_(f"ActionOverride(Player1,{acao})")))
    for i in itens:
        out += [(1200, r.eval_(f'GiveItemCreate("{i}",Player1,1,0,0)')), (2000, r.eval_(f'ActionOverride(Player1,XEquipItem("{i}",Player1,{LUGAR[i]},EQUIP))'))]
    return out + [(3500, foto), (1000, "uvLog('fim')")]


def lua():
    t = r.MOTOR + "local n = Infinity_GetINIValue('Program Options', 'UVPARTE', 0)\n"
    for i, nome in enumerate(CASOS):
        t += f"if n == {i} then uvP = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(nome)) + "} end\n"
    return t


def passos(nome):
    return (f"{f.MENU} clique:390,315 espera:2 clique:886,318 espera:4 clique:LOAD/LOAD_BUTTON espera:4 log:UVREF.fase.1[.] espera:1 foto:antes "
            f"log:UVREF.fase.{len(fases(nome)) - 1}[.] espera:1.5 foto:depois espera:3 foto:depois2 espera:3 foto:depois3 espera:3 foto:depois4 tecla:i espera:2 foto:inventario").split()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--casos", default=",".join(CASOS))
    a = ap.parse_args()
    casos = a.casos.split(",")
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    ov = a.copia / "override"
    menu, alvo = ov / "ui.menu", ov / r.LUA
    if alvo.exists():
        sys.exit("outra prova esta usando esta copia")
    novos, tem = arquivos(a.copia), {p.name.upper() for p in ov.iterdir()}
    assert not {n.upper() for n in novos} & tem, "nome de prova ja existe no jogo"
    original = menu.read_bytes()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))

    def joga(nome):
        shutil.rmtree(a.destino / nome, ignore_errors=True)
        with tempfile.TemporaryDirectory(prefix="uvle-", dir=Path.home() / ".cache") as t:
            shutil.copytree(a.base, Path(t) / "save" / a.base.name)
            subprocess.run([sys.executable, f.__file__, str(a.copia), str(a.destino / nome), "--perfil", t, f"--ini=UVPARTE={list(CASOS).index(nome)}", *passos(nome)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    try:
        for n, b in novos.items():
            (ov / n).write_bytes(b)
        alvo.write_text(lua(), encoding="utf-8")
        menu.write_bytes(r.gancho(original.decode("utf-8"), {"name 'LEFT_SIDEBAR'": "uvTick()"}).encode("utf-8"))
        with concurrent.futures.ThreadPoolExecutor(3) as fila:
            list(fila.map(joga, casos))
    finally:
        menu.write_bytes(original)
        for p in [alvo, *(ov / n for n in novos)]:
            p.unlink(missing_ok=True)
    fotos = ("antes", "depois", "depois2", "depois3", "depois4", "inventario")
    folha, faltou = Image.new("RGB", (400 * len(fotos), 400 * len(casos))), 0
    for i, nome in enumerate(casos):
        for j, foto in enumerate(fotos):
            p = a.destino / nome / f"{foto}.png"
            if p.is_file():
                corte = (480, 60, 780, 360) if foto == "inventario" else (590, 340, 690, 440)  # em volta do protagonista
                folha.paste(Image.open(p).convert("RGB").crop(corte).resize((400, 400), 0), (400 * j, 400 * i))
            else:
                faltou = 1
        ImageDraw.Draw(folha).text((4, 400 * i + 4), nome, fill="yellow")
    folha.save(a.destino / "folha.png")
    print(a.destino / "folha.png", "FALTOU FOTO" if faltou else "")
    return faltou


if __name__ == "__main__":
    sys.exit(main())
