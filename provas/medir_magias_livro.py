#!/usr/bin/env python3
"""medir_magias_livro.py - P138 e P276, numa COPIA: quanto a magia demora a sair e quanto dura, antes e depois de tempo_do_livro.tph e duracao_do_livro.tph, numa partida so.

A magia velha roda com o nome dela; a nova, com nome de prova (UVN*), lancada pela mesma pessoa. No instante da ordem entra um marcador de prazo conhecido. No save, a diferenca
entre os dois vencimentos e execucao + duracao, em tiques do proprio jogo: nao depende da velocidade do PC. A duracao sai do arquivo; o que sobra tem de ser a execucao (0,6 s por ponto, folga de 1 s).
Uso: python3 medir_magias_livro.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~7 min)
Saida 0 = tudo medido e igual ao arquivo; 1 = alguma diferente; 2 = alguma sem medida.
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import duracao_do_livro as dl
import medir_regras_vida as mv
import tempo_do_livro as tl

des, p, r, v = mv.des, mv.p, mv.r, mv.v
TIQUES, MARCA = 15, 6000  # tiques por segundo; prazo do marcador, em segundos
NIVEL_MAGO = 30  # posto no save de partida: prova tambem as habilidades novas, acima do nivel 20
# quem lanca: (vaga no save, segundos de espera antes, o que lanca, em ordem). "n" = nova, "v" = velha. As curtas no fim, para ainda estarem no save;
# por isso o Player1 comeca 35 s depois: a fila dele tem de ser a ultima a acabar.
# A nova vai antes porque a velha Forca e a velha Invisibilidade tiram a de nome igual; as de forma sao ao contrario (a nova barra a de nome velho)
FILAS = {
    "Player1": (0, 35, ["vspwi416", "nspwi416"] + [m + a for a in ("spwi111", "spwi214", "spwi310", "spwi405", "spwi212", "spwi109") for m in "nv"]),
    "UVT0": (1, 90, [m + a for a in ("sppr107", "sppr506", "sppr403") for m in "nv"]),
    "UVT1": (2, 0, ["vspwi916", "nspwi916"]),
}


def nome(x):
    return x[1:].upper() if x[0] == "v" else f"UVN{x[3].upper()}{x[5:]}"


def lances():
    """[(quem, vaga, lance, marcador)]"""
    return [(q, vaga, x, f"UVK{i:02}") for i, (q, vaga, x) in enumerate((q, vaga, x) for q, (vaga, _, fila) in FILAS.items() for x in fila)]


def novas(copia):
    """{arquivo: bytes} depois dos dois componentes, feitos pelo WeiDU num jogo de rascunho; o numero do texto volta ao velho, que e o que a copia tem"""
    tempo, dura = (json.loads(m.JSON.read_text(encoding="utf-8")) for m in (tl, dl))
    usa, saiu = {x[1:] for _, _, x, _ in lances()}, {}
    tempo, dura = ([c for c in cs if c["arq"] in usa] for cs in (tempo, dura))

    def guarda(velho, novo):
        if not saiu:
            for k, b in novo[0].items():
                if k.endswith(".spl"):
                    b = bytearray(b)
                    b[0x50:0x54] = velho[0][k][0x50:0x54]
                    saiu[k[:-4]] = bytes(b)
        return []
    erros = tl.miniatura(copia, tl.gerar(tempo) + dl.gerar(dura), sorted({(c["arq"], "spl") for c in tempo + dura}), guarda, "_do_livro:")
    if erros or usa - saiu.keys():
        raise SystemExit(f"os componentes nao entraram: {erros[:3]} {sorted(usa - saiu.keys())}")
    return saiu


def magias(copia):
    novo = novas(copia)
    marca = bytearray(des.magia(91, 1, 0))
    struct.pack_into("<I", marca, 0x9A + 0xE, MARCA)
    return {**{m: bytes(marca) for *_, m in lances()}, **{nome(x): novo[x[1:]] for _, _, x, _ in lances() if x[0] != "v"}}


def fases():
    ev = r.eval_

    def fila(quem):
        out = [f"Wait({FILAS[quem][1]})"] if FILAS[quem][1] else []
        for q, _, x, marca in lances():
            if q == quem:
                out += [f'ApplySpellRES("{marca}",Myself)', f'ForceSpellRES("{nome(x)}",Myself)', "Wait(8)"]
        return " ".join(ev(f"ActionOverride({quem if quem == 'Player1' else chr(34) + quem + chr(34)},{a})") for a in [*out, 'IncrementGlobal("uvkfim","GLOBAL",1)'])
    falta = f"if uvLe('uvkfim') < {len(FILAS)} then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
    return [(3000, "if game:GetPartyAI() then game:ToggleAI() end"), *((1000, fila(q)) for q in FILAS), (2000, falta + "uvLog('lancou tudo')"), (12000, ev("SaveGame(1)")), (1000, "uvLog('fim')")]


def lua():
    le = "function uvLe(n) return tonumber(Infinity_GetScriptVarInt(n)) or 0 end\n"
    return r.MOTOR + le + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    n = len(fases())
    return (v.ABRE + f"log:UVREF.fase.{len(FILAS) + 1}[.] espera:60 foto:lancando espera:110 log:UVREF.fase.{n - 1}[.] saves:fim,1 foto:fim").split()


def no_nivel(save, destino):
    """copia do save-base com o mago (o protagonista, vaga 0) no nivel NIVEL_MAGO"""
    shutil.rmtree(destino, ignore_errors=True)
    novo = Path(shutil.copytree(save, destino / Path(save).name))
    gam = v.gam_de(novo)
    g = bytearray(gam.read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    e = next(e for e in range(o, o + 352 * n, 352) if struct.unpack_from("<H", g, e + 2)[0] == 0)
    c = struct.unpack_from("<I", g, e + 4)[0]
    g[c + 0x234], g[c + 0x273] = NIVEL_MAGO, 1  # o do save-base e guerreiro: vira mago, para o nivel de conjurador ser o dele
    gam.write_bytes(g)
    return novo


def vence(cre):
    """{magia de origem: maior vencimento, em tiques} dos efeitos com prazo de uma ficha CRE com efeitos V2"""
    o, n = struct.unpack_from("<II", cre, 0x2C4)
    out = {}
    for q in range(o, o + 0x108 * n, 0x108):
        tempo, prazo = struct.unpack_from("<H", cre, q + 0x1C)[0], struct.unpack_from("<I", cre, q + 0x20)[0]
        if tempo not in (1, 2, 9) and prazo:
            dono = cre[q + 0x8C:q + 0x94].split(b"\0")[0].decode("latin-1").upper()
            out[dono] = max(prazo, out.get(dono, 0))
    return out


def ler(save):
    """{vaga: (nivel, vencimentos)}"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for e in range(o, o + 352 * n, 352):
        c, t = struct.unpack_from("<II", g, e + 4)
        out[struct.unpack_from("<H", g, e + 2)[0]] = (g[c + 0x234], vence(g[c:c + t]))
    return out


def do_arquivo(b, nivel):
    """(tempo de execucao, segundos de duracao) da habilidade que vale neste nivel"""
    k = max(i for i, (n, _) in enumerate(dl.perfil(b)) if n <= nivel or not i)
    return tl.tempos(b)[k], dl.perfil(b)[k][1]


def medir(prazos, magia, marca, duracao):
    """segundos entre a ordem e o efeito, tirada a duracao do arquivo; None = um dos dois nao esta no save"""
    if magia not in prazos or marca not in prazos:
        return None
    return round((prazos[magia] - prazos[marca]) / TIQUES + MARCA - duracao, 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    spl = magias(a.copia)
    if not a.so_comparar:
        ao_lado = a.destino.with_name(a.destino.name + "-base")  # fora do destino: a partida comeca apagando ele
        normal = mv.ida.BASE  # o protagonista vem do save-base; o do save da equipe nao joga (27/12: a 3a partida saiu no nivel 1)
        mv.ida.BASE = no_nivel(normal, ao_lado)
        try:
            if not mv.jogar(a, spl, lua(), passos()):
                return 2
        finally:
            mv.ida.BASE = normal
            shutil.rmtree(ao_lado, ignore_errors=True)
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    save = v.ultimo(a.destino / "partida/fim")
    if not save:
        print("SEM PROVA: a partida nao chegou ao save")
        return 2
    from lojas_itens import Leitor
    l, gente, notas = Leitor(a.copia), ler(save), []
    if gente[0][0] != NIVEL_MAGO:
        print(f"SEM PROVA dos niveis altos: o mago saiu no nivel {gente[0][0]}, devia ser {NIVEL_MAGO}")
        notas.append(2)
    for _, vaga, x, marca in lances():
        nivel, prazos = gente[vaga]
        tempo, dura = do_arquivo(l.ler(x[1:], "spl") if x[0] == "v" else spl[nome(x)], nivel)
        s = medir(prazos, nome(x), marca, dura)
        ok = s is not None and abs(s - 0.6 * tempo) <= 1
        notas.append(2 if s is None else int(not ok))
        print(("igual    ", "DIFERENTE", "SEM MEDIDA")[notas[-1]], "|", x[1:], {"v": "antes", "n": "depois"}[x[0]], f"| nivel {nivel} | dura {dura} s | tempo {tempo} = {0.6 * tempo:.1f} s | medido {s} s")
    return max(notas)


if __name__ == "__main__":
    sys.exit(main())
