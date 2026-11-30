# Core de Inteligência — implementação da Etapa 2

Pacote Python sem dependências externas que fornece a fundação persistente do DOCUMENTARY_CHANNELS.

## Componentes
- documentary_core.models: registros canônicos de canal, episódio, pacotes editorial/visual, beats, cenas, fontes, assets, artefatos, aprovações, consultas editoriais, requisitos, execuções, renders, QC e eventos.
- documentary_core.states: transições explícitas para episódio, asset e execução.
- documentary_core.event_store: log append-only JSONL, com flush e fsync.
- documentary_core.service: criação de canais/episódios, transições auditáveis, registro de entidades/artefatos/aprovações/handoffs, consultas formais entre fases e recuperação de snapshot do episódio pelo histórico.
- documentary_core.workspace: workspace por episódio, gravação JSON atômica e SHA-256.
- documentary_core.capabilities: registry persistente de motores e seleção determinística sem fallback silencioso, com limite de custo.
- documentary_core.handoff: gates explícitos A→B e B→C.
- documentary_core.adapters.vox_bc_v1_1: intake/validação do pacote Vox B→C v1.1.0 candidato.
- documentary_core.validation: validações estruturais, hash, áudio bloqueado e segurança de caminhos.

## Requisitos e instalação
Python 3.11 ou superior. Nenhuma dependência de runtime.

A partir desta pasta:
python -m pip install -e .
python -m unittest discover -s tests -v

## Persistência
- records/: snapshots JSON por entidade.
- events/event_log.jsonl: histórico append-only.
- channels/<channel>/episodes/<episode>/: workspace com diretórios por fase.
- engines/registry/engines.json: catálogo de capabilities com status de verificação.

## Regras importantes
- Transições inválidas são recusadas.
- Aprovação é explícita e registrada como evento.
- O áudio bloqueado exige ID, SHA-256 e duração medida.
- Seleção de motor considera status VERIFIED por padrão e respeita teto de custo.
- Se nenhuma ferramenta verificada cumprir os requisitos, a seleção falha; não existe fallback silencioso.
- Handoffs inválidos são bloqueados; A→B pode iniciar planejamento sem áudio final, mas B→C exige áudio bloqueado e fingerprint.
- Arquivos importados não são considerados interpretados automaticamente.

## Testes automatizados
GitHub Actions executou **28 testes com sucesso em Python 3.12 no Windows e Ubuntu** (run 46534597004), incluindo persistência, recuperação, gates, schemas, segurança de paths, adapters A→B, Visual Planning v2 e importer Vox B→C. Isso é teste unitário/contrato em runners limpos; não equivale a homologação de produção, FFmpeg/GPU ou episódio real.

## Limites atuais
O core é a fundação de coordenação, não a operação A/B/C completa. Ainda faltam: integração de todos os campos dos contratos A/B/C; adapter editorial A→B baseado em schema oficial completo (não disponível no pacote-fonte); execução multi-processo/distribuída; UI de workspace; workers; migrations; interpretação semântica de todos os campos avançados de Visual Planning v2.0.0; integração efetiva e homologação dos motores visuais.