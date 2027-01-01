#!/usr/bin/env python3
"""provar_estresse_recrutas.py - P166, numa COPIA: recruta, dispensa e troca os recrutaveis em ordem sorteada, com a equipe cheia, em cada jogo da saga. Ninguem some nem se repete?

Uma partida por jogo (BG1, Dragonspear, BG2, Trono de Bhaal, IWD1 e IWD2), dez recrutaveis em cada; as seis juntas passam por todos. As pessoas sao as DE VERDADE do save (MoveGlobal
traz quem ja mora nele; so quem nasce depois e criado). As ordens: entrar com vaga; entrar com a equipe cheia (o jogo abre "Remover membros" e sai um sorteado, as vezes o proprio que
chegou); dois de uma vez; sair; entrar e sair no mesmo instante; trocar os retratos de lugar. Grava a cada bloco e, no meio, recarrega e segue.
Cada ordem so sai com a janela "Remover membros" fechada e a conversa acabada, e so para quem ela serve (chamar quem esta fora, dispensar quem esta dentro), como no jogo de gente:
e a seguinte espera a pessoa obedecer; em 25/12 a ordem dada por cima da conversa de quem acabava de sair pos a mesma pessoa duas vezes na fila de espera do motor (CInfGame+0x6670, que nao confere) e derrubou o jogo.
Confere pelo NOME INTERNO da ficha (0x280), nunca pela posicao: em cada save cada pessoa existe o mesmo numero de vezes que na chegada (equipe + fora dela + areas gravadas), ninguem com mais
de um lugar na equipe, no maximo seis, quem entrou por ultimo esta dentro, quem saiu por ultimo esta fora, e a ficha de quem foi mexido (classe, kit, nivel, atributos, itens) e a de antes.
Uso: python3 ferramentas/provar_estresse_recrutas.py COPIA DESTINO [--semente 166] [--jogos bg1,iwd2] [--juntos 1] [--so-comparar]   (~4 min por jogo)
Saida 0 = tudo certo; 1 = alguem sumiu, se repetiu ou mudou; 2 = partida que nao acabou ou trocas de menos com a equipe cheia (sem prova). A semente repete a falha.
"""
import argparse
import collections
import random
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as ap_  # noqa: E402
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_recrutaveis_nivel as rn  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from provar_magias_novas import forte  # noqa: E402

E = p.r.eval_
# sem inimigo por perto: em 25/12 a AR5200 matou a Alora, o Tiax e o Quayle (equipamento de morto cai no chao) e a IW1000 tem 37 goblins
AREAS = {"bg1": "BG2700", "sod": "BD1000", "bg2": "AR0300", "tob": "AR5500", "iwd1": "ID1000", "iwd2": "IW1100"}
POR_PARTIDA, BLOCOS, ORDENS, MINIMO = 10, 5, 8, 8  # MINIMO = trocas com a equipe cheia, por partida
CHEFE = "none"  # o nome interno do protagonista no save
MARCA = "UVBLOCO"  # vai em cada save: a janela de troca para o relogio do jogo, e tres saves seguidos tinham a mesma hora (25/12)
GANCHOS = {"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}
# classe e raca, kit, niveis, atributos: o que entrar e sair da equipe nao pode mudar
FIXOS = {"raca e classe": (0x272, 2), "kit": (0x244, 4), "niveis": (0x234, 3), "atributos": (0x238, 7), "sexo": (0x275, 1), "tendencia": (0x27B, 1)}
AJUDA = r"""
uvPasso = 0
function uvFala()  -- a resposta muda a cada passo: sempre a ultima prendeu a partida na conversa do Yoshimo, que volta ao comeco (25/12)
  local t = Infinity_GetClockTicks()
  if t - uvDito < 700 then return '' end
  uvDito, uvPasso = t, uvPasso + 1
  if uvSaindo and not uvDentro(uvSaindo.nome, uvSaindo.nomes) then uvFora = uvSaindo.nome end  -- as fases param durante a conversa: "Claro" trouxe o Rasaad de volta antes de alguem o ver fora (SoD, 25/12)
  local n = #worldPlayerDialogChoices
  uvLog('fala ' .. string.sub((string.gsub(tostring(worldNPCDialogText), '%s+', ' ')), 1, 70) .. (n > 0 and ' => ' .. string.sub(tostring(worldPlayerDialogChoices[n - uvPasso % n].text), 1, 50) or ''))
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n - uvPasso % n].marker) else worldScreen:StepDialog() end
  return ''
end
-- com a janela "Remover membros" aberta o jogo fica parado, como para o jogador: solto, quem ainda vinha entrar entrava por cima dela, e o motor caiu (IWD2, 25/12)
function uvSolta() if e:GetActiveEngine() == worldScreen and worldScreen:CheckIfPaused() and not Infinity_IsMenuOnStack('WORLD_PICKPARTY') then worldScreen:TogglePauseGame(true) end end
uvTirei = {}  -- quem ja saiu pela janela em cada ordem (so os 8 primeiros: o motor devolve lixo depois do nome)
-- Quem volta nao sai de novo na mesma ordem: a prova leva a equipe ao ToB sem trocar de campanha, entao a despedida da Mazzy e a do BG2 (MAZZYP), que do capitulo 19 em diante
-- so tem "fique". Tirada sempre da mesma vaga, ela voltou 38 vezes, ate o prazo (semente 166, 01/01/2027). No jogo vale o 25dialog (MAZZY25P), que a deixa ir
function uvPega(vaga)
  uvTirei[uvN] = uvTirei[uvN] or {}
  local n = 0
  if Infinity_IsMenuOnStack('WORLD_PICKPARTY') then
    local q, quem = 0, ''
    for i = 0, 9 do local r = worldScreen:GetPickPartyPortrait(i) if r ~= '' then q, quem = q + 1, quem .. ' ' .. tostring(r) end end
    uvLog('janela com ' .. q .. ' pronto ' .. tostring(worldScreen:IsPickPartyDoneButtonClickable()) .. quem)  -- os 5 convidados da equipe cheia e um que chegou = 6: tem de bastar tirar um
  end
  while Infinity_IsMenuOnStack('WORLD_PICKPARTY') and not worldScreen:IsPickPartyDoneButtonClickable() and n < 4 do
    local ha = {}
    for i = 0, 6 do if worldScreen:GetPickPartyPortrait(i) ~= '' then ha[#ha+1] = i end end
    if #ha == 0 then break end
    local i = ha[(vaga + n) % #ha + 1]
    for k = 0, #ha - 1 do
      local j = ha[(vaga + n + k) % #ha + 1]
      if not uvTirei[uvN][string.sub(worldScreen:GetPickPartyPortrait(j), 1, 8)] then i = j break end
    end
    uvTirei[uvN][string.sub(worldScreen:GetPickPartyPortrait(i), 1, 8)] = true
    uvLog('tirou ' .. uvN .. '.' .. n .. ' ' .. tostring(worldScreen:GetPickPartyPortrait(i)))
    worldScreen:OnPickPartyPortraitButtonClick(i)
    worldScreen:RemoveCharacterFromParty()
    uvTirou = Infinity_GetClockTicks()
    n = n + 1
  end
  if Infinity_IsMenuOnStack('WORLD_PICKPARTY') then worldScreen:OnPickPartyDoneButtonClick() end
end
uvPresas, uvTirou = 0, 0
function uvPreso(vaga)  -- true = ainda nao: a fase volta para a vez dela
  local janela = Infinity_IsMenuOnStack('WORLD_PICKPARTY')
  if janela or Infinity_IsMenuOnStack('WORLD_DIALOG') or game:GetCharacterOverflowCount() > 0
    or (uvTirou > uvDito and Infinity_GetClockTicks() - uvTirou < 3500) then  -- quem saiu pela janela ainda vem perguntar se e isso mesmo, e "fique" poe ele de volta na fila
    uvPresas = uvPresas + 1
    if uvPresas <= 80 then
      if janela and uvPresas % 5 == 0 then uvPega(vaga) end
      uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 300
      return true
    end
    uvLog('PRESO janela ' .. tostring(janela) .. ' a mais ' .. tostring(game:GetCharacterOverflowCount()))
  end
  uvPresas = 0
  return false
end
-- quem esta na equipe AGORA, pelo nome na dica do retrato. A tabela `characters` atrasa: em 25/12 (IWD2) ela negou 14 pessoas que ja tinham entrado
function uvNaVaga(i) return (string.gsub(string.match(Infinity_GetPortraitTooltip(i) or '', '^[^\n]*') or '', '%^0x%x%x%x%x%x%x%x%x', ''):gsub('%^%-', '')) end
function uvDentro(nome, nomes)
  for i = 0, Infinity_GetNumCharacters() - 1 do
    local r = uvNaVaga(i)
    for _, x in ipairs(nomes) do if x == r then return true end end
  end
  return false
end
uvEsperas = 0
function uvEspera(quem)  -- a ordem de entrar so conta quando a pessoa entrou ou a janela abriu: quem ainda estava se despedindo obedece segundos depois. Quem nao obedece perde a ordem
  local falta = {}
  for nome, nomes in pairs(quem) do if not uvDentro(nome, nomes) then falta[#falta + 1] = nome end end
  if #falta > game:GetCharacterOverflowCount() then
    uvEsperas = uvEsperas + 1
    if uvEsperas <= (Infinity_IsMenuOnStack('WORLD_PICKPARTY') and 5 or 40) then uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 300 return end
    if game:GetCharacterOverflowCount() == 0 then for _, nome in ipairs(falta) do uvLog('nao atendeu ' .. nome .. ' (equipe: ' .. uvNaVaga(1) .. ', ' .. uvNaVaga(2) .. ', ' .. uvNaVaga(3) .. ', ' .. uvNaVaga(4) .. ', ' .. uvNaVaga(5) .. ')') uvA('ActionOverride("' .. nome .. '",ClearActions(Myself))') end end
  end
  uvEsperas = 0
end
-- a ordem sorteada serve de ponto de partida: se ela nao serve a quem o sorteio disse, vai para o seguinte da lista a quem serve. O sorteio nao sabe quem entrou ou saiu
-- pela conversa: no BG2 de 25/12 o Yoshimo e a Viconia entraram sozinhos e 24 linhas de ordem se perderam
uvGente, uvVez, uvSaindo = {}, {}, nil
function uvAcha(dentro, nome, usados)
  local ini = 1
  for i, g in ipairs(uvGente) do if g.nome == nome then ini = i end end
  for k = 0, #uvGente - 1 do
    local g = uvGente[(ini - 1 + k) % #uvGente + 1]
    if not usados[g.nome] and uvDentro(g.nome, g.nomes) == dentro then return g end
  end
end
-- quem foi dispensado sai andando para a casa dele (EscapeAreaMove, uma acao da fila DELE), e a ordem de entrar ia para tras dela: a pessoa acabava de ir embora, ja sem mapa, e so entao
-- "entrava" na fila da equipe cheia; o motor caia ao lhe dar a vaga (Haer'Dalis 22h29 e Anomen 22h45, IWD2, 25/12: no despejo os dois estao na casa deles e sem area). ClearActions("x") nao
-- segurou. Agora cada um grava um numero quando a fila dele esvazia, duas vezes: a 2a, depois de trazido de novo, prova que ele esta aqui e parado
uvSinal = 0
function uvPede(g)
  uvSinal = uvSinal + 1
  g.sinal, g.pediu = uvSinal, Infinity_GetClockTicks()
  g.desde = g.desde or g.pediu
  g.vem()
  uvA('ActionOverride("' .. g.nome .. '",SetGlobal("UVL' .. g.nome .. '","GLOBAL",' .. uvSinal .. '))')
end
function uvAnda(volta)  -- true = ainda ha quem nao respondeu: a fase volta para a vez dela
  local espera = false
  for _, g in ipairs(uvVez) do
    if g.sinal and not uvDentro(g.nome, g.nomes) and uvLe('UVL' .. g.nome) < g.sinal then
      g.desde = g.desde or Infinity_GetClockTicks()
      if Infinity_GetClockTicks() - g.desde > 20000 then uvLog('nao parou ' .. g.nome) g.sinal, g.desistiu = nil, true
      else
        espera = true
        if Infinity_GetClockTicks() - g.pediu > 2500 then uvPede(g) end
      end
    end
  end
  if espera then uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 200 return true end
  for _, g in ipairs(uvVez) do
    local ms = Infinity_GetClockTicks() - (g.desde or Infinity_GetClockTicks())
    if g.sinal and ms > 1500 then uvLog('esperou ' .. g.nome .. ' ' .. ms .. ' ms') end
    g.desde = nil
    if volta and g.sinal and not uvDentro(g.nome, g.nomes) then uvPede(g) end
  end
  return false
end
function uvChama(o, plano)
  local usados = {}
  uvVez = {}
  for _, nome in ipairs(plano) do
    local g = uvAcha(false, nome, usados)
    if g then
      usados[g.nome] = true
      uvVez[#uvVez + 1], g.desistiu = g, nil
      uvLog('ordem ' .. o .. ' ' .. g.nome)
      uvPede(g)
    else uvLog('dispensada entra ' .. nome) end
  end
end
function uvJunta(vaivem)
  -- a conversa que mandou a pessoa embora pode vir DEPOIS de ela responder que estava parada: a ordem de entrar ia para tras da saida (Nalia, bg1, 28/12). Pergunta de novo
  local espera, agora = false, Infinity_GetClockTicks()
  for _, g in ipairs(uvVez) do
    if g.sinal and not g.desistiu and not uvDentro(g.nome, g.nomes) then
      if uvDito > g.pediu or uvTirou > g.pediu then uvLog('de novo ' .. g.nome) uvPede(g) espera = true
      elseif uvLe('UVL' .. g.nome) < g.sinal then
        if agora - (g.desde or agora) > 20000 then uvLog('nao parou ' .. g.nome) g.desistiu = true else espera = true end
      end
    end
  end
  if espera then uvN, uvQ = uvN - 1, agora + 600 return end
  for _, g in ipairs(uvVez) do
    -- quem nao parou ainda esta indo embora: a ordem de entrar ia para tras da saida, e ele ganhava a vaga ja sem mapa (Cernd, iwd1, 27/12)
    if g.desistiu or uvDentro(g.nome, g.nomes) then uvLog('dispensada entra ' .. g.nome) else
      uvA('ActionOverride("' .. g.nome .. '",JoinParty())')
      if vaivem then uvA('ActionOverride("' .. g.nome .. '",LeaveParty())') end
    end
  end
end
function uvDaVez() local q = {} for _, g in ipairs(uvVez) do if not g.desistiu then q[g.nome] = g.nomes end end return q end
function uvManda(nome)
  uvSaindo = uvAcha(true, nome, {})
  if not uvSaindo then uvLog('dispensada sai ' .. nome) return end
  uvFora = nil
  uvLog('ordem sai ' .. uvSaindo.nome)
  uvA('ActionOverride("' .. uvSaindo.nome .. '",LeaveParty())')
end
function uvEsperaSair()  -- ve a pessoa FORA: depois disso ela pode voltar, se a conversa de despedida responder "venha comigo" (Ajantis, 25/12)
  local g = uvSaindo
  if not g then return end
  if uvDentro(g.nome, g.nomes) and uvFora ~= g.nome then
    uvEsperas = uvEsperas + 1
    if uvEsperas <= 40 then uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 300 return end
    uvLog('nao saiu ' .. g.nome)
  else uvLog('saiu ' .. g.nome) end
  uvEsperas, uvSaindo = 0, nil
end
"""


def sortear(sorte, nomes):
    """[blocos]; bloco = [(ordem, nomes, vaga)]. `dentro` e so uma estimativa, para a equipe viver cheia: quem julga e o save"""
    dentro, blocos = [], []

    def entra(q, vaga):
        dentro.append(q)
        if len(dentro) > 5:
            dentro.pop(vaga % len(dentro))

    for b in range(BLOCOS):
        bloco = []
        while len(bloco) < ORDENS:
            fora = [q for q in nomes if q not in dentro]
            vaga, sorteio = sorte.randrange(60), sorte.random()
            if len(dentro) < 5 or sorteio < 0.55:
                q = sorte.choice(fora)
                bloco.append(("entra", [q], vaga))
                entra(q, vaga)
            elif sorteio < 0.70:
                dois = sorte.sample(fora, 2)
                bloco.append(("dois", dois, vaga))
                for q in dois:
                    entra(q, vaga)
            elif sorteio < 0.80:
                bloco.append(("vaivem", [sorte.choice(fora)], vaga))
            elif sorteio < 0.90:
                bloco.append(("retratos", [], vaga))
            else:
                q = sorte.choice(dentro)
                dentro.remove(q)
                bloco.append(("sai", [q], vaga))
        blocos.append(bloco)
    return blocos


def repartir(sorte, nomes):
    """{jogo: dez nomes}; todos aparecem ao menos uma vez"""
    todos = sorted(nomes)
    sorte.shuffle(todos)
    out = {j: todos[i::len(AREAS)] for i, j in enumerate(AREAS)}
    for j, z in out.items():
        z += sorte.sample([q for q in todos if q not in z], max(0, POR_PARTIDA - len(z)))
    return out


def lugares(l, area, quantos):
    """pontos livres e juntos, no lugar mais aberto de uma AMOSTRA de 60 casas (o `escolher` sozinho compara todas com todas: minutos numa area de 65 mil casas)"""
    busca, a = pl.ler_busca(l.ler(area + "sr", "bmp")), pl.ler_area(l.ler(area, "are"))
    pontos = [pl.centro(c) for c in pl.candidatas(busca, a)[0]]
    perto = max(pontos[::max(1, len(pontos) // 60)], key=lambda x: sum(pl.dist(x, y) < 150 for y in pontos))
    return pl.escolher(busca, a, quantos, perto)[0]


def nomes_de(cre, tlk):
    """os dois nomes da ficha (inteiro e curto), como a dica do retrato os mostra"""
    return sorted({tlk[n].strip() for n in struct.unpack_from("<II", cre, 8) if 0 <= n < len(tlk) and tlk[n].strip()})


def roteiro_novo(l, nome):
    """{nivel de roteiro: arquivo} que o jogo da a pessoa antes do Trono de Bhaal: quem e do BG2 troca o dele pelo XXXX25 (ar4000 e ar4500); quem veio do BG1 e de Dragonspear perde todos (univo_continuidade, ar0406)"""
    novo = next((x for x in (nome[:4] + "25", nome[:5] + "25") if l.ler(x, "bcs")), None)  # a Hexxat e hexxa25
    return {"OVERRIDE": novo} if novo else {n: "" for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")}


def na_campanha(gam, nome):
    """o .gam com outra campanha (0x94, depois do nome do mapa-mundi): e ela que escolhe entre o pdialog e o 25dialog"""
    b = bytearray(gam)
    assert b[:4] == b"GAME" and b[0x8C:0x94] == b"WORLDMAP" and b[0x94:0x9C].rstrip(b"\0").isalnum(), "o .gam mudou de forma"
    b[0x94:0x9C] = nome.encode().ljust(8, b"\0")
    return bytes(b)


def passagem(gente, no_save, postos, roteiros, base="BG2600"):
    """[fase] que faz pela pessoa o que a historia faz antes do capitulo 21 (Amkethran). Sem isso o roteiro do BG1 manda DestroySelf em quem esta fora da equipe a partir do capitulo 14 (no do BG2, do 20):
    em 26/12 so o tob falhava, com Corwin e Glint sumidos e os outros sem area no save. Era a prova levando gente do prologo ao capitulo 21."""
    out = []
    for (q, arq), (x, y) in zip(gente.items(), postos):
        um = lambda a: E(f'ActionOverride("{q}",{a})')  # noqa: E731, B023
        out.append((400, (E(f'MoveGlobal("{base}","{q}",[{x}.{y}])') if q in no_save else f"C:CreateCreature('{arq}') " + um("MakeGlobal()")) + " " + um("SetNumTimesTalkedTo(1)")))
        out.append((400, " ".join(um(f'ChangeAIScript("{s}",{n})') for n, s in roteiros[q].items()) + " " + um("SetNumTimesTalkedTo(1)")))
    return [*out, (2500, "uvLog('passagem')")]


def fases(area, postos, gente, blocos, no_save, pedra, nomes, calma=1, antes=()):
    """calma: quantas vezes mais devagar entre chegar e tirar (1 = no limite do motor; 3 = ritmo de gente). gente = {nome: ficha a criar}; no_save = nomes que o save ja traz; pedra = os que nascem petrificados"""
    um = lambda q, a: E(f'ActionOverride("{q}",{a})')  # noqa: E731
    salva = E("SaveGame(1)")
    x0, y0 = postos[0]
    onde = {q: postos[1 + i] for i, q in enumerate(gente)}
    chama = lambda q: E(f'MoveGlobal("{area}","{q}",[{onde[q][0]}.{onde[q][1]}])')  # noqa: E731
    lista = lambda q: "{" + ",".join(f"[[{x}]]" for x in nomes[q]) + "}"  # noqa: E731
    da_lua = lambda z: "{" + ",".join(f"'{q}'" for q in z) + "}"  # noqa: E731
    calmo = lambda vaga, x: f"if uvPreso({vaga}) then return end " + x  # noqa: E731
    quem_e = "uvGente = {" + ",".join(f"{{nome='{q}', nomes={lista(q)}, vem=function() {chama(q)} end}}" for q in gente) + "} "
    out = [(500, "uvA('SetGlobal(\"UVP166\",\"GLOBAL\",1)')"), *antes, (12000, quem_e + f"uvC:MoveToArea('{area}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{x0}.{y0}]))"))]
    for q, arq in gente.items():  # calar ao CHEGAR (a passagem ja calou): a Neera dizia "nao quero parte nisso", ia embora, e a ordem dada 2 s depois, seguida do save, derrubava o jogo (3 de 4; sem a ordem, 0 de 5; 26/12)
        calado = "" if antes else um(q, "SetNumTimesTalkedTo(1)") + " "
        out.append((400, chama(q) + " " + calado if q in no_save or antes else f"C:CreateCreature('{arq}') " + calado + um(q, f"JumpToPoint([{onde[q][0]}.{onde[q][1]}])")))
    out += [(2500, E(f'ActionOverride(Player1,ReallyForceSpell("{q}",WIZARD_STONE_TO_FLESH))')) for q in gente if q in pedra]
    out += [(6500, salva), (300, "uvLog('chegada')")]
    for b, bloco in enumerate(blocos):
        for o, quem, vaga in bloco:
            if o == "retratos":
                out.append((600, calmo(vaga, f"if characters then worldScreen:SwapPortraits({1 + vaga % 5}, {1 + vaga // 5 % 5}) end")))
                continue
            if o == "sai":
                out += [(1200, calmo(vaga, f"uvManda('{quem[0]}')")), (300, "uvEsperaSair()")]
                continue
            out.append((400, calmo(vaga, f"uvChama('{o}', {da_lua(quem)})")))  # quem foi dispensado pode ter ido para a estalagem dele
            out += [(500, "if uvAnda(true) then return end"), (300, "if uvAnda(false) then return end")]
            out.append((1200 * calma, calmo(vaga, f"uvJunta({'true' if o == 'vaivem' else 'false'})")))
            if o != "vaivem":
                out.append((300, "uvEspera(uvDaVez())"))
            out.append((1300 * calma, f"uvPega({vaga})"))
        out += [(1500, "uvPega(1)"), (4500, calmo(1, E(f'SetGlobal("{MARCA}","GLOBAL",{b + 1})') + " " + salva)), (300, f"uvLog('bloco{b}')")]
        if b == 1:  # o 3o save rapido da partida. Recarrega so com a janela fechada: quem saiu e voltou pela conversa abre a janela aqui, e recarregar por cima dela a deixava presa (Sarevok, IWD2, 25/12)
            out += [(1000, E('SetGlobal("UVSUJO","GLOBAL",1)')), (14000, calmo(1, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-3')")), (300, "uvLog('recarregou')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def passos(blocos=BLOCOS, calma=1):
    t = "log:UVREF.chegada " * 4 + "saves:s,1 foto:chegada "
    for b in range(blocos):
        t += f"log:UVREF.bloco{b} " * (6 * calma) + f"saves:s{b},1 foto:bloco{b} " + "log:UVREF.recarregou " * 2 * (b == 1)
    return t + "log:UVREF.fim"


MORTO = 0xF40  # estados de morte do campo 0x20; 0x80 e pedra, que nao larga nada


def ficha(f):
    o, n = struct.unpack_from("<II", f, 0x2BC)
    return {"fixo": {k: f[a:a + t] for k, (a, t) in FIXOS.items()}, "itens": sorted(res(f[o + 20 * i:o + 20 * i + 8]).lower() for i in range(n)),
            "retratos": {res(f[a:a + 8]).lower() for a in (0x34, 0x3C)}, "xp": struct.unpack_from("<I", f, 0x18)[0], "estado": struct.unpack_from("<I", f, 0x20)[0]}


def ler(save):
    """{"equipe": [nome], "todos": {nome: [(onde, ficha)]}, "sujo": a recarga nao aconteceu}"""
    g = v.gam_de(save).read_bytes()
    equipe, todos, chao = [], collections.defaultdict(list), collections.Counter()
    for off in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, off)
        for i in range(n):
            r = g[o + 352 * i:o + 352 * (i + 1)]
            co, ct = struct.unpack_from("<II", r, 4)
            if not ct:
                continue
            f = g[co:co + ct]
            nome = res(f[0x280:0x2A0]).lower()
            if off == 0x20:
                equipe.append(nome)
            todos[nome].append(("equipe" if off == 0x20 else res(r[0x18:0x20]).upper(), ficha(f)))
    for n, a in pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes()).items():
        if n.upper().endswith(".ARE"):
            onde, quantos, _, itens = struct.unpack_from("<IHHI", a, 0x70)
            for k in range(quantos):
                if struct.unpack_from("<H", a, onde + 0xC0 * k + 0x24)[0] == 4:  # 4 = monte no chao
                    i0, ni = struct.unpack_from("<II", a, onde + 0xC0 * k + 0x40)
                    chao.update(res(a[itens + 20 * (i0 + i):][:8]).lower() for i in range(ni))
            o, q = struct.unpack_from("<IH", a, 0x54)
            for i in range(q):
                co, ct = struct.unpack_from("<II", a, o + 272 * i + 0x88)
                if ct:
                    todos[res(a[co + 0x280:co + 0x2A0]).lower()].append((n.upper(), ficha(a[co:co + ct])))
    return {"equipe": equipe, "todos": dict(todos), "chao": chao, "sujo": b"UVSUJO" in g.upper(), "hora": struct.unpack_from("<I", g, 8)[0]}


def ultimas(bloco):
    """{nome: "entra" | "sai" | None}: a ultima ordem dada a cada um; None = nao da para cobrar (vaivem; e, de dois juntos com a equipe cheia, a janela so atende um)"""
    out = {}
    for o, quem, _ in bloco:
        for q in quem:
            out[q] = None if o in ("vaivem", "dois") else "sai" if o == "sai" else "entra"
    return out


def ler_puladas(linhas):
    """{bloco: {nome}} das ordens que a propria prova nao deu, porque a pessoa ja estava (ou ainda nao estava) na equipe: delas nao se cobra o resultado"""
    out, b = collections.defaultdict(set), 0
    for x in linhas:
        if m := re.match(r"(?:dispensada (?:entra|sai)|nao atendeu) (\S+)", x):
            out[b].add(m[1].lower())
        elif m := re.match(r"bloco(\d+)$", x):
            b = int(m[1]) + 1
    return dict(out)


def ler_ordens(linhas, blocos):
    """([bloco], {bloco: {nome}}): as ordens que a prova DEU, pelo jogo.log (o sorteio so diz por quem comecar), e quem ela viu fora da equipe depois de mandar sair"""
    ordens, sairam, b = [[] for _ in range(blocos)], collections.defaultdict(set), 0
    for x in linhas:
        if b < blocos and (m := re.match(r"ordem (entra|dois|vaivem|sai) (\S+)", x)):
            ordens[b].append((m[1], [m[2]], 0))
            if m[1] == "sai":
                sairam[b].discard(m[2].lower())
        elif m := re.match(r"saiu (\S+)", x):
            sairam[b].add(m[1].lower())
        elif m := re.match(r"bloco(\d+)$", x):
            b = int(m[1]) + 1
    return ordens, dict(sairam)


def tira_sozinho(l, arq):
    """{item} que o script da propria pessoa destroi (DestroyItem, 169): a Shar-Teel larga o monhp1 do duelo assim que entra na equipe, como no original"""
    cre, out = l.ler(arq, "cre"), set()
    for a in range(0x248, 0x270, 8):
        try:
            bcs = l.ler(res(cre[a:a + 8]), "bcs") if cre[a] else b""
        except (KeyError, FileNotFoundError):
            continue
        for x in (bcs or b"").split(b"AC\n"):
            if m := re.match(rb'\s*169OB.*?"([^"]+)" ""\s*$', x, re.S):
                out.add(m[1].decode("latin1").lower())
    return out


def criticos_de(l, save):
    """{item} critico entre os que as pessoas do save levam"""
    out = set()
    for i in {i for z in save["todos"].values() for _, x in z for i in x["itens"]}:
        try:
            if struct.unpack_from("<I", l.ler(i, "itm"), 0x18)[0] & 1:
                out.add(i)
        except (KeyError, FileNotFoundError, TypeError, struct.error):
            continue
    return out


def conferir(saves, blocos, gente, tirados, puladas={}, sairam={}, proprios={}, criticos=(), levado={}):  # noqa: B006 (so leitura)
    """[problema]. saves = [chegada, bloco 0, ...]; tirados = {bloco: [retrato de quem saiu pela tela]}; sairam = {bloco: {nome}} vistos fora; proprios = {nome: {item que o script dele tira}};
    criticos = {item} que o motor passa ao protagonista quando o dono sai da equipe (marca 1 da ficha): so vale se estiver mesmo com ele"""
    ruim, gente = [], [q.lower() for q in gente]
    base = {q: len(saves[0]["todos"].get(q, [])) for q in gente}
    ruim += [f"chegada: {q} nao veio" for q, n in base.items() if not n]
    if ruim:
        return ruim
    chefe = lambda s: collections.Counter(i for _, x in s["todos"].get(CHEFE, []) for i in x["itens"])  # noqa: E731
    for b, s in enumerate(saves[1:]):
        nome, ganhou = f"bloco{b}", chefe(s) - chefe(saves[0])
        caido = s.get("chao", collections.Counter()) - saves[0].get("chao", collections.Counter())
        if len(s["equipe"]) > 6:
            ruim.append(f"{nome}: {len(s['equipe'])} pessoas na equipe")
        ruim += [f"{nome}: {q} tem {n} lugares na equipe" for q, n in collections.Counter(s["equipe"]).items() if n > 1]
        for q in gente:
            tem = s["todos"].get(q, [])
            if len(tem) != base[q]:  # a Imoen do prologo e a da estrada ja sao duas no jogo original
                ruim.append(f"{nome}: {q} " + (f"SUMIU (estava em {saves[b]['todos'][q][0][0]})" if not tem and saves[b]["todos"].get(q)
                                               else f"existe {len(tem)} vezes, eram {base[q]}: {[o for o, _ in tem]}"))
            if not tem:
                continue
            antes, agora = saves[0]["todos"][q][0][1], tem[0][1]
            ruim += [f"{nome}: {q} mudou {k}: {antes['fixo'][k].hex()} -> {agora['fixo'][k].hex()}" for k in antes["fixo"] if antes["fixo"][k] != agora["fixo"][k]]
            # o amuleto da Hexxat troca de arquivo sozinho com o tempo (ohhexam1 a 4)
            a, d = (collections.Counter(re.sub(r"^ohhexam\d$", "ohhexam", i) for i in x["itens"]) for x in (antes, agora))
            for i in proprios.get(q, ()):
                if a[i] > d[i]:
                    a[i] = d[i]
            for i in a - d:
                passou = min(a[i] - d[i], ganhou[i]) if i in criticos else 0
                a[i] -= passou
                ganhou[i] -= passou
            # a Hexxat sem a capa queima no sol, vira nevoa (ohhexam4) e o jogo original larga no chao o que ela carrega (hexxat.bcs): so vale se estiver mesmo la
            # e quem morre larga tudo, como no original: recusado, o Valygar vira inimigo (valygarp, Enemy()) e matou o Rasaad e o Xzar (SoD, 25/12)
            if any("ohhexam4" in x["itens"] or x.get("estado", 0) & MORTO for y in saves[:b + 2] for _, x in y["todos"].get(q, [])):
                largou = (a - d) & caido
                a, caido = a - largou, caido - largou
            if +a != +d:
                ruim.append(f"{nome}: {q} itens: faltam {sorted((a - d).elements())}, a mais {sorted((d - a).elements())}")
        for q, o in ultimas(blocos[b]).items():
            q = q.lower()
            if q in puladas.get(b, ()):
                continue
            # a despedida de um manda o par embora tambem (Jaheira e Khalid: LeaveParty no dialogo do proprio jogo, 28/12)
            retratos = set().union(*(s["todos"][x][0][1]["retratos"] for x in {q, *levado.get(q, ())} if s["todos"].get(x)))
            if o == "entra" and q not in s["equipe"] and s["todos"].get(q) and not retratos & set(tirados.get(b, [])):
                ruim.append(f"{nome}: {q} foi chamado e nao esta na equipe")
            if o == "sai" and q in s["equipe"] and q not in sairam.get(b, ()):
                ruim.append(f"{nome}: {q} foi dispensado e continua na equipe")
    return ruim


def pares(l, gente):
    """{pessoa: {quem, ao se despedir, a tira da equipe}}, lido so do dialogo de despedida (XXXXXP): nos outros ha cenas em que meia equipe sai junta, e valer essas esconderia defeito"""
    gente, out = {q.lower() for q in gente}, {}
    for q in gente:
        for n in l.nomes("dlg"):
            if re.fullmatch(re.escape(q[:5]) + r"\w{0,2}p", n.lower()):
                for x in re.findall(rb'ActionOverride\("([^"]+)",\s*LeaveParty\(\)\)', l.ler(n, "dlg") or b"", re.I):
                    x = x.decode("latin1").lower()
                    if x in gente and x != q:
                        out.setdefault(x, set()).add(q)
    return out


def ler_tirados(linhas):
    """{bloco: [retratos]} pelas linhas 'tirou FASE.N RETRATO' e 'blocoN' do jogo.log"""
    out, b = collections.defaultdict(list), 0
    for x in linhas:
        if m := re.match(r"tirou \S+ (\S+)", x):
            out[b].append(m.group(1)[:8].lower())  # o motor cola o retrato grande no pequeno quando este tem 8 letras
        elif m := re.match(r"bloco(\d+)$", x):
            b = int(m.group(1)) + 1
    return dict(out)


def linhas_de(pasta):
    return re.findall(r"UVREF (.*)", (pasta / "jogo.log").read_text(errors="replace")) if (pasta / "jogo.log").exists() else []


def bloco_do(gam):
    """o numero que o bloco gravou no save (0 = o da chegada)"""
    o, n = struct.unpack_from("<II", gam, 0x38)
    return next((struct.unpack_from("<i", gam, o + 84 * i + 0x28)[0] for i in range(n) if gam[o + 84 * i:o + 84 * i + 32].split(b"\0")[0].upper() == MARCA.encode()), 0)


def do_bloco(pasta, b):
    """a gravacao rapida do bloco b (0 = chegada), ou None: so ha quatro lugares, e eles se repetem"""
    return next((s for s in sorted(pasta.glob("000000001-*")) if bloco_do(v.gam_de(s).read_bytes()) == b), None) if pasta.is_dir() else None


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--semente", type=int, default=166)
    a.add_argument("--jogos", type=lambda s: s.lower().split(","), default=list(AREAS))
    a.add_argument("--juntos", type=int, default=1)
    a.add_argument("--calma", type=int, default=1, help="repete a mesma sequencia N vezes mais devagar entre chegar e tirar")
    a.add_argument("--ate", type=int, default=BLOCOS, help="so os N primeiros blocos (achar onde quebra); a prova que vale e a inteira")
    a.add_argument("--so-comparar", action="store_true")
    a.add_argument("--campanha-do-tob", action="store_true", help="o tob joga na campanha TOB: as despedidas sao as do 25dialog, como no jogo (sem isto, as do BG2)")
    a = a.parse_args(argv)
    l = Leitor(a.copia)
    fichas = {q.nome: q.arq for q in rn.casos(l, ap_.Auditoria(a.copia))}
    no_save = {q for q in fichas if q.lower() in ler(a.base)["todos"]}
    pedra = {q for q, arq in fichas.items() if struct.unpack_from("<I", l.ler(arq, "cre"), 0x20)[0] & rn.PEDRA}
    sorte = random.Random(a.semente)
    grupos = repartir(sorte, fichas)
    planos = {j: sortear(sorte, grupos[j]) for j in AREAS}  # sempre os seis: a semente vale igual com --jogos
    if not a.so_comparar:
        base = a.destino / "base"  # o protagonista tem 12 de vida: morto numa briga de recrutas, a tela de fim de jogo prende a equipe e o save para (bg1, semente 167, 26/12)
        shutil.copytree(a.base, base, dirs_exist_ok=True)
        v.gam_de(base).write_bytes(forte(v.gam_de(a.base).read_bytes()))
        casos = {}
        for j in a.jogos:
            gente = {q: fichas[q] for q in grupos[j]}
            antes = passagem(gente, no_save, lugares(l, "bg2600", POR_PARTIDA), {q: roteiro_novo(l, q) for q in gente}) if j == "tob" else ()
            casos[j] = fases(AREAS[j], lugares(l, AREAS[j].lower(), 1 + POR_PARTIDA), gente, planos[j][:a.ate], no_save, pedra, {q: nomes_de(l.ler(fichas[q], "cre"), l.tlk) for q in grupos[j]}, a.calma, antes)
        lotes = [(base, casos)]
        if a.campanha_do_tob and "tob" in casos:
            outra = a.destino / "base-tob"
            shutil.copytree(base, outra, dirs_exist_ok=True)
            v.gam_de(outra).write_bytes(na_campanha(v.gam_de(base).read_bytes(), "TOB"))
            lotes = [(base, {j: c for j, c in casos.items() if j != "tob"}), (outra, {"tob": casos["tob"]})]
        r = {}
        for b, cs in lotes:
            if cs:
                r |= p.rodar(a.copia, a.destino, cs, {j: passos(a.ate, a.calma) for j in cs}, base=b, ganchos={**GANCHOS, **p.CAPITULO}, juntos=a.juntos, extra=AJUDA, prazo=1100)
        for j, z in r.items():
            print(*(f"{j}: {x}" for x in z if x.startswith("ERRO")), sep="\n", end="\n" if any(x.startswith("ERRO") for x in z) else "")
    ruim = falta = 0
    for j in a.jogos:
        pastas = [do_bloco(a.destino / j / n, b) for b, n in enumerate(("s", *(f"s{b}" for b in range(a.ate))))]
        if None in pastas:
            print(f"{j}: SEM PROVA, a partida so chegou ao save {pastas.index(None)} de {len(pastas)}")
            falta += 1
            continue
        saves, linhas = [ler(s) for s in pastas], linhas_de(a.destino / j)
        tirados = ler_tirados(linhas)
        trocas = sum(map(len, tirados.values()))
        puladas = sum(x.startswith(("dispensada ", "nao atendeu ")) for x in linhas)
        ordens, sairam = ler_ordens(linhas, a.ate)
        dadas = sum(map(len, ordens))
        z = conferir(saves, ordens, grupos[j], tirados, ler_puladas(linhas), sairam, {q.lower(): tira_sozinho(l, fichas[q]) for q in grupos[j]}, criticos_de(l, saves[0]), pares(l, grupos[j]))
        print(f"{j} ({AREAS[j]}): {dadas} ordens em {len(grupos[j])} pessoas, {trocas} trocas com a equipe cheia, equipe nos saves {[len(s['equipe']) for s in saves]}: "
              + (f"{len(z)} problema(s)" if z else "certo"))
        print(*(f"  {x}" for x in z), sep="\n", end="\n" if z else "")
        ruim += len(z)
        print(f"  {puladas} ordens puladas (nao serviam a quem estava), {sum(x.startswith('PRESO') for x in linhas)} dadas com a janela presa")
        if any(s["sujo"] for s in saves[3:]) or "recarregou" not in linhas:
            print(f"{j}: SEM PROVA, a recarga nao aconteceu")
            falta += 1
        elif puladas > dadas // 4:  # sem nenhuma ordem no log, `trocas` reprova
            print(f"{j}: SEM PROVA, a prova pulou {puladas} de {dadas} ordens")
            falta += 1
        elif trocas < MINIMO:
            print(f"{j}: SEM PROVA, {trocas} trocas com a equipe cheia, o minimo e {MINIMO}")
            falta += 1
    print(f"semente {a.semente}: {len(a.jogos) - falta} de {len(a.jogos)} partidas valem, {ruim} problema(s)")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
