# PEARL - ESI Scopes utilizados

Arquivo informativo separado do aplicativo.

**Base verificada:** PEARL 1.1.10  
**Última revisão:** 2026-08-26  
**Total de scopes autenticados atualmente:** 14

> Regra de manutenção: sempre que um scope ESI for adicionado, removido ou alterado no PEARL, este arquivo deve ser atualizado e a mudança deve ser informada explicitamente antes da release.

## Scopes autenticados atuais

| Grupo | Scope ESI | Uso no PEARL |
|---|---|---|
| Localização | `esi-location.read_location.v1` | Ler a localização atual dos personagens conectados e atualizar mapa/rotas. |
| Waypoints | `esi-ui.write_waypoint.v1` | Enviar destinos e waypoints para o cliente do EVE. |
| EVE Mail | `esi-mail.read_mail.v1` | Ler EVE Mails usados pelo sistema de sincronização. |
| EVE Mail | `esi-mail.send_mail.v1` | Enviar EVE Mails usados pelo sistema de sincronização. |
| Contatos | `esi-characters.read_contacts.v1` | Ler contatos/standings pessoais do personagem. |
| Contatos | `esi-corporations.read_contacts.v1` | Ler contatos/standings da corporação quando disponíveis ao personagem. |
| Contatos | `esi-alliances.read_contacts.v1` | Ler contatos/standings da aliança quando disponíveis ao personagem. |
| Fleet | `esi-fleets.read_fleet.v1` | Importar a fleet atual para funções como Teamwork FC. |
| Inventário | `esi-assets.read_assets.v1` | Ler os ativos pessoais do personagem de fabricação para comparar estoque e faltas no Industrial Works. |
| Skills | `esi-skills.read_skills.v1` | Ler Industry, Advanced Industry, Reactions e demais skills industriais do personagem selecionado para calcular tempos e preparar os cálculos de reprocessamento. |
| Blueprints | `esi-characters.read_blueprints.v1` | Ler BPOs/BPCs pessoais para usar ME/TE reais e runs disponíveis no planejamento industrial. |
| Industry Jobs | `esi-industry.read_character_jobs.v1` | Ler jobs pessoais ativos/concluíveis para considerar produção já em andamento e seus locais de saída. |
| Estruturas | `esi-search.search_structures.v1` | Pesquisar estruturas acessíveis, incluindo estruturas usadas em rotas e Pharolux/Ansiblex. |
| Estruturas | `esi-universe.read_structures.v1` | Ler informações de estruturas acessíveis encontradas pelo PEARL. |

## Lista pronta para copiar no cadastro ESI

```text
esi-location.read_location.v1
esi-ui.write_waypoint.v1
esi-mail.read_mail.v1
esi-mail.send_mail.v1
esi-characters.read_contacts.v1
esi-corporations.read_contacts.v1
esi-alliances.read_contacts.v1
esi-fleets.read_fleet.v1
esi-assets.read_assets.v1
esi-skills.read_skills.v1
esi-characters.read_blueprints.v1
esi-industry.read_character_jobs.v1
esi-search.search_structures.v1
esi-universe.read_structures.v1
```

## Recursos que NÃO exigem scope OAuth

As funções abaixo usam endpoints públicos e não exigem adicionar permissões ao login ESI:

- NPC kills / ratting por sistema;
- ship kills por sistema;
- pod kills por sistema;
- jumps / indicador de tráfego por sistema;
- soberania pública;
- ADM / Activity Defense Multiplier e índices Military/Industrial/Strategic via endpoint público de soberania (`/sovereignty/systems/`);
- dados públicos de Skyhooks usados pela camada do mapa;
- nomes/IDs públicos do universo;
- dados públicos de personagem e corporação usados para descobrir `corporation_id` / `alliance_id`;
- resolução pública de nomes de alianças usada pela política de acesso dos Pharolux;
- resolução pública de nomes de personagens, corporações e alianças usada para montar os destinatários dos recibos Teamwork;
- conexões Thera e Turnur obtidas pela API pública do EVE-Scout.
- Incursions ativas via endpoint público `/incursions/`;
- centros de Metaliminal Storms via tracker público do EVE-Scout Rescue (não é ESI e não usa OAuth);
- preços ajustados públicos usados no EIV industrial (`/markets/prices/`);
- índices públicos de custo industrial por sistema usados na estimativa de job (`/industry/systems/`);

Esses recursos podem fazer requisições HTTP, mas não adicionam permissões à conta do personagem.

## Histórico de scopes

### PEARL 1.1.8

Seleção de armazéns por categoria na aba Mineração e estabilização do Preview. **Nenhum scope foi adicionado, removido ou alterado.** A leitura de quantidades/localizações reutiliza `esi-assets.read_assets.v1`.
Scopes autenticados nesta revisão: **14**.


### PEARL 1.1.7

Correção P0 de segurança de input no Preview/foreground do Windows. **Nenhum scope foi adicionado, removido ou alterado.**
Scopes autenticados nesta revisão: **14**. `app/esi_settings.py` permanece byte a byte idêntico à PEARL 1.1.5 / PEARL-TESTE 1.1.4 / base estável 1.1.0.

### PEARL 1.1.5

Promoção da refatoração concluída para o runtime normal do PEARL. **Nenhum scope foi adicionado, removido ou alterado.**
Scopes autenticados nesta revisão: **14**, com `app/esi_settings.py` byte a byte idêntico à PEARL-TESTE 1.1.4 e à base estável 1.1.0.

### PEARL-TESTE 1.1.3

Parser/clipboard de Locations e correções visuais locais. **Nenhum scope foi adicionado, removido ou alterado.**
Scopes autenticados nesta revisão: **14**, byte a byte idênticos à PEARL 1.1.0.

### PEARL 1.1.0

Nenhum scope autenticado foi adicionado, removido ou alterado. A correção desta release é local ao mapa/Preview: largura do seletor regional e troca imediata de foreground via WM_HOTKEY no Windows.

Scopes autenticados nesta revisão: **14**, idênticos à PEARL 1.0.12.

### PEARL 1.0.12

Nenhum scope autenticado foi adicionado, removido ou alterado. Os ajustes desta rodada afetam apenas mapa, renderização tática e troca/foco de janelas do Preview.

Scopes autenticados nesta revisão: **14**, idênticos à PEARL 1.0.11.

### PEARL 1.0.11

Nenhum scope autenticado foi adicionado, removido ou alterado. Os novos emblemas do mapa reutilizam os mesmos dados públicos de Incursions, Metaliminal Storms e wormholes de Thera/Turnur.

Scopes autenticados nesta revisão: **14**, idênticos à PEARL 1.0.10.

### PEARL 1.0.9

Nenhum scope autenticado foi adicionado, removido ou alterado. A ampliação do parser de Locations e a identidade de duplicatas são alterações locais de parsing/configuração.

Scopes autenticados nesta revisão: **14**, idênticos à PEARL 1.0.8.

### PEARL 1.0.8

Nenhum scope autenticado foi adicionado, removido ou alterado. O importador de Locations e os novos controles da Teamwork operam somente sobre dados locais já disponíveis no aplicativo.

Scopes autenticados nesta revisão: **14**, idênticos à PEARL 1.0.7.

### PEARL 1.0.7

Nenhum scope autenticado foi adicionado, removido ou alterado. A persistência de Intel/Danger e o layout inicial do mapa são alterações locais de configuração/UI e mantêm os mesmos 14 scopes da 1.0.6.

Scopes autenticados nesta revisão: **14**.

### PEARL 1.0.6
Nenhum scope autenticado foi adicionado, removido ou alterado. A correção de hotkeys/hotswap troca apenas o mecanismo local de teclado/foreground no Windows e reutiliza exatamente os mesmos endpoints ESI da 1.0.5.

Scopes autenticados nesta revisão: **14**.

### PEARL 1.0.5
Nenhum scope autenticado foi adicionado, removido ou alterado. A correção restaura hotkeys dentro do cliente EVE usando o HWND raiz gerenciado como critério principal de contexto, mantendo os mesmos 14 scopes da 1.0.4.


### PEARL 1.0.4
Nenhum scope autenticado foi adicionado, removido ou alterado. As correções de congelamento do Preview, isolamento do hook de teclado, refresh incremental de localização e redução de pressão da thread de UI são locais ao cliente Windows e reutilizam os mesmos endpoints existentes.

Scopes autenticados nesta revisão: **14**.

### PEARL 1.0.3
Nenhum scope autenticado foi adicionado, removido ou alterado. A correção de estoque do Industrial Works apenas separa quantidade real disponível da parcela consumida pelo plano e torna explícito o cache do endpoint de assets.

Scopes autenticados nesta revisão: **14**.

### PEARL 1.0.1
Nenhum scope autenticado foi adicionado, removido ou alterado. A auditoria do código confirmou os mesmos **14 scopes** da 1.0.0.

### PEARL 1.0.0
Adicionados `esi-characters.read_blueprints.v1` e `esi-industry.read_character_jobs.v1` para o Industrial Works usar ME/TE e runs dos blueprints reais do personagem e considerar jobs pessoais já em andamento nos respectivos locais de saída. Personagens conectados antes da 1.0.0 precisam reconectar o ESI uma vez para conceder esses dois scopes.

Scopes autenticados nesta revisão: **14**.

### PEARL 0.9.8
Nenhum scope autenticado foi adicionado, removido ou alterado. A Mineração reutiliza `esi-skills.read_skills.v1` para skills de reprocessamento e Gas Decompression Efficiency, e `esi-assets.read_assets.v1` para descontar estoque de minério/gelo/gás.

Scopes autenticados nesta revisão: **12**.

### PEARL 0.9.6
Nenhum scope autenticado foi adicionado, removido ou alterado. A nova área de Mineração reutiliza `esi-skills.read_skills.v1` e `esi-assets.read_assets.v1` já introduzidos nas versões anteriores.

Scopes autenticados nesta revisão: **12**.

### PEARL 0.9.5
Adicionado `esi-skills.read_skills.v1` para o Industrial Works carregar automaticamente as skills industriais do personagem selecionado. O cálculo usa Industry, Advanced Industry e Reactions e a mesma permissão passa a alimentar as skills de reprocessamento/minério na Mineração. Usuários que conectaram personagens antes da 0.9.5 precisam reconectar o ESI uma vez.

Scopes autenticados nesta revisão: **12**.

### PEARL 0.9.4
Adicionado `esi-assets.read_assets.v1` para o Industrial Works consultar os ativos pessoais do personagem de fabricação selecionado e mostrar estoque/falta por local. Usuários que quiserem usar essa comparação precisam reconectar o personagem ESI uma vez para conceder o novo scope.

Scopes autenticados nesta revisão: **11**.

### PEARL 0.8.9
Nenhum scope autenticado foi adicionado, removido ou alterado. As mudanças de rota, combustível de Jump Freighter, Teamwork, Intel e janela de atualização reutilizam os mesmos endpoints e permissões já existentes.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.6
Nenhum scope autenticado foi adicionado, removido ou alterado. As correções de recibo Teamwork reutilizam `esi-mail.send_mail.v1` já existente, e o novo fluxo guiado de monitoramento de mercado é totalmente local. A resolução de destinatários extras continua usando o endpoint público `/universe/ids/`.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.5
Nenhum scope autenticado foi adicionado, removido ou alterado. O novo recibo automático da Teamwork reutiliza `esi-mail.send_mail.v1`, que já fazia parte dos 10 scopes do PEARL. A resolução dos nomes extras de destinatários (personagem/corporação/aliança) usa o endpoint público `/universe/ids/` e não amplia o OAuth. As demais mudanças de histórico, Preview e mapa são locais.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.4
Nenhum scope autenticado foi adicionado, removido ou alterado. A correção de alcance de Pharolux/Black Ops e a exibição de distâncias com maior precisão são mudanças locais do planejador e não ampliam o OAuth nem os endpoints autenticados do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.3
Nenhum scope autenticado foi adicionado, removido ou alterado. As mudanças de hotkeys compartilhadas, visibilidade de perfis offline e reutilização de crops/layouts do Preview são locais e não ampliam o OAuth nem os endpoints autenticados do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.2
Nenhum scope autenticado foi adicionado, removido ou alterado. A auditoria de traduções, o acabamento dos textos e a limpeza conservadora de caminhos/funções locais não alteram o OAuth, os endpoints autenticados nem a sessão ESI do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.1
Nenhum scope autenticado foi adicionado, removido ou alterado. O agrupamento de créditos/loot da Teamwork entre múltiplas runs e os novos desempates do planejador (gates em igualdade de passos e Pharolux apenas com economia real de etapas) são mudanças locais de contabilidade e planejamento. Não ampliam o OAuth do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.8.0
Nenhum scope autenticado foi adicionado, removido ou alterado. A integração Teamwork ↔ Escalations, as ações rápidas de rota, a entrega automática sequencial, os refinamentos visuais do mapa/Pathfinder e a leitura de ADM usam os scopes já existentes ou endpoints públicos. Os dados de ADM (Activity Defense Multiplier, Military, Industrial e Strategic) são obtidos pelo endpoint público de soberania e não ampliam o OAuth do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.9
Nenhum scope autenticado foi adicionado, removido ou alterado. As correções de integridade do planejador alinharam painel, animação e waypoints usando os dados já autorizados e não ampliaram o OAuth do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.8
Nenhum scope autenticado foi adicionado, removido ou alterado. O novo filtro de propriedade dos Pharolux usa endpoints públicos para identificar a corporação proprietária, a aliança dessa corporação, a aliança do personagem e alianças explicitamente permitidas. A correção do gate de build WebView2 e as mudanças de Teamwork também não alteram o OAuth do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.7
Nenhum scope autenticado foi adicionado, removido ou alterado. As correções do empacotamento WebView2/Pathfinder e do retorno do mapa destacado são mudanças locais de interface/runtime e não ampliam o OAuth do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.6
Nenhum scope autenticado foi adicionado, removido ou alterado. A correção do ciclo de vida do WebView2/Pathfinder altera somente a forma como a página hospedada é renderizada e detectada dentro do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.5
Nenhum scope autenticado foi adicionado, removido ou alterado.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.4
Nenhum scope autenticado foi adicionado, removido ou alterado.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.3
Nenhum scope autenticado foi adicionado, removido ou alterado. O login ESI do Pathfinder continua separado do login ESI do PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.2
Nenhum scope autenticado foi adicionado, removido ou alterado.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.1
Nenhum scope autenticado foi adicionado, removido ou alterado.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.7.0
Nenhum scope autenticado foi adicionado, removido ou alterado. A integração com Pathfinder usa a sessão do próprio Pathfinder e não amplia as permissões ESI solicitadas pelo PEARL.

Scopes autenticados nesta revisão: **10**.

### PEARL 0.6.7
Nenhum scope autenticado foi adicionado, removido ou alterado.

Scopes autenticados nesta revisão: **10**.

---

Este arquivo é apenas documentação. Ele não participa do funcionamento do PEARL e não precisa ser incluído dentro do executável.


## Alterações na 0.9.7

Nenhum scope ESI autenticado foi adicionado, removido ou alterado. O Industrial Works continua reutilizando `esi-assets.read_assets.v1`, `esi-skills.read_skills.v1`, `esi-search.search_structures.v1` e `esi-universe.read_structures.v1`.


## Alterações na 0.9.9

Nenhum scope ESI autenticado foi adicionado, removido ou alterado. Os ajustes da Industrial Works são locais de interface/estado e continuam reutilizando os scopes de assets e skills já presentes.



## Revisão PEARL 1.1.10

Nenhum scope autenticado foi adicionado, removido ou alterado. A correção visual do Preview usa apenas Win32/DWM local, e a refatoração de Intel/chatlog usa os mesmos arquivos de chat locais e integrações já existentes. O total permanece em **14 scopes autenticados**.

## Revisão PEARL 1.1.9

Nenhum scope autenticado foi adicionado, removido ou alterado. A atualização do Preview reutiliza apenas integração Win32/DWM local e mantém os mesmos 14 scopes.
