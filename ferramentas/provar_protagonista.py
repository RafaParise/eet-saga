#!/usr/bin/env python3
"""provar_protagonista.py - P302, em partida, numa COPIA com o componente 2060: quem puxa conversa com a equipe passa pelo outro, que esta perto, e fala com o protagonista, que esta longe.

Uma pessoa REAL por campanha (roteiro, conversa e lugar do jogo) e tres situacoes de borda com a mesma pessoa do BG1: protagonista invisivel, dormindo, e num canto sem caminho.
O save ja nasce com o protagonista longe, o outro ao lado da pessoa, e o sono ou a invisibilidade na ficha: montar a cena com a partida andando deixava a conversa sair antes dela (28/12).
Quem recebeu a conversa ganha a marca (LastTalkedToBy) no instante em que ela abre, pela mao do outro: perguntar depois falhava com quem fala e vai embora. A marca e lida no save.
Uso: ~/.cache/eet-vaga.sh python3 -u ferramentas/provar_protagonista.py COPIA DESTINO --base SAVE --equipe SAVE [--casos bg1,semcaminho] [--so-comparar]     (~1 min por caso)
Saida 0 = em todos a conversa aconteceu e com quem devia; 1 = com a pessoa errada, ou ninguem falou; 2 = alguma partida nao acabou. Sem o 2060 os de campanha tem de sair ERRO.
"""
import argparse
import collections
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from equipe_padrao import efeito as efeito_da_ficha  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = r.eval_
# caso: (area, ficha, quem tem de receber a conversa). "um dos dois" = o que importa e nao ficar presa
CASOS = {"bg1": ("BG0123", "RAHVIN", "protagonista"), "sod": ("BD5100", "BDFERRUS", "protagonista"), "iwd1": ("IW1000", "10BROGAN", "protagonista"), "iwd2": ("ID4004", "MWATER", "protagonista"),
         "bg2": ("AR1100", "VALRAN01", "protagonista"), "tob": ("AR5006", "SARVAM01", "protagonista"), "bp2": ("OH4100", "OHRHGUA1", "protagonista"),
         "invisivel": ("BG0123", "RAHVIN", "um dos dois"), "dormindo": ("BG0123", "RAHVIN", "outro"), "semcaminho": ("BG0123", "RAHVIN", "um dos dois")}
PERTO, LONGE = 7, 32  # casas do mapa de busca (16x12), pelo caminho
FALA = """
uvPrimeira, uvDito, uvSalvo, uvFim = true, 0, false, false
function uvFala()
  local t = Infinity_GetClockTicks()
  if uvPrimeira or t - uvDito > 2500 then
    uvA('ActionOverride(Player2,GiveItemCreate("uvmarca",LastTalkedToBy("' .. uvNomes[Infinity_GetINIValue('Program Options', 'UVPARTE', 0) + 1] .. '"),1,0,0))')
    uvDito = t + (uvPrimeira and 3500 or 0)
    if uvPrimeira then uvPrimeira = false uvLog('falou.') end
    return ''
  end
  if t - uvDito < 700 then return '' end
  uvDito = t
  local n = #worldPlayerDialogChoices
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) else worldScreen:StepDialog() end
  return ''
end
function uvGrava(ja)
  if uvSalvo then
    if not uvFim then uvFim = true uvLog('fim') end
  elseif ja or (not uvPrimeira and Infinity_GetClockTicks() - uvDito > 2500) then
    uvSalvo = true uvA('SaveGame(1)')
  end
end
"""


def distancias(livre, inicio):
    d, fila = {inicio: 0}, collections.deque([inicio])
    while fila:
        c = fila.popleft()
        for n in pl.vizinhos(c):
            if n in livre and n not in d:
                d[n] = d[c] + 1
                fila.append(n)
    return d


def lugares(busca, pessoa, caso, saidas=()):
    """(ponto do protagonista, ponto do outro), em pontos do jogo; None se a area nao serve"""
    livre = {(x, y) for y, l in enumerate(busca) for x, c in enumerate(l) if c not in pl.BLOQUEADO}
    aberta = {c for c in livre if all((c[0] + i, c[1] + j) in livre for i in (-1, 0, 1) for j in (-1, 0, 1))}
    fora = {c for c in aberta if all(pl.fora_da_caixa(pl.centro(c), cx, 40) for cx in saidas)}  # longe de porta de saida
    eu = min(livre, key=lambda c: pl.dist(pl.centro(c), pessoa))
    d = distancias(livre, eu)
    perto = min((c for c in fora if 4 <= d.get(c, 0)), key=lambda c: (abs(d[c] - PERTO), c), default=None)
    if caso == "semcaminho":  # um canto fechado, o mais perto da pessoa
        longe = min((c for c in aberta if c not in d), key=lambda c: pl.dist(pl.centro(c), pessoa), default=None)
    else:
        longe = min((c for c in fora if d.get(c, 0) > 2 * PERTO), key=lambda c: (abs(d[c] - LONGE), c), default=None)
    return (pl.centro(longe), pl.centro(perto)) if perto and longe else None


def pessoa_da_area(d, ficha):
    o, n = struct.unpack_from("<IH", d, 0x54)
    for z in range(o, o + 272 * n, 272):
        if v.c.txt(d[z + 0x80:z + 0x88]).upper() == ficha:
            return struct.unpack_from("<HH", d, z + 0x20)
    raise ValueError(f"{ficha} nao esta na area")


def nome_de_roteiro(d, ficha, cre):
    """como o roteiro chama a pessoa: o nome escrito na area quando o sinalizador 8 manda, senao o da ficha (29/12: Brogan e Marchon eram chamados pelo da ficha, e a marca nunca vinha)"""
    o, n = struct.unpack_from("<IH", d, 0x54)
    z = next(z for z in range(o, o + 272 * n, 272) if v.c.txt(d[z + 0x80:z + 0x88]).upper() == ficha)
    nome = v.c.txt(d[z:z + 32]) if d[z + 0x28] & 8 else v.c.txt(cre[0x280:0x2A0])
    if nome.upper() in ("", "NONE"):
        raise ValueError(f"{ficha} nao tem nome de roteiro: escolher outra pessoa")
    return nome


def comeca_em(gam, area, lugares_de, efeito=None):
    """o save com cada um da equipe ja na area, no seu ponto ({lugar na equipe: ponto}), e o efeito (opcode) para sempre na ficha do protagonista. Viajar no meio deixa a camera na area antiga, e olhar para quem saiu dela derruba o jogo (28/12, 10 de 10)"""
    b = bytearray(gam)
    for z in (0x40, 0x58):
        b[z:z + 8] = area.encode().ljust(8, b"\0")
    o, n = struct.unpack_from("<II", b, 0x20)
    for z in range(o, o + 352 * n, 352):
        lugar, c, t = struct.unpack_from("<HII", b, z + 2)
        x, y = lugares_de[lugar]
        b[z + 0x18:z + 0x20] = area.encode().ljust(8, b"\0")
        struct.pack_into("<HHHH", b, z + 0x20, x, y, max(0, x - 640), max(0, y - 360))
        if efeito and lugar == 0:
            f = com_efeito(bytes(b[c:c + t]), efeito)
            struct.pack_into("<II", b, z + 4, len(b), len(f))
            b += f
    return bytes(b)


def com_efeito(ficha, op):
    """a ficha com mais um efeito, permanente. A lista inteira vai para o fim: as outras partes ficam onde estavam"""
    if ficha[0x33] != 1:
        raise ValueError("ficha com efeitos do formato antigo")
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    f = bytearray(ficha) + ficha[o:o + 264 * n] + efeito_da_ficha(op)
    struct.pack_into("<II", f, 0x2C4, len(ficha), n + 1)
    return bytes(f)


EFEITO = {"dormindo": 39, "invisivel": 20}


def fases(nome, perto):
    # vida minima 1 nos tres: o bando do Rahvin matou a equipe antes do fim (28/12) e a partida acabou no video da derrota
    vive = " ".join(E(f"ActionOverride(Player2,ApplySpellRES(\"UVRVIVE\",{q}))") for q in ("Player1", "Player2", f'"{nome}"'))
    return [(1500, E(f"MoveViewPoint([{perto[0]}.{perto[1]}],INSTANT)") + " " + vive), (500, "uvLog('chegou.')"), *[(3000, "uvGrava()")] * 12, (4000, "uvGrava(true)"), (500, "uvGrava(true)")]


PASSOS = "log:UVREF.chegou[.] foto:chegou log:UVREF.falou[.] espera:0.5 foto:conversa log:UVREF.fim foto:fim saves:s0,0"


def equipe(g):
    """{lugar na equipe: ficha}"""
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for z in range(o, o + 352 * n, 352):
        lugar, c, t = struct.unpack_from("<HII", g, z + 2)
        out[lugar] = g[c:c + t]
    return out


def quem(g):
    com = [i for i, f in equipe(g).items() if b"UVMARCA" in f.upper()]
    return {(): "ninguem", (0,): "protagonista", (1,): "outro"}.get(tuple(com), f"lugares {com}")


def julgar(caso, achado):
    quer = CASOS[caso][2]
    return achado in ("protagonista", "outro") if quer == "um dos dois" else achado == quer


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, casos = a.copia.resolve(), a.casos.split(",")
    if not a.so_comparar:
        l, fs, onde_de, nomes, postos = Leitor(a.copia), {}, {}, [], {}
        postos["uvmarca.itm"] = l.ler("misc07", "itm")
        sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
        from medir_regras_combate import magias  # noqa: PLC0415
        postos["uvrvive.spl"] = magias()["UVRVIVE"]
        for c in casos:
            area, ficha, _ = CASOS[c]
            d = l.ler(area.lower(), "are")
            nome = nome_de_roteiro(d, ficha, l.ler(ficha.lower(), "cre"))
            onde = lugares(pl.ler_busca(l.ler(area.lower() + "sr", "bmp")), pessoa_da_area(d, ficha), c, pl.ler_area(d)["caixas"])
            if not onde:
                sys.exit(f"{c}: a area {area} nao tem lugar para a prova")
            print(f"{c}: {ficha} em {area} {pessoa_da_area(d, ficha)}, protagonista {onde[0]}, outro {onde[1]}")
            fs[c], onde_de[c] = fases(nome, onde[1]), (area, dict(enumerate(onde)), EFEITO.get(c))
            nomes.append(nome)
        bases = {}
        for c, lugar in onde_de.items():
            bases[c] = a.destino / f"base-{c}"
            shutil.rmtree(bases[c], ignore_errors=True)
            shutil.copytree(a.base, bases[c])
            gam = v.gam_de(bases[c])
            gam.write_bytes(comeca_em(pn.forte(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes())[:1])), *lugar))
        antes = {n: (f.read_bytes() if (f := a.copia / "override" / n).is_file() else None) for n in postos}
        try:
            for n, b in postos.items():
                (a.copia / "override" / n).write_bytes(b)
            for c, linhas in p.rodar(a.copia, a.destino, fs, dict.fromkeys(fs, PASSOS), base=bases, juntos=1, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=f"uvNomes = {{{', '.join(map(repr, nomes))}}}" + FALA).items():
                print(*(f"{c}: {x[:200]}" for x in linhas if x.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n, b in antes.items():
                f = a.copia / "override" / n
                f.unlink(missing_ok=True) if b is None else f.write_bytes(b)
    sai = 0
    for c in casos:
        gs = sorted((a.destino / c).rglob("BALDUR.gam"), key=lambda x: x.stat().st_mtime)
        if not gs:
            print(f"SEM PROVA {c}: a partida nao acabou"); sai = 2
            continue
        achado = quem(gs[-1].read_bytes())
        ok = julgar(c, achado)
        print(f"{'ok  ' if ok else 'ERRO'} {c:10} {CASOS[c][1]:9} falou com: {achado} (devia: {CASOS[c][2]})")
        sai = sai or int(not ok)
    return sai


if __name__ == "__main__":
    sys.exit(main())
