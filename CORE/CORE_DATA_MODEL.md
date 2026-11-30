# Modelo de Dados Canônico — Core

## Entidades
- Channel: identidade do canal, idioma, perfil visual e estado.
- Episode: unidade de produção, canal proprietário, idioma, fase, estado e versão.
- EditorialPackage: pacote aprovado pela FASE A; conteúdo detalhado permanece no contrato A→B.
- VisualPlan: direção visual aprovada pela FASE B e modelo bloqueado.
- Scene: unidade de montagem com IDs, timebase, beat de origem e requisitos.
- Beat: unidade semântica da narração; não é sinônimo de cena.
- Asset: mídia ou documento adquirido/gerado, com procedência, licença, hash e estado de aprovação.
- Source: origem documental ou audiovisual do asset/claim.
- Approval: decisão humana explícita sobre uma entidade versionada.
- EngineRequirement: capacidades exigidas por cena/operação.
- Execution: tentativa de execução por motor e versão específicos.
- Render: arquivo de saída, hash, perfil e duração.
- QCReport: resultados técnicos automatizados e revisão humana separados.
- Event: registro imutável de uma mudança relevante.

## Identidade e relações
IDs são estáveis e independentes de nomes de arquivos. Episode pertence a um Channel. Beats podem mapear para uma ou mais Scenes; Scenes podem usar múltiplos Assets. Asset pode ser referenciado por várias cenas, mas sua procedência e aprovação são próprias. Execution registra inputs e outputs por ID; Render pertence a uma Execution; QCReport avalia um Render.

## Separação de estado
O estado do episódio não substitui estados de asset, aprovação, execução ou render. Um episódio em QC não implica que todos os assets estejam aprovados. Um asset aprovado não aprova automaticamente a cena que o utiliza.

## Persistência
- Event log append-only: histórico de decisões e transições.
- Projeções/snapshots: estado atual reconstruível.
- Workspace por canal/episódio: artefatos e mídia local.
- Registry: catálogo de engines e capabilities verificadas.
- Manifest: índices e referências, não cópia duplicada de todos os arquivos.

## Tempo e áudio
Todos os timecodes devem declarar base e unidade. A especificação canônica deve suportar segundos decimais e/ou frames com fps explícito; não misturar bases silenciosamente. O áudio aprovado tem hash, duração medida e identidade imutável. Alterar bytes do áudio cria novo artefato e exige novo gate editorial.

## Aprovação
Aprovação deve indicar ator, alvo, versão/hash, decisão, data e justificativa. Aprovação de uma versão não se transfere automaticamente para outra. Rejeição não pode ser apagada; substituição cria novo registro.

## Limite da implementação inicial
Os registros Python atuais são fundação do core. Os contratos completos de EditorialPackage, VisualPlan, Beat, Scene, Source e Asset serão definidos em schemas versionados após mapeamento campo a campo dos handoffs existentes.