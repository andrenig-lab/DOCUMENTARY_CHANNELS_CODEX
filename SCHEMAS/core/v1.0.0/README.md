# Core schemas v1.0.0

Schemas JSON Schema Draft 2020-12 para registros básicos do núcleo: Channel, Episode, ArtifactRef, Approval e Event.

## Política de evolução
- Alteração incompatível exige nova versão major.
- Campo opcional adicionado de forma compatível pode incrementar minor.
- Correção documental/semântica sem mudança de contrato pode incrementar patch.
- Não remover campos nem reinterpretar estados sem migration explícita.
- Payloads específicos de A, B e C ficam em schemas próprios e não devem ser comprimidos em um objeto genérico.

## Limite
Esta versão define registros centrais, não substitui os contratos A→B e B→C nem pretende validar todo o pacote editorial/visual.