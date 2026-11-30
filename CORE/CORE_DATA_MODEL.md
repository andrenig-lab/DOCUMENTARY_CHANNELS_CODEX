# Modelo de Dados Canônico — Core

## Entidades
- Channel: identidade do canal, idioma, perfil visual e estado.
- Episode: unidade de produção, canal proprietário, idioma, fase, estado, versão e identidade do áudio aprovado.
- EditorialPackage: pacote aprovado pela FASE A; payload detalhado permanece no contrato A→B.
- VisualPlan: direção visual aprovada pela FASE B, versão e modelo bloqueado.
- Beat: unidade semântica da narração; não é sinônimo de cena.
- Scene: unidade de montagem que referencia beats, assets, intervalo temporal e requisitos.
- Asset: mídia/documento adquirido ou gerado, com fontes, direitos e aprovação.
- Source: origem documental/audiovisual do asset ou claim.
- ArtifactRef: referência a arquivo de projeto com caminho relativo, schema, status e hash.
- Approval: decisão humana explícita sobre uma entidade/versionamento.
- EditorialQuery: consulta formal entre fases, com IDs afetados, pergunta, resposta, estado e histórico.
- EngineRequirement: capacidades exigidas por cena/operação.
- Execution: tentativa de execução por motor e versão específicos.
- Render: arquivo de saída, hash, perfil e duração.
- QCReport: resultados técnicos automatizados e revisão humana separados.
- Event: registro imutável de mudança relevante.

## Identidade e relações
IDs são estáveis e independentes de nomes de arquivos. Episode pertence a Channel. Beats podem mapear para uma ou mais Scenes; Scenes podem usar múltiplos Assets. Asset referencia uma ou mais Sources. Execution registra inputs e outputs por ID; Render pertence a Execution; QCReport avalia Render.

## Separação de estado
O estado do episódio não substitui estados de asset, aprovação, execução ou render. Um episódio em QC não implica que todos os assets estejam aprovados. Um asset aprovado não aprova automaticamente a cena que o utiliza.

## Persistência e recuperação
- Event log append-only: histórico de decisões e transições.
- Snapshots JSON: estado atual reconstruível.
- Recovery: replay de eventos de episódio para reconstruir snapshot ausente/inconsistente.
- Workspace por canal/episódio: artefatos e mídia local.
- Registry persistente: catálogo de engines e capabilities verificadas.
- Manifest: índices e referências, não cópia duplicada de todos os arquivos.

## Tempo e áudio
Beat e Scene usam timebase AUDIO_SECONDS: segundos relativos ao áudio final aprovado daquele episódio/capítulo, com duração medida. Conversões para frames exigem fps explícito. Não misturar timebases silenciosamente.

O áudio aprovado é identificado por artifact_id, SHA-256 e duração medida. O estado audio_locked exige os três. Qualquer alteração dos bytes cria novo artefato/hash e exige novo gate editorial; a FASE B/C não pode substituir ou retimar o áudio para acomodar visuais.

## Aprovação
Aprovação registra ator, alvo, decisão, data e justificativa. EditorialQuery registra fase de origem/destino, IDs afetados, abertura, resposta e encerramento; não permite encerramento antes de resposta. Aprovação de uma versão não se transfere automaticamente para outra. Rejeição não pode ser apagada; substituição cria novo registro.

## Schemas
SCHEMAS/core/v1.0.0 contém JSON Schemas Draft 2020-12 para Channel, Episode, ArtifactRef, Approval, Event, EngineCapability, Execution, Render, QCReport, Source, Asset, Beat, Scene, EditorialPackage e VisualPlan.

## Limites
Os registros e schemas centrais não substituem os contratos detalhados A→B e B→C. O mapeamento campo a campo dos handoffs legados, migrations e adapters de cada fase permanece necessário antes da integração operacional completa.