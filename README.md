# DOCUMENTARY_CHANNELS

Plataforma modular de inteligência e produção documental para múltiplos canais, com núcleo editorial compartilhado e identidades audiovisuais independentes.

## Princípio central

A inteligência deve compreender o que precisa ser mostrado, por que precisa ser mostrado, onde encontrar ou como produzir essa representação audiovisual e qual motor é adequado para transformá-la em uma narrativa coerente.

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

## Arquitetura de agentes e Skills

O repositório é a fonte canônica de conhecimento, contratos, código e Skills. Codex, Claude Code, Antigravity e futuros agentes são operadores substituíveis.

- [Contrato de operação dos agentes](AGENTS.md)
- [Arquitetura de Skills portáveis](AGENT_SKILLS/README.md)
- [Padrão de conclusão das Skills](AGENT_SKILLS/SKILL_COMPLETION_STANDARD_v1.0.0.md)
- [Matriz de cobertura das 22 Skills](AGENT_SKILLS/SKILL_COVERAGE_MATRIX_v1.0.0.md)
- [Roteamento e dependências das Skills](AGENT_SKILLS/SKILL_ROUTING_AND_DEPENDENCY_MAP_v1.0.0.md)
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
- [Biblioteca consolidada e atlas de composição Global Dossiers](VISUAL_MODELS/GLOBAL_DOSSIERS/README.md) — os manuais atuais são referências resumidas; a expansão dos manuais completos permanece na auditoria.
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

CORE · PHASE_B · PHASE_C · PHASE_C_EXECUTION · VISUAL_MODELS · ENGINES · CHANNELS · SCHEMAS · TESTS · DOCUMENTATION · AGENT_SKILLS · TOOL_CONTRACTS · PLATFORM_ADAPTERS

`PHASE_A`, `DOCUMENTARY_INTELLIGENCE`, `ASSET_INTELLIGENCE`, `RESEARCH` e `CHANNELS/GLOBAL_DOSSIERS` são dependências previstas na arquitetura, mas ainda não estão completas nesta branch; estão registradas como lacunas de reconciliação, não como diretórios já entregues.

Git armazena código, contratos, documentação, manifests, índices e metadados. Vídeos, renders, datasets e assets pesados ficam em armazenamento/entrega de arquivos. O pacote final poderá ser entregue em ZIP.
