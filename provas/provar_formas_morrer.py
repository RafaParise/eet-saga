#!/usr/bin/env python3
"""provar_formas_morrer.py - P145, numa COPIA: gravar, carregar, morrer e ressuscitar TRANSFORMADO, em cada transformacao do jogador.

A provar_surtos.py --formas prova a ida e a volta; esta cobre o que faltava. Cinco pessoas por partida, uma forma em cada, todas com modelo e cores escolhidos:
  antes      a aparencia escolhida
  forma      transformada
  carregado  o save da forma recarregado (UVSUJO posto DEPOIS de salvar: se sobra, nao recarregou): tem de estar igual a forma
  morto      Kill em cada uma; tem de estar morta
  vivo       ressuscitada pelo protagonista (SPPR712)
  volta      desfeita a forma (so importa a quem voltou ainda transformado)
Certo: quem ressuscita volta igual ao "antes", ou volta ainda na forma e a volta devolve tudo. Corpo de um com item do outro, ou resto depois da volta, e defeito.
Saida 0 = tudo certo; 1 = defeito; 2 = sem prova.
Uso: python3 provar_formas_morrer.py COPIA DESTINO --base SAVE --equipe SAVE [--grupos 0,1] [--so-comparar] [--md ARQ]
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import auditar_feiticos  # noqa: E402
import folga  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_surtos as s  # noqa: E402
import provar_volta as v  # noqa: E402
from provar_reforma import eval_  # noqa: E402

PARADAS = ("antes", "forma", "carregado", "morto", "vivo", "volta")
MORTO = 0xFC0  # bits de morte do estado da ficha
SALVA = eval_("SaveGame(1)")
PERDEU = "perdeu a cor escolhida ao morrer (da janela de aparencia, nao da forma)"
FOTO = 5000  # ms parado depois do aviso: com 400 a foto saia ja no passo seguinte (25/12: "carregado" mostrava todos mortos)


def fases(grupo, onde):
    """a ida e a mesma da provar_surtos.py (ate o segundo save); depois, o que ela nao faz"""
    out, saves = [], 0
    for ms, x in s.fases(grupo, True, onde):
        out.append((ms, x))
        saves += "SaveGame" in x
        if "SaveGame" in x:
            out.append((FOTO, f"uvLog('fez {PARADAS[saves - 1]}')"))
        if saves == 2:
            break
    nomes = [f"{v.MARCA}{i}" for i in range(len(grupo))]

    def parada(nome):
        return [(5000, SALVA), (FOTO, f"uvLog('fez {nome}')")]
    out += [(800, eval_('SetGlobal("UVSUJO","GLOBAL",1)')), (13000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-2')")] + parada("carregado")
    out += [(300, eval_(f'ActionOverride("{n}",Kill(Myself))')) for n in nomes] + [(6000, "uvLog('mortos')")] + parada("morto")
    out += [(4500, eval_(f'ActionOverride(Player1,ReallyForceSpellRES("SPPR712","{n}"))')) for n in nomes] + [(8000, "uvLog('ressuscitou')")] + parada("vivo")
    out += [(150, eval_(f'ActionOverride("{n}",ApplySpellRES("{s.volta(m)}",Myself))')) for n, (m, _) in zip(nomes, grupo)]
    out += [(150, eval_(f'ActionOverride("{n}",ApplySpellRES("SPWI302",Myself))')) for _ in range(4) for n, (m, _) in zip(nomes, grupo) if s.volta(m) == "SPWI302"]
    return out + [(5000, "uvLog('desfez')")] + parada("volta") + [(500, "uvLog('acabou')")]


def passos():
    return " ".join(f"log:UVREF.fez.{n} espera:2 saves:{n},0 foto:{n}" for n in PARADAS) + " log:UVREF.acabou"


def retrato(f):
    """o da provar_surtos.py, sem a variavel OHDRESS que a Ressurreicao do jogo comprado grava em quem volta (SPPR712A, efeito 309)"""
    r = s.retrato(f)
    o, n = struct.unpack_from("<II", f, 0x2C4)
    r["efeitos"][(187, "")] -= sum(struct.unpack_from("<I", f, o + 264 * i + 8)[0] == 187 and f[o + 264 * i + 0xA0:o + 264 * i + 0xA8] == b"OHDRESS\0" for i in range(n))
    r["efeitos"] = +r["efeitos"]
    return r


def lido(pasta):
    """{nome da pessoa: retrato}, {nome: morta?}, sujo?"""
    ult = v.ultimo(pasta)
    if not ult:
        return None
    g = v.gam_de(ult).read_bytes()
    fs = {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(g)}
    return {n: retrato(f) for n, f in fs.items()}, {n: bool(struct.unpack_from("<I", f, 0x20)[0] & MORTO) for n, f in fs.items()}, b"UVSUJO" in g


def difere(a, b, nome=""):
    """diferencas entre dois retratos, sem o estado de quem levou dano ou cura; de efeito, so o que sobrou"""
    return s.conferir(nome, {k: x for k, x in a.items() if k != "estado"}, {k: x for k, x in b.items() if k != "estado"})


def julgar(magia, r):
    """(defeitos, sem prova, nota) de uma pessoa; r = {parada: (retrato, morta)}"""
    defeitos, sem = [], []
    if r["antes"][0] == r["forma"][0]:
        sem.append("a forma nao entrou")
    if d := difere(r["forma"][0], r["carregado"][0]):
        defeitos.append("mudou ao carregar: " + "; ".join(d))
    if not r["morto"][1]:
        sem.append("nao morreu")
    if r["vivo"][1]:
        sem.append("nao ressuscitou")
    if defeitos or sem:
        return defeitos, sem, "; ".join(defeitos + sem)
    # a cor da janela some em QUALQUER morte, com ou sem forma (efeito 7 no modo 1; provar_cor_fica.py): conta a parte, para nao esconder sobra da forma
    cor = r["antes"][0]["tintas"] and not r["vivo"][0]["tintas"] and not r["volta"][0]["tintas"]
    if cor:
        r = {k: ({**x, "tintas": {}} if k in ("antes", "forma") else x, m) for k, (x, m) in r.items()}
    com = [PERDEU] if cor else []
    na_volta = difere(r["antes"][0], r["vivo"][0], magia)
    if not na_volta:
        return com, [], "; ".join(["gravou, carregou, morreu; ressuscitou na forma normal, sem sobra da forma"] + com)
    resta = difere(r["antes"][0], r["volta"][0], magia)
    if resta:
        defeitos.append("sobrou depois da volta: " + "; ".join(resta))
    elif meia := difere(r["forma"][0], r["vivo"][0]):
        defeitos.append("ressuscitou pela metade: " + "; ".join(meia))
    return defeitos + com, sem, "; ".join((defeitos or ["gravou, carregou, morreu; ressuscitou ainda transformado e a volta devolveu tudo"]) + com)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--equipe", type=Path, required=True)
    ap.add_argument("--grupos", type=lambda t: [int(x) for x in t.split(",")])
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntos", type=int, default=3)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    todas = s.formas(o.copia)
    grupos = [todas[i:i + 5] for i in range(0, len(todas), 5)]
    quais = o.grupos or list(range(len(grupos)))
    if not o.so_comparar:
        reg, base = next(z for z in v.criados(v.gam_de(o.equipe).read_bytes()) if z[1][0x273] == 2)
        gam = v.gam_de(o.base).read_bytes()
        onde = struct.unpack_from("<HH", gam, struct.unpack_from("<I", gam, 0x20)[0] + 0x20)
        bases = {}
        for n in quais:
            shutil.rmtree(o.destino / f"base{n}", ignore_errors=True)
            shutil.copytree(o.base, o.destino / f"base{n}")
            alvo = v.gam_de(o.destino / f"base{n}")
            alvo.write_bytes(v.montar(alvo.read_bytes(), [(reg, s.ficha(base))] * len(grupos[n])))
            bases[f"m{n}"] = o.destino / f"base{n}"
        folga.rodar(p, o.copia, o.destino, {f"m{n}": fases(grupos[n], onde) for n in quais}, {f"m{n}": passos() for n in quais}, base=bases)
    ruim = falta = 0
    linhas = []
    for n in quais:
        lidos = {x: lido(o.destino / f"m{n}" / x) for x in PARADAS}
        sem = [x for x, z in lidos.items() if not z]
        if sem or lidos["carregado"][2]:
            print(f"SEM PROVA: grupo {n}: " + (f"sem save de {', '.join(sem)}" if sem else "a recarga nao aconteceu"))
            falta = 1
            continue
        for i, (magia, corpos) in enumerate(grupos[n]):
            nome = f"{v.MARCA}{i}"
            if saiu := [x for x in PARADAS if nome not in lidos[x][0]]:
                print(f"{magia}: saiu da equipe em {saiu[0]}")
                ruim += 1
                continue
            defeitos, sem, nota = julgar(magia, {x: (lidos[x][0][nome], lidos[x][1][nome]) for x in PARADAS})
            ruim += len(defeitos)
            falta |= bool(sem)
            print(f"{magia} ({'/'.join(corpos)}): {'DEFEITO: ' if defeitos else 'SEM PROVA: ' if sem else ''}{nota}")
            linhas.append(f"| {magia} | {'/'.join(corpos)} | {nota} |")
    print(f"{len(linhas)} transformacoes, {ruim} defeito(s)" + (", ha parte sem prova" if falta else ""))
    if o.md:
        o.md.write_text("# Morrer transformado (P145)\n\nGerado por `provar_formas_morrer.py`, em jogo, numa cópia idêntica à final.\n\n| Magia | Corpo | Resultado |\n|---|---|---|\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
