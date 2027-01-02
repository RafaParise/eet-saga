#!/usr/bin/env python3
"""provar_conversas_iwd_48.py - o conserto conversas_iwd_48.d compila nas conversas de um JOGO e muda so o que diz? (P82, 02/01/2027)

Monta uma miniatura em ~/.cache (atalhos para o jogo, conversas e .ids copiados), instala la o .d com o WeiDU numa caixa em que o resto do disco e so leitura, e compara antes e depois.
Uso: python3 provar_conversas_iwd_48.py [JOGO]      (sem JOGO: ~/Jogos/_prova-zero; ~10 s)
Saida 0 = cada defeito existia e sumiu, e nada mais mudou; 1 = algum nao; 2 = o jogo ja tem o conserto, ou falta arquivo.
"""
import collections
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import ler_roteiro  # noqa: E402

AQUI = Path(__file__).resolve().parent
D = AQUI / "conversas_iwd_48.d"
CONVERSAS = ("cddaen", "dkutowng", "djoril", "dflozem", "dbeorn", "ddavin")
# conversa: (o que entra, o que sai), uma vez cada
ESPERADO = {
    "cddaen": ({'GiveItemCreate("cdmyr",Player1,0,0,0)', 'GiveItemCreate("cddaen2",Player1,1000,1,1)'}, {'GiveItemCreate("cdmyr",LastTalkedToBy,0,0,0)', 'GiveItemCreate("cddaen2",LastTalkedToBy,1000,1,1)'}),
    "dkutowng": ({'Global("Priest_Gem","GLOBAL",0)'}, set()),
    "djoril": ({'SetGlobal("Know_Sacrifices","GLOBAL",1)', "AddJournalEntry(274135,QUEST)"}, set()),
    "dflozem": ({'Global("Know_Marketh","GLOBAL",1)'}, set()),
    "dbeorn": ({"AddJournalEntry(273973,QUEST)"}, set()),
    "ddavin": ({f"EraseJournalEntry({n})" for n in (274151, 274153, 274154, 274155, 274156)} | {"AddJournalEntry(274152,QUEST_DONE)"}, set()),
}
JA = ("cddaen", 'GiveItemCreate("cdmyr",Player1,0,0,0)')   # (conversa, o que so existe depois do conserto)
TP2 = 'BACKUP ~m48/volta~\nAUTHOR ~univo~\nBEGIN ~conversas 48~\nCOMPILE ~m48/c.d~\n'


def miniatura(jogo, onde):
    """o jogo em atalhos; conversas e .ids copiados, porque o WeiDU grava no override"""
    ler_roteiro.vista(jogo, onde)
    for x in (onde / "lang").iterdir():   # o WeiDU regrava o texto de toda lingua que encontra, e com uma lingua so ele nao acha nenhuma
        if x.is_symlink():
            de = x.resolve()
            x.unlink()
            if x.name == "en_US":
                shutil.copytree(de, x, ignore=lambda d, ns: [n for n in ns if not n.lower().endswith(".tlk")])
    (onde / "override").unlink()
    (onde / "override").mkdir()
    for x in (jogo / "override").iterdir():
        if x.suffix.lower() == ".ids" or x.suffix.lower() == ".dlg" and x.stem.lower() in CONVERSAS:
            shutil.copyfile(x, onde / "override" / x.name)
    for log in onde.glob("[Ww]ei[Dd][Uu].log"):
        log.unlink()
    (onde / "m48").mkdir()
    shutil.copyfile(D, onde / "m48/c.d")
    (onde / "m48/m48.tp2").write_text(TP2, encoding="utf-8")


def weidu(onde, *args):
    caixa = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--bind", str(onde), str(onde), "--chdir", str(onde)]
    return subprocess.run([*caixa, "weidu", *args, "--game", ".", "--use-lang", ler_roteiro.LINGUA, "--noautoupdate", "--no-exit-pause"], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=180)


def linhas(onde, pasta):
    """{conversa: quantas vezes aparece cada acao, condicao, destino e fala}: por linha nao serve, porque a resposta muda de forma ao ganhar condicao ou acao"""
    (onde / pasta).mkdir()
    r = {}
    for c in CONVERSAS:
        weidu(onde, "--out", pasta, f"{c}.dlg")
        achado = [p for p in (onde / pasta).iterdir() if p.stem.lower() == c]
        if not achado:
            raise FileNotFoundError(f"{c}.dlg")
        t = re.sub(r"/\*.*?\*/|//[^\n]*", "", achado[0].read_text(encoding="utf-8", errors="replace"), flags=re.S)
        r[c] = collections.Counter(re.findall(r"!?\w+\([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\)|GOTO \d+|EXTERN ~\w+~ \d+|\bEXIT\b|(?:SAY|REPLY) #\d+|BEGIN \d+", t))
    return r


def diferenca(antes, depois):
    """(entram, saem), com a repeticao contando"""
    return sorted((depois - antes).elements()), sorted((antes - depois).elements())


def provar(jogo):
    onde = Path(tempfile.mkdtemp(prefix="conversas48-", dir=Path.home() / ".cache"))
    marcas = ler_roteiro.marcas(jogo)
    try:
        miniatura(jogo, onde / "jogo")
        onde_j = onde / "jogo"
        antes = linhas(onde_j, "antes")
        if JA[1] in antes[JA[0]]:
            print("este jogo ja tem o conserto")
            return 2
        r = weidu(onde_j, "m48/m48.tp2", "--force-install", "0", "--language", "0", "--skip-at-view")
        if "SUCCESSFULLY INSTALLED" not in r.stdout:
            print("nao instalou:", "\n".join((r.stdout + r.stderr).splitlines()[-12:]))
            return 1
        depois = linhas(onde_j, "depois")
        ruim = 0
        for c in CONVERSAS:
            d = diferenca(antes[c], depois[c])
            certo = d == tuple(map(sorted, ESPERADO[c]))
            ruim += not certo
            print(f"{c}: {'certo' if certo else f'DIFERENTE: entra {sorted(d[0])} sai {sorted(d[1])}'}")
    except FileNotFoundError as e:
        print("falta:", e)
        return 2
    finally:
        shutil.rmtree(onde, ignore_errors=True)
    if ler_roteiro.marcas(jogo) != marcas:
        print("O JOGO MUDOU enquanto se provava")
        return 1
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(provar(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Jogos/_prova-zero"))
