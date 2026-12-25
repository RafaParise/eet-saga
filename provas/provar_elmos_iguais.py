#!/usr/bin/env python3
"""provar_elmos_iguais.py PASTA_DOS_BAM [JOGO] - P129: confere os BAM do elmos_iguais.py contra os do jogo. Só lê.
  forma     mesmos quadros e ciclos do arquivo que substitui, e nenhum elmo onde o jogo não tinha
  cabeça    o elmo novo anda junto com o casco do H0 do jogo: salto de mais de 6 pontos (na escala humana) entre dois quadros seguidos, os dois com a cabeça à vista, em que ela não saltou = defeito
  cor       cor_e_figura.py com os BAM por cima: 0 achado sem motivo
  instala   o elmos_iguais.tph no WeiDU, num jogo em miniatura: entra igual, desinstalar devolve
Saída 0 = os quatro certos; 1 = algum não; 2 = uso errado"""
import collections
import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

E = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(E / "ferramentas"), str(Path.home() / "Projetos/univo-unificado/entregas-eet")]
ORIG = [E / x for x in ("Baldur's Gate Enhanced Edition", "Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition")]
SALTO = 6


def saltos(novo, h0, escala=1.0):
    """[(ciclo, tempo, quanto)] dos quadros em que o elmo pulou e a cabeça não"""
    r, cheia = [], collections.Counter()
    for c, seq in enumerate(h0.ciclos):
        cheia[c % 9] = max(cheia[c % 9], *(len(h0.pontos(k)[0]) for k in seq), 0)
    for c, seq in enumerate(novo.ciclos):
        ant = None
        for t, k in enumerate(seq):
            a, b = novo.pontos(k), h0.pontos(k)
            eu = (a[0].min(), a[1].mean(), b[0].min(), b[1].mean()) if len(a[0]) > 5 and len(b[0]) > 0.8 * cheia[c % 9] else None
            if eu and ant:
                d = max(abs((eu[i] - ant[i]) - (eu[i + 2] - ant[i + 2])) for i in (0, 1))
                if d > SALTO * escala:
                    r.append((c, t, round(float(d), 1)))
            ant = eu
    return r


def confere(args):
    pasta, jogo, altura = args
    from estocada_antiga import Bam, leitor
    from gerar_corpos import RACAS
    ler, forma, pulos, vistos = leitor(jogo), [], [], 0
    escala = max([1.0, *(max(x[5:7]) for x in RACAS.values() if x[4] == altura)])
    for p in sorted(Path(pasta).glob(f"{altura}*.BAM")):
        n, novo, velho = p.stem, Bam(p.read_bytes()), ler(p.stem)
        h0 = ler(f"{altura}H0{n[5:]}")
        if not velho or novo.ciclos not in (velho.ciclos, h0.ciclos if h0 else None):  # o do BG1 pode seguir o H0 da mesma altura
            forma.append(f"{n}: quadros ou ciclos diferentes")
            continue
        for k in range(len(novo.quadros)):
            if len(novo.pontos(k)[0]) > 5 and not any(len(b.pontos(k)[0]) for b in (h0, velho) if b):
                forma.append(f"{n}: quadro {k} desenhado onde o jogo não mostra")
                break
        if n[3] == "H" and h0 and (n[3:5] != "H2" or altura[1] == "P"):  # H2 em corpo novo só muda de cor: o desenho é o do jogo
            vistos += sum(map(len, novo.ciclos))
            pulos += [(n, *x) for x in saltos(novo, h0, escala)]
    return forma, pulos, vistos


def cor(pasta, jogo):
    import cor_e_figura as cf
    novos = {p.stem: p for p in Path(pasta).glob("*.BAM")}
    pega = cf.cob.Jogo.pega
    cf.cob.Jogo.pega = lambda s, n, t, *a: novos[n.upper()].read_bytes() if s.dele and t == cf.cob.BAM and n.upper() in novos else pega(s, n, t, *a)
    ini = cf.cob.Jogo.__init__

    def abre(s, p, f):
        s.dele = Path(p).resolve() == jogo
        ini(s, p, f)
    cf.cob.Jogo.__init__ = abre
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        r = cf.main([str(jogo), "--ferramentas", str(E / "ferramentas"), "--originais", *map(str, ORIG), "--motivos", str(Path(__file__).resolve().parent / "p129-motivos.json")])
    return r, s.getvalue()


def instala(pasta, jogo):
    """[erros] do elmos_iguais.tph num jogo em miniatura, com três elmos que o jogo já teria e um que só mora no BIF"""
    from lojas_itens import Leitor
    l, nomes = Leitor(jogo), sorted(p.stem for p in Path(pasta).glob("*.BAM"))
    antes = {n: l.ler(n.lower(), "bam") for n in (nomes[0], nomes[len(nomes) // 2], nomes[-1])}
    with tempfile.TemporaryDirectory(prefix="elmos-") as tmp:
        m = Path(tmp)
        for x in ("override", "certos", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            shutil.copyfile(jogo / x, m / x)
        shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        for n, b in antes.items():
            (m / f"override/{n}.BAM").write_bytes(b)
        shutil.copytree(pasta, m / "certos/elmos")
        shutil.copyfile(Path(__file__).resolve().parent / "elmos_iguais.tph", m / "certos/elmos_iguais.tph")
        (m / "certos/certos.tp2").write_text("BACKUP ~certos/backup~\nAUTHOR ~univo~\nBEGIN ~elmos iguais~\nINCLUDE ~certos/elmos_iguais.tph~\n", encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "certos/certos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=100, stdin=subprocess.DEVNULL)
            return {p.stem.upper(): p.read_bytes() for p in (m / "override").iterdir()} if certo in r.stdout else {"erro": r.stdout[-600:]}
        novos = {n: (Path(pasta) / f"{n}.BAM").read_bytes() for n in nomes}
        erros = [] if (d := weidu("--force-install", "SUCCESSFULLY INSTALLED")) == novos else [f"instalar: {len(d)} arquivos, {d.get('erro', 'conteúdo diferente')}"]
        return erros + ([] if (d := weidu("--force-uninstall", "SUCCESSFULLY REMOVED")) == antes else [f"desinstalar não devolveu: {len(d)} arquivos"])


def main():
    if len(sys.argv) < 2 or not Path(sys.argv[1]).is_dir():
        print(__doc__)
        return 2
    pasta, jogo = sys.argv[1], Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "Jogos/_prova-iwd2ui").resolve()
    alturas = sorted({p.stem[:3] for p in Path(pasta).glob("*.BAM")})
    with ProcessPoolExecutor(6) as ex:
        c, w = ex.submit(cor, pasta, jogo), ex.submit(instala, pasta, jogo)
        rs = list(ex.map(confere, [(pasta, str(jogo), h) for h in alturas]))
        rc, txt = c.result()
        inst = w.result()
    forma, pulos, vistos = [x for r in rs for x in r[0]], [x for r in rs for x in r[1]], sum(r[2] for r in rs)
    print(f"{len(alturas)} alturas; forma: {len(forma)} erros", *forma[:10], sep="\n  ")
    print(f"cabeça: {len(pulos)} saltos em {vistos} quadros;", collections.Counter(p[0][:5] + " " + p[0][5:] for p in pulos).most_common(14))
    print("instala:", inst or "certo, e desinstalar devolve")
    print("cor: saída", rc)
    print(txt if rc else "\n".join(txt.splitlines()[:12]))
    return int(bool(forma or pulos or rc or inst or not alturas))


if __name__ == "__main__":
    sys.exit(main())
