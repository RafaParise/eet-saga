# Toda ação de personagem e o movimento dela (P352)

Gerado por `ferramentas/acoes_e_movimentos.py documento`. A lista de ações sai do executável: são as funções que o motor chama para executar uma ação.

| O que a pessoa faz | Movimento | No motor |
|---|---|---|
| golpear e atirar | motor: um golpe por tipo de arma, e o arremesso de tres jeitos (P347) | `Attack`, `AttackReevaluate`, `GroupAttack`, `OneSwing`, `ProtectObject`, `ProtectPoint`, `Berserk` |
| andar, seguir, fugir e sair do lugar | motor: andar | `MoveToObject`, `MoveToPoint`, `MoveToOffset`, `Follow`, `FollowObjectFormation`, `Formation`, `Leader`, `RandomWalk`, `RandomWalkContinuous`, `RunAwayFrom`, `EscapeArea`, `LeaveArea`, `LeaveAreaName`, `LeaveAreaLUA`, `LeaveAreaLUAEntry`, `SetTargetFly`, `RandomFly`, `Panic` |
| lancar magia ou poder | gesto: por familia e escola (P348 a P350); sopro: oficio sopro (P353) | `Spell`, `SpellPoint`, `ForceSpell`, `ForceSpellPoint`, `ApplySpell` |
| usar pocao, varinha, pergaminho ou item | uso: o objeto na mao (P185, P186, P357) | `UseItem`, `UseItemPoint` |
| furtar | oficio furta; de bicho, oficio furta animal (P355) | `PickPockets` |
| desarmar armadilha | oficio desarma (P354) | `RemoveTraps` |
| abrir fechadura com gazua | oficio abre fechadura (P354) | `PickLock` |
| procurar armadilha e achar ilusao | oficio procura armadilha; oficio acha ilusao (P354) | `FindTraps` |
| cantar, expulsar mortos-vivos e dancar | oficio canta; oficio expulsa mortos-vivos; oficio danca | `SetModalState` |
| esconder-se | oficio esconde-se | `Hide` |
| abrir e fechar porta | oficio abre porta | `UseDoor` |
| arrombar | oficio arromba | `BashDoor` |
| abrir bau e apanhar do chao | oficio mexe no bau | `UseContainer` |
| apanhar um item, por roteiro | oficio mexe no bau | `PickUpItem` |
| entregar um item a outro, por roteiro | oficio entrega | `GiveItem` |
| levar um golpe | motor: dano | `Recoil` |
| cair e fingir-se de morto | motor: queda | `PlayDead` |
| movimento pedido pelo roteiro | motor: o do roteiro | `StaticSequence` |
| conversar e comprar | nenhum: o relogio do jogo para enquanto a conversa ou a loja esta aberta, e o corpo com ele | `Dialogue`, `PlayerDialog`, `StartDialog`, `Interact`, `StartStore` |
| descansar | nenhum: a tela da lugar ao filme do descanso | `Rest` |
| trocar de arma | motor: a arma nova sai do corpo para a mao assim que ha luta (P125) | `EquipItem`, `EquipRanged`, `EquipMostDamagingMelee`, `SelectWeaponAbility`, `FillSlot`, `XEquipItem` |
| largar tudo ao morrer | motor: queda | `DropInventory` |
| largar um item | nenhum: larga-se com o inventario aberto, que cobre a area; por roteiro, quem larga some ou morre em seguida | `DropItem` |

Fora da tabela, por não serem do corpo de ninguém (conta, tela, roteiro e estado): 117 funções, listadas no programa.
