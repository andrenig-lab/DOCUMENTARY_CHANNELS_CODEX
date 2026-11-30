# Core de Inteligência — implementação inicial

Pacote Python sem dependências externas para fornecer a fundação persistente do DOCUMENTARY_CHANNELS.

## Componentes
- documentary_core.models: registros canônicos e serialização.
- documentary_core.states: transições explícitas por domínio.
- documentary_core.event_store: log append-only para eventos.
- documentary_core.workspace: estrutura persistente por canal/episódio e gravação atômica.
- documentary_core.capabilities: registry de motores e seleção sem fallback silencioso.
- documentary_core.validation: validações estruturais mínimas.

## Requisitos
Python 3.11 ou superior. Somente biblioteca padrão.

## Testes
Na pasta CORE:
python -m unittest discover -s tests -v

## Estado
Núcleo inicial implementado. Ainda não é integração completa com FASE A/B/C, nem homologação de produção. Os adapters e schemas específicos serão ligados nas etapas seguintes.