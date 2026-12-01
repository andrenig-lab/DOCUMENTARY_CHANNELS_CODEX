# CONTRATO DE ENTREGA VOX → AI GEEK PYTHON REA

**Versão do pacote Vox:** 1.1.0  
**Catálogo:** 1.0.2  
**Pré-validador-alvo:** AI GEEK Python REA v0.2.2  
**Status:** contrato operacional candidato; requer teste com entrega real.

## 1. Estrutura da entrega

```text
VOX_DELIVERY_[EPISODE_ID]/
  delivery_manifest.json
  narration/
    chapter_001.wav
    chapter_002.wav
  planning/
    scene_plan.csv
    asset_manifest.csv
    transcript_timestamps.csv
    approval_log.csv
    continuity_bible.csv
    source_register.csv
  assets/
    images/
    videos/
    maps/
    graphics/
  prompts/
    image/
    animation/
  reports/
    visual_qc.csv
```

## 2. Campos exigidos pelo pré-validador v0.2.2

`delivery_manifest.json`:
- `schema_version`
- `project_id`
- `episode_id`
- `visual_model_id`
- `chapters` (lista com `chapter_id`, `audio_path`, `duration_seconds`; `audio_sha256` recomendado)
- `scene_plan_path`
- `asset_manifest_path`
- `transcript_path`
- `delivery_status`

`scene_plan.csv` deve conter:
`scene_id,chapter_id,sequence,start_time,end_time,narration_text_exact,visual_function,visual_model_id,approval_status`

`asset_manifest.csv` deve conter:
`asset_id,scene_id,asset_type,relative_path,approval_status,sha256`

`transcript_timestamps.csv` deve conter:
`chapter_id,segment_id,start_time,end_time,text_exact`

## 3. Base temporal canônica

`timestamp_basis = CHAPTER_LOCAL_SECONDS`.
- `start_time` e `end_time` em `scene_plan.csv` e `transcript_timestamps.csv` são segundos decimais a partir do início do áudio do respectivo `chapter_id`.
- `chapter_id` liga cada cena ao arquivo de áudio correspondente.
- `chapters[].duration_seconds` é a duração medida do arquivo de áudio, não estimativa de roteiro.
- `chapters[].episode_offset_seconds` registra o início do capítulo na sequência global, calculado pela soma das durações reais anteriores, sem modificar áudio.
- Os tempos de cena devem estar dentro de `0 <= start_time < end_time <= duration_seconds` do capítulo. O pré-validador v0.2.2 atual não faz esta verificação; ela é requisito de QC Vox e de futura atualização do importador.
- Não usar timecode `HH:MM:SS:FF` nos CSVs atuais. Converter para segundos decimais somente a partir de timestamps verificados no áudio.

## 4. Identidade visual

`visual_model_id` deve ser um dos cinco IDs oficiais. Todas as linhas do scene plan devem repetir o mesmo ID do episódio. `visual_module_ids` pode conter `FLAT_VECTOR_2D` somente quando o modelo for `MIXED_MEDIA_MOTION_GRAPHICS`.

## 5. Estados

`delivery_status`: `draft`, `in_review`, `approved`.
Para pré-validação final v0.2.2, usar `approved`. Cena e asset devem ter `approval_status = approved`. O approval log registra quem aprovou e quando.

## 6. Integridade

- Todos os caminhos são relativos à raiz da entrega.
- Não usar `..`, caminhos absolutos ou links externos como substitutos de arquivos necessários.
- Calcular SHA-256 para assets locais; calcular também para áudio quando possível.
- `asset_id` e `scene_id` são únicos.
- Cada asset deve referenciar uma cena existente.
- Cada cena deve referenciar um capítulo existente.
- O manifesto aponta para os três CSVs.
- Assets externos não incorporados devem ser registrados no source register e marcados como referência externa, não como arquivo local pronto para render.

## 7. Limites de v0.2.2

O pré-validador atual verifica estrutura, existência, IDs, hashes e identidade visual. Ele não valida JSON Schema, duração real do áudio, timebase, sobreposição/gap entre cenas, correspondência literal com waveform/transcrição, codec, resolução, fps, licenças nem renderização. Não declarar esses itens como verificados pelo preflight.

## 8. Relação com o exporter do DOCUMENTARY_CHANNELS

Este documento preserva a especificação candidata original Vox v1.1.0. O exporter implementado no DOCUMENTARY_CHANNELS adiciona validações e proveniência, mas não transforma este contrato em um contrato oficialmente homologado para episódio real.

- O contrato v1.1.0 é a referência mínima de entrega B→C.
- O exporter v1.1.0 é uma implementação de empacotamento e validação sintética compatível com o subset documentado.
- Campos adicionais, sidecars, relações N:N e especificações estruturadas devem ser tratados como extensões versionadas e não como parte do contrato mínimo, salvo aprovação formal.
- A integração sintética chegou a `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED`; não houve render nem homologação de episódio real.
