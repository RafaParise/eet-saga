#!/usr/bin/env python3
"""provar_esculpir_tempo.py - 2190 e 2290 (EET): o "dobro da duracao" da Escultura de Feitico chega aos efeitos que as quatro protecoes contra elementos (SPWI232, 319, 320 e 731) poem por subfeitico? Numa COPIA _prova-*. (univo-core, 29/12/2026)

A pericias.so dobra o efeito cuja magia de ORIGEM e a escolhida (328, estado 223, com o nome no recurso). Desde a parte 1c do 2290 a protecao contra o fogo e o frio magicos sai de subfeitico (UVRMFO, UVREF30...).
Quatorze magos de nivel 12, cada um lanca em si: cada magia sem escolha, com a escolha de hoje e com a escolha tambem no nome dos subfeiticos (o conserto); e o Escudo (SPWI114) sem e com, de controle.
O que se le: o que falta de cada efeito no save, e a linha "esculpe-tempo" do registro da biblioteca.
--de PASTA: poe por cima, so durante a prova, os .spl e .eff dessa pasta (para medir o arquivo de uma leva noutra copia).
--magias detectar: em vez das quatro protecoes, Detectar o Mal e Detectar Invisibilidade (SPWI202 e 203), cujo subfeitico vem por 326 so para quem e do jogador (102, EA=2): os magos entram com EA 2.
Uso: ~/.cache/eet-vaga.sh python3 provar_esculpir_tempo.py COPIA DESTINO [--de PASTA] [--magias detectar] [--so-comparar]      ~1 min
Saida 0 = o dobro chega em tudo; 1 = a escolha de hoje nao chega (diz se o conserto chega); 2 = falta prova
"""
import argparse
import os
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from provar_chamados import criaturas, fases, forca

NIVEL, ESTADO = 12, 223
ESCUDO = "SPWI114"  # o controle: tudo sai da propria magia
# magia: (codigos que a ficha tem de mostrar, subfeiticos que ela chama, segundos no nivel 12)
MAGIAS = {"SPWI232": ((28, 30, 84, 85, 142), ("UVRMFO", "UVRMFR"), 72), "SPWI319": ((30, 84, 142), ("UVRPFO",), 720), "SPWI320": ((28, 85, 142), ("UVRPFR",), 720),
          "SPWI731": ((27, 28, 29, 30, 84, 85, 142), ("UVREF30", "UVREF84", "UVREF28", "UVREF85"), 72), ESCUDO: ((0, 142), (), 300)}
DETECTAR = {"SPWI202": ((142, 272), ("UVDMALW",), 360), "SPWI203": ((142, 193, 272), ("UVDINVS",), 360), ESCUDO: MAGIAS[ESCUDO]}
SEM, HOJE, CONSERTO = "sem escolha", "escolha de hoje", "escolha e subfeiticos"


def casos(magias):
    return [(jeito, m, {SEM: (), HOJE: (m,), CONSERTO: (m, *magias[m][1])}[jeito]) for m in magias for jeito in ((SEM, HOJE) if m == ESCUDO else (SEM, HOJE, CONSERTO))]


CASOS = casos(MAGIAS)
FOLGA = 3  # segundos


def escolha(molde, nomes):
    """feitico de uma habilidade em si mesmo, que so guarda o 328 com cada nome, como o menu do 2190"""
    h, = struct.unpack_from("<I", molde, 0x64)
    b = bytearray(molde[:0x72] + molde[h:h + 40])
    struct.pack_into("<IH", b, 0x64, 0x72, 1)
    struct.pack_into("<I", b, 0x6A, 0x72 + 40)
    struct.pack_into("<HH", b, 0x6E, 0, 0)
    b[0x72 + 0x0C] = 5
    struct.pack_into("<H", b, 0x72 + 0x10, 1)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(nomes), 0)
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    return bytes(b) + b"".join(struct.pack("<HBBiiBBIBB8s", 328, 1, 0, 0, ESTADO, 9, 0, 0, 100, 0, n.encode()) + bytes(16) + struct.pack("<I", 1) for n in nomes)


def falta(ficha, agora, magia):
    """{codigo: segundos que faltam} dos efeitos com prazo que esta magia pos, por ela ou pelos subfeiticos"""
    return {op: round((fim - agora) / t.TIQUE, 1) for op, _, _, modo, fim, fonte in t.efeitos(ficha) if op in MAGIAS[magia][0] and fonte in (magia, *MAGIAS[magia][1]) and fim > agora}


def julgar(lidos):
    """lidos = {numero do caso: {codigo: segundos}} -> (saida, linhas)"""
    linhas, chega = [], {}
    sem = {m: lidos.get(i) or {} for i, (jeito, m, _) in enumerate(CASOS) if jeito == SEM}
    for i, (jeito, magia, nomes) in enumerate(CASOS):
        quer, _, inteira = MAGIAS[magia]
        meu, base = lidos.get(i) or {}, sem[magia]
        if set(quer) - set(meu) or set(quer) - set(base):
            chega[magia, jeito] = None
            linhas.append(f"SEM PROVA {magia}, {jeito}: {meu}")
            continue
        falho = [op for op in quer if abs(meu[op] - base[op] - (inteira if nomes else 0)) > FOLGA or abs(base[op] - inteira) > FOLGA * 2]
        chega[magia, jeito] = not falho
        linhas.append(f"{'ERRADO' if falho else 'certo '} {magia}, {jeito}: faltam {meu}" + (f"; sem o prazo certo: {falho}" if falho else ""))
    if None in chega.values() or not chega[ESCUDO, HOJE] or not all(x for (_, jeito), x in chega.items() if jeito == SEM):
        return 2, linhas
    for m in MAGIAS:
        if m != ESCUDO:
            linhas.append(f"{m}: hoje o dobro {'chega' if chega[m, HOJE] else 'NAO chega'}; com o nome dos subfeiticos na escolha {'chega' if chega[m, CONSERTO] else 'NAO chega'}")
    return 0 if all(x for (_, jeito), x in chega.items() if jeito == HOJE) else 1, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--de", type=Path)
    ap.add_argument("--magias", choices=("protecoes", "detectar"), default="protecoes")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    global MAGIAS, CASOS
    if a.magias == "detectar":
        MAGIAS, CASOS = DETECTAR, casos(DETECTAR)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    import convidados
    import pericias
    log = a.destino / "registro.txt"
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        log.unlink(missing_ok=True)
        d.r.shutil.rmtree(a.destino / "um", ignore_errors=True)
        l, o = d.mm.gm.Leitor(a.copia), a.copia / "override"
        novos = {q.name.lower(): q.read_bytes() for q in a.de.iterdir() if q.suffix.lower() in (".spl", ".eff")} if a.de else {}
        molde = d.mm.alvo(l, "a")
        cria = []
        for i, (_, _, nomes) in enumerate(CASOS):
            q = f"uvza{i:02}"
            f = bytearray(t.ficha(d.pt, molde, q, "a", {"nivel": NIVEL, "morto": False, "costas": False, "longe": False, "vida": {"a": t.VIDA}}))
            f[0x273] = 1  # mago
            if a.magias == "detectar":
                f[0x270] = 2  # do jogador
            novos[q + ".cre"] = bytes(f)
            novos[f"uvzt{i}.spl"] = escolha(l.ler(ESCUDO.lower(), "spl"), nomes)
            cria.append((q, t.vaga(6 + i)))
        cena = fases(d.E, cria, [(1500, [forca(q, f"UVZT{i}") for i, (q, _) in enumerate(cria) if CASOS[i][2]]), (3500, [forca(q, CASOS[i][1]) for i, (q, _) in enumerate(cria)]), (0, "S1")])
        base = a.destino / "base"
        t.por_base(d, base)
        os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log))
        achar = {q.name.lower(): q for q in o.iterdir()}
        antes = {n: (achar.get(n, o / n), achar[n].read_bytes() if n in achar else None) for n in novos}
        try:
            for n, b in novos.items():
                antes[n][0].write_bytes(b)
            for y in d.p.rodar(a.copia, a.destino, {"um": cena}, {"um": "log:UVREF.criados log:UVREF.salvo1[.] saves:s1,0 foto:um log:UVREF.fim"}, base=base, juntos=1)["um"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for onde, b in antes.values():
                onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
            d.r.shutil.rmtree(base, ignore_errors=True)
    lidos = {}
    for save in sorted((a.destino / "um").glob("s*/000000001-*")):
        agora, = struct.unpack_from("<I", d.v.gam_de(save).read_bytes(), 8)
        for _, nome, _, _, f in criaturas(d, save):
            if nome.startswith("uvza"):
                i = int(nome[4:])
                lidos[i] = falta(f, agora * t.TIQUE, CASOS[i][1])
    s, linhas = julgar(lidos)
    print(*linhas, sep="\n")
    if log.is_file():
        print(*(f"   biblioteca: {x}" for x in log.read_text(errors="replace").splitlines() if x.startswith("esculpe-tempo")), sep="\n")
    return s


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
