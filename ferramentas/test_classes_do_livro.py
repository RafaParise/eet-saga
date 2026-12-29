"""o componente 2190 (classes do livro): cada poder da lista tem ficha, e o WeiDU de verdade poe tudo no lugar, numa pasta com as tabelas do jogo"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as c  # noqa: E402
import poderes_do_livro as pl  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-r"
PRECISA = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def test_todo_poder_tem_ficha_e_o_mesmo_nivel():
    f = c.fichas()
    for p in pl.PODERES:
        x = next((q for q in f[p.kit]["poderes"] if q["nome"] == p.nome), None) or next(q for q in f["DIVINER"]["poderes"] if q["nome"] == p.nome)
        assert x["nivel"] == min(p.niveis) or p.troca and p.troca[1] or p.titulo.startswith(("Domínio, ", "Inimigo predileto do nível ")), (p.kit, p.nome)
        assert c.regra(f, p.kit, p.nome) and "~" not in x["regra"] and "%" not in x["regra"].replace("% ", "").replace("%;", "").replace("%.", "").replace("%,", "")
    assert len({(p.kit, p.nome, p.titulo, p.jeito) for p in pl.PODERES}) == len(pl.PODERES)


def test_junta():
    a, b = pl.ef(278, 1), pl.ef(73, 1)
    assert c.junta([a, b, a, b]) == [pl.ef(278, 2), pl.ef(73, 2)] and len(c.junta(pl.imune(5, 24, 5))) == 3

    portas = [pl.ef(326, 211, 1, res=(a,)), pl.ef(326, 213, 1, res=(a,))]  # 29/12: 211 + 213 virava o estado 424, que nao existe
    assert c.junta(portas) == portas
    cores = {e.p1 for p in pl.PODERES if p.kit == "DRAGON_DISCIPLE" and p.jeito == "sempre" for efs in p.niveis.values() if not isinstance(efs, str) for e in c.junta(efs) if e.op == 326}
    assert cores == set(pl.ELEMENTOS)


@PRECISA
def test_montagem():
    m = c.montar(Leitor(COPIA))
    assert all(4 <= len(n) <= 8 and len(b) >= 0x9A for n, (b, _) in m.spl.items())
    assert all(any(li.values()) for v in m.linhas.values() for li in v)
    # guerreiro: +1/+1 no 5 e +4/+4 no 17, e so ele (326 com a classe 2)
    linha = next(li for li in m.linhas["FIGHTER"] if 5 in li and 4 not in li and li[5] != li[9])
    dentro = c.so_efeitos(m.spl[linha[17][3:].lower()][0])[0]
    assert int.from_bytes(dentro[4:8], "little") == 2 and int.from_bytes(dentro[:2], "little") == 326
    alvo = c.so_efeitos(m.spl[dentro[20:28].rstrip(b"\0").decode().lower()][0])
    assert [(x[0] | x[1] << 8, x[4]) for x in alvo][-2:] == [(278, 4), (73, 4)] and sum(x[0] | x[1] << 8 == 321 for x in alvo) == 4


@PRECISA
def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang", "univo_eet"):
        (t / d).mkdir()
    shutil.copy(COPIA / "chitin.key", t / "chitin.key")
    (t / "data").symlink_to(COPIA / "data")
    subprocess.run(["cp", "-r", "--reflink=auto", str(COPIA / "lang/pt_BR"), str(t / "lang/pt_BR")], check=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    for ext in ("2da", "ids"):
        for n in l.nomes(ext):
            if n in ("kitlist", "clastext", "splprot", "projectl", "missile", "splstate", "haterace") or n.startswith(("clab", "oh")):
                (t / f"override/{n}.{ext}").write_bytes(l.ler(n, ext))
    for n in ("invis10", "abreath"):
        (t / f"override/{n}.pro").write_bytes(l.ler(n, "pro"))
    usadas = {p.troca[0] for p in pl.PODERES if p.troca and p.troca[1]} | {x for p in pl.PODERES for x in (p.icone, p.projetil, p.forma) if isinstance(x, str) and not x.startswith("UV") and x} | {"SPPR403", "CDIEVAD"}
    for p in pl.PODERES:
        if p.jeito == "menu":  # opcao que e a copia de uma magia do jogo
            usadas |= {o[1] for x in p.forma for o in (x[1] if isinstance(x[0], int) else [x]) if isinstance(o[1], str)}
            usadas |= {o[0][1:] for x in p.forma for o in (x[1] if isinstance(x[0], int) else [x]) if (o[0] or "").startswith("@SP")}
    for n in usadas:
        (t / f"override/{n.lower()}.spl").write_bytes(l.ler(n.lower(), "spl"))
    for n, ext in [*((x, "itm") for x in ("cdbrbrp", "cdbrbrp2")), *((b, "cre") for b in ("shadowsu", *(x[1].lower() for x in pl.FERAS))), *((f"spirsu{x}{k}", "eff") for x in "abcd" for k in range(1, 6))]:
        b = l.ler(n, ext)
        (t / f"override/{n}.{ext}").write_bytes(b)
        if ext == "eff":
            n = b[0x30:0x38].split(b"\0")[0].decode().lower()
            (t / f"override/{n}.cre").write_bytes(l.ler(n, "cre"))
    c.gravar(COPIA, t / "univo_eet/classes")
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/classes/poe.tph~\n")
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-3000:]
    n = Leitor(t)
    assert c.conferir(n) == []
    assert (t / "override/uvavista.txt").read_text() == "12 0 17\n4 10 13\n"
    ids = c.Montagem(n).projetil
    for eu, pro in c.montar(n).areas:
        b = n.ler(eu, "spl")
        assert int.from_bytes(b[0x72 + 0x26:0x72 + 0x28], "little") == ids[pro], (eu, pro)
    print(n.txt(c.tabelas(n)["OLD_ORDER"][1]))
