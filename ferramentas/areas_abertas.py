#!/usr/bin/env python3
"""areas_abertas.py - P82: em que areas da saga o motor ja entrou de verdade, e quais so foram conferidas por leitura (so le os saves das provas).

Cada save guarda, no BALDUR.SAV, toda area visitada ate ali. Junta os nomes de todos os saves das provas e compara com as areas que a partida alcanca (referencias.py --json).
Soma as que o provar_todas_areas.py confirmou (ENTROU no resultado.json): area com a marca 1 nunca vai para o save. Entrar na area prova que ela abre; nao prova cada conversa dela. O save pode ser de uma versao anterior do jogo: o resultado diz "ja abriu", nao "abriu na final".
Uso: python3 ferramentas/areas_abertas.py JOGO            ~1 min na primeira vez; depois so le save novo (memoria em ~/.cache/eet-areas-abertas.json)
Saida 0 = escreveu docs/O-QUE-NAO-SE-TESTOU.md; 2 = faltou o jogo ou nenhum save achado.
"""
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CACHE = Path.home() / ".cache/eet-areas-abertas.json"
REF = Path.home() / ".cache/eet-areas-abertas-ref.json"
DOC = RAIZ / "docs/O-QUE-NAO-SE-TESTOU.md"
CAMPANHA = (("bg", "Baldur's Gate 1"), ("bd", "Siege of Dragonspear"), ("oh", "Black Pits"), ("id", "Icewind Dale 1"), ("iw", "Icewind Dale 2"), ("ar", "Baldur's Gate 2 e Trono de Bhaal"))
FIM = Path(__file__).resolve().parents[1] / "docs/missoes-sem-fim.json"
MOTIVOS = FIM.with_name("missoes-sem-fim-motivos.json")  # "missao": por que o fecho nao se alcanca; "missao:entrada" e do missoes_sem_fim.py


def areas_do_sav(caminho):
    """nomes das areas de um BALDUR.SAV, sem descompactar nada; save cortado no meio vale ate onde da"""
    out = set()
    with open(caminho, "rb") as f:
        if f.read(8) != b"SAV V1.0":
            return out
        while len(b := f.read(4)) == 4:
            n = struct.unpack("<I", b)[0]
            if not 0 < n < 64:
                break
            nome = f.read(n).split(b"\0")[0].decode("latin1").lower()
            t = f.read(8)
            if len(t) < 8:
                break
            if nome.endswith(".are"):
                out.add(nome[:-4])
            f.seek(struct.unpack("<II", t)[1], 1)
    return out


def confirmadas(caminho):
    """as areas que o provar_todas_areas.py confirmou com o jogo dizendo onde o heroi estava; vale tambem para area que nunca vai para o save"""
    try:
        r = json.loads(Path(caminho).read_text("utf-8"))
        return set(r.get("ENTROU", ())) if isinstance(r, dict) else set()
    except ValueError:
        return set()


def saves(raiz):
    """BALDUR.SAV debaixo de raiz, sem entrar em atalho nem nas pastas pesadas do jogo"""
    fila = [str(raiz)]
    while fila:
        try:
            with os.scandir(fila.pop()) as it:
                for e in it:
                    if e.is_dir(follow_symlinks=False):
                        if e.name.lower() not in ("override", "data", "lang", "backup", ".git", "movies", "music"):
                            fila.append(e.path)
                    elif e.name.lower() == "baldur.sav":
                        yield e.path
        except OSError:
            continue


def juntar(raizes, cache):
    """{area: quantos saves}; cache = {caminho: [hora, areas]}: o que ja foi lido continua valendo mesmo se o save sumir"""
    with ThreadPoolExecutor(6) as ex:
        achados = [p for l in ex.map(lambda r: list(saves(r)), raizes) for p in l]
        provas = [str(Path(r) / "resultado.json") for r in raizes if (Path(r) / "resultado.json").is_file()]

        def um(p):
            try:
                h = os.stat(p).st_mtime
                return p, cache[p] if p in cache and cache[p][0] == h else [h, sorted((confirmadas if p.endswith(".json") else areas_do_sav)(p))]
            except OSError:
                return p, None
        cache.update((p, v) for p, v in ex.map(um, achados + provas, chunksize=64) if v)
    conta = {}
    for _, areas in cache.values():
        for a in areas:
            conta[a] = conta.get(a, 0) + 1
    return conta, len(achados)


def campanha(a):
    return next((n for p, n in CAMPANHA if a.startswith(p)), "outras")


def missoes_por_origem(missoes, como, motivos=None):
    """as linhas das missoes sem fim, separadas pelo que o missoes_sem_fim.py achou no jogo comprado"""
    grupos = [("Iguais ao jogo comprado, que também não as fecha", "igual ao original"), ("De mod: anotação de poucas linhas, que o autor não fecha", "de mod"),
              ("DEFEITO de mod: missão repetida, que toma a anotação da verdadeira e nunca fecha", "gemea de mod"),
              ("O fecho existe no arquivo, mas a partida não chega nele", None), ("SEM OLHAR contra o original", "")]
    L = []
    for titulo, chave in grupos:
        nomes = [t.strip()[:110] + (": " + motivos[str(q)] if str(q) in (motivos or {}) else "") for q, t in missoes if (como.get(t.strip()) if como else "") == chave]
        if nomes:
            L += [f"### {titulo}: {len(nomes)}", *(f"- {n}" for n in nomes), ""]
    return L


def documento(jogo, todas, fora, abertas, missoes, passagens, como=None):
    """o texto para o Rafael: o que o motor ja abriu, o que so se leu, e o que fica aberto no diario"""
    alcanca = todas - fora
    sim, nao = alcanca & abertas, alcanca - abertas
    nomes = [n for _, n in CAMPANHA] + ["outras"]
    por = {n: (sum(campanha(a) == n for a in sim), sum(campanha(a) == n for a in alcanca)) for n in nomes}
    L = ["# O que ainda não se testou (P82)", "", f"Gerado por `python3 ferramentas/areas_abertas.py JOGO` sobre `{jogo}`. Não editar à mão.", "",
         "## Áreas", f"Entrou em {len(sim)} de {len(alcanca)} áreas que a partida alcança. As outras {len(nao)} só foram conferidas por leitura do arquivo: portas, pessoas, conversas e roteiros existem, mas nenhuma prova guardada passou por elas.",
         "Entrar prova que a área abre; não prova cada conversa, luta ou missão dela. A prova pode ser de uma versão anterior do mod.", "", "| Campanha | Já abriu | Alcançáveis |", "|---|---|---|"]
    L += [f"| {n} | {a} | {b} |" for n, (a, b) in por.items() if b]
    L += ["", "## Passagens entre os jogos", "Caminho inteiro, por leitura: " + ", ".join(f"{x[0]} > {x[1]} {'sim' if x[2] else 'NÃO'}" for x in passagens) + ".", "",
          f"## Missões que começam e nada marca como terminadas: {len(missoes)}", "O diário as mantém abertas. Não trava a partida. Comparadas com os jogos originais por `missoes_sem_fim.py`.", ""]
    L += missoes_por_origem(missoes, como or {}, json.loads(MOTIVOS.read_text("utf-8")) if MOTIVOS.exists() else {})
    L += ["", "## Áreas em que nenhuma prova entrou"]
    L += [f"- **{n}** ({b - a}): " + " ".join(sorted(x for x in nao if campanha(x) == n)) for n, (a, b) in por.items() if b > a]
    return "\n".join(L) + "\n"


def main(argv):
    if not argv or not (Path(argv[0]) / "chitin.key").exists():
        print(__doc__)
        return 2
    casa = Path.home()
    raizes = [p for r in (casa / ".cache", casa / "Jogos/_fotos-provas", casa / ".local/share") if r.is_dir() for p in r.iterdir() if p.is_dir() and not p.is_symlink()]
    cache = json.loads(CACHE.read_text("utf-8")) if CACHE.exists() else {}
    with tempfile.TemporaryDirectory() as d:
        ref = subprocess.Popen([sys.executable, str(RAIZ / "ferramentas/referencias.py"), argv[0], "--json", f"{d}/r.json", "--missoes"], stdout=subprocess.PIPE, text=True)
        conta, n = juntar(raizes, cache)
        saida = ref.communicate()[0]
        r = json.loads(Path(f"{d}/r.json").read_text("utf-8"))
    if not conta:
        print("nenhum save de prova achado")
        return 2
    CACHE.write_text(json.dumps(cache), "utf-8")
    REF.write_text(json.dumps({"r": r, "saida": saida}, ensure_ascii=False), "utf-8")
    todas = set(Leitor(Path(argv[0])).nomes("are"))
    texto = documento(Path(argv[0]).name, todas, set(r["fora"]), set(conta), r["abertas"], r["passagens"], json.loads(FIM.read_text("utf-8"))["abertas"] if FIM.exists() else {})
    DOC.write_text(texto, "utf-8")
    print(f"{n} saves lidos agora, {len(cache)} na memoria;", *re.findall(r"^Entrou em .*$", texto, re.M))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
