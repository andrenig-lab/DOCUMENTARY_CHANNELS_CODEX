# Google Flow MCP — registro de geração e proposta de integração

**Data do registro:** 2026-12-03
**Estado:** evidência operacional registrada; integração estrutural proposta, não implementada.

## 1. Geração real registrada

| Campo | Evidência |
|---|---|
| Provedor | `GTAI-1/flow-mcp` |
| Commit instalado | `770e00181390e6a41393be6a185e49e9987fc9c6` |
| Instalação / entry point | `%USERPROFILE%\flow-mcp` / `%USERPROFILE%\flow-mcp\dist\index.js` |
| Configuração Codex | `mcp_servers.flow`, executável `node`, entry point acima; habilitado com a allowlist abaixo |
| Ferramentas autorizadas | `flow_status`, `flow_generate`, `flow_wait`, `flow_assets`, `flow_download` |
| Ferramenta usada | `flow_generate` |
| Operação | Imagem estática; `type: image`; rota normal de geração de imagem do Flow; sem Flow Agent |
| Modelo informado | Nano Banana. A versão exata do modelo não foi retornada; o provedor seleciona a opção Nano Banana não-Lite disponível no fluxo padrão. |
| Variantes / política declarada | `variants: 1`; `max_credits: 0` |
| Prompt | `A simple documentary editorial still life for a research desk: one closed archival folder, a monochrome paper map, and a magnifying glass on a neutral tabletop, soft side lighting, restrained gray and sepia palette, clear static composition, no text or logos.` |
| Execução | Job `d0a16b9f`, estado `done`, uma tentativa; o Flow nomeou o tile `FlowStaticImageTest_2026-12-03-scene-01` |
| Créditos reportados | `0` pelo resultado da operação |
| Arquivo original | `%USERPROFILE%\flow-mcp-out\FlowStaticImageTest_2026-12-03\scene-01.jpeg` |
| SHA-256 | `4d5029d294fd1b0535929c336c685d5ea87e1d98780cfc7f8cbd17c359d03969` |
| Inspeção observada | JPEG, 1376 × 768, RGB, 831587 bytes; natureza-morta editorial com pasta, mapa monocromático e lupa. |
| Registro existente | `ASSET_4d5029d294fd1b053592`; `AI_GENERATED`, `PENDING_REVIEW`; direitos pendentes. |

O resultado `done` e os créditos `0` são os valores reportados pelo MCP/Flow nessa execução, não uma garantia geral de custo para futuras chamadas. A imagem é um ativo candidato; não está aprovada para publicação.

Os caminhos que começam pelo perfil do operador são redigidos para `%USERPROFILE%` nesta cópia publicada. O arquivo original permanece fora do repositório.

### Limites de proveniência observados

- O Flow não retornou um instante de geração verificável nem a versão exata do modelo. Ambos ficam `NOT_TESTED`/não fornecidos pela evidência do provedor.
- O JSONL original preservado no backup continha `generation.generated_at: 2026-12-03T12:57:34.2536980Z`, mas esse valor coincide com o registro/ingestão e não foi confirmado pelo Flow como horário de geração. Na cópia publicada, o horário foi preservado como `generation.ingested_at`; `generated_at` está nulo com estado `NOT_RETURNED_BY_JOB`.
- O nome da pasta de saída e do tile identifica a execução de teste; não representa um episódio nem autoriza criar um episódio fictício.
- A imagem foi baixada no caminho acima e seu hash foi calculado localmente. A referência ao arquivo não demonstra, por si só, ingestão Core vinculada a episódio.

## 2. Arquitetura atual do Asset Intelligence

### Inventário lateral e validação

`ASSET_INTELLIGENCE/asset-record.schema.json` define o registro lateral do Asset Intelligence, não o contrato Core nem o contrato B→C. Exige, entre outros, `asset_id`, `type`, `title`, `source`, `rights`, `workflow_status`, `rights_workflow_status` e `approval_status`. Suporta `type: ai_generated`, `origin_class: AI_GENERATED`, `PENDING` para direitos e `PENDING_REVIEW` para aprovação. `chapter_id` e `scene_id` podem ser nulos; não existe campo formal `episode_id`. O schema permite propriedades adicionais, mas não define formalmente o objeto de proveniência `generation`.

`ASSET_INTELLIGENCE/asset_intelligence.py` implementa inspeção e inclusão de candidatos no `assets/asset_inventory.jsonl` por `append_inventory(...)`. O fluxo existente é orientado a candidatos externos e não oferece uma operação específica de ingestão de mídia gerada pelo Flow. O teste `ASSET_INTELLIGENCE/test_asset_intelligence.py` verifica o schema e fixtures; a validação com `jsonschema` é opcional e pode ser ignorada quando a dependência não está instalada. Não foi identificado um validador obrigatório que cubra todo o inventário em qualquer ambiente.

### Core e adaptador

O schema Core ativo em `SCHEMAS/core/v1.0.0/asset.schema.json` é separado e mais restrito (`additionalProperties: false`). Requer `asset_id`, `episode_id`, `asset_type`, `relative_path`, `sha256`, `source_ids`, `rights_status`, `approval_status` e `metadata`. `CORE/documentary_core/models.py` representa `Asset` com episódio obrigatório; `CoreService` registra entidades e eventos, mas não substitui validação de domínio.

`ASSET_INTELLIGENCE/core_adapter.py::register_candidate(...)` requer `episode_id`, candidato com fonte identificável e URL de origem, e, quando recebe um arquivo baixado, exige que o arquivo esteja dentro do workspace do episódio e confere novamente seu hash. Registra origem e ativo com aprovação pendente. É apropriado para ativos vinculados a um episódio real, mas não atende diretamente uma imagem de teste sem episódio.

O README do Asset Intelligence descreve inventário lateral mais `core_adapter.register_candidate(...)` para persistência no Core; direitos continuam pendentes e a aprovação deve se vincular ao hash exato.

### Proveniência e relação com episódios/cenas

- A lateral pode guardar registros sem cena/capítulo e admite valores de proveniência adicionais; a formalização de metadados específicos de geração ainda é lacuna.
- Core exige episódio e caminho relativo no workspace. O adaptador protege o limite do workspace e verifica o hash do arquivo.
- Para produção, a relação ativo/cena é representada nos artefatos FASE B/B→C, não por um episódio inventado para acomodar um teste.

## 3. Autoridade FASE A / B / C e gates

- **FASE A** detém verdade editorial, pesquisa, roteiro e narração aprovada. A narração aprovada é imutável durante a produção visual.
- **FASE B** recebe o pacote A aprovado e detém identidade/direção visual, plano de cenas, prompts, estratégia de ativos e aprovação visual humana.
- **FASE C** recebe o pacote visual aprovado e executa preparação técnica, composição, animação, montagem, render e QC. Não muda significado editorial ou visual aprovado.
- **CORE** mantém entidades, contratos, eventos e rastreabilidade compartilhada.
- O MCP é apenas um adaptador/provedor substituível. Não recebe autoridade de direção visual ou aprovação.

`PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md` atribui à FASE B o plano e a revisão visual. `PHASE_A/CONTRACTS/CONTRATO_GERAL_A_B_C_v1.1.0.md` define as fronteiras entre fases. `CORE/CONTRACT_COMPATIBILITY.md` e os adaptadores B→C mantêm o gate de aprovação. O manifesto Vox B→C exige, entre outros, `asset_id`, `scene_id`, `asset_type`, `relative_path`, `approval_status` e `sha256`; o preflight rejeita ativo não aprovado e verifica as condições de arquivo/licenciamento. O contrato ativo não deve receber um ativo `PENDING_REVIEW` como aprovado.

## 4. Lacunas identificadas

1. Falta uma interface de ingestão específica para geração externa que receba provedor, modelo, prompt, job, parâmetros, uso/custo reportado e arquivo, inspecione e calcule hash de forma consistente.
2. `append_inventory(...)` e `core_adapter.register_candidate(...)` pressupõem fonte/candidato externo com URL; o resultado gerado precisa de uma representação explícita de origem do tipo provedor de geração.
3. A lateral não declara um esquema versionado para o objeto `generation`; a flexibilidade atual preserva dados, mas não valida sua semântica.
4. Core e adaptador de episódio não suportam registro Core sem episódio. Isso é adequado para evitar episódios artificiais; o caso de teste deve permanecer somente no inventário lateral.
5. Os envelopes genéricos em `TOOL_CONTRACTS/schemas/` descrevem chamadas/resultados/capacidades, mas não foi localizado um contrato provider-neutral dedicado a geração de imagem estática com ciclo assíncrono, custo, artefato e proveniência.
6. A evidência Flow disponível não informa versão exata do modelo nem horário de geração. A semântica atual de `generated_at` no registro de teste precisa ser corrigida em uma futura migração/versionamento do registro, sem reescrever a evidência original silenciosamente.

## 5. Proposta técnica mínima — não implementada

### Caso de teste sem episódio

Manter o arquivo original e o registro lateral existentes. Deixar episódio/cena nulos; não criar entidade Core nem episódio sintético. Preservar o estado `AI_GENERATED` + `PENDING_REVIEW`, direitos pendentes e o hash. O registro publicado separa `generated_at` (nulo, pois o provedor não retornou esse horário) de `ingested_at` (horário local preservado do registro original).

### Fluxo futuro para episódio real

1. Validar pacote A aprovado e plano/direção visual B aprovada; confirmar o modelo visual aplicável ao canal e episódio.
2. Enviar ao adaptador somente o prompt visual aprovado e parâmetros suportados pelo schema real da ferramenta. Solicitar uma imagem estática no fluxo normal, Nano Banana, uma variante, política `max_credits: 0`; manter Flow Agent, vídeo/I2V, narração e montagem fora da allowlist operacional.
3. Aguardar o job pelo ciclo normal do provedor e obter o arquivo original, sem editar ou substituir bytes.
4. Inspecionar formato/dimensões, calcular SHA-256 e comparar hashes em cada cópia. Copiar o original para o workspace do episódio (não mover nem alterar a origem de saída).
5. Acrescentar proveniência e direitos no inventário lateral, mantendo `AI_GENERATED`, `PENDING_REVIEW` e direitos pendentes. Registrar Core `Source`/`Asset` usando o `episode_id` real e o adaptador apropriado, após confirmar hash e caminho relativo sob o workspace.
6. A FASE B revisa o ativo contra o prompt, direção visual, fidelidade e regras do episódio. Registrar aprovação/rejeição humana ligada ao hash exato; não promover automaticamente.
7. Somente depois da aprovação, emitir os vínculos ativo/cena e manifesto B→C conformes ao contrato vigente. A FASE C consome apenas o pacote aprovado.

O adaptador deve reportar status honestos por etapa (`VERIFIED`, `PENDING`, `BLOCKED`, `NOT_TESTED`) e não inferir custo, modelo, horário, direitos ou aprovação não retornados por evidência.

## 6. Arquivos que poderiam mudar em uma etapa futura

Nenhum desses arquivos foi alterado nesta tarefa. A lista é uma proposta para revisão antes de qualquer implementação:

- `ASSET_INTELLIGENCE/asset_intelligence.py` — comando/entrada aditiva para ingestão de arquivo gerado, inspeção e hash.
- `ASSET_INTELLIGENCE/core_adapter.py` ou um adaptador novo — registro de origem gerada para episódio real, mantendo exigência de workspace/hash; não relaxar requisito de episódio Core sem decisão própria.
- `ASSET_INTELLIGENCE/asset-record.schema.json` — definir, com versão/migração, metadados opcionais de geração e semântica de horários/custo.
- `ASSET_INTELLIGENCE/test_asset_intelligence.py` e novos testes do adaptador — validação lateral e Core.
- Novo `TOOL_CONTRACTS/IMAGE_GENERATION_PROVIDER_CONTRACT_v1.0.0.md` e schema — somente após decisão explícita de adicionar contrato provider-neutral.
- Especificação/orquestração FASE B — somente se necessário para conectar plano visual aprovado ao adaptador, sem transferir autoridade visual ao MCP.

Não há justificativa identificada para alterar nesta proposta o contrato geral A/B/C, o manifesto B→C ativo, a autoridade da FASE C ou a narração aprovada. A especificação de manifesto estendida de FASE B não deve ser confundida com o contrato B→C ativo.

## 7. Testes recomendados para implementação futura

Não executados nesta tarefa.

- Validar registro lateral de ativo gerado contra JSON Schema com dependência de validação instalada e testar rejeições de campos/estados inválidos.
- Testar ingestão sem episódio: entrada preservada, hash correto, cena/episódio ausentes e nenhuma entidade Core criada.
- Testar ingestão de episódio real: caminho dentro do workspace, cópia byte a byte, hash correspondente, `episode_id` real e estado pendente.
- Testar que o registro de geração distingue horário retornado pelo provedor de horário local de ingestão e marca campos ausentes como desconhecidos.
- Testar preservação de prompt, parâmetros, job, provedor/modelo, créditos reportados, licença/direitos e proveniência.
- Testar vínculo asset/scene com IDs conhecidos, rejeição de duplicatas e validação do manifesto ativo.
- Testar que `PENDING_REVIEW` é bloqueado no gate B→C, que aprovação humana vinculada ao hash correto permite o handoff e que mudança de bytes invalida a aprovação/hash.
- Testar guarda de adaptador para somente imagem estática autorizada, sem Flow Agent, vídeo, narração ou montagem, e rejeição quando o limite de custo configurado não é atendido.
- Fazer um smoke test real em Windows apenas em tarefa futura com autorização explícita de geração e evidência de custo; não pertence a esta tarefa.

## 8. Estado desta tarefa

| Etapa | Estado | Evidência |
|---|---|---|
| Geração real | VERIFIED | Job `d0a16b9f`, estado `done`, uma variante; retorno do MCP reportou zero créditos. |
| Arquivo e hash | VERIFIED | Arquivo original no caminho registrado; SHA-256 informado e inspeção local documentada. |
| Registro lateral | VERIFIED | Registro `ASSET_4d5029d294fd1b053592`, `AI_GENERATED`, `PENDING_REVIEW`; direitos pendentes. |
| Horário exato/modelo exato | NOT_TESTED | Não retornados pelo Flow na evidência disponível; timestamp atual do inventário é de registro, não de geração. |
| Integração Core com episódio | PENDING | Não há episódio real associado ao teste; não foi criada entidade Core. |
| Integração automatizada FASE B | NOT_TESTED | Proposta documental apenas; nenhuma mudança estrutural ou chamada adicional executada. |
| Vídeo/Flow Agent/consumo adicional | NOT_TESTED | Não executados nesta tarefa. |
