#!/usr/bin/env python3
"""provar_objetos.py - P59, numa COPIA com o componente 690 do univo_eet: quem ganhou pocao BEBE quando precisa?

Cria ao lado do jogador um gladiador (so tem o roteiro uvpocao) e um ladrao, salva, fere o gladiador em 70% da vida e envenena o ladrao; espera e salva de novo.
As fichas dentro da area salva dizem quantas pocoes sobraram e a vida. Sem teclado: motor uvTick() do provar_reforma.py.
Uso: python3 ferramentas/provar_objetos.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET [--ladrao ARQUIVO] [--so-comparar] [--sem-depuracao]   (~1 min)
Saida 0 = os dois beberam; 1 = alguem nao bebeu; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import auditar_fichas as af  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

VENENO = "sppr411"  # magia Veneno, de sacerdote


def quem_na_area(save):
    """{nome de roteiro: (ficha, {objeto: cargas})} de cada criatura das areas do save"""
    b = next(p for p in Path(save).iterdir() if p.name.upper() == "BALDUR.SAV").read_bytes()
    out, o = {}, 8
    while o + 4 <= len(b):
        t, = struct.unpack_from("<I", b, o)
        area = b[o + 4:o + 4 + t].lower().rstrip(b"\0").endswith(b".are")
        _, c = struct.unpack_from("<II", b, o + 4 + t)
        o += 12 + t
        d = zlib.decompress(b[o:o + c]) if area else b""
        o += c
        i = d.find(b"CRE V1.0")
        while i >= 0:
            f = d[i:]
            _, io, n = struct.unpack_from("<3I", f, 0x2B8)
            out[af.res(f[0x280:0x2A0])] = ({"vida": struct.unpack_from("<HH", f, 0x24)},
                                          {af.res(f[io + 20 * k:io + 20 * k + 8]): struct.unpack_from("<H", f, io + 20 * k + 10)[0] for k in range(n)})
            i = d.find(b"CRE V1.0", i + 8)
    return out


def fases(ladrao):
    salva = r.eval_("SaveGame(1)")
    return [(1500, f"C:CreateCreature('glad1') C:CreateCreature('{ladrao}')"), (6000, salva),
            (500, r.eval_('ApplyDamagePercent("gladiator",70,CRUSHING)')), 
            # sem isto o ladrao as vezes resiste ao veneno (teste contra morte) e nao tem por que beber: 23/12, saida 1 sem defeito nenhum
            (500, r.eval_(f'ChangeStat("{ladrao}",SAVEVSDEATH,30,SET)') + " " + r.eval_(f'ActionOverride("{ladrao}",ReallyForceSpellRES("{VENENO}",Myself))')),
            (18000, "uvLog('espera')"), (6000, salva), (1000, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--ladrao", default="hobart")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        original, fs = lembra(menu), fases(a.ladrao)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = (v.ABRE + "log:UVREF.fase.2[.] log:UVREF.fase.2[.] saves:antes,1 log:UVREF.fase.4[.] espera:3 foto:ferido "
                   + "log:UVREF.fase.6[.] " * 2 + "saves:depois,2 foto:fim").split()
        try:
            alvo.write_text(r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fs) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro)
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    antes, depois = (v.ultimo(a.destino / "partida" / q) for q in ("antes", "depois"))
    if not antes or not depois:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    x, y, ruim = quem_na_area(antes), quem_na_area(depois), 0
    for quem, objeto in (("gladiator", "potn08"), (a.ladrao, "potn20")):
        if quem not in x or objeto not in x[quem][1]:
            print(f"SEM PROVA: {quem} nao esta na area com {objeto}")
            return 2
        doses = [sum(z[quem][1].get(o, 0) for o in (objeto, "dw#" + objeto.replace("potn", "ptn"))) if quem in z else None for z in (x, y)]
        bebeu = doses[1] is not None and doses[1] < doses[0]
        ruim |= not bebeu
        print(quem, objeto, "antes", doses[0], "depois", doses[1], "vida", x[quem][0]["vida"], ">", y[quem][0]["vida"] if quem in y else "morreu", "bebeu" if bebeu else "NAO BEBEU")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
