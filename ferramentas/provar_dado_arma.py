#!/usr/bin/env python3
"""provar_dado_arma.py - P308 e P312, em partida, numa COPIA: o dado de dano de cada arma, lido na conta que o proprio motor escreve de cada golpe ("Extra Feedback").

Seis pessoas batem num ogro que nao morre, cada uma com uma arma. O esperado (quantos dados, faces, bonus) vem do proprio arquivo da arma; o livro contra o arquivo e com armas_do_livro.py.
Durante a partida a arma perde os requisitos (classe, Forca, nivel), porque a equipe do save e a que ha: aqui se mede o golpe, nao quem pode usar.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_dado_arma.py COPIA DESTINO [--armas a,b,c...] [--ms 90000] [--so-comparar]     (seis armas por etapa; ~4 min com seis)
Saida 0 = toda jogada cabe no dado, a media bate e o bonus e o do arquivo; 1 = diferente; 2 = alguma arma com menos de 8 golpes certos.
"""
import argparse
import math
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))

ARMAS = "uvmal0,uvmal1,uvmal4,halb01,sw1h01,sper01"
GOLPES = 8


def dado(b):
    """(quantos dados, faces, bonus) do primeiro ataque de um .itm"""
    h = struct.unpack_from("<I", b, 0x64)[0]
    return b[h + 0x18], b[h + 0x16], struct.unpack_from("<h", b, h + 0x1A)[0]


def grupos(armas, n=6):
    return [armas[i:i + n] for i in range(0, len(armas), n)]


def comparar(golpes, dados):
    """(linhas, falhas, faltas); golpes = [(arma, jogada, bonus)]"""
    linhas, ruim, falta = [], [], []
    for arma, (n, f, bonus) in dados.items():
        x = [j for a, j, _ in golpes if a == arma]
        if len(x) < GOLPES:
            falta.append(f"SEM PROVA: {arma} acertou {len(x)} vez(es)")
            continue
        media, certa = sum(x) / len(x), n * (f + 1) / 2
        folga = 3 * math.sqrt(n * (f * f - 1) / 12 / len(x))
        b = sorted({z for a, _, z in golpes if a == arma})
        linhas.append(f"{arma:8} {n}d{f}+{bonus}: {len(x)} golpes, de {min(x)} a {max(x)}, media {media:.1f} (certa {certa:.1f}, folga {folga:.1f}), bonus {b}")
        if min(x) < n or max(x) > n * f or abs(media - certa) > folga:
            ruim.append(f"{arma}: a jogada nao e {n}d{f}: {sorted(x)}")
        if b != [bonus]:
            ruim.append(f"{arma}: bonus {b}, no arquivo {bonus}")
    return linhas, ruim, falta


def roteiro(mc, gs, ms):
    """(Lua, passos) da partida: uma etapa por grupo de armas"""
    ev, quem = mc.r.eval_, [g[0] for g in mc.GENTE]
    em = lambda q, *acoes: " ".join(ev(f'ActionOverride("{q}",{a})') for a in acoes)  # noqa: E731
    x, y = mc.ONDE
    cria, vira = mc.d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    fs = [(cria[0], cria[1]), (vira[0], vira[1]),
          (4000, f"if game:GetPartyAI() then game:ToggleAI() end C:CreateCreature('OGRE01') {em(mc.ALVO, *parado, f'JumpToPoint([{x}.{y}])')} "
           + em("UVT0", *(f'ApplySpellRES("{s}","{mc.ALVO}")' for s in ("UVRVIVE", "UVRABRE"))) + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)"))]
    mostra = []
    for i, g in enumerate(gs):
        par = list(zip(quem, g))
        fs += [(3000, " ".join(em(q, "ClearActions(Myself)", f'CreateItem("{a}",1,0,0)') for q, a in par)),
               (4000, " ".join(em(q, 'XEquipItem("' + a + '",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)") for q, a in par)),
               (3000, " ".join(em(q, f"JumpToPoint([{x + dx}.{y + dy}])") for q, (dx, dy) in zip(quem, mc.VOLTA))),
               (ms, f"uvLog('ETAPA g{i}') " + " ".join(em(q, f'Attack("{mc.ALVO}")') for q, _ in par))]
        mostra.append(len(fs))
    fs.append((1000, "uvLog('ETAPA fim') uvLog('fim')"))
    lua = mc.r.MOTOR + mc.OUVE + "uvP = {\n" + "".join(f"  {{{t}, function() {mc.p.PRONTO}{c} end}},\n" for t, c in fs) + "}\n"
    # cada `log:` espera 40 s; repetido, so o ultimo reprova
    passos = mc.v.ABRE + "".join(f"log:UVREF.fase.{n}[.] " * (2 + ms // 40000) + f"espera:5 foto:g{i} " for i, n in enumerate(mostra)) + f"pula:UVREF.fase.{len(fs)}[.]"
    return lua, passos.split()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--armas", default=ARMAS)
    ap.add_argument("--ms", type=int, default=90000)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    import gerar_magias_iwd2 as gm  # noqa: PLC0415
    import medir_regras_combate as mc  # noqa: PLC0415
    from provar_corpos import livre  # noqa: PLC0415
    a.copia, gs = a.copia.resolve(), grupos(a.armas.lower().split(","))
    l = gm.Leitor(a.copia)
    itens = {i: l.ler(i, "itm") for g in gs for i in g}
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova"):
            sys.exit("so numa copia _prova-*: mexe no override")
        ov = {f.name.lower(): f for f in (a.copia / "override").iterdir()}
        postos = {ov.get(f"{i}.itm", a.copia / f"override/{i}.itm"): i for i in itens}
        velho = {f: f.read_bytes() if f.exists() else None for f in postos}
        try:
            for f, i in postos.items():
                f.write_bytes(livre(itens[i]))
            m = mc.magias()
            if not mc.mv.jogar(a, {n: m[n] for n in ("UVRVIVE", "UVRABRE")}, *roteiro(mc, gs, a.ms)):
                return 2
        finally:
            for f, b in velho.items():
                f.write_bytes(b) if b is not None else f.unlink(missing_ok=True)
    arq = a.destino / "partida/jogo.log"
    if not arq.is_file():
        print("SEM PROVA: nao ha partida")
        return 2
    log = arq.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ERRO.*", log), sep="\n")
    nomes = mc.nomes(mc.v.gam_de(mc.ida.equipe()).read_bytes())  # {nome na tela: classe}
    vaga = {classe: i for i, (_, classe, *_) in enumerate(mc.GENTE)}
    golpes = []
    for etapa, classe, _c, _a, dano in mc.registro(log, nomes):
        if dano and etapa.startswith("g") and vaga[classe] < len(gs[int(etapa[1:])]):
            golpes.append((gs[int(etapa[1:])][vaga[classe]], dano["Roll"], dano["DamageMod"]))
    linhas, ruim, falta = comparar(golpes, {i: dado(b) for i, b in itens.items()})
    print(*linhas, *ruim, *falta, sep="\n")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
