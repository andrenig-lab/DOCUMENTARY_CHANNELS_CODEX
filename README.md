# DOCUMENTARY_CHANNELS

## Start here — execute the complete project

- **Root Skill for chat/agent execution:** [SKILL.md](SKILL.md)
- **ZIP upload and local-agent instructions:** [CHAT_EXECUTION_GUIDE.md](CHAT_EXECUTION_GUIDE.md)
- **Single user-facing orchestrator:** [documentary-orchestrator](AGENT_SKILLS/documentary-orchestrator/SKILL.md)

Use the root Skill as the single entry point. The 21 specialist Skills remain internal modules.

Plataforma modular de inteligência e produção documental para múltiplos canais, com núcleo editorial compartilhado e identidades audiovisuais independentes.

## Princípio central

A inteligência deve compreender o que precisa ser mostrado, por que precisa ser mostrado, onde encontrar ou como produzir essa representação audiovisual e qual motor é adequado para transformá-la em uma narrativa coerente.

## Autoridade documental e continuidade

A conversa completa `Texto colado(2).txt` é a única fonte histórica de decisões aprovadas. `Texto colado(1).txt` é apenas um fragmento dessa primeira conversa. `Texto colado(3).txt` é uma segunda conversa não autoritativa e deve ser tratada somente como registro de trabalho sujeito a auditoria. Consulte o [Decision Ledger](DECISIONS/PROJECT_DECISION_LEDGER.md) e o [handoff para a próxima conversa](DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md) antes de alterar a arquitetura.

## Fases

- **FASE A — Produção Editorial:** pauta, pesquisa, evidências, roteiro, narração, SEO e aprovação editorial.
- **FASE B — Inteligência e Direção Visual:** interpretação da narração, direção visual específica do canal, pesquisa de assets, storyboard, composição, movimento, continuidade e handoff.
- **FASE C — Execução Técnica:** importação, validação, timeline, composição, animação, render, exportação e QC.

As fases colaboram, mas preservam autoridade, contratos e gates próprios. A narração aprovada é imutável durante a montagem.

## Canais

- **Global Dossiers:** possui cinco modelos visuais oficiais independentes; um é selecionado e bloqueado por episódio.
- **Fern Channel:** identidade visual **não definida e não aprovada**. O playbook atual registra quatro famílias funcionais observadas no corpus, apenas como referência provisória. Não iniciar produção visual Fern nem tratar essas famílias como identidade aprovada.

## Modelos visuais Global Dossiers

1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR 2D é um módulo de MIXED MEDIA MOTION GRAPHICS, não um sexto modelo.

## Estado do projeto — 2026-12-01

- **Etapa 1:** baseline arquitetural consolidado.
- **Etapa 2:** Core-base implementado: entidades, persistência, eventos, estados, gates, workspace, hashes e serviços.
- **Etapa 3 — integração de contratos/adapters:** implementação-base concluída e registrada nos commits `b3904d3` e `73744d6`; testes Windows/Ubuntu reportados para a integração-base.
- **FASE C — integração sintética:** demonstrada até a validação do plano de composição com fixture de teste; nenhum render foi executado nessa auditoria.
- **Homologação de produção:** PENDENTE — pacote B→C real aprovado, execução no Windows de produção, render, inspeção audiovisual e QC.
- **Arquitetura portátil e 22 Skills:** autoria e auditoria estática concluídas nesta branch; descoberta/invocação em Codex, Claude Code ou Antigravity permanece pendente.

Não confundir implementação de código, testes de contrato, integração sintética, execução local e homologação de episódio real. Cada estado exige evidência própria.

## Validação técnica atual

- Core Tests [#658](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46626345243): **106/106 testes passaram em Windows e 106/106 em Ubuntu** (Python 3.12) no code head `319636c3d099e1767e6795837b37ed03621a6f3a`.
- Agent Skills Validation [#496](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46626224616): **22 Skills**, 0 authoring gaps, **63 referências**, 0 ausentes; testes de especificação visual passaram em Windows e Ubuntu; homologação estática da FASE B aprovada.
- O teste integrado sintético percorre A→B adapter → Visual Planning v2 → Vox exporter → B→C intake → Skill handoff/Core state. Não executa Skills em runtime de agente, não renderiza e não equivale a homologação de produção.
- A simulação manual multi-Skill foi concluída e documentada em `DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md`; o pacote local é sintético, não publicável e não foi renderizado.
- Homologação sintética da FASE B: aprovada. Isso não valida runtime Codex, operação no Windows local, qualidade de um episódio real, renderização ou QC audiovisual.

## Arquitetura de agentes e Skills

O repositório é a fonte canônica de conhecimento, contratos, código e Skills. Codex, Claude Code, Antigravity e futuros agentes são operadores substituíveis.

- [Project Charter](PROJECT/PROJECT_CHARTER.md)
- [Decision Ledger — decisões aprovadas e precedência](DECISIONS/PROJECT_DECISION_LEDGER.md)
- [Auditoria de reconciliação baseada na primeira conversa](DOCUMENTATION/PROJECT_RECONCILIATION_AUDIT_2026-12-01.md)
- [Handoff completo para a próxima conversa](DOCUMENTATION/HANDOFF_NEXT_CHAT_v1.0.0.md)
- [Correção de compatibilidade das fontes/patches FASE C v1.4.0](CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.4.0.md)
- [FASE A — Editorial System v1.1.0](PHASE_A/EDITORIAL_SYSTEM_v1.1.0.md)
- [FASE A — Source Package Manifest v1.1.0](PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md)
- [Contrato geral A/B/C v1.1.0](PHASE_A/CONTRACTS/CONTRATO_GERAL_A_B_C_v1.1.0.md)
- [Contrato de entrega Vox B→C v1.1.0 — candidato](PHASE_B/CONTRACTS/VOX_DELIVERY_CONTRACT_v1.1.0.md)
- [DOCUMENTARY_INTELLIGENCE — Knowledge Digest](DOCUMENTARY_INTELLIGENCE/KNOWLEDGE_BASE_DIGEST_v1.0.0.md)
- [DOCUMENTARY_INTELLIGENCE — Source Archive Manifest](DOCUMENTARY_INTELLIGENCE/SOURCE_ARCHIVE_MANIFEST_v1.0.0.md)
- [DOCUMENTARY_INTELLIGENCE — Content Audit](DOCUMENTARY_INTELLIGENCE/CONTENT_AUDIT_v1.0.0.md)
- [Asset Intelligence](ASSET_INTELLIGENCE/README.md)
- [Reference Study Matrix](RESEARCH/REFERENCE_STUDIES/REFERENCE_STUDY_MATRIX_v1.0.0.md)
- [Vox + iGeek process findings](RESEARCH/REFERENCE_STUDIES/VOX_AND_IGEEK_PROCESS_FINDINGS_v1.0.0.md)
- [Vox + iGeek mechanism traceability audit](RESEARCH/REFERENCE_STUDIES/VOX_IGEEK_MECHANISM_TRACEABILITY_v1.0.0.md)
- [End-to-end synthetic Skill workflow simulation](DOCUMENTATION/END_TO_END_SKILL_WORKFLOW_SIMULATION_v1.0.0.md)
- [FASE C source probe reconciliation v1.5.0](CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.5.0.md)
- [FASE C source probe runbook v1.0.0](CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.0.0.md)
- [Vox video reference inventory v1.1.0](RESEARCH/REFERENCE_STUDIES/VOX_VIDEO_REFERENCE_INVENTORY_v1.1.0.md)
- [Global Dossiers five-model comparative audit](VISUAL_MODELS/GLOBAL_DOSSIERS/REFERENCE_COMPARATIVE_AUDIT_v1.0.0.md)
- [Vox source package manifest](RESEARCH/REFERENCE_STUDIES/VOX_SOURCE_PACKAGE_MANIFEST.md)
- [iGeek source package manifest](RESEARCH/REFERENCE_STUDIES/AI_GEEK_SOURCE_PACKAGE_MANIFEST.md)
- [Global Dossiers Channel Profile](CHANNELS/GLOBAL_DOSSIERS/CHANNEL_PROFILE.md)
- [Fern Channel Status — identity pending](CHANNELS/FERN/CHANNEL_STATUS.md)

- [Contrato de operação dos agentes](AGENTS.md)
- [Arquitetura de Skills portáveis](AGENT_SKILLS/README.md)
- [Padrão de conclusão das Skills](AGENT_SKILLS/SKILL_COMPLETION_STANDARD_v1.0.0.md)
- [Matriz de cobertura das 22 Skills](AGENT_SKILLS/SKILL_COVERAGE_MATRIX_v1.0.3.md)
- [Roteamento e dependências das Skills](AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.1.md)
- [Arquitetura de agentes, ferramentas e adaptadores](ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md)
- [Especificação da FASE B](PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md)
- [Matriz de conclusão e handoff FASE B](PHASE_B/FASE_B_COMPLETION_AND_HANDOFF_MATRIX_v1.0.0.md)
- [Governança visual por canal](PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md)
- [Referências visuais Fern](CHANNELS/FERN/REFERENCE_PLAYBOOK/README.md)
- [Biblioteca visual Global Dossiers](VISUAL_MODELS/GLOBAL_DOSSIERS_VISUAL_MODELS_LIBRARY_v1.0.2.md)
- [Dicionário Scene Plan v2](PHASE_B/SCENE_PLAN_DATA_DICTIONARY_v2.md)
- [Pacote de referência Visual Planning v2](PHASE_B/VISUAL_PLANNING_V2/VISUAL_PLANNING_WORKFLOW.md)
- [Governança de geração e animação](PHASE_B/IMAGE_GENERATION_AND_ANIMATION_GOVERNANCE_v1.0.0.md)
- [Especificação do Asset Manifest](PHASE_B/ASSET_MANIFEST_SPEC_v1.0.0.md)
- [QC de planejamento visual](PHASE_B/VISUAL_PLANNING_V2/VISUAL_PLANNING_QC.md)
- [Matriz de capacidades visuais](VISUAL_MODELS/VISUAL_MODEL_TECHNICAL_CAPABILITY_MATRIX_v1.0.0.md)
- [Governança visual por canal](PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md)
- [Registro dos modelos Global Dossiers](VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md)
- [Biblioteca Global Dossiers com cinco manuais detalhados e atlas de composição](VISUAL_MODELS/GLOBAL_DOSSIERS/README.md).
- [Governança normativa Global Dossiers v1.1.0](VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md)
- [Contratos de ferramentas](TOOL_CONTRACTS/README.md)
- [Mapeamento Visual Planning v2 → Scene Composition](TOOL_CONTRACTS/VISUAL_PLANNING_V2_TO_SCENE_COMPOSITION_MAPPING_v1.0.0.csv)
- [Validador semântico de composição](scripts/validate_scene_composition.py)
- [Schema proposto de composição de cenas v1.2.1 — não substitui o contrato B→C ativo](TOOL_CONTRACTS/SCENE_COMPOSITION_SCHEMA_v1.2.1.md)
- [Gates de capacidade dos motores FASE C](PHASE_C/ENGINE_CAPABILITY_GATES_v1.0.0.md)
- [Baseline do Production System ativo](PHASE_C/ACTIVE_PRODUCTION_SYSTEM_CAPABILITY_BASELINE_v1.0.2.md)
- [Decisão arquitetural de agentes portáveis](ARCHITECTURE/ADR_001_PORTABLE_AGENT_EXECUTION.md)
- [Adaptadores de plataforma](PLATFORM_ADAPTERS/README.md)
- [Sincronizador de Skills](scripts/sync_agent_skills.py)
- [Auditoria estática de homologação da FASE B](scripts/validate_phase_b_homologation.py)
- [Status de homologação da FASE B](PHASE_B/FASE_B_HOMOLOGATION_STATUS_v1.0.0.md)
- [Primeira sessão do Codex](DOCUMENTATION/CODEX_FIRST_SESSION_HANDOFF_v1.0.0.md)

## Core

Veja [CORE/README.md](CORE/README.md) para instalação, serviços, persistência, testes e limites atuais.

## Organização

PROJECT · DECISIONS · CORE · DOCUMENTARY_INTELLIGENCE · PHASE_A · PHASE_B · PHASE_C · PHASE_C_EXECUTION · ASSET_INTELLIGENCE · RESEARCH · VISUAL_MODELS · ENGINES · CHANNELS/GLOBAL_DOSSIERS · CHANNELS/FERN · SCHEMAS · TESTS · DOCUMENTATION · AGENT_SKILLS · TOOL_CONTRACTS · PLATFORM_ADAPTERS

O pacote original da FASE A está integralmente representado no repositório: 10/10 documentos normativos de origem, 13/13 templates e o contrato geral A/B/C, com inventário e hashes em `PHASE_A/SOURCE_PACKAGE_MANIFEST_v1.1.0.md`. A Skill da FASE A agora lista os dez documentos-fonte no bloco obrigatório de leitura inicial. A base DOCUMENTARY_INTELLIGENCE ainda não está integralmente espelhada: o repositório contém um README/digest derivado, não os 218 arquivos-fonte completos. O playbook Fern v2 completo (12 documentos) está no repositório como referência provisória, sem identidade visual aprovada. Os cinco manuais Global Dossiers foram comparados com a governança canônica, prompts originais e amostras dos sete vídeos de referência; veja `VISUAL_MODELS/GLOBAL_DOSSIERS/REFERENCE_COMPARATIVE_AUDIT_v1.0.0.md`. O inventário audiovisual foi atualizado para v1.1.0.

Git armazena código, contratos, documentação, manifests, índices e metadados. Vídeos, renders, datasets e assets pesados ficam em armazenamento/entrega de arquivos. O pacote final poderá ser entregue em ZIP.
