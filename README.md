# DOCUMENTARY_CHANNELS

Plataforma modular de inteligência e produção documental para múltiplos canais, com núcleo editorial compartilhado e identidades audiovisuais independentes.

## Arquitetura
- Etapa 1 — [Baseline arquitetural consolidado](ARCHITECTURE/ETAPA_1_ARQUITETURA_CONSOLIDADA.md).
- Etapa 2 — [Núcleo de inteligência implementado](ARCHITECTURE/ETAPA_2_CORE_IMPLEMENTADO.md).

## Princípio central
A inteligência deve compreender o que precisa ser mostrado, por que precisa ser mostrado, onde encontrar ou como produzir essa representação audiovisual e qual motor é adequado para transformá-la em uma narrativa coerente.

## Fases
- **FASE A — Produção Editorial:** pauta, pesquisa, evidências, roteiro, narração, SEO e aprovação editorial.
- **FASE B — Inteligência e Direção Visual:** interpretação da narração, modelo visual, pesquisa de assets, storyboard, composição, movimento, continuidade e handoff.
- **FASE C — Execução Técnica:** importação, validação, timeline, composição, animação, render, exportação e QC técnico.

As fases colaboram, mas preservam autoridade, contratos e gates próprios. A narração aprovada é imutável durante a montagem.

## Canais
- Global Dossiers
- Fern Channel

## Estado do projeto
- **Etapa 1:** concluída — baseline arquitetural.
- **Etapa 2:** concluída — núcleo-base, persistência, histórico, estados, gates, registry, workspace e adapter Vox B→C v1.1.0 candidato.
- **Etapa 3:** em execução — adapters A→B e B→C implementados em baseline e 28 testes Windows/Ubuntu aprovados; pendente pacote real aprovado, testes de integração de episódio e conexão completa dos motores.
- **Homologação geral:** reservada para o final do projeto, após integração A/B/C e motores.

## Core
Veja [CORE/README.md](CORE/README.md) para instalação, serviços, persistência, testes e limites atuais.

## Organização planejada
CORE · PHASE_A · PHASE_B · PHASE_C · ASSET_INTELLIGENCE · VISUAL_MODELS · ENGINES · CHANNELS · SCHEMAS · TESTS · RESEARCH · DOCUMENTATION

Git armazena código, contratos, documentação, manifests, índices e metadados. Vídeos, renders, datasets e assets pesados ficam em armazenamento/entrega de arquivos. O pacote final poderá ser entregue em ZIP.