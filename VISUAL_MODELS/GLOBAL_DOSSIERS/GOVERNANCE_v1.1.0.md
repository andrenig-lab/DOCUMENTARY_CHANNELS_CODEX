# VOX MODEL GOVERNANCE STANDARD
**Versão:** 1.1.0  
**Escopo:** FASE B — Direção Visual / Global Dossiers  
**Status:** normativo

## 1. Catálogo fechado

Exatamente cinco modelos: `ARCHIVAL_INVESTIGATION`, `CARTOGRAPHIC_EDITORIAL`, `PAPER_COLLAGE_DOCUMENTARY`, `MIXED_MEDIA_MOTION_GRAPHICS`, `CINEMATIC_PAPER_DIORAMA`.

`FLAT_VECTOR_2D` é módulo interno exclusivo de `MIXED_MEDIA_MOTION_GRAPHICS`; nunca é sexto modelo.

## 2. Bloqueio por episódio

Selecionar pela lógica explicativa dominante. Registrar o ID canônico em `episode_config.json`. Repetir o mesmo `visual_model_id` em todas as cenas. Não trocar de modelo no meio do episódio. Tipos de assets podem aparecer subordinados à gramática dominante.

## 3. Regras universais

- Narração/áudio aprovados são autoridade; não cortar, acelerar, esticar, reordenar ou reescrever.
- Timestamps locais: `CHAPTER_LOCAL_SECONDS`; offsets globais derivados das durações reais dos capítulos anteriores.
- Sem quotas de cenas, imagens ou animações; `HOLD` é válido.
- Clipe generativo máximo de 5 segundos por geração.
- Não produzir prompt de animação antes da aprovação explícita da imagem-base.
- Aprovação de imagem e aprovação de animação são gates independentes.
- Movimento tem função narrativa; evitar repetição mecânica e cortes de conteúdo.
- Não apresentar reconstrução/IA como arquivo autêntico.
- Texto, números, nomes, datas, mapas e dados críticos devem ser verificados e controlados.

## 4. Estados e gates

Imagem: `NOT_STARTED`, `PENDING_RESEARCH`, `READY_FOR_PROMPT`, `PROMPTED`, `GENERATED`, `PENDING_REVIEW`, `APPROVED`, `REVISION_REQUIRED`, `REJECTED`, `BLOCKED`, `SUPERSEDED`.

Animação: `NOT_STARTED`, `PROMPTED`, `GENERATED`, `PENDING_REVIEW`, `APPROVED`, `REVISION_REQUIRED`, `REJECTED`, `BLOCKED`, `SUPERSEDED`.

Nenhum sistema promove automaticamente `PENDING_REVIEW` para `APPROVED`. Alterar uma imagem aprovada invalida sua aprovação para a nova versão. Animação deve apontar para a versão exata da imagem aprovada.

## 5. Registros mínimos por cena

IDs de episódio/capítulo/cena/ativo; timestamps locais; trecho exato; função visual; claim/source IDs; modelo; composição; proveniência/licença; texto; movimento/HOLD; transição; continuidade; versão e status de aprovação da imagem e da animação.

## 6. Precedência

1. Decisões explícitas mais recentes do usuário e arquitetura DOCUMENTARY_CHANNELS.
2. Este padrão e o catálogo canônico de cinco modelos.
3. Manual individual do modelo selecionado.
4. Atlas de composição e biblioteca de movimento.
5. Templates e exemplos históricos.

Materiais de seis modelos são legado e não definem o catálogo atual.
