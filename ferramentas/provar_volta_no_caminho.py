#!/usr/bin/env python3
"""provar_volta_no_caminho.py - P166, numa COPIA: com a equipe cheia, dispensar alguem pela janela e falar com ele ENQUANTO ele anda para casa. Chamado de volta assim, o jogo cai?

Em 25/12 (22h29) o motor caiu na prova de recrutas: quem ainda andava para casa (EscapeAreaMove) entrou na fila da equipe cheia, saiu do mapa, e a vaga foi dada a quem nao tinha area.
La a ordem vinha pelo console. Aqui e o caminho do jogador: a janela "Remover membros", a despedida, o protagonista vai falar com ele (PlayerDialogue, a acao do clique; UM clique so, --cliques repete a cada 3 s) e escolhe a resposta que o traz de volta.
Em 26/12 (00h06) caiu assim com o Cernd, no 2o clique: a conversa abriu no instante em que ele saia do mapa (CGameDialogEntry::Display com o mapa nulo). O jogador so clica em quem ainda ve, e a prova
pedia pelo nome. Agora quem clica e o roteiro da area, e so se InMyArea disser que a pessoa ainda esta la (--pelo-nome repete o jeito antigo). O clique unico e o padrao, e cada pessoa tem a sua partida, para uma queda nao esconder as outras.
Quem anda para casa NAO atende o clique (26/12, 5 de 5 com um clique): isso e certo, desde que a pessoa siga existindo. A folga 0 e o controle: a pessoa fica parada onde foi
dispensada (KickedOut ja ligado, como na 2a dispensa), e ai o clique tem de abrir a conversa e traze-la de volta. As outras folgas forcam a 1a dispensa, a que anda.
Um por vez: chega o novato, a janela tira a pessoa, ela se despede e anda; `folga` ms depois o protagonista fala com ela, ela volta, e a janela tira o novato.
Uso: python3 ferramentas/provar_volta_no_caminho.py COPIA DESTINO [--quem yoshimo,anomen] [--folgas 0,300,1500,3000] [--cliques 1] [--area AR0300] [--so-comparar]
Saida 0 = quem ficou parado voltou, quem andava voltou ou seguiu para casa, e o jogo seguiu; 1 = o jogo caiu; 2 = sem prova.
"""
import argparse
import contextlib
import os
import re
import signal
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import historia_intacta as hi  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_estresse_recrutas as er  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

FIXOS = ["imoen2", "keldorn", "mazzy", "jan"]  # ficam na equipe o tempo todo; ninguem de casal (tirar a Dynaheir leva o Minsc)
NOVATO = "nalia"
QUEM = ["yoshimo", "anomen", "cernd", "valygar"]  # tirados pela janela, saem ANDANDO e aceitam voltar. O Coran fica parado onde esta; o Haer'Dalis, com a gema da missao dele, vai embora de vez
AJUDA = er.AJUDA + r"""
uvModo, uvCertas, uvUltima, uvSaiu = 'vai', {vai = {}, vem = {}}, 0, 0
function uvTem(texto, lista) for _, x in ipairs(lista) do if string.find(texto, x, 1, true) then return true end end return false end
function uvFala()  -- escolhe pela INTENCAO da vez: 'vai' = a resposta que manda embora, 'vem' = a que traz de volta. Sem nenhuma das duas, a seguinte da lista
  local t = Infinity_GetClockTicks()
  if t - uvDito < 700 then return '' end
  uvDito, uvPasso, uvUltima = t, uvPasso + 1, t
  local n, qual = #worldPlayerDialogChoices, nil
  local contra = uvModo == 'vai' and 'vem' or 'vai'
  for i = 1, n do if uvTem(tostring(worldPlayerDialogChoices[i].text), uvCertas[uvModo]) then qual = i end end
  for k = 0, n - 1 do local i = (uvPasso + k) % n + 1 if not qual and not uvTem(tostring(worldPlayerDialogChoices[i].text), uvCertas[contra]) then qual = i end end
  qual = qual or 1
  uvLog('fala ' .. uvModo .. ' ' .. uvPasso .. ' ' .. string.sub((string.gsub(tostring(worldNPCDialogText), '%s+', ' ')), 1, 90) .. (n > 0 and ' => ' .. string.sub(tostring(worldPlayerDialogChoices[qual].text), 1, 70) or ''))
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[qual].marker) else worldScreen:StepDialog() end
  return ''
end
uvEsp = 0
function uvAte(pronto, vezes, nome)  -- true = ainda nao
  if pronto then uvEsp = 0 return false end
  uvEsp = uvEsp + 1
  if uvEsp > vezes then uvLog('desistiu ' .. nome) uvEsp = 0 return false end
  uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 200
  return true
end
function uvQuieto() return not Infinity_IsMenuOnStack('WORLD_DIALOG') and not Infinity_IsMenuOnStack('WORLD_PICKPARTY') and Infinity_GetClockTicks() - uvUltima > 900 end
function uvTira(rosto, nome)  -- na janela, tira ESTA pessoa; quem aperta Pronto e a uvFecha
  if uvAte(Infinity_IsMenuOnStack('WORLD_PICKPARTY'), 60, 'janela ' .. nome) then return end
  if not Infinity_IsMenuOnStack('WORLD_PICKPARTY') then return end
  local vistos = ''
  for i = 0, 6 do
    local foto = string.lower(tostring(worldScreen:GetPickPartyPortrait(i)))
    if string.find(foto, rosto, 1, true) == 1 then
      worldScreen:OnPickPartyPortraitButtonClick(i) worldScreen:RemoveCharacterFromParty() uvLog('tirou ' .. nome) uvSaiu = Infinity_GetClockTicks() return
    end
    vistos = vistos .. ' ' .. foto
  end
  uvLog('sem o rosto de ' .. nome .. ' (' .. rosto .. ') na janela:' .. vistos)  -- calada, a prova seguia com a janela aberta e o mundo parado: 16 voltas "sem conversa" em 24 min (02/01/2027)
end
function uvFecha(nome)  -- o Pronto no mesmo quadro da remocao nao fecha a janela, e com ela aberta o mundo fica parado: ninguem se despede (25/12 22h51, 9 voltas perdidas)
  local aberta = Infinity_IsMenuOnStack('WORLD_PICKPARTY')
  if aberta and uvEsp % 5 == 0 and worldScreen:IsPickPartyDoneButtonClickable() then worldScreen:OnPickPartyDoneButtonClick() uvSaiu = Infinity_GetClockTicks() end
  return uvAte(not aberta, 40, 'fechar ' .. nome)
end
uvMarca, uvPar = 0, nil
function uvParado(nome, traz)  -- o PREPARO nao pode provocar a queda que se procura: so segue quando a fila da pessoa esvaziou duas vezes, a 2a depois de trazida de novo (como a uvPede da prova de recrutas)
  local t = Infinity_GetClockTicks()
  if uvPar and uvLe('UVL' .. nome) >= uvMarca then
    if uvPar.n == 2 then uvPar = nil return false end
    uvPar.n, uvPar.t = 2, 0
  end
  uvPar = uvPar or {n = 1, t = 0, ini = t}
  if t - uvPar.ini > 25000 then uvLog('nao parou ' .. nome) uvPar = nil return false end
  if t - uvPar.t > 2500 then
    uvPar.t, uvMarca = t, uvMarca + 1
    traz() uvA('ActionOverride("' .. nome .. '",SetGlobal("UVL' .. nome .. '","GLOBAL",' .. uvMarca .. '))')
  end
  uvN, uvQ = uvN - 1, t + 200
  return true
end
-- o jogador so clica em quem ve. Quem responde se a pessoa ainda esta no mapa e o motor, no roteiro da area (bloco CLIQUE); pelo nome, o console alcanca ate quem ja saiu, e o jogo cai por culpa da prova (26/12)
function uvClica(nome) if uvPeloNome then uvA('ActionOverride(Player1,PlayerDialogue("' .. nome .. '"))') else uvPoeClique = nome uvA('SetGlobal("UVCLICA' .. nome .. '","GLOBAL",1)') end end
function uvOlha(passo)  -- true = ainda sem resposta do roteiro da area
  if uvPeloNome then return false end
  local x = uvLe('UVCLICA' .. uvPoeClique)
  if uvAte(x > 1, 30, 'olhar ' .. passo) then return true end
  uvLog((x == 2 and 'clicou ' or x == 3 and 'fora do mapa ' or 'sem resposta ') .. passo)
  return false
end
"""
CLIQUE = """IF Global("UVCLICA{q}","GLOBAL",1) InMyArea("{q}") THEN RESPONSE #100 SetGlobal("UVCLICA{q}","GLOBAL",2) ActionOverride(Player1,PlayerDialogue("{q}")) END
IF Global("UVCLICA{q}","GLOBAL",1) !InMyArea("{q}") THEN RESPONSE #100 SetGlobal("UVCLICA{q}","GLOBAL",3) END
"""


def com_clique(copia, roteiro, quem):
    """o roteiro da area com os dois blocos do CLIQUE de cada pessoa na frente; o resto igual byte a byte"""
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        (Path(t) / "uvclique.baf").write_text("".join(CLIQUE.format(q=q) for q in quem))
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{t}/w.log", "--out", t, f"{t}/uvclique.baf"], cwd=copia, capture_output=True, text=True, timeout=120)
        feito = Path(t) / "uvclique.bcs"
        if not feito.exists():
            sys.exit("o bloco do clique nao compilou: " + (s.stdout + s.stderr)[-400:])
        novo = feito.read_bytes()
    a, b = novo.index(b"CR"), novo.rindex(b"SC")
    i = roteiro.index(b"SC") + len(b"SC")
    i += len(re.match(rb"\r?\n", roteiro[i:])[0])
    return roteiro[:i] + novo[a:b] + roteiro[i:]


@contextlib.contextmanager
def roteiro_da_prova(l, copia, area, quem):
    """poe o clique no roteiro da area da COPIA e devolve o arquivo no fim, mesmo com erro"""
    arq = l.over.get(f"{area}.bcs") or copia / "override" / f"{area}.bcs"
    antes = arq.read_bytes() if arq.exists() else None

    def por(dados):
        tmp = arq.with_name(arq.name + ".uv")
        tmp.write_bytes(dados)
        os.replace(tmp, arq)
    from uma_saida import uma_saida
    signal.signal(signal.SIGTERM, uma_saida)
    try:
        por(com_clique(copia, antes or l.ler(area, "bcs"), quem))
        yield
    finally:
        por(antes) if antes is not None else arq.unlink(missing_ok=True)


def pedaco(t):
    """o maior trecho sem marca (<CHARNAME>) nem quebra de linha: e o que a tela mostra igual"""
    return max(re.split(r"<[^>]*>|[\r\n]+", t), key=len).strip()


def rumo(estados, t, nome="", fundo=4):
    """aonde a resposta leva, seguindo a conversa: {"vem"} poe na equipe, {"vai"} manda andar, os dois = ainda se decide adiante"""
    acao = t[3].lower()
    if "joinparty()" in acao or "escapearea" in acao:
        return {"vem" if "joinparty()" in acao else "vai"}
    if not fundo or not 0 <= t[5] < len(estados) or t[4].lower() != nome.lower():
        return set()
    return set().union(*(rumo(estados, x, nome, fundo - 1) for x in estados[t[5]][2]))


def respostas(estados, tlk, nome=""):
    """{"vai": [texto], "vem": [texto]}: vem = a resposta que poe na equipe; vai = a que manda andar ou, se nenhuma manda, a vizinha de uma que poe na equipe"""
    out = {"vai": set(), "vem": set()}
    for _, _, trans in estados:
        rumos = [rumo(estados, t, nome) for t in trans]
        for t, r in zip(trans, rumos):
            if not isinstance(t[0], int) or not 0 <= t[0] < len(tlk) or not (texto := pedaco(tlk[t[0]])):
                continue
            if r == {"vem"}:
                out["vem"].add(texto)
            elif r == {"vai"} or {"vem"} in rumos and {"vai"} not in rumos:
                out["vai"].add(texto)
    return {k: sorted(x) for k, x in out.items()} | {"vai": sorted(out["vai"] - out["vem"])}


def despedidas(l):
    """{nome de roteiro: conversa de quem saiu da equipe}"""
    return {c[0].lower(): c[1].lower() for x in l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:] if len(c := x.split()) > 1}


def sem_tamanho(retrato):
    """a ficha guarda o retrato pequeno (NVALYGAS) e a janela da versao final mostra o medio (NVALYGAM): a ultima letra e so o tamanho (02/01/2027, 16 voltas sem prova)"""
    return re.sub(r"[sml]$", "", retrato.lower())


def fases(area, postos, quem, folgas, rosto, nomes, falas, cliques=1):
    um = lambda q, a: er.E(f'ActionOverride("{q}",{a})')  # noqa: E731
    lua = lambda z: "{" + ",".join(f"[=[{x}]=]" for x in z) + "}"  # noqa: E731
    dentro = lambda q: f"uvDentro('{q}', {lua(nomes[q])})"  # noqa: E731
    todos = [*FIXOS, NOVATO, *quem]
    onde = dict(zip(todos, postos[1:]))
    chama = lambda q: er.E(f'MoveGlobal("{area}","{q}",[{onde[q][0]}.{onde[q][1]}])')  # noqa: E731
    out = [(12000, "uvA('SetGlobal(\"UVP166\",\"GLOBAL\",1)') " + f"uvCertas = {{vai = {lua(falas['vai'])}, vem = {lua(falas['vem'])}}} uvC:MoveToArea('{area}')"),
           (2500, er.E(f"ActionOverride(Player1,JumpToPoint([{postos[0][0]}.{postos[0][1]}]))"))]
    mudo = lambda q: um(q, "SetNumTimesTalkedTo(1)")  # noqa: E731  logo ao chegar: senao abre a conversa de apresentacao (Jan, Mazzy, Yoshimo), que pode manda-lo embora
    for q in todos:
        out += [(100, chama(q)), (100, mudo(q)), (500, mudo(q))]
    out += [(1500, f"if uvAte(uvQuieto(), 100, 'apresentacoes') then return end " + " ".join(mudo(q) for q in todos))] + [(900, um(q, "JoinParty()")) for q in FIXOS]
    out += [(5000, er.E("SaveGame(1)")), (300, "uvLog('chegada')")]
    for q in quem:
        for folga in folgas:
            passo = f"{q} {folga}"
            quieto = lambda x, v=100: f"if uvAte(uvQuieto(), {v}, 'quieto {passo}') then return end " + x  # noqa: E731, B023
            out += [
                (300, quieto(f"uvLog('preparando {passo}') uvModo = 'vai' if {dentro(NOVATO)} then " + um(NOVATO, "LeaveParty()") + " end")),
                (300, f"if uvAte(not {dentro(NOVATO)}, 40, 'dar a vaga {passo}') then return end"),
                (300, f"if not {dentro(q)} and uvParado('{q}', function() {chama(q)} end) then return end"),
                (300, f"if not {dentro(q)} then uvModo = 'vem' " + um(q, "JoinParty()") + " end"),
                (300, f"if uvAte({dentro(q)}, 40, 'entrar {passo}') then return end uvModo = 'vai' " + um(q, f'SetGlobal("KickedOut","LOCALS",{int(not folga)})')),
                (300, f"if uvParado('{NOVATO}', function() {chama(NOVATO)} end) then return end"),
                # a Nalia dispensada ja puxa conversa ao chegar, e o "Sim" dela a poe na equipe: mandar entrar de novo pelo console deixava a janela sem Pronto (01/01/2027, anomen 1500 e cernd 3000)
                (800, f"if uvAte(not Infinity_IsMenuOnStack('WORLD_DIALOG') and Infinity_GetClockTicks() - uvUltima > 900, 100, 'novato {passo}') then return end if not Infinity_IsMenuOnStack('WORLD_PICKPARTY') and not {dentro(NOVATO)} then " + um(NOVATO, "JoinParty()") + " end"),
                (400, f"uvTira('{rosto[q]}', '{q}')"),
                (100, f"if uvFecha('{q}') then return end"),
                (200, f"if uvAte(uvUltima > uvSaiu, 60, 'despedida {passo}') then return end"),
                (folga, f"if uvAte(not Infinity_IsMenuOnStack('WORLD_DIALOG') and Infinity_GetClockTicks() - uvUltima > 300, 60, 'fim da despedida {passo}') then return end uvLog('andando {passo}')"),
                (300, f"uvModo = 'vem' uvLog('foi falar {passo}') uvClica('{q}')"),
                (100, f"if uvOlha('{passo}') then return end"),
                (300, f"if uvEsp % 15 == 14 and uvEsp < {15 * (cliques - 1)} then uvClica('{q}') end if uvAte(Infinity_IsMenuOnStack('WORLD_PICKPARTY') or {dentro(q)}, 90, 'volta {passo}') then return end"),
                (300, f"uvModo = 'vai' if Infinity_IsMenuOnStack('WORLD_PICKPARTY') then uvTira('{rosto[NOVATO]}', '{NOVATO}') end"),
                (2500, f"if uvFecha('{NOVATO}') then return end"),
                (1500, quieto(f"uvLog({dentro(q)} and 'voltou {passo}' or 'nao voltou {passo}')")),
                (300, f"if not {dentro(q)} and uvParado('{q}', function() {chama(q)} end) then return end"),
                (300, f"uvLog('achada {passo}')"),
            ]
        out += [(1500, f"uvModo = 'vai' uvLog('preparando fim de {q}') " + um(q, "LeaveParty()")), (1500, f"if uvAte(not {dentro(q)}, 40, 'dar a vaga {q}') then return end")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(1500, "uvSolta()"), (5000, er.E("SaveGame(1)")), (500, "uvLog('fim')")]


ANDOU = "certo: seguiu para casa sem atender"
SUMIU = "certo: ja tinha saido do mapa, nao da para clicar"


def quem_fala(linha):
    """nome de quem diz a fala do registro, em minusculas; "" = nao deu para ler. Fofoca de dois da equipe no meio da volta nao e a resposta de quem foi chamado (01/01/2027, Jan e Mazzy)"""
    m = re.match(r"fala \w+ \d+ (?:\^0x[0-9a-f]{8})?([^^]*)\^-", linha)
    return m[1].strip(" :").lower() if m else ""


def julgar(linhas, quem, folgas, morreu=False):
    """[(passo, veredito)]; veredito = "certo" | ANDOU | "caiu" | "sem prova: ..."; morreu = o jogo acabou sozinho: a culpa e da ultima volta comecada, a nao ser que ja se preparasse a seguinte (ai as ordens eram da prova)"""
    out, z = [], set(linhas)
    ultima = next((y for y in reversed(linhas) if y.startswith(("foi falar ", "preparando "))), "") if morreu else ""
    for q in quem:
        for folga in folgas:
            x = f"{q} {folga}"
            if ultima == f"foi falar {x}":
                out.append((x, "caiu"))
            elif f"fora do mapa {x}" in z and f"achada {x}" in z:
                out.append((x, SUMIU))
            elif f"voltou {x}" in z:
                i = linhas.index(f"foi falar {x}") if f"foi falar {x}" in z else -1
                falou = i >= 0 and any(y.startswith("fala vem ") for y in linhas[i:linhas.index(f"voltou {x}")])
                out.append((x, "certo" if falou else "sem prova: voltou sem conversa"))
            elif f"nao voltou {x}" in z:
                i, f = (linhas.index(y) if y in z else -1 for y in (f"foi falar {x}", f"achada {x}"))
                volta = linhas[i:f] if 0 <= i < f else []
                if folga and f"desistiu volta {x}" in volta and f"nao parou {q}" not in volta and not any(y.startswith("fala vem ") and quem_fala(y) in (q, "") for y in volta):
                    out.append((x, ANDOU))
                else:
                    out.append((x, "sem prova: " + (next((y for y in linhas if y.startswith("desistiu") and y.endswith(x)), "nao foi alcancado"))))
            else:
                out.append((x, "sem prova: " + ("caiu no preparo, nao no caminho do jogador" if ultima == f"preparando {x}" else "a partida nao chegou aqui")))
    return out


def julgar_todos(destino, quem, folgas):
    """cada pessoa pela partida dela: a queda de uma nao tira a prova da outra"""
    out = []
    for q in quem:
        log = destino / q / "jogo.log"
        out += julgar(er.linhas_de(destino / q) if log.exists() else [], [q], folgas, log.exists() and "(o jogo morreu)" in log.read_text(errors="replace"))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lista = lambda s: s.lower().split(",")  # noqa: E731
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=er.can.BASE)
    a.add_argument("--quem", type=lista, default=QUEM)
    a.add_argument("--folgas", type=lambda s: [int(x) for x in s.split(",")], default=[0, 300, 1500, 3000])
    a.add_argument("--cliques", type=int, default=1)
    a.add_argument("--area", type=str.upper, default="AR0300")
    a.add_argument("--pelo-nome", action="store_true", help="o clique como ate 26/12: pelo console, mesmo em quem ja saiu do mapa (derruba o motor)")
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        l = Leitor(a.copia)
        fichas = {q.nome.lower(): q.arq for q in er.rn.casos(l, er.ap_.Auditoria(a.copia))}
        todos = [*FIXOS, NOVATO, *a.quem]
        if fora := [q for q in todos if q not in fichas or q not in er.ler(a.base)["todos"]]:
            sys.exit(f"nao estao no save de base: {', '.join(fora)}")
        cre, sai = {q: l.ler(fichas[q], "cre") for q in todos}, despedidas(l)
        falas = {"vai": set(), "vem": set()}
        for q in todos:
            for k, x in respostas(hi.dlg(l.ler(sai[q], "dlg")), l.tlk, sai[q]).items():
                falas[k] |= set(x)
        falas = {"vem": sorted(falas["vem"]), "vai": sorted(falas["vai"] - falas["vem"])}
        rosto, nomes = {q: sem_tamanho(res(f[0x34:0x3C])) for q, f in cre.items()}, {q: er.nomes_de(f, l.tlk) for q, f in cre.items()}
        postos = er.lugares(l, a.area.lower(), 1 + len(todos))
        casos = {q: fases(a.area, postos, [q], a.folgas, rosto, nomes, falas, a.cliques) for q in a.quem}
        espera = {q: "log:UVREF.chegada " * 4 + "".join(f"log:UVREF.achada.{q}.{x} " * 4 for x in a.folgas) + p.FIM for q in a.quem}
        with contextlib.nullcontext() if a.pelo_nome else roteiro_da_prova(l, a.copia.resolve(), a.area.lower(), a.quem):
            r = p.rodar(a.copia, a.destino, casos, espera, base=a.base, ganchos=er.GANCHOS, juntos=1, extra=AJUDA + f"uvPeloNome = {str(a.pelo_nome).lower()}\n", prazo=700)
        print(*(f"  {q}: {x}" for q in a.quem for x in r[q] if x.startswith("ERRO")), sep="\n")
    z = julgar_todos(a.destino, a.quem, a.folgas)
    print(*(f"{x}: {v}" for x, v in z), sep="\n")
    caiu, certo = sum(v == "caiu" for _, v in z), sum(v.startswith("certo") for _, v in z)
    print(f"{len(z)} voltas: {certo} certas, {caiu} com queda, {len(z) - certo - caiu} sem prova")
    return 1 if caiu else 0 if certo == len(z) else 2


if __name__ == "__main__":
    sys.exit(main())
