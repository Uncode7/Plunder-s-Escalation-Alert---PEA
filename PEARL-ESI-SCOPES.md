# PEARL - ESI Scopes utilizados

Arquivo informativo separado do aplicativo.

**Base verificada:** PEARL 0.8.9  
**Última revisão:** 2026-08-10  
**Total de scopes autenticados atualmente:** 10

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

Esses recursos podem fazer requisições HTTP, mas não adicionam permissões à conta do personagem.

## Histórico de scopes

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
