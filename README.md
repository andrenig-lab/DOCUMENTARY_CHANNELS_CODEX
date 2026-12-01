# DOCUMENTARY_CHANNELS

Plataforma modular de inteligência e produção documental para múltiplos canais, com núcleo editorial compartilhado e identidades audiovisuais independentes.

## Princípio central

A inteligência deve compreender o que precisa ser mostrado, por que precisa ser mostrado, onde encontrar ou como produzir essa representação audiovisual e qual motor é adequado para transformá-la em uma narrativa coerente.

## Fases

- **FASE A — Produção Editorial:** pauta, pesquisa, evidências, roteiro, narração, SEO e aprovação editorial.
- **FASE B — Inteligência e Direção Visual:** interpretação da narração, modelo visual, pesquisa de assets, storyboard, composição, movimento, continuidade e handoff.
- **FASE C — Execução Técnica:** importação, validação, timeline, composição, animação, render, exportação e QC.

As fases colaboram, mas preservam autoridade, contratos e gates próprios. A narração aprovada é imutável durante a montagem.

## Canais

- Global Dossiers
- Fern Channel

Cada canal mantém identidade audiovisual, manual visual e configuração de produção próprios. Regras editoriais e infraestrutura podem ser compartilhadas sem misturar identidades.

## Modelos visuais oficiais

1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

Um único modelo é escolhido e bloqueado por episódio. FLAT VECTOR 2D é um módulo de MIXED MEDIA MOTION GRAPHICS, não um sexto modelo.

## Estado do projeto — 2026-12-01

- **Etapa 1:** baseline arquitetural consolidado.
- **Etapa 2:** Core-base implementado: entidades, persistência, eventos, estados, gates, workspace, hashes e serviços.
- **Etapa 3 — integração de contratos/adapters:** implementação-base concluída e registrada nos commits `b3904d3` e `73744d6`; testes Windows/Ubuntu reportados para a integração-base.
- **FASE C — integração sintética:** demonstrada até a validação do plano de composição com fixture de teste; nenhum render foi executado nessa auditoria.
- **Homologação de produção:** PENDENTE — pacote B→C real aprovado, execução no Windows de produção, render, inspeção audiovisual e QC.
- **Arquitetura portátil de agentes e Skills:** em desenvolvimento nesta branch; ainda não homologada em Codex, Claude Code ou Antigravity.

Não confundir implementação de código, testes de contrato, integração sintética, execução local e homologação de episódio real. Cada estado exige evidência própria.

## Arquitetura de agentes e Skills

O repositório é a fonte canônica de conhecimento, contratos, código e Skills. Codex, Claude Code, Antigravity e futuros agentes são operadores substituíveis.

- [Contrato de operação dos agentes](AGENTS.md)
- [Arquitetura de Skills portáveis](AGENT_SKILLS/README.md)
- [Arquitetura de agentes, ferramentas e adaptadores](ARCHITECTURE/PORTABLE_AGENT_AND_TOOL_ARCHITECTURE_v1.0.0.md)
- [Registro dos cinco modelos visuais](VISUAL_MODELS/VISUAL_MODEL_REGISTRY_v1.0.0.md)
- [Adaptadores de plataforma](PLATFORM_ADAPTERS/README.md)

## Core

Veja [CORE/README.md](CORE/README.md) para instalação, serviços, persistência, testes e limites atuais.

## Organização

CORE · PHASE_A · PHASE_B · PHASE_C · ASSET_INTELLIGENCE · VISUAL_MODELS · ENGINES · CHANNELS · SCHEMAS · TESTS · RESEARCH · DOCUMENTATION · AGENT_SKILLS · PLATFORM_ADAPTERS

Git armazena código, contratos, documentação, manifests, índices e metadados. Vídeos, renders, datasets e assets pesados ficam em armazenamento/entrega de arquivos. O pacote final poderá ser entregue em ZIP.
