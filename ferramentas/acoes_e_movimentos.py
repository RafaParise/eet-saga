#!/usr/bin/env python3
"""acoes_e_movimentos.py - P352 da EET: toda acao que o motor manda um personagem fazer, e o movimento que o corpo mostra.

A lista nao e de memoria: sai do proprio executavel (as funcoes que CGameSprite::ExecuteAction e CGameAIBase::ExecuteAction chamam). Cada uma tem de estar em ACOES; uma nova reprova.
Uso: python3 ferramentas/acoes_e_movimentos.py conferir JOGO     saida 0 = toda acao do executavel esta classificada, e todo movimento citado existe na gestos.c ou no motor
     python3 ferramentas/acoes_e_movimentos.py documento         o texto de docs/ACOES-E-MOVIMENTOS.md
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
C = Path(__file__).resolve().parent / "gestos" / "gestos.c"
EXECUTAM = ("CGameSprite::ExecuteAction()", "CGameAIBase::ExecuteAction()")
# funcao do motor -> (o que a pessoa faz, movimento). "oficio X" e a tabela OFICIO; "motor" = o corpo ja se mexia; "gesto" = GESTO, por escola e familia; "uso" = usadas.py
ACOES = {
    **dict.fromkeys(("Attack", "AttackReevaluate", "GroupAttack", "OneSwing", "ProtectObject", "ProtectPoint", "Berserk"), ("golpear e atirar", "motor: um golpe por tipo de arma, e o arremesso de tres jeitos (P347)")),
    **dict.fromkeys(("MoveToObject", "MoveToPoint", "MoveToOffset", "Follow", "FollowObjectFormation", "Formation", "Leader", "RandomWalk", "RandomWalkContinuous", "RunAwayFrom", "EscapeArea", "LeaveArea", "LeaveAreaName", "LeaveAreaLUA", "LeaveAreaLUAEntry", "SetTargetFly", "RandomFly", "Panic"), ("andar, seguir, fugir e sair do lugar", "motor: andar")),
    **dict.fromkeys(("Spell", "SpellPoint", "ForceSpell", "ForceSpellPoint", "ApplySpell"), ("lancar magia ou poder", "gesto: por familia e escola (P348 a P350); sopro: oficio sopro (P353)")),
    **dict.fromkeys(("UseItem", "UseItemPoint"), ("usar pocao, varinha, pergaminho ou item", "uso: o objeto na mao (P185, P186, P357)")),
    "PickPockets": ("furtar", "oficio furta; de bicho, oficio furta animal (P355)"),
    "RemoveTraps": ("desarmar armadilha", "oficio desarma (P354)"),
    "PickLock": ("abrir fechadura com gazua", "oficio abre fechadura (P354)"),
    "FindTraps": ("procurar armadilha e achar ilusao", "oficio procura armadilha; oficio acha ilusao (P354)"),
    "SetModalState": ("cantar, expulsar mortos-vivos e dancar", "oficio canta; oficio expulsa mortos-vivos; oficio danca"),
    "Hide": ("esconder-se", "oficio esconde-se"),
    "UseDoor": ("abrir e fechar porta", "oficio abre porta"),
    "BashDoor": ("arrombar", "oficio arromba"),
    "UseContainer": ("abrir bau e apanhar do chao", "oficio mexe no bau"),
    "PickUpItem": ("apanhar um item, por roteiro", "oficio mexe no bau"),
    "GiveItem": ("entregar um item a outro, por roteiro", "oficio entrega"),
    "Recoil": ("levar um golpe", "motor: dano"),
    "PlayDead": ("cair e fingir-se de morto", "motor: queda"),
    "StaticSequence": ("movimento pedido pelo roteiro", "motor: o do roteiro"),
    **dict.fromkeys(("Dialogue", "PlayerDialog", "StartDialog", "Interact", "StartStore"), ("conversar e comprar", "nenhum: o relogio do jogo para enquanto a conversa ou a loja esta aberta, e o corpo com ele")),
    "Rest": ("descansar", "nenhum: a tela da lugar ao filme do descanso"),
    **dict.fromkeys(("EquipItem", "EquipRanged", "EquipMostDamagingMelee", "SelectWeaponAbility", "FillSlot", "XEquipItem"), ("trocar de arma", "motor: a arma nova sai do corpo para a mao assim que ha luta (P125)")),
    "DropInventory": ("largar tudo ao morrer", "motor: queda"),
    "DropItem": ("largar um item", "nenhum: larga-se com o inventario aberto, que cobre a area; por roteiro, quem larga some ou morre em seguida"),
}
# o que essas duas funcoes tambem chamam e nao e o corpo de ninguem: contas, tela, roteiro e estado
NAO_E_DO_CORPO = """AddExperiencePartyGlobal AddGlobals AddNewSpecialAbilities AddSpecialAbility AddStoreItem AddXP2DA Ally AttachTransitionToDoor ChangeAIScript ChangeAnimation ChangeTileState CheckQuickLists
ClearActions ClearAllActions ClickLButtonObject ClickLButtonPoint ClickRButtonObject ClickRButtonPoint CloseDoor ContainerEnable CreateCreature CreateCreatureObject CreateItem CreateVisualEffect
CreateVisualEffectObject DeathMatchPosition DestroyItem DetectSecretDoor DisplayString DisplayStringPoint DisplayStringWait DisplayTextRef DoubleClickLButtonObject DoubleClickLButtonPoint
DoubleClickRButtonObject DoubleClickRButtonPoint Enemy ExecuteAction ExportParty FadeFromColor FadeToColor FeedBack FindItemBags FindItemPersonal GetDirection GetGlobalVariable GetName GetNextAction
GetTargetShare GetTargetShareType GetVariableReference GiveItemCreate GiveObjectGoldGlobal GiveOrder GivePartyAllEquipment GivePartyGold GivePartyGoldGlobal Help IncrementChapter IncrementGlobal JoinParty
JumpToArea JumpToPoint LeaveAreaLuaPanic LeaveAreaLuaPanicEntry LeaveParty Lock MakeGlobal MoveContainerContents MoveCursorPoint MoveGlobal MoveGlobalObject MoveViewObject MoveViewPoint MultiPlayerSynch
OpenDoor PartyHasItem PlaySound RemoveFromArea RemoveNewSpecialAbilities RemoveSpell RemoveStoreItem RemoveTrapsNonSprite ResetAIScript ResolveTargetPoint RevealAreaOnMap SaveLocation SaveObjectLocation
SendTrigger SetAtOffset SetDialog SetDirection SetGabber SetGlobal SetGlobalTimer SetItemFlags SetupWish Shout SmallWait SpawnPtActivate SpawnPtDeactivate SpawnPtSpawn StartCutScene StartMovie
StartTextScreen StartTimer StaticPalette StaticStart TakeObjectGoldGlobal TakePartyGold TakePartyItem TakePartyItemList TransformItem TriggerActivation Unlock UpdateToolbar Wait""".split()
FORA_DAS_DUAS = {"UseContainer"}  # o jogador a chama pelo clique, e o motor a poe noutra tabela


def do_executavel(exe):
    """as funcoes de personagem que as duas chamam"""
    nomes = subprocess.run(["nm", "-C", "--numeric-sort", str(exe)], capture_output=True, text=True, check=True).stdout.splitlines()
    out = set()
    for f in EXECUTAM:
        i = next(i for i, l in enumerate(nomes) if l.endswith(" " + f))
        a, b = (int(nomes[k].split()[0], 16) for k in (i, i + 1))
        t = subprocess.run(["objdump", "-dC", "--no-show-raw-insn", f"--start-address={a}", f"--stop-address={b}", str(exe)], capture_output=True, text=True, check=True).stdout
        out |= set(re.findall(r"(?:call|jmp) +[0-9a-f]+ <CGame(?:Sprite|AIBase)::(\w+)\(", t))
    return out


def conferir(jogo):
    c = C.read_text(encoding="utf-8")
    oficios = set(re.findall(r'(?m)^    \[\w+\] = \{"([^"]+)"', c))
    exe = do_executavel(Path(jogo) / "BaldursGateII")
    ruim = [f"{f}: acao do motor sem classe" for f in sorted(exe - set(ACOES) - set(NAO_E_DO_CORPO))]
    ruim += [f"{f}: na lista, e o motor nao a chama" for f in sorted((set(ACOES) | set(NAO_E_DO_CORPO)) - exe - FORA_DAS_DUAS)]
    citados = {m for _, mov in ACOES.values() for m in re.findall(r"oficio ([\w -]+?)(?= \(|[;,:]|$)", mov)}
    ruim += [f"oficio {o}: citado, e nao esta na gestos.c" for o in sorted(citados - oficios)] + [f"oficio {o}: na gestos.c, e nenhuma acao o cita" for o in sorted(oficios - citados)]
    return ruim


def documento():
    linhas = {}
    for f, x in ACOES.items():
        linhas.setdefault(x, []).append(f)
    t = ["# Toda ação de personagem e o movimento dela (P352)", "", "Gerado por `ferramentas/acoes_e_movimentos.py documento`. A lista de ações sai do executável: são as funções que o motor chama para executar uma ação.",
         "", "| O que a pessoa faz | Movimento | No motor |", "|---|---|---|"]
    t += [f"| {x[0]} | {x[1]} | {', '.join(f'`{f}`' for f in fs)} |" for x, fs in linhas.items()]
    return "\n".join(t + ["", f"Fora da tabela, por não serem do corpo de ninguém (conta, tela, roteiro e estado): {len(NAO_E_DO_CORPO)} funções, listadas no programa.", ""])


def main(a):
    if a[:1] == ["documento"]:
        print(documento(), end="")
        return 0
    if len(a) == 2 and a[0] == "conferir":
        r = conferir(a[1])
        print("\n".join(r[:20]))
        print(f"{len(r)} falta(s) em {len(ACOES)} acoes")
        return 1 if r else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
