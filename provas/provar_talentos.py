#!/usr/bin/env python3
"""provar_talentos.py - P89, numa COPIA: o motor faz o que os talentos "a provar" do Icewind Dale 2 precisam? (univo-core, 25/12/2026)

Cada mecanismo tem o caso em que tem de acontecer e o CONTROLE em que nao pode. Bichos criados na hora, lidos no save do fim; so a magia e o efeito sao de prova.
  critico    efeito 341: magia so no acerto critico (Golpe Sujo)          punhalada  efeito 340: magia so na punhalada (Golpe Arterial, Golpe Incapacitante, Cortar Tendao)
  vida       efeito 232 condicao 2: abaixo de metade da vida (Inspiracao)  matou      efeito 248 + 232 condicao 14: quem matou ganha a magia (Trespassar)
  arma       efeito 183: vale so com aquele tipo de arma na mao (Acuidade com Arma, Tiro Rapido, Tiro Preciso)
  perto      efeito 232 condicao 8: inimigo por perto (Tiro Preciso)       mente      efeito 272 + 220: tenta sair do encanto de tempos em tempos (Mente Escorregadia)
  cancao     efeito 251: cancao que dura mais (Cancao Prolongada)
  pericia    um numero guardado na LOCALS da pessoa e lido por outra com NextTriggerObject (as pericias do P90 nos dialogos)
Uso: python3 provar_talentos.py COPIA DESTINO [--casos golpes,quieto,perto,pericia] [--so-comparar]      ~1 min por caso.  Saida 0 = tudo como esperado; 1 = o motor fez outra coisa; 2 = falta prova.
"""
import argparse
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import provar_resistencias as pr

p, v, mm, r, E = pr.p, pr.v, pr.mm, pr.r, pr.E
VEZES = 3
ARMA1, ARMA2 = 9, 10  # lugares das duas primeiras armas
ADAGA, ESPADA = "DAGG01", "SW1H01"
TIPO_ADAGA = 16
LADRAO, BARDO = {0x273: 4, 0x234: 20}, {0x273: 5, 0x234: 20}
ACERTA = [(54, 40, 0), (1, 5, 1)]  # acerto garantido menos no 1, cinco ataques por rodada
IMORTAL = [(208, 100, 0)]
MARCA = (142, 0, 31, 9, 0, 0)  # um icone no retrato, para sempre: so serve para se achar no save


def eff(op, p1=0, p2=0, modo=9, prazo=0, alvo=2, rec=""):
    """um .eff de prova (V2.0)"""
    return b"EFF V2.0" * 2 + efeito(op, p1, p2, rec, modo, prazo, alvo)[8:]


def efeito(op, p1=0, p2=0, rec="", modo=9, prazo=0, alvo=1):
    e = bytearray(264)
    struct.pack_into("<IIIiIIIHH8s", e, 8, op, alvo, 0, p1, p2, modo, prazo, 100, 0, rec.encode())
    return bytes(e)


def bicho(molde, nome, efs=(), ficha=None, itens=(), vida=(400, 400), lado=128):
    """o ogro de prova com efeitos permanentes (op, p1, p2[, recurso]), itens {lugar: nome} e a primeira arma na mao"""
    b = bytearray(pr.bicho(molde, nome))
    struct.pack_into("<HH", b, 0x24, *vida)
    b[0x270] = lado
    for lugar, z in (ficha or {}).items():
        b[lugar] = z
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    for e in efs:
        b += efeito(*e)
    slots, = struct.unpack_from("<I", b, 0x2B8)
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i, (lugar, item) in enumerate(itens):
        b += item.encode().ljust(8, b"\0") + struct.pack("<HHHHI", 0, 0, 0, 0, 1)
        struct.pack_into("<H", b, slots + 2 * lugar, i)
    struct.pack_into("<HH", b, slots + 76, 0, 0)
    return bytes(b)


# o leitor olha as duas pessoas e escreve a resposta em globais, que o Lua le: 1 = passou de 2; 2 = nao passou
ROTEIRO = "".join(f"""IF
  Global("UVTR{x}","GLOBAL",0)
  GlobalGT("UVTPRON","GLOBAL",0)
  NextTriggerObject("uvtp0{x}a")
  {nao}GlobalGT("UVTDIP","LOCALS",2)
THEN
  RESPONSE #100
    SetGlobal("UVTR{x}","GLOBAL",{valor})
END
""" for x in (0, 1) for nao, valor in (("", 1), ("!", 2)))


def compilado(copia):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as pasta:
        (Path(pasta) / "uvtler.baf").write_text(ROTEIRO)
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{pasta}/w.log", "--out", pasta, f"{pasta}/uvtler.baf"], cwd=copia, capture_output=True, text=True, timeout=50)
        feito = Path(pasta) / "uvtler.bcs"
        if not feito.is_file():
            sys.exit("o roteiro de prova nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def escola(b, qual):
    b = bytearray(b)
    b[0x25] = qual
    return bytes(b)


ARQUIVOS = {
    **{n + ".spl": pr.magia([MARCA]) for n in ("uvtcrit", "uvtpunh", "uvtvida", "uvtgolp", "uvtpert")},
    "uvtmata.eff": eff(232, 1, 14, 0, 120, rec="UVTGOLP"),             # no alvo atingido: ao morrer, lanca em quem bateu por ultimo
    "uvtarma.eff": eff(30, 50, 0, alvo=1),                              # 50% contra fogo, so para se medir
    "uvtfogo.spl": pr.magia([(12, 100, 8 << 16, 1, 0, 0)]),
    "uvtchar.spl": escola(pr.magia([(5, 0, 3, 0, 300, 0)]), 4),         # encanto, da escola do encantamento
    "uvtesc.eff": eff(146, 1, 1, 1, alvo=1, rec="UVTSAI"),
    "uvtsai.spl": pr.magia([(220, 9, 4, 1, 0, 0)]),                     # tira o que for da escola do encantamento
    "uvtcan1.spl": pr.magia([(142, 0, 31, 0, 6, 0)]), "uvtcan2.spl": pr.magia([(142, 0, 31, 0, 60, 0)]),
}


# {caso: [(mecanismo, rotulo, espera, quem se olha, magia que marca, quem age, quem apanha, ordem)]}; quem = dict do bicho()
def lista():
    corta = [*ACERTA]
    punhal = {"ficha": LADRAO, "itens": [(ARMA1, ADAGA)]}
    fogo = lambda *itens: {"efs": [(183, 0, TIPO_ADAGA, "UVTARMA")], "itens": itens}  # noqa: E731
    return {
        "golpes": [
            ("critico", "todo acerto e critico", True, "alvo", "UVTCRIT", {"efs": [*corta, (341, 0, 0, "UVTCRIT"), (301, 20, 0)]}, {"efs": IMORTAL}, "bate"),
            ("critico", "controle: nenhum acerto e critico", False, "alvo", "UVTCRIT", {"efs": [*corta, (341, 0, 0, "UVTCRIT"), (301, -20, 0)]}, {"efs": IMORTAL}, "bate"),
            ("punhalada", "todo golpe e punhalada", True, "alvo", "UVTPUNH", {**punhal, "efs": [*corta, (340, 0, 0, "UVTPUNH"), (303, 0, 1)]}, {"efs": IMORTAL}, "bate"),
            ("punhalada", "controle: golpe comum de ladrao", False, "alvo", "UVTPUNH", {**punhal, "efs": [*corta, (340, 0, 0, "UVTPUNH")]}, {"efs": IMORTAL}, "bate"),
            ("matou", "o alvo morre", True, "autor", "UVTGOLP", {"efs": [*corta, (248, 0, 0, "UVTMATA")]}, {"vida": (12, 12)}, "bate"),
            ("matou", "controle: o alvo nao morre", False, "autor", "UVTGOLP", {"efs": [*corta, (248, 0, 0, "UVTMATA")]}, {"efs": IMORTAL}, "bate"),
        ],
        "quieto": [
            ("vida", "150 de 400", True, "autor", "UVTVIDA", {"efs": [(232, 0, 2, "UVTVIDA")], "vida": (150, 400)}, None, ""),
            ("vida", "controle: 300 de 400", False, "autor", "UVTVIDA", {"efs": [(232, 0, 2, "UVTVIDA")], "vida": (300, 400)}, None, ""),
            ("arma", "adaga na mao", 50, "autor", None, fogo((ARMA1, ADAGA)), None, "fogo"),
            ("arma", "controle: espada na mao", 100, "autor", None, fogo((ARMA1, ESPADA)), None, "fogo"),
            ("arma", "controle: espada na mao e adaga guardada", 100, "autor", None, fogo((ARMA1, ESPADA), (ARMA2, ADAGA)), None, "fogo"),
            ("mente", "tenta sair a cada 3 s", False, "autor", "UVTCHAR", {"efs": [(272, 3, 3, "UVTESC")]}, None, "encanta"),
            ("mente", "controle: sem o talento", True, "autor", "UVTCHAR", {}, None, "encanta"),
            ("cancao", "cancao de 60 s, parada ha 15 s", True, "autor", "UVTCAN2", {"ficha": BARDO, "efs": [(251, 0, 0, "UVTCAN2")]}, None, "canta"),
            ("cancao", "controle: cancao de 6 s, parada ha 15 s", False, "autor", "UVTCAN1", {"ficha": BARDO, "efs": [(251, 0, 0, "UVTCAN1")]}, None, "canta"),
        ],
        "perto": [
            ("perto", "inimigo encostado", True, "autor", "UVTPERT", {"efs": [(232, 0, 8, "UVTPERT")], "lado": 4}, {"lado": 255, "longe": 30}, ""),
            ("perto", "controle: inimigo longe", False, "autor", "UVTPERT", {"efs": [(232, 0, 8, "UVTPERT")], "lado": 4}, {"lado": 255, "longe": 280}, ""),
        ],
        "pericia": [("pericia", "uma pessoa com 3, outra com 1, e quem le", True, "autor", None, {}, None, "")],
    }


def montar(caso, molde):
    """({arquivo: bytes}, [(nome de quem age, nome do alvo ou None, a prova)], [criar...])"""
    arq, gente, cria = dict(ARQUIVOS), [], []
    largo = 400 if caso == "perto" else 150
    if caso == "pericia":
        arq.update({f"uvtp0{i}a.cre": bicho(molde, f"uvtp0{i}a", ficha=dict(zip(range(0x248, 0x24E), b"UVTLER")) if i == 2 else None) for i in range(3)})
        return arq, [("uvtp02a", None, lista()[caso][0])], [E(f'ActionOverride(Player1,CreateCreature("uvtp0{i}a",[{880 + 90 * i}.520],0))') for i in range(3)]
    for prova in lista()[caso]:
        for _ in range(1 if caso == "perto" else VEZES):
            i = len(gente)
            x, y = 880 + largo * (i % (2 if caso == "perto" else 4)), 520 + (0 if caso == "perto" else 60 * (i // 4))
            nomes = []
            for letra, quem, dx in (("a", prova[5], 0), ("b", prova[6], 34)):
                if quem is None:
                    nomes.append(None)
                    continue
                q = dict(quem)
                dx = q.pop("longe", dx)
                nome = f"uvt{caso[0]}{i:02}{letra}"
                arq[nome + ".cre"] = bicho(molde, nome, **q)
                cria.append(E(f'ActionOverride(Player1,CreateCreature("{nome}",[{x + dx}.{y}],0))'))
                nomes.append(nome)
            gente.append((*nomes, prova))
    return arq, gente, cria


def fases(caso, gente, cria):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    faz = lambda ordem, acao: junto([E(f'ActionOverride("{a}",{acao.format(b=b)})') for a, b, z in gente if z[7] == ordem], 250)  # noqa: E731
    out = [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')")]
    out += faz("bate", 'Attack("{b}")') + faz("encanta", 'ApplySpellRES("UVTCHAR",Myself)') + faz("canta", "BattleSong()")
    if caso == "pericia":
        out += [(500, " ".join(E(f'ActionOverride("uvtp0{i}a",SetGlobal("UVTDIP","LOCALS",{z}))') for i, z in ((0, 3), (1, 1)))), (500, E('SetGlobal("UVTPRON","GLOBAL",1)')), (4000, "uvLog('espera')"),
                (300, " ".join(f"uvLog('pericia {i} ' .. Infinity_GetScriptVarInt('UVTR{i}'))" for i in (0, 1)))]
    elif caso == "quieto":
        out += [(9000, "uvLog('cantaram')")] + faz("canta", "MoveToPoint([900.560])") + [(15000, "uvLog('pararam')")] + faz("fogo", 'ApplySpellRES("UVTFOGO",Myself)') + [(2500, "uvLog('fogo')")]
    else:
        out += [(24000 if caso == "golpes" else 9000, "uvLog('espera')")]
    return out + [(3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar_pericia(linhas, save):
    """(certo? ou None, texto) para cada pessoa: a resposta lida pela outra, e a variavel dentro da ficha dela no save"""
    lido = {int(x[1]): int(x[2]) for x in (y.split() for y in linhas) if len(x) == 3 and x[0] == "pericia"}
    for i, quer in ((0, 1), (1, 2)):
        v_ = lido.get(i, 0)
        yield (None if not v_ else v_ == quer), f"pericia: pessoa {i}, resposta {v_ or 'nenhuma'}, esperada {quer} (1 = passou de 2)"
        f = save.get(f"uvtp0{i}a")
        yield (None if f is None else b"UVTDIP" in f), f"pericia: a variavel da pessoa {i} esta na ficha do save"


def marcado(f, magia):
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return any(v.c.txt(f[z + 0x8C:z + 0x94]).upper() == magia for z in range(o, o + 264 * n, 264))


def julgar(quem, save):
    """(certo? ou None, texto) de um bicho"""
    a, b, (mec, rotulo, espera, olha, magia, _, alvo, ordem) = quem
    nome, diz = a if olha == "autor" else b, f"{mec}: {rotulo}"
    f, outro = save.get(nome), save.get(b) if b else None
    if f is None:
        return None, f"{diz}: {nome} nao esta no save"
    vida = lambda z: struct.unpack_from("<h", z, 0x24)[0]  # noqa: E731
    if ordem == "fogo":
        perda = 400 - vida(f)
        return perda == espera, f"{diz}: perdeu {perda} de 100, esperado {espera}"
    if ordem == "bate":  # sem golpe acertado o "nao marcou" nao prova nada
        morre = "vida" in alvo
        if morre and outro is not None and not struct.unpack_from("<I", outro, 0x20)[0] & 0x800:
            return None, f"{diz}: o alvo nao morreu"
        if not morre and (outro is None or vida(outro) >= 400):
            return None, f"{diz}: nenhum golpe acertou"
    tem = marcado(f, magia)
    return tem == espera, f"{diz}: {'aconteceu' if tem else 'nao aconteceu'}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="golpes,quieto,perto,pericia")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia = o.copia.resolve()
    if not o.copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    molde = mm.alvo(mm.gm.Leitor(o.copia), "a")
    feitos = {c: montar(c, molde) for c in o.casos.split(",")}
    if not o.so_comparar:
        arq = {n: b for z, *_ in feitos.values() for n, b in z.items()}
        if "pericia" in feitos:
            arq["uvtler.bcs"] = compilado(o.copia)
        base = o.destino / "base"
        r.shutil.rmtree(base, ignore_errors=True)
        r.shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        try:
            for n, b in arq.items():
                (o.copia / "override" / n).write_bytes(b)
            linhas = p.rodar(o.copia, o.destino, {c: fases(c, g, cria) for c, (_, g, cria) in feitos.items()},
                             {c: "log:UVREF.criados espera:6 foto:meio log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim" for c in feitos}, base=base, juntos=1)
            (o.destino / "pericia.txt").write_text("\n".join(linhas.get("pericia", ())))
            for c, z in linhas.items():
                print(*(f"{c}: {y}" for y in z if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n in arq:
                (o.copia / "override" / n).unlink(missing_ok=True)
    conta = {True: 0, False: 0, None: 0}
    for c, (_, gente, _) in feitos.items():
        ss = pr.dos_saves(o.destino / c)
        if len(ss) != 1:
            print(f"SEM PROVA {c}: {len(ss)} saves de 1")
            conta[None] += 1
            continue
        for ok, texto in julgar_pericia((o.destino / "pericia.txt").read_text().splitlines(), ss[0]) if c == "pericia" else (julgar(g, ss[0]) for g in gente):
            print(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'OUTRA COISA':11} {texto}")
            conta[ok] += 1
    print(f"{conta[True]} como esperado, {conta[False]} diferentes, {conta[None]} sem prova")
    return 2 if conta[None] else int(bool(conta[False]))


if __name__ == "__main__":
    sys.exit(main())
