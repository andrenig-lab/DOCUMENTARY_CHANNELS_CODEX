# Compatibilidade de contratos — Core v1.0.0

## Autoridade
Fonte normativa geral: DOCUMENTARY_CHANNELS, CONTRATO GERAL DE INTEGRAÇÃO v1.1.0.
Fonte do B→C: Vox DELIVERY_CONTRACT v1.1.0, status operacional candidato e sujeito a teste com entrega real.
O desenho B→C v1.2.0 permanece DRAFT e não substitui v1.1.0.

## A→B — contrato geral v1.1.0
FASE A entrega pacote com status APPROVED_FOR_PHASE_B. Conteúdo mínimo identificado nos documentos disponíveis:
- episode_id, canal e idioma;
- tese e dossier/fontes;
- claim ledger e cronologia;
- capítulos ordenados;
- roteiro aprovado;
- briefing visual informativo;
- narração/áudio original por capítulo ou arquivo único com mapeamento, quando disponível;
- segmentos/timecodes reais quando disponíveis;
- IDs, versão, data e changelog do handoff.

O contrato geral disponível não contém schema JSON completo nem nomes normativos de todos os campos internos do pacote editorial. Portanto, o Core define um envelope de validação, mas preserva o payload editorial original sem reserializar ou descartar campos. Áudio ainda não bloqueado permite planejamento semântico inicial em B; não autoriza fechar timing visual nem entregar B→C.

## B→C — Vox Delivery Contract v1.1.0 candidato
Estrutura esperada inclui:
- delivery_manifest.json;
- narration/ com áudio original por capítulo;
- planning/scene_plan.csv;
- planning/asset_manifest.csv;
- planning/transcript_timestamps.csv;
- planning/approval_log.csv;
- planning/continuity_bible.csv;
- planning/source_register.csv;
- assets/, prompts/ e reports/ quando aplicável.

Campos mínimos:
- Manifest: schema_version, project_id, episode_id, visual_model_id, chapters, scene_plan_path, asset_manifest_path, transcript_path, delivery_status.
- Chapters: chapter_id, audio_path, duration_seconds; audio_sha256 é recomendado no contrato candidato.
- Scene: scene_id, chapter_id, sequence, start_time, end_time, narration_text_exact, visual_function, visual_model_id, approval_status.
- Asset: asset_id, scene_id, asset_type, relative_path, approval_status, sha256.
- Transcript: chapter_id, segment_id, start_time, end_time, text_exact.

## Semântica temporal
Base canônica: CHAPTER_LOCAL_SECONDS. Tempos locais começam no áudio do capítulo correspondente. Offset global deriva da soma das durações reais anteriores. Não alterar o áudio aprovado. Tempos devem ficar dentro da duração real medida. O importer do Core compara duração declarada e medida quando FFprobe está disponível; sem probe, usa a duração declarada e emite warning.

## Compatibilidade e preservação
- O preflight v0.2.2 lê apenas subset mínimo; não valida JSON Schema, direitos, waveform, codec, fps, resolução ou estética.
- O Visual Planning System v2.0.0 contém semântica mais rica que os CSVs mínimos do B→C.
- Campos avançados como evidence_required, visual_claim, composition_id, camera_spec, motion rationale, animation_spec, transition, text_legibility, continuity_refs e research_status não podem ser descartados.
- O adapter preserva colunas desconhecidas e os arquivos de origem. Importar não significa interpretar ou executar.
- A relação interna Asset↔Scene deve suportar N:N, embora o CSV legado use scene_id singular.
- Licença declarada não é validação jurídica. A importação verifica presença de dados e hashes; não concede direito de publicação.
- Correspondência literal entre narração, transcript e waveform, e legibilidade/coerência estética continuam fora da validação automática atual.

## Adapter implementado
CORE/documentary_core/adapters/vox_bc_v1_1.py:
- extração segura de ZIP com rejeição de traversal e symlink;
- validação de manifesto, capítulos, caminhos, IDs, status, timebase, bounds temporais, scene/model consistency;
- verificação SHA-256 de assets e áudio quando informado;
- medição de duração via FFprobe quando disponível;
- validação de approval log atual ou preservado legacy image_approvals;
- preservação de colunas desconhecidas e demais arquivos.

## Auditoria do Preflight real v0.2.2

A implementação fonte do `AI_GEEK_DELIVERY_PREFLIGHT_v0.2.2.zip` e o código correspondente no pacote FASE C integrado foram inspecionados e testados separadamente. A auditoria técnica, incluindo limites de cada etapa, hashes dos arquivos e resultados de testes, está em `CORE/PHASE_C_PREFLIGHT_COMPATIBILITY_AUDIT_v1.0.0.md`.

Correção de compatibilidade aplicada ao adapter do repositório: `timestamp_basis` ausente agora bloqueia a validação. A FASE C Importer exige explicitamente `CHAPTER_LOCAL_SECONDS`; um aviso não era suficiente.

## Auditoria do pacote real da FASE B

A inspeção do pacote Global Dossiers atual e do A→B V2.1 está documentada em `CORE/PHASE_B_TO_BC_EXPORT_GAP_ANALYSIS_GLOBAL_DOSSIERS_v1.0.0.md`. O ZIP existente é um pacote de planejamento, não uma entrega B→C. Foram alinhados os templates de aprovação, proveniência e relações asset→scene com os campos exigidos pelo intake; a auditoria estática da FASE B agora verifica esses cabeçalhos.

## Exportador B→C implementado para homologação sintética

`documentary_core.adapters.vox_bc_export` converte um pacote Phase B Visual Planning v2.0.0 em ZIP Vox B→C v1.1.0 candidato, somente quando os gates upstream estão explicitamente aprovados. Inclui dry-run read-only, WAV duration measurement, hash de áudio/assets, correspondência de texto com transcript segment IDs, aprovação de imagem vinculada ao hash, direitos/proveniência, relações N:N e ZIP determinístico.

O exportador também preserva os sidecars nos caminhos consumidos pelo Execution Core real: `vox_source/plans/scene_plan.csv`, `asset_manifest.csv`, `vox_source/approvals/image_approvals.csv`, `vox_source/research/source_register.csv` e `vox_source/inputs/transcript_timestamps.csv`, além da árvore de planejamento original em `vox_source/phase_b_planning/`. Assets e WAVs são copiados sem transformação.

A cobertura é exclusivamente sintética: 12 testes específicos do exportador dentro da suíte Core, sem episódio real. Os fixtures são marcados `SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE`. O exportador v1.1.0 aceita WAV por capítulo e não executa animação, render, mux ou QC audiovisual final. A especificação vigente no repositório é `CORE/VOX_BC_EXPORTER_v1.1.0.md`. A integração sintética não representa episódio real.

## Correção de vínculo explícito de narração

O Visual Planning v2 entrega `narration_segment_ids`; o Timeline Builder FASE C v0.1.0 consome `narration_ref`, `transcript_refs` ou `segment_ids`. O adapter agora mantém o campo original e acrescenta `narration_ref` com os mesmos IDs, sem alterar texto ou áudio. Os testes de adapter e exportador verificam essa tradução.

## Probe sintético com o runtime FASE C real

Os pacotes-fonte fornecidos foram testados novamente: Preflight v0.2.2 **6/6**, Execution Core v0.1.0 **44/44**. Um ZIP sintético montado para espelhar o formato de saída e os sidecars passou pelo Preflight e pelo fluxo real de importação, Asset Registry, Timeline Builder, Visual Interpreter, gate de assets, adapter de teste e Composition Engine. Resultado final: `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, `render_ready=false`.

O teste posterior, registrado na continuação do planejamento, substituiu essa etapa manual: o ZIP foi gerado pelo próprio Vox B→C Exporter em CI Windows e Linux; os dois arquivos foram byte a byte idênticos e compartilharam o mesmo SHA-256. O ZIP gerado foi então executado contra os códigos-fonte exatos do Preflight v0.2.2 e Execution Core v0.1.0. Preflight, Importer, Asset Registry, Timeline Builder, Visual Interpreter, elegibilidade de assets e Composition Engine passaram até `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`, com `render_ready=false`. Isso comprova integração sintética até o plano de composição, não renderização.

## Proposta de composição visual v1.2.0 — não ativa

`TOOL_CONTRACTS/SCENE_COMPOSITION_SCHEMA_v1.2.0.md` e `TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.2.0.csv` são propostas de design-time e não substituem Vox B→C v1.1.0. A proposta v1.1.0 foi supersedida.

Correções semânticas introduzidas:
- Phase B `motion_type` é intenção solicitada e mapeia para `motion.intent_type`; não é `motion.mode`.
- `motion.mode` e `motion.camera_family` são resoluções FASE C após validação de especificações e capacidades.
- `animation_plan.action`, prompt, câmera, parallax, static elements e constraints são preservados em `motion.animation_intents[]`; não viram ações executáveis automaticamente.
- `layer_plan`, `camera_plan`, transição e texto na tela são preservados como intenção até haver dados estruturados suficientes para gerar camadas, câmera, transições e overlays normalizados.
- `visual_function` usa os 12 tokens explicitamente enumerados em `VISUAL_PLANNING_WORKFLOW.md`.
- `visual_method` usa nove tokens canônicos definidos a partir das categorias enumeradas em `SCENE_PLAN_DATA_DICTIONARY_v2.md`; a normalização está documentada em `VISUAL_TAXONOMY_v1.0.0.md`.
- `channel_id` vem do envelope A→B validado em `handoff/a_to_b_handoff.json`, com `episode_id` correspondente. O Exporter v1.1 copia `channel_id` e `handoff_id` para o manifesto e preserva o envelope original.

O validador opcional `scripts/validate_scene_composition.py` agora verifica a schema v1.2.0 e invariantes entre cenas. Ele não substitui Preflight/Importer, medição de áudio, Asset Registry, revisão de direitos ou seleção de motor. Ver `TOOL_CONTRACTS/SCENE_COMPOSITION_MAPPING_GAP_ANALYSIS_v1.0.0.md`.

## Resolução de taxonomia e identidade de canal — 2026-12-01

- Taxonomia oficial consolidada em `PHASE_B/VISUAL_PLANNING_V2/VISUAL_TAXONOMY_v1.0.0.md`: 12 funções visuais, 9 métodos e 15 movimentos. O adaptador Visual Planning v2 e o Exporter v1.1 rejeitam valores desconhecidos; `NONE` é aceito somente como marcador legado de ausência de movimento.
- Identidade de canal não é derivada de `project_id`, `visual_model_id`, nome de pasta ou aparência. É extraída do A→B envelope aprovado e validado pelo Core.
- Novo caminho de origem obrigatório para o Exporter v1.1: `handoff/a_to_b_handoff.json`.
- Manifesto de saída recebe `channel_id` e `source_handoff_id`; envelope é copiado para `handoff/` e hash é registrado no audit.
- Scene Composition Schema v1.2.0 exige taxonomia e identidade/handoff por cena; o validador confere consistência com envelope de episódio.

O Exporter v1.1 e o schema v1.2 são extensões versionadas. O contrato Vox B→C v1.1.0 continua como candidato operacional; os campos adicionais de proveniência são aditivos e precisam passar CI e validação do importer.

## Pendências explícitas
- Schema editorial completo A→B: não existe no pacote fonte disponível; não inventar.
- Especificações estruturadas de origem para layers, câmera, transições e overlays de texto; os campos descritivos continuam preservados sem execução.
- Adapter semântico de composition/motion/animation/continuity; hoje esses dados são preservados, não todos executados.
- Teste com ZIP Vox real e homologação no Windows do usuário.


## Etapa 3 — adapters implementados (baseline)

### A→B — contrato geral v1.1.0
- `documentary_core.adapters.editorial_a_b_v1_1` valida o gate A→B usando os campos e estados documentados pelo contrato.
- O pacote editorial completo é preservado como payload de origem; o adapter não inventa schema interno para dossier, fontes, claims, cronologia, roteiro ou briefing.
- Áudio ainda não bloqueado gera warning conforme o contrato: permite planejamento semântico em B, mas não autoriza timing final ou B→C.
- A→B schema completo e serialização de artefatos continuam dependentes do formato oficial de pacote editorial, caso venha a ser publicado.

### B→C — Visual Planning v2.0.0 e Vox Delivery v1.1.0
- `documentary_core.adapters.visual_planning_v2` mapeia somente equivalências documentadas: `start_time_local→start_time`, `end_time_local→end_time`, `model_id→visual_model_id`, `image_approval_status→approval_status`.
- `timestamp_basis` deve ser `CHAPTER_LOCAL_SECONDS`; time ranges são validados contra duração de capítulo fornecida; troca de modelo no mesmo episódio é rejeitada.
- `visual_function` e `visual_method` são campos obrigatórios e validados contra a taxonomia canônica; `visual_claim`, `evidence_required`, `composition_id`, `camera_plan`, `motion_rationale`, `transition`, `continuity_refs` e `research_status` permanecem preservados, mas não são convertidos em comandos de renderização.
- Relações de assets são verificadas. Referência a asset inexistente, vínculo divergente ou relação N:N sem `asset_scene_links.csv` é bloqueada.
- `vox_bc_v1_1.validate_delivery` agora detecta opcionalmente `visual_planning_source_path` (ou os caminhos convencionais), adapta a fonte v2 e compara IDs, capítulos, sequência, texto literal, modelo, aprovação e tempos com o CSV normalizado B→C.

### Limite
Este é um adapter de contrato/intake, não um executor de todas as especificações visuais. Composição, câmera, movimento, animação, continuidade, direitos e evidência só podem ser marcados como executados quando houver runtime e testes específicos. A FASE C preflight v0.2.2 também não cobre todas essas verificações. Ver `CONTRACT_FIELD_MAPPING_A_B_C_v1.1.0.csv`.


## Fonte do contrato B→C

O documento candidato de entrega que foi recuperado do pacote de referência está disponível em [PHASE_B/CONTRACTS/VOX_DELIVERY_CONTRACT_v1.1.0.md](../PHASE_B/CONTRACTS/VOX_DELIVERY_CONTRACT_v1.1.0.md). Ele define o contrato mínimo legado do pré-validador; o exporter v1.1.0 acrescenta validações e proveniência. A existência do documento não significa homologação com episódio real.

## Reconciliação documental — 2026-12-01

- A versão de exportação vigente nesta branch é **Vox B→C Exporter v1.1.0**. Referências históricas a v1.0.0 descrevem a implementação anterior e não devem orientar novas entregas.
- O teste com ZIP gerado pelo exportador e executado contra Preflight v0.2.2 + Execution Core v0.1.0 supersede o relatório anterior que utilizava ZIP montado manualmente.
- O resultado validado continua sendo `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`; nenhum renderer foi executado e nenhum MP4 foi produzido nesse teste.
- Scene Composition Schema v1.2.1 supersede a proposta v1.2.0 para trabalho de design-time, mas continua sendo uma extensão proposta. Não substitui o contrato operacional Vox B→C v1.1.0.
- O contrato de entrega original Vox v1.1.0 deve permanecer disponível como fonte normativa candidata em `PHASE_B/CONTRACTS/VOX_DELIVERY_CONTRACT_v1.1.0.md`. O status continua candidato até homologação com entrega real.
