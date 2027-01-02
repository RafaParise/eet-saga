#!/usr/bin/env python3
"""prova_rapida.py - roda fases de Lua numa partida de uma COPIA (_prova-*), varios casos ao mesmo tempo, sem as esperas fixas do menu.

O proprio Lua abre a tela Carregar e um clique entra na 1a partida da lista (LoadGame chamado de dentro do desenho da tela DERRUBA o jogo); cada caso le o numero dele em 'Program Options' UVPARTE.
Fase = (ms de folga DEPOIS, Lua). uvLog('x') vira 'UVREF x' no jogo.log; uvA([[ACAO]]) manda a acao pelo console; uvD(nome, tabela, fundo) despeja uma tabela.
Uso direto (medir algo): python3 ferramentas/prova_rapida.py COPIA DESTINO --base PASTA_DO_SAVE --fases ARQUIVO.py [passos do foto_jogo...]
  ARQUIVO.py = um dicionario {caso: [(ms, "lua"), ...]}; as linhas UVREF de cada caso saem na tela.
"""
import argparse
import concurrent.futures
import contextlib
import fcntl
import json
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import provar_reforma as r  # noqa: E402
from uma_saida import uma_saida  # noqa: E402

BASE = Path.home() / "Jogos/_fotos-provas/iwd2ui/partida/000000007-(Abdel)-Prologue Start"
ENTRA = "pula:UVREF.menu log:UVREF.lista espera:1.5 clique:LOAD/LOAD_BUTTON log:UVREF.fase.1[.]"
FIM = "log:UVREF.fim"
CARGA = r"""
function uvEntra(onde)
  local t = Infinity_GetClockTicks()
  if uvOnde ~= onde then uvOnde, uvDesde = onde, t uvLog(onde) return '' end
  if t - uvDesde < 1200 then return '' end
  uvDesde = t + 60000
  if onde == 'menu' then startEngine:SetEngineState(1) Infinity_TransitionMenu('START_SP')
  elseif onde == 'jogador' then Infinity_PopMenu() startEngine:OnLoadGameButtonClick() end
  return ''
end
-- o valor de uma variavel GLOBAL. C:GetGlobal NAO devolve nada ao Lua: so escreve na tela (medido em 25/12)
function uvLe(nome) return tonumber(Infinity_GetScriptVarInt(nome)) or 0 end
-- tela de texto de capitulo: o relogio das fases mora na barra do jogo e para enquanto ela esta aberta; 3 s depois de abrir, aperta PRONTO
function uvCapitulo()
  local t = Infinity_GetClockTicks()
  if not uvCapT or t - uvCapT > 20000 then uvCapT, uvCapFoi = t, false uvLog('tela de capitulo') end
  if t - uvCapT > 3000 and not uvCapFoi and chapterScreen:IsDoneButtonClickable() then uvCapFoi = true chapterScreen:OnDoneButtonClick() end
  return ''
end
function uvD(nome, t, fundo)
  if type(t) ~= 'table' then uvLog(nome .. ' = ' .. tostring(t)) return end
  for k, v in pairs(t) do
    if type(v) == 'table' and (fundo or 0) > 0 then uvD(nome .. '.' .. tostring(k), v, fundo - 1)
    else uvLog(nome .. '.' .. tostring(k) .. ' = ' .. string.sub((string.gsub(tostring(v), '\n', '|')), 1, 120)) end
  end
end
"""
GANCHOS = {"name 'START_MAIN'": "uvEntra('menu')", "name 'START_SP'": "uvEntra('jogador')", "name 'LOAD'": "uvEntra('lista')", "name 'LEFT_SIDEBAR'": "uvTick()"}

CAPITULO = {"name 'CHAPTER'": "uvCapitulo()", "name 'EPILOGUE'": "uvCapitulo()"}  # so para quem pedir, em `ganchos`


def lua(casos, extra=""):
    # uvD do MOTOR e o relogio da fala: aqui o nome e da funcao que despeja, e o relogio vira uvDito
    t = re.sub(r"\buvD\b", "uvDito", r.MOTOR) + CARGA + extra + "\nlocal n = Infinity_GetINIValue('Program Options', 'UVPARTE', 0)\n"
    for i, fases in enumerate(casos.values()):
        t += f"if n == {i} then uvP = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases) + "} end\n"
    return t


@contextlib.contextmanager
def tranca(copia, avisa=print):
    """uma prova por copia: a segunda ESPERA a primeira (25/12: duas ao mesmo tempo trocaram o gancho uma da outra). A tranca morre com o processo; o gancho que um processo morto deixou sai aqui."""
    pasta = Path.home() / ".cache/eet-trancas"
    pasta.mkdir(parents=True, exist_ok=True)
    with open(pasta / copia.name, "w") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            avisa(f"outra prova esta usando {copia.name}: esperando ela acabar", flush=True)
            fcntl.flock(f, fcntl.LOCK_EX)
        devolver(copia)
        yield


def guardada(copia):
    return Path.home() / ".cache/eet-trancas" / f"{copia.name}.postos"


def por(copia, postos):
    """{arquivo: bytes} na copia, com a tranca na mao. O que havia (achado sem olhar a caixa do nome) fica guardado em disco ANTES da 1a troca: `devolver` serve ate a quem foi morto com SIGKILL"""
    fora = [str(f) for f in postos if not Path(f).is_absolute() or not Path(f).resolve().is_relative_to(Path(copia).resolve())]
    if fora:  # 29/12: nome sem pasta foi parar na pasta do projeto, e a partida rodou sem os alvos
        raise ValueError(f"arquivo da prova fora da copia: {fora[0]}")
    guarda, lista, nomes = guardada(copia), [], {}
    guarda.mkdir(parents=True)
    for f, b in postos.items():
        f = Path(f)
        if f.parent not in nomes:
            nomes[f.parent] = {x.name.lower(): x for x in f.parent.iterdir()}
        ha = nomes[f.parent].get(f.name.lower())
        if ha:
            shutil.copy2(ha, guarda / str(len(lista)))
        lista.append((str(ha or f), bool(ha), b))
    troca(guarda / "lista.json", json.dumps([x[:2] for x in lista]).encode())
    for f, _, b in lista:
        troca(Path(f), b)


def devolver(copia):
    """a copia como estava antes de `por`; nada guardado = nada a fazer"""
    guarda = guardada(copia)
    if (guarda / "lista.json").exists():
        for i, (f, havia) in enumerate(json.loads((guarda / "lista.json").read_bytes())):
            f = Path(f)
            if not havia:
                f.unlink(missing_ok=True)
            elif f.parent.is_dir():
                novo = f.with_name(f.name + ".uvnovo")
                shutil.copy2(guarda / str(i), novo)
                novo.replace(f)
    shutil.rmtree(guarda, ignore_errors=True)


def troca(arquivo, dados):
    """o arquivo inteiro ou nada: morrer no meio deixa o de antes"""
    novo = arquivo.with_name(arquivo.name + ".uvnovo")
    novo.write_bytes(dados)
    novo.replace(arquivo)


def limpo(menu):
    """o ui.menu sem nenhum gancho de prova, mesmo posto duas vezes. Lista fechada: o mod tambem poe rotulos uvAlgo() no menu"""
    return re.sub(r"""\tlabel\n\t\{\n\t\tarea 0 0 1 1\n\t\ttext lua "uv(?:Entra\('\w+'\)|(?:Tick|Capitulo|Fala)\(\))"\n\t\ttext style "label"\n\t\}\n""", "", menu)


def jogar(cmd, prazo, **saida):
    """codigo de saida do cmd; passou do prazo = TimeoutExpired, como no subprocess.run. Encerra com SIGTERM, para o finally do foto_jogo.py fechar o jogo; SIGKILL so se ele nao sair (o do subprocess.run deixava o jogo orfao)"""
    q = subprocess.Popen(cmd, **{"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, **saida})
    try:
        return q.wait(prazo)
    finally:
        if q.poll() is None:
            q.terminate()
            try:
                q.wait(20)
            except subprocess.TimeoutExpired:
                q.kill()
                q.wait()


def com_prazo(cmd, prazo):
    """roda cmd; False se passou do prazo"""
    try:
        jogar(cmd, prazo)
        return True
    except subprocess.TimeoutExpired:
        return False


def quieto(copia):
    """o `postos` que cala os vigias de Candlekeep: um deles (cajado, esmagamento) anda ate os inimigos da prova e bate neles pelo roteiro SEEENEMY (30/12: 11 e 12 de dano que pareciam da flecha, P310; 01/01/2027: 22 e 16 que pareciam da adaga e do machado). O `rodar` ja poe sozinho"""
    return {Path(copia) / "override/seeenemy.bcs": b"SC\nSC\n"}


def nome_na_partida(base):
    """o nome que a pasta do save tem DENTRO da partida: e este que o LoadGame aceita (02/01/2027: a chegada-iwd pedia "vale" e nunca recarregou)"""
    n = Path(base).name
    return n if n.startswith("0") else "000000007-Prova"


def congelou(log):
    """(fases com o mundo parado, fases) se o relogio do mundo parou na primeira metade da prova; senao None. Heroi morto, conversa ou janela aberta: o Lua segue falando e a prova le um jogo que nao anda.
    Nos 552 registros de 02/01/2027 acusou so as duas que enganaram: a bebida (heroi de 12 de vida, morto) e a volta no caminho (janela de membros aberta). Copia sem o UVQGIRO nao acusa."""
    linhas = log.splitlines()
    fases = [i for i, x in enumerate(linhas) if "UVREF fase " in x]
    relogio = [i for i, x in enumerate(linhas) if "m_sGlobalName=UVQGIRO" in x]
    parado = sum(i > relogio[-1] for i in fases) if relogio else 0
    return (parado, len(fases)) if parado >= 10 and 2 * parado > len(fases) else None


def rodar(copia, destino, casos, passos, base=BASE, ganchos=None, juntos=3, extra="", ini=(), prazo=400, postos=None, perfil=None):
    """{caso: linhas UVREF}. base: a pasta do save, ou {caso: pasta}. passos: {caso: texto com os passos depois de entrar}. ini: 'CHAVE=N' a mais no perfil da prova. prazo: segundos por partida, contando a abertura. O override volta como estava, mesmo com erro.
    postos: {arquivo da copia: bytes} que so esta prova usa; entram e saem com a copia trancada, e o que havia no lugar volta. Pode ser uma funcao que devolve o dicionario: ela roda ja com a tranca (para quem le a copia antes de montar). Quem os grava por fora da tranca pisa na prova que esta rodando (29/12, duas vezes no mesmo dia)."""
    copia, destino = Path(copia).resolve(), Path(destino)
    if not copia.name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: mexe no override")
    with tranca(copia):
        try:
            por(copia, quieto(copia) | ((postos() if callable(postos) else postos) or {}))  # o vigia calado em TODA prova: lista de quem precisa esqueceu a tipo-dano (01/01/2027)
            return _rodar(copia, destino, casos, passos, base, ganchos, juntos, extra, ini, prazo, perfil)
        finally:
            devolver(copia)


def _rodar(copia, destino, casos, passos, base, ganchos, juntos, extra, ini, prazo=400, perfil=None):
    menu, alvo = copia / "override/ui.menu", copia / "override" / r.LUA
    if alvo.exists() and time.time() - alvo.stat().st_mtime < 600:  # prova das antigas, sem tranca, ou processo que morreu agora ha pouco
        sys.exit(f"outra prova esta usando esta copia ({alvo}); NAO apagar o arquivo: esperar, ou conferir que nenhum provar_*.py esta vivo")
    original = limpo(menu.read_bytes().decode("utf-8")).encode("utf-8")
    signal.signal(signal.SIGTERM, uma_saida)  # sem isto o `timeout` mata sem passar pelo finally e o gancho fica na copia

    texto = lua(casos, extra)
    com_gancho = r.gancho(original.decode("utf-8"), {**GANCHOS, **(ganchos or {})}).encode("utf-8")

    def armar():
        """(re)poe o Lua e o gancho: em 25/12 seis partidas abriram sem eles, porque algo de fora tirou o arquivo no meio da rodada"""
        for onde, quer in ((alvo, texto.encode("utf-8")), (menu, com_gancho)):
            if not onde.exists() or onde.read_bytes() != quer:
                onde.write_bytes(quer)

    def joga(nome):
        armar()
        shutil.rmtree(destino / nome, ignore_errors=True)
        with tempfile.TemporaryDirectory(prefix="uvrap-", dir=Path.home() / ".cache") as t:
            for x in perfil or ():  # pastas que entram no perfil da prova, com o nome delas (ex.: characters)
                shutil.copytree(x, Path(t) / Path(x).name)
            de = Path(base[nome] if isinstance(base, dict) else base)
            shutil.copytree(de, Path(t) / "save" / nome_na_partida(de))
            no_prazo = com_prazo([sys.executable, f.__file__, str(copia), str(destino / nome), "--perfil", t, f"--ini=UVPARTE={list(casos).index(nome)}", *(f"--ini={x}" for x in ini),
                            *f"{ENTRA} {passos.get(nome, FIM)}".split()], prazo)
        arq = destino / nome / "jogo.log"
        log = arq.read_text(errors="replace") if arq.is_file() else ""
        if not no_prazo:  # o que ja saiu vale; a partida continua reprovada
            log += f"\nnao veio no log: a partida passou do prazo de {prazo} s\n"
        if c := congelou(log):  # so avisa: quem julga e cada prova
            print(f"AVISO {nome}: o mundo ficou parado em {c[0]} das {c[1]} fases (heroi morto, conversa ou janela aberta?); ver a foto antes de culpar o jogo", flush=True)
        # campo '?' nulo = o motor desenhando a ficha antes de ela chegar: aparece em toda partida, com ou sem os nossos mods
        return list(dict.fromkeys(re.findall(r"UVREF (.*)|(nao veio no log.*|.*(?:Invalid token|attempt to(?! index field '\?')|syntax error|bad argument).*)", log)))
    try:
        armar()
        with concurrent.futures.ThreadPoolExecutor(juntos) as fila:
            return dict(zip(casos, ([a or "ERRO " + b for a, b in x] for x in fila.map(joga, casos))))
    finally:
        troca(menu, original)
        alvo.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--fases", type=Path, required=True)
    ap.add_argument("passos", nargs="*")
    a = ap.parse_args(argv)
    casos = eval(a.fases.read_text(encoding="utf-8"), {})  # arquivo nosso
    ruim = 0
    for nome, linhas in rodar(a.copia, a.destino, casos, {n: " ".join(a.passos) or FIM for n in casos}, a.base).items():
        print(f"== {nome}", *(x for x in linhas if not re.match(r"fase |menu$|jogador$|lista$|console ", x)), sep="\n")
        ruim |= not linhas or any(x.startswith("ERRO") for x in linhas)
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
