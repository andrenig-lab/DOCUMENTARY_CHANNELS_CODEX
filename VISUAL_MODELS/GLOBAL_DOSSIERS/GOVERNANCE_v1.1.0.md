# VOX MODEL GOVERNANCE STANDARD
**Versão:** 1.1.0  
**Escopo:** FASE B — Direção Visual / Global Dossiers  
**Status:** normativo

## 1. Catálogo fechado

Exatamente cinco modelos: `ARCHIVAL_INVESTIGATION`, `CARTOGRAPHIC_EDITORIAL`, `PAPER_COLLAGE_DOCUMENTARY`, `MIXED_MEDIA_MOTION_GRAPHICS`, `CINEMATIC_PAPER_DIORAMA`.

`FLAT_VECTOR_2D` é módulo interno exclusivo de `MIXED_MEDIA_MOTION_GRAPHICS`; nunca é sexto modelo.

## 2. Bloqueio por episódio

Selecionar pela lógica explicativa dominante durante o intake do novo episódio, antes da descoberta de temas. O usuário escolhe um dos cinco modelos; o orquestrador registra o ID canônico em `episode_config.json`. A FASE B valida e aplica esse lock, não reescolhe silenciosamente. Se o tema escolhido parecer incompatível, apresentar a incompatibilidade e solicitar decisão explícita do usuário antes de alterar o lock. Repetir o mesmo `visual_model_id` em todas as cenas. Não trocar de modelo no meio do episódio. Tipos de assets podem aparecer subordinados à gramática dominante.

## 3. Regras universais

- Narração/áudio aprovados são autoridade; não cortar, acelerar, esticar, reordenar ou reescrever.
- Timestamps locais: `CHAPTER_LOCAL_SECONDS`; offsets globais derivados das durações reais dos capítulos anteriores.
- Sem quotas de cenas, imagens ou animações; `HOLD` é válido.
- Clipe generativo máximo de 5 segundos por geração.
- A geração de stills é image-first: Text-to-Image, seguida de revisão/aprovação humana quando o still for usado em produção. Text-to-Video não é permitido.
- O método de movimento é escolhido por cena conforme a gramática visual e o resultado necessário: HOLD, animação procedural/código 2D, composição 2.5D, 3D real, composição híbrida ou Image-to-Video seletivo.
- A aprovação explícita da imagem-base é pré-requisito apenas para solicitar/gerar Image-to-Video. Ela não bloqueia o planejamento de movimento procedural/2.5D/3D nem substitui a aprovação do plano visual e a verificação técnica da FASE C.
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


## 7. Separação de canal

Este padrão aplica-se somente ao Global Dossiers. A identidade visual Fern permanece NÃO DEFINIDA / NÃO APROVADA. As quatro famílias do playbook Fern são observações de referência, não modelos nem autorização de produção. Não aplicar o catálogo Global Dossiers ao Fern e não iniciar produção visual Fern antes de definição e aprovação próprias.
