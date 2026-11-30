# ETAPA 2 — Núcleo de Inteligência Implementado

**Versão de referência:** Core v0.1.0 · Schemas Core v1.0.0  
**Data:** 30/11/2026  
**Status:** implementação-base concluída; integração operacional A/B/C permanece para a Etapa 3.

## 1. Entrega implementada

### Modelo canônico
Registros tipados para:
Channel, Episode, EditorialPackage, VisualPlan, Beat, Scene, Source, Asset, ArtifactRef, Approval, EditorialQuery, EngineRequirement, Execution, Render, QCReport e Event.

### Persistência e memória operacional
- Snapshots JSON por entidade.
- Event log append-only em JSONL, com flush/fsync.
- Versões em registros mutáveis de episódio e consulta editorial.
- Recuperação de snapshot de episódio a partir do histórico de eventos.
- Workspace por canal/episódio, com diretórios por fase.
- Escrita atômica de JSON e hashes SHA-256.
- Preservação de referências e arquivos originais.

### Governança de estado e decisões
- State machine explícita para episódio, asset, execução e consulta editorial.
- Transições inválidas bloqueadas.
- Aprovação humana registrada com alvo, ator, decisão, data e justificativa.
- Consulta formal entre fases: abertura, resposta e encerramento, sempre associada aos IDs afetados.
- Gates A→B e B→C, sem promover estados automaticamente.

### Contratos
- Schemas JSON Schema Draft 2020-12 versionados para entidades centrais.
- Envelope A→B alinhado ao contrato geral DOCUMENTARY_CHANNELS v1.1.0.
- Gate A→B aceita pacote editorial APPROVED_FOR_PHASE_B. Se o áudio ainda não estiver bloqueado, permite planejamento semântico, mas impede fechamento temporal e handoff B→C.
- Gate B→C exige direção visual aprovada, modelo bloqueado, áudio imutável com SHA-256/duração, scene plan completo, aprovações de assets e revisão de direitos.
- Adapter de intake Vox B→C v1.1.0 candidato, com validação de manifesto, CSVs, IDs, caminhos, hashes, aprovações, timebase e limites temporais.
- Campos desconhecidos dos CSVs e arquivos de origem são preservados; importar não significa interpretar ou executar.

### Registry de motores
- Registry persistente por JSON.
- Capabilities separadas de presença de executável.
- Status VERIFIED/UNVERIFIED/UNAVAILABLE/DEPRECATED.
- Seleção determinística por capacidades e teto de custo.
- Nenhum fallback silencioso quando não existe motor verificado compatível.

## 2. Testes

GitHub Actions, Python 3.12:
- 18 testes unitários passaram.
- Cobertura: registros, validação, áudio bloqueado, transições, event log, workspace, recuperação, capability registry, custo, path traversal, gates, consulta editorial, schemas e importer Vox.
- Workflow configurado em .github/workflows/core-tests.yml.

Este resultado confirma a execução do conjunto unitário no runner Linux. Não substitui a auditoria final, a execução no Windows do usuário, nem a homologação com pacote audiovisual real.

## 3. Limites conhecidos

1. O contrato geral A/B/C v1.1.0 não fornece schema JSON completo do pacote editorial A→B. O core valida envelope e requisitos descritos, preservando payload original; não inventa campos internos ausentes.
2. O contrato Vox B→C v1.1.0 é candidato e requer teste com ZIP real. O importer não substitui ainda o preflight/importer da FASE C.
3. O Visual Planning System v2.0.0 contém campos semânticos avançados. O adapter preserva colunas e arquivos desconhecidos, mas ainda não interpreta/executa todas as especificações de composição, câmera, movimento, animação, continuidade e evidência.
4. A recuperação automática implementada cobre snapshot de episódio; recuperação transacional de todos os tipos de entidade ainda não está concluída.
5. Persistência é local e single-process; não há locking multi-processo, banco de dados remoto, workers ou execução distribuída.
6. UI/workspace visual e integrações de motores permanecem fora desta etapa.
7. O registry reflete somente capabilities documentadas e verificadas no escopo atual da FASE C; engines marcados UNVERIFIED são candidatos, não integrações prontas.

## 4. Critério de conclusão da Etapa 2

A fundação de contexto, entidades, estado, histórico, versionamento, consultas entre fases, gates, workspace, retomada básica, schemas e registry de capacidades está implementada e coberta pelos testes unitários.

**Etapa 2 concluída como núcleo-base.** A Etapa 3 deverá conectar os contratos e adapters às implementações reais das FASES A, B e C, preservando as limitações listadas. A homologação geral continua reservada ao final do projeto.
