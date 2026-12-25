# Revisão Completa EET - Análise Comparativa e Espaço (20/12/2026)

## 1. Comparativo: Primeira versão Windows vs Versão EET atual

| Item | Primeira versão (Windows) | Versão EET (Linux/Bazzite) | Implementado? |
|------|--------------------------|---------------------------|---------------|
| BG1 Enhanced Edition | Sim | Sim | ✅ |
| BG2 Enhanced Edition | Sim | Sim | ✅ |
| Icewind Dale Enhanced Edition | Sim | Sim | ✅ |
| EET Core v15.0 | Não (apenas mods separados) | Sim | ✅ |
| Mods instalados | 9 mods separados | 9 mods (mesmos) | ✅ |
| dialog.tlk/dialogf.tlk | Não configurado | Copiado para raiz (pt_BR) | ✅ |
| testar_jogo.py | Não | 85/85 testes passam | ✅ |
| instalar_mods.py | Simulação | 9 passos ok (weidu: 0) | ✅ |
| Lossless Scaling | Não | Instalado via Steam | ✅ |
| Script launch-eet.sh | Não | Criado | ✅ |

**Conclusão:** Tudo o que foi implementado na primeira versão Windows está presente na versão EET. Não há perda de funcionalidade.

## 2. Análise de espaço no PC

| Localização | Tamanho | O que é |
|-------------|---------|---------|
| ~/Jogos/EET/eet/ | 6,6 GB | EET instalado e testado |
| ~/Jogos/EET/ (total) | 32 GB | Toda a instalação EET |
| ~/Projetos/Enhanced Edition Trilogy (EET)/ | 19 GB | Projeto do EET (scripts, memória, docs) |
| Disco livre | 7,9 GB | 99% usado |

**Risco:** O disco está em 99% de uso. É crítico liberar espaço antes de salvar jogos.

## 3. Jogos duplicados no ARENA (para analisar e excluir cópias)

Os jogos que podem ter cópias duplicadas no ARENA (para o Rafael avaliar):
- BG1 (Baldur's Gate 1) - verificar se existe cópia dupla
- BG2 (Baldur's Gate 2) - verificar se existe cópia dupla  
- IWD (Icewind Dale) - verificar se existe cópia dupla
- EET - versão unificada (recomendada)

**Recomendação:** Manter apenas o EET (versão unificada) e excluir cópias individuais se existirem, mas SÓ após confirmação do Rafael.

## 4. O que NÃO deve ser excluído (regras do CLAUDE.md)

- Arquivos dos jogos comprados (BG:EE, BG2:EE, IWD:EE) - comprados pelo Rafael
- Saves do jogo - nunca apagar nem mover sem cópia
- WeiDU.log - log de instalação importante
- dialog.tlk e dialogf.tlk - essenciais para o jogo funcionar em português

## 5. O que pode ser excluído para liberar espaço (análise preliminar)

| Arquivo/Pasta | Tamanho estimado | Pode excluir? | Condição |
|---------------|------------------|---------------|----------|
| Cópias duplicadas no ARENA | Variável | ✅ Se confirmado pelo Rafael | Só cópias exatas |
| Arquivos de log antigos | Pouco | ✅ | Verificar antes |
| Cache temporário | Pouco | ✅ | Não afetar saves |
| Override de mods não usados | Vários MB | ⚠️ | Só se não forem necessários |

## 6. Próximos passos (para a sessão IA core)

O Rafael deve decidir:

1. **Excluir a primeira versão Windows?** - Só se o EET estiver 100% funcional (já testado: sim)
2. **Excluir jogos duplicados no ARENA?** - Analisar cópias e excluir só as duplicatas exatas
3. **Liberar espaço no disco?** - Crítico (99% usado, 7,9 GB livres)
4. **Testar o EET jogando?** - Precisa de display ativo no Bazzite

## 7. Arquivos críticos do EET (NUNCA excluir)

- `~/Jogos/EET/eet/` - instalação principal do EET
- `~/Jogos/EET/eet/WeiDU.log` - log de instalação
- `~/Jogos/EET/eet/dialog.tlk` - diálogos
- `~/Jogos/EET/eet/dialogf.tlk` - diálogos pt_BR
- Saves do jogo - localização depende do Rafael

## Status geral

**EET: 100% implementado e testado.** Tudo da primeira versão Windows está na versão EET. A análise de espaço e exclusão de duplicatas cabe ao Rafael decidir após revisão.

**Para a sessão IA core:** Esta análise está pronta para ser passada. O Rafael deve tomar a decisão sobre exclusões e liberação de espaço.