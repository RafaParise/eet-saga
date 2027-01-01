#!/usr/bin/env python3
"""provar_tamanho_retrato.py - P373 da EET: qual arquivo de retrato (S, M ou L) o jogo desenha em cada tela? (parise-linux, 30/12/2026)

Troca numa COPIA de prova os retratos de dois da equipe por cor lisa: S vermelho, M verde, L azul. O primeiro (OGBERSER) fica com a ficha como e (campo pequeno = M);
o segundo (OCTOTEMI) ganha o S no campo pequeno. Joga os dois pelo provar_equipe.py da EET (fotos: jogo, ficha, inventario) e conta as cores de cada foto. No fim devolve tudo.
Com --mapa a cor de cada ponto diz de onde ele veio (vermelho = quanto da largura, verde = quanto da altura): mostra o pedaco do retrato que a barra desenha e se ela espreme.
Com --novos ou --estreita entram os retratos de verdade (retratos_da_equipe.py) nos dois, os dois com o S no campo pequeno, para olhar as fotos: --novos = o S esticado na barra de hoje;
--estreita = o S sem esticar e a caixa da barra na proporcao do arquivo (o ui.menu da copia muda e volta).
Com --conversa (31/12/2026): um morador feito aqui, com o retrato de um da equipe, fala com ela, e a foto diz qual arquivo a tela de conversa desenha. Duas partidas: a copia como esta (olhar: real/conversa.png) e com as cores.
Quem troca o S pelo M na conversa NAO e o motor: e o getDialogPortrait() do ui.menu, e so quando existe um .BMP de nome identico com M no fim; sem ele a tela estica o S.
Uso: python3 provar_tamanho_retrato.py COPIA DESTINO [--mapa | --novos | --estreita | --conversa]     (a copia tem de ser sua e estar parada)
Saida 0 = mediu os dois e devolveu a copia (na conversa: o M, e so ele); 1 = a conversa desenha outro tamanho; 2 = nao mediu
"""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

EET = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas/provar_equipe.py"
sys.path.insert(1, str(EET.parent))
import retratos_da_equipe as r  # noqa: E402  (mora na EET desde 31/12)
from retratos_da_equipe import TAMANHOS, bmp  # noqa: E402

CORES = {"S": (255, 0, 0), "M": (0, 255, 0), "L": (0, 0, 255)}
QUEM = {"OGBERSER": "BERSE", "OCTOTEMI": "TOTEM"}


BARRA = (770, 527, 815, 576)  # o primeiro retrato da barra na foto de 1280x720, medido pela prova das cores


def graduada(t):
    w, h = TAMANHOS[t]
    im = Image.new("RGB", (w, h))
    im.putdata([(round(255 * x / (w - 1)), round(255 * y / (h - 1)), 0) for y in range(h) for x in range(w)])
    return im


def mapa(foto):
    """{canto da caixa: (% da largura, % da altura) do retrato que aparece ali}; pontos longe das letras de vida e dos icones"""
    im = Image.open(foto).convert("RGB")
    e, c, d, b = BARRA
    pontos = {"esquerda meio": (e + 1, (c + b) // 2), "direita meio": (d - 2, (c + b) // 2), "meio": ((e + d) // 2, (c + b) // 2), "alto direita": (d - 2, c + 1), "baixo meio": ((e + d) // 2, b - 2), "baixo direita": (d - 2, b - 2)}
    return {n: tuple(round(v / 2.55) for v in im.getpixel(p)[:2]) for n, p in pontos.items()}


def cores(foto):
    """{S, M, L: (pontos, caixa)} dos pontos de cor quase pura"""
    im = Image.open(foto).convert("RGB")
    out = {}
    for t, c in CORES.items():
        k = c.index(255)
        faixas = [b.point(lambda v, dentro=i == k: 255 * (v > 200 if dentro else v < 60)) for i, b in enumerate(im.split())]
        m = Image.merge("RGB", faixas).convert("L").point(lambda v: 255 * (v > 250))
        if caixa := m.getbbox():
            out[t] = (m.histogram()[255], caixa)
    return out


# o rosto da conversa e o de quem FALA, e ninguem fala consigo mesmo: nem por StartDialogOverride (31/12) nem por SetDialog + StartDialogNoSet (01/01). Quem fala e um morador feito aqui,
# com a conversa feita aqui: o motor so comeca por um estado COM condicao verdadeira, e as falas da GORION3 nao tem nenhuma (gatilho -1; 01/01, a conversa nao abria)
MORADOR, MOLDE = "uvretr", "beornen.cre"
CHAMA = f"""C:Eval('ActionOverride(Player1,CreateCreatureObjectOffset("{MORADOR}",Myself,[40.30]))')"""
FALA = f"""C:Eval('ActionOverride("{MORADOR}",StartDialogNoSet(Player1))')"""


def conversa(fala=220543):
    """um .dlg de uma fala so (um texto que o jogo ja tem), com a condicao True() e uma resposta escrita que encerra: sem resposta, o motor so escreve a fala no registro e a janela nao fica (6o ensaio, 01/01)"""
    se = b"True()\r\n"
    estado, saida = 0x34, 0x44
    gatilho = saida + 32
    texto = gatilho + 8
    b = b"DLG V1.0" + struct.pack("<11I", 1, estado, 1, saida, gatilho, 1, texto, 0, texto, 0, 0)
    b += struct.pack("<4I", fala, 0, 1, 0) + struct.pack("<5I8sI", 1 | 8, fala, 0xFFFFFFFF, 0, 0, b"", 0)
    return b + struct.pack("<2I", texto, len(se)) + se


def morador(molde, retrato):
    """a ficha do molde sem roteiro, neutra, com esse retrato pequeno e a conversa() daqui"""
    b = bytearray(molde)
    oito = lambda z: z.encode().ljust(8, b"\0")  # noqa: E731
    b[0x34:0x3C], b[0x248:0x270], b[0x270] = oito(retrato), bytes(40), 128
    b[0x280:0x2A0], b[0x2CC:0x2D4] = MORADOR.encode().ljust(32, b"\0"), oito(MORADOR)
    return bytes(b)


def julgar_conversa(c):
    """(saida, texto) do cores() da foto da conversa: o retrato grande da tela tem de sair do M. Menos de 6000 pontos nao e o retrato dela (90x141 = 12690), e o da barra (1970, medido em 01/01): a conversa nao abriu"""
    c = {t: n for t, (n, _) in c.items() if n >= 6000}
    if not c:
        return 2, "a conversa nao abriu, ou o retrato nao apareceu"
    return int(set(c) != {"M"}), "a conversa desenha " + " e ".join(f"{t} ({n} pontos)" for t, n in sorted(c.items()))


def conversar(jogo, destino, nome):
    """uma partida nova com aquele pronto, e ele abre a conversa: DESTINO/conversa.png"""
    import foto_jogo as f
    import prova_rapida as rapida
    import provar_equipe as q
    passos = [*q.passos(nome)[:-1], "tecla:i", "espera:2", "console:1", "espera:1.5", "tecla:Escape", "espera:3",
              "console:2", "espera:4", "foto:conversa", "tecla:Escape", "espera:4", "foto:depois"]  # sem o ultimo, que espera o save. A conversa que abre ja fecha o console, e o Escape a cobre com as Opcoes (ensaio de 01/01): a foto vem antes dele; a de depois serve se o console ainda segurava o jogo
    try:
        rapida.jogar([sys.executable, f.__file__, str(jogo), str(destino), "--sem-depuracao", "--console", CHAMA, "--console", FALA, *passos], 280)
    except subprocess.TimeoutExpired:  # sem foto = nao mediu (2), nunca "tamanho errado" (1)
        print("a partida passou de 280 s")
    return destino / "conversa.png"


def trocar(p, b):
    """arquivo novo no lugar do velho: gravar por cima mudaria tambem a copia que partilha o mesmo arquivo"""
    novo = p.with_name(p.name + ".novo")
    novo.write_bytes(b)
    novo.replace(p)


def estreitar(menu):
    """(ui.menu com a caixa de cada retrato da barra na proporcao do arquivo, sem sair do centro; quantas mudou)"""
    def troca(m):
        x, y, w, h = map(int, m.group(2).split())
        n = round(h * TAMANHOS["S"][0] / TAMANHOS["S"][1])
        return f"{m.group(1)}{x + (w - n) // 2} {y} {n} {h}{m.group(3)}"
    return re.subn(r"(\n\tbutton\s*\{[^{}]*?\barea )(\d+ \d+ \d+ \d+)([^{}]*?\n\s*portrait [0-5]\s*\n)", troca, menu)


def guardar(destino, muda):
    guarda = destino / "guarda"
    guarda.mkdir()
    for p in muda:
        shutil.copy2(p, guarda / p.name)
    return guarda


def medir_conversa(jogo, destino, muda):
    """duas partidas, com o morador ja na copia: como ela esta (real/conversa.png, para olhar) e com as cores, que da a saida"""
    if not conversar(jogo, destino / "real", "OGBERSER").is_file():  # antes de trocar qualquer coisa
        print("sem a foto da conversa na copia como esta")
        return 2
    guarda = guardar(destino, muda)
    try:
        for p, b in muda.items():
            trocar(p, b)
        foto = conversar(jogo, destino / "cores", "OGBERSER")
    finally:
        for p in muda:
            trocar(p, (guarda / p.name).read_bytes())
    s, texto = 2, "sem a foto da conversa com as cores"
    for p in (foto, foto.with_name("depois.png")):
        if s == 2 and p.is_file():
            s, texto = julgar_conversa(cores(p))
    print(texto)
    return s


def main():
    modo = next((a for a in sys.argv if a in ("--mapa", "--novos", "--estreita", "--conversa")), "")
    ver, reais = modo == "--mapa", modo in ("--novos", "--estreita")
    if modo:
        sys.argv.remove(modo)
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    jogo, destino = (Path(x).expanduser().resolve() for x in sys.argv[1:])
    if not jogo.name.startswith("_prova-") or (jogo / "override/M_UVREF.lua").exists():
        print("so numa copia _prova-*, e sem outra prova nela")
        return 2
    arqs = {p.name.lower(): p for d in ("override", "characters") for p in (jogo / d).iterdir()}
    muda = {arqs[f"{b}{t}.bmp".lower()]: bmp(graduada(t) if ver else Image.new("RGB", TAMANHOS[t], CORES[t])) for b in QUEM.values() for t in CORES}
    if modo == "--estreita":
        r.MOSTRA["S"] = TAMANHOS["S"]
        menu, n = estreitar(arqs["ui.menu"].read_bytes().decode("latin-1"))
        if n not in (6, 8):  # 8 com os dois convidados
            print(f"a barra tem {n} retratos no ui.menu, esperava 6 ou 8")
            return 2
        muda[arqs["ui.menu"]] = menu.encode("latin-1")
    if reais:
        muda.update({arqs[f"{b}{t}.bmp".lower()]: bmp(r.desenhar(r.abrir(b, r.ORIGINAIS), r.ROSTOS[b], t)) for b in QUEM.values() for t in CORES})
    for nome, base in QUEM.items() if reais or modo == "--conversa" else [("OCTOTEMI", "TOTEM")]:
        ficha = arqs[f"{nome.lower()}.chr"]
        d = bytearray(ficha.read_bytes())
        o, = struct.unpack_from("<I", d, 0x28)
        d[o + 0x34:o + 0x3C] = f"{base}S".encode().ljust(8, b"\0")
        muda[ficha] = bytes(d)
    destino.mkdir(parents=True, exist_ok=True)
    if modo == "--conversa":
        novos = {jogo / "override" / f"{MORADOR}.cre": morador(arqs[MOLDE].read_bytes(), "BERSES"), jogo / "override" / f"{MORADOR}.dlg": conversa()}
        try:
            for p, b in novos.items():
                p.write_bytes(b)
            return medir_conversa(jogo, destino, muda)
        finally:
            for p in novos:
                p.unlink(missing_ok=True)
    guarda = guardar(destino, muda)
    try:
        for p, b in muda.items():
            trocar(p, b)
        subprocess.run([sys.executable, str(EET), str(jogo), str(destino / "fotos"), *QUEM], cwd=EET.parent.parent, timeout=1500)
    finally:
        for p in muda:
            trocar(p, (guarda / p.name).read_bytes())
    fotos = sorted((destino / "fotos").rglob("*.png"))
    for p in fotos:
        print(p.relative_to(destino / "fotos"), Image.open(p).size, "" if reais else mapa(p) if ver else cores(p))
    return 0 if len(fotos) >= 2 * 3 else 2


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
