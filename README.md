# PEA-Plunder's Escalation Alert v0.5.0

Aplicativo para Windows que acompanha os chatlogs do EVE Online e toca um alerta quando uma nova mensagem contém um sistema monitorado e as palavras exigidas pela regra.

Exemplo reconhecido:

```text
selling guristas 10-10 JQP 150m
```

## Novidades da versão 0.5.0

- Corrige o consumo da Black Ops para 700 isótopos por LY antes do JFC: uma Panther com JFC IV usa 420 unidades/LY.
- Mantém o conduit em 1.000 isótopos fixos por ativação, independentemente da distância e da quantidade de passageiros.
- Registra o combustível realmente gasto ao detectar saltos da Black Ops pela rota planejada e inclui seu custo no investimento e no lucro.
- Atualiza localizações ESI em segundo plano sem bloquear os cálculos de rota.
- Move os personagens ESI para um painel superior retrátil e mostra o estado conectado/desconectado de cada conta.
- Congela o tempo restante quando uma escalation é concluída.
- Amplia a janela e os cabeçalhos do Histórico para manter textos e ações visíveis.
- Remove MOTD e WTB dos filtros de alerta, mantém o início silencioso e adiciona exemplos multilinha aos sistemas extras.
- Revisa e completa os textos em português, inglês, espanhol, francês, alemão, italiano, russo e chinês.

## Novidades da versão 0.4.5

- Recupera o primeiro sistema quando a quebra removida produz textos como `eachWB-AYY`.
- Aceita tempos individuais escritos como `19h`, `19hr` ou `19hrs`.
- Novo filtro de personagens compradores: respostas feitas pelos seus alts enviam somente os sistemas citados para Em progresso.
- Nome do vendedor seguido apenas de `x` continua selecionando todas as escalations da oferta.
- Quando o mesmo vendedor anuncia novamente no canal, os botões das ofertas ativas anteriores passam para Desatualizado.

## Novidades da versão 0.4.4

- Ofertas em vários parágrafos preservam corretamente separadores `<br>`, `<br/>`, codificados em HTML ou quebras reais.
- Textos colados como `22hrwb-ayy` são separados antes da identificação dos sistemas.
- Cada tempo individual também é associado corretamente quando o sistema foi escrito de forma abreviada.

## Novidades da versão 0.4.3

- Cálculo corrigido: o conduit custa 1.000 isótopos fixos por salto, sem variar com LY ou quantidade de naves.
- Preço do isótopo editável, com valores iniciais de Jita separados por tipo de combustível.
- Tempos individuais reconhecidos quando cada duração aparece logo após o sistema em ofertas com várias 10/10.
- Campo manual de tempo para escalations cujo prazo não foi informado pelo vendedor.
- Localizações dos personagens e dados oficiais de mapas/rotas atualizados automaticamente.
- Sistema de origem manual exibido somente quando o modo manual está selecionado.
- Nave Black Ops, JDC, JFC, conduit e preço do combustível reunidos no mesmo painel.
- Rota recomendada entre todas as escalations disponíveis/em progresso, priorizando menos saltos.
- Destinos 10/10 destacados na rota e envio de todos os waypoints de cyno ao personagem selecionado.
- Cabeçalho e monitoramento compactados, regra ativa retrátil e doação movida para o rodapé.
- Cabeçalhos de tempo e valores em Minhas Escalations ampliados e quebrados em duas linhas.

## Novidades da versão 0.4.2

- Localização dos personagens atualizada automaticamente ao abrir a Navegação e antes de calcular.
- Seletor de escalation com tempo restante, pulos e distância em anos-luz.
- Configuração separada para nave Black Ops, Jump Fuel Conservation e passageiros do conduit.
- Estimativa de isótopos e ISK usando preços públicos do ESI.
- Combustível salvo junto à escalation e exibido no Histórico e em Minhas Escalations.
- Mais barras de rolagem, alturas mínimas e tooltips com as mensagens completas.
- Estado **Indisponível** manual e automático para respostas como `WSK x` ou `Nome do vendedor x`.
- Uma escalation indisponível continua podendo ser adquirida em caso de acordo posterior.

## Novidades da versão 0.4.1

- Login EVE SSO simplificado: basta usar **Conectar personagem EVE**.
- O PEA abre automaticamente a página oficial de login no navegador.
- O usuário não precisa informar Client ID, callback ou Client Secret.
- Callback local mais robusto contra timeout, IPv4, IPv6 e acessos locais irrelevantes.
- Aba **Navegação** com rolagem vertical e campos reorganizados para não ficarem esmagados.

## Novidades da versão 0.4.0

- Nova seção **Navegação** dentro de **Minhas Escalations**.
- Distância por portais para o personagem cyno selecionado.
- Distância direta em anos-luz partindo de um Black Ops autenticado ou de um sistema manual.
- Planejador automático de saltos de Black Ops com JDC configurável de I a V.
- Rota completa com sistemas intermediários e distância de cada trecho.
- Suporte a vários personagens ESI, com seleção independente do personagem que receberá **Set Destination**.
- Tokens de renovação protegidos localmente pela segurança do Windows.
- A versão estável 0.3.12 permanece preservada em `stable/0.3.12`.

### Login do EVE SSO

1. Expanda **Personagens ESI** no topo do aplicativo.
2. Use **Conectar personagem**.
3. O PEA abrirá automaticamente a página oficial do EVE SSO no navegador.
4. Escolha o personagem e autorize as duas permissões solicitadas.
5. Repita para cada personagem que será utilizado.

O login e a escolha do personagem acontecem pela página oficial do EVE SSO.

## Novidades da versão 0.3.12

- Largura mínima aumentada em 10%, de 1000 para 1100 pixels, mantendo a coluna **Ações** totalmente visível no lado direito.

## Novidades da versão 0.3.11

- Abas com largura mínima fixa, sem nomes esmagados ou cortados.
- Nenhuma coluna é mais escondida automaticamente quando a janela muda de tamanho.
- Tabelas mantêm tamanhos previsíveis e oferecem rolagem horizontal quando necessário.
- Botões **Adquirir** voltaram para a extremidade direita do Histórico.
- Janela padrão levemente reduzida para 1120×820, preservando um limite mínimo seguro.

## Novidades da versão 0.3.10

- A facção escolhida no seletor agora é o filtro ativo do alerta.
- Uma facção conhecida diferente da selecionada é bloqueada mesmo quando ofertas sem facção são aceitas.
- Mensagens `Channel MOTD` publicadas por `EVE System` são ignoradas sem bloquear ofertas semelhantes de jogadores.
- Histórico e Minhas Escalations se adaptam a janelas estreitas mantendo as ações visíveis.
- Novas ações **Concluir todas** e **Remover todas** em Minhas Escalations.
- Versão atual exibida discretamente no rodapé.

## Novidades da versão 0.3.9

- O tempo restante agora desconta o período desde o horário da mensagem do vendedor.
- O sistema aparece diretamente no botão **Adquirir** e nos estados posteriores.
- O aviso foi simplificado para informar que o item foi movido localmente e que o PEA não envia mensagens ao vendedor.
- Novos filtros por facção NPC para Angel, Blood Raiders, Guristas, Sansha e Serpentis.
- Cada facção possui apelidos predefinidos e personalizáveis, como ACNS e BRNS.
- Ofertas sem uma facção reconhecida podem ser aceitas ou bloqueadas por uma opção separada.


## Novidades da versão 0.3.8

- Texto inicial corrigido para **Adquirir**.
- Aquisição sem janelas de confirmação e sem troca automática de aba.
- Aviso local exibido em um pequeno balão temporário no canto.
- Ao remover uma escalation, o botão correspondente volta a **Adquirir** e é reativado.

## Novidades da versão 0.3.7

- Botão do Histórico passa por **Adquirida**, **Em progresso** e **Concluída**.
- Botão bloqueado após a aquisição para impedir registros duplicados.
- Preço identificado no anúncio é usado automaticamente.
- Timer individual iniciado no momento da aquisição, com horário aproximado de expiração.
- Cartões separados para investimento, drop e lucro.
- Lucro de pelo menos três vezes o investimento recebe destaque dourado animado.

## Novidades da versão 0.3.6

- A ação do Histórico agora se chama **Mover para Minhas Escalations**.
- Aviso explícito de que o PEA não compra no EVE nem envia mensagens ao vendedor.
- Campos de preço e drop trocados por entradas de texto estáveis.
- Valores aceitam vírgula ou ponto decimal e só são salvos ao terminar a edição.

## Novidades da versão 0.3.5

- Opções avançadas agora abrem em uma janela separada, sem alterar a lista de regiões.
- Nova aba **Minhas Escalations** com registros persistentes.
- Cada sistema aceito no Histórico possui uma ação de compra independente.
- Preço padrão de 150 milhões de ISK, editável pelo usuário.
- Controle de preço pago, drop, status e lucro/prejuízo.
- Resumo total de investimento, drop e lucro.

## Novidades da versão 0.3.4

- Painel persistente com estado do monitoramento e resumo da regra ativa.
- Destaque claro para iniciar o monitoramento quando ele estiver parado.
- Dados públicos do mapa movidos para a aba Regiões.
- Regiões especiais e chats privados ocultos por padrão.
- Reconhecimento de vários sistemas na mesma oferta, com resumo verde/vermelho no Histórico.
- Extração do preço e do tempo restante informados na oferta.
- Variante `1010` adicionada às palavras obrigatórias padrão.

## Novidades da versão 0.3.3

- Pergunta automática no primeiro uso quando os dados públicos do mapa ainda não existem.
- Aviso traduzido com estimativa de download de 100–150 MB.
- Caso o download seja recusado, o painel avançado é aberto e o botão de atualização pulsa discretamente.
- Monitoramento limitado às mensagens criadas durante a sessão atual, inclusive após relog ou troca de arquivo do chat.
- Nova faixa de doação fixa em todas as abas, com link para Plunder Skol.
- Interface com tons verdes e dourados inspirados no novo ícone.

## Correções da versão 0.3.2

- As abas Monitoramento e Filtros agora têm rolagem vertical própria.
- A lista de canais mantém uma área visível fixa e não invade mais Regras ativas ou os botões inferiores.
- A área Palavras obrigatórias tem altura delimitada e não cobre a opção de nome exato.
- Melhor compatibilidade com escala de interface do Windows em 125%, 150% ou superior.

## Novidades da versão 0.3.1

- Monitoramento simultâneo de vários canais.
- Som independente para cada canal.
- Três sons internos: alerta clássico, dinheiro e sirene.
- Arquivo `.wav` ou `.mp3` personalizado para cada canal.
- Interface completa em inglês, espanhol, chinês simplificado, alemão, russo, francês, italiano e português brasileiro.
- Idioma inicial escolhido automaticamente pelo idioma do Windows.
- Migração automática da configuração da versão 0.1.0.
- Campo de palavras obrigatórias ampliado para várias linhas.
- Histórico agora informa em qual canal o anúncio apareceu.

## Recursos principais

- Detecção automática de `Documents\EVE\logs\Chatlogs` e caminhos comuns do OneDrive.
- Lista dos canais abertos usando o nome real salvo no cabeçalho do chatlog.
- Leitura somente das mensagens novas, sem alertar anúncios antigos ao iniciar.
- Troca automática para o novo arquivo do mesmo canal depois de relogar no EVE.
- Seleção de várias regiões.
- Sistemas extras e sistemas ignorados.
- Palavras obrigatórias com modo “qualquer uma” ou “todas”.
- Um alerta por mensagem em cada canal.
- Histórico dos alertas encontrados.
- Minimização para a bandeja do Windows.
- Opção para abrir junto com o Windows.
- Configurações salvas em `%LOCALAPPDATA%\PlunderEscalationAlert`.
- Banco do universo salvo localmente após a primeira atualização.

## Primeira execução

1. Execute `install_requirements.bat`.
2. Execute `run.bat`.
3. Na primeira abertura, aceite o download dos dados públicos do mapa. Se recusar, eles continuam disponíveis nas opções avançadas.
4. Abra a aba **Regiões** e marque as regiões desejadas.
5. Na aba **Monitoramento**, marque um ou mais canais.
6. Escolha um som para cada canal.
7. Clique em **Iniciar monitoramento**.

O aplicativo registra a posição atual de todos os chats selecionados quando o monitoramento começa. Apenas mensagens escritas depois disso podem gerar alerta.

## Atualização da versão 0.1.0

A configuração antiga é mantida em `%LOCALAPPDATA%\PlunderEscalationAlert`. Ao abrir uma versão atual, o antigo canal único e o som personalizado são convertidos automaticamente para o novo perfil de canais.

## Gerar o executável

Depois de instalar as dependências, execute:

```text
build_exe.bat
```

O resultado será criado em:

```text
dist\PEA-Plunder's Escalation Alert.exe
```

## Estrutura

```text
PEA_Project/
├── app/
│   ├── alerts.py
│   ├── app_paths.py
│   ├── autostart.py
│   ├── chatlogs.py
│   ├── config.py
│   ├── main_window.py
│   ├── matcher.py
│   ├── translations.py
│   ├── universe.py
│   └── workers.py
├── data/
│   └── universe_data.json
├── resources/
│   ├── default_alert.wav
│   ├── money_alert.wav
│   ├── siren_alert.wav
│   ├── pea.ico
│   └── pea.png
├── tests/
├── main.py
├── run.bat
├── install_requirements.bat
└── build_exe.bat
```

## Observações

- O programa não lê a tela nem interage com o cliente do EVE. Ele acompanha apenas os arquivos de chatlog criados pelo jogo.
- O atualizador utiliza o SDE JSON Lines oficial disponibilizado pela CCP.
- Por padrão, a correspondência do nome do sistema é exata, evitando detectar nomes dentro de palavras maiores.
- Opcionalmente, é possível permitir prefixos únicos com 3 ou mais caracteres, por exemplo `JQP` para `JQP-7K`.
