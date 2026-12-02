# Camera, Motion and Rhythm Rules

## Princípio

Movimento deve acrescentar informação, revelar hierarquia, orientar atenção ou conectar ideias. Movimento sem função é ruído.

## Vocabulário

`HOLD`, `PUSH_IN`, `PULL_OUT`, `PAN`, `TILT`, `TRACK`, `PARALLAX`, `LAYER_REVEAL`, `MAP_TRAVEL`, `DOCUMENT_REVEAL`, `COUNTER_BUILD`, `LINE_DRAW`, `OBJECT_MOVE`, `CUT`, `MATCH_CUT`.

Usar somente quando compatível com o modelo e com a capacidade técnica conhecida.

## Regras

- Não repetir automaticamente o mesmo movimento em cenas consecutivas.
- Não usar zoom para preencher duração. Não cortar informação importante nas bordas.
- Definir enquadramento inicial, ação, enquadramento final e ponto de repouso.
- Movimentos de câmera e movimentos de elementos devem ser especificados separadamente.
- Não prometer 3D/parallax se a imagem não tiver separação de camadas ou se a FASE C não suportar o efeito.
- Clipes generativos: máximo 5 segundos por clipe. Para duração maior, usar HOLD, corte ou clipes distintos com continuidade planejada.
- HOLD é preferível a animação artificial quando a imagem já comunica a informação.
- Prompts de animação permanecem bloqueados até a aprovação da imagem-base.

## Plano de movimento por cena

Registrar: motivo, elemento que se move, câmera, direção, amplitude, duração, easing, estado inicial/final, restrições, áudio (sem alterar a narração), transição e fallback estático.
