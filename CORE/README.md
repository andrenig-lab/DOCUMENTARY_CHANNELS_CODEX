# Core de Inteligência — implementação da Etapa 2

Pacote Python sem dependências externas que fornece a fundação persistente do DOCUMENTARY_CHANNELS.

## Componentes
- documentary_core.models: registros canônicos de canal, episódio, pacotes editorial/visual, beats, cenas, fontes, assets, artefatos, aprovações, requisitos, execuções, renders, QC e eventos.
- documentary_core.states: transições explícitas por domínio.
- documentary_core.event_store: log append-only JSONL, com flush e fsync.
- documentary_core.service: criação de canais/episódios, transições auditáveis, registro de artefatos/aprovações e recuperação de snapshot pelo histórico.
- documentary_core.workspace: workspace por episódio, gravação JSON atômica e SHA-256.
- documentary_core.capabilities: registry persistente de motores e seleção determinística sem fallback silencioso.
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
- Seleção de motor só considera status VERIFIED por padrão.
- Se nenhuma ferramenta verificada cumprir os requisitos, a seleção falha; não existe fallback silencioso.
- Arquivos importados não são considerados interpretados automaticamente.

## Limites atuais
Este core não é ainda o orquestrador completo de A/B/C. Não contém os adapters finais dos contratos editoriais/visuais, sincronização multi-processo, UI de workspace, workers, execução distribuída, migrações automáticas ou integração efetiva com todos os motores. Essas integrações exigem mapeamento de contratos e testes específicos.

Os testes unitários estão definidos no repositório, mas a execução e homologação geral ainda não foram realizadas nesta etapa.