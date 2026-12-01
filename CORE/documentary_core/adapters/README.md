# Adapters do Core

## A→B — DOCUMENTARY_CHANNELS v1.1.0
- Módulo: `editorial_a_b_v1_1.py`
- Entrada: payload JSON original que cumpre o gate A→B do contrato geral.
- Saída: envelope de rastreabilidade + cópia integral do payload original.
- Não normaliza nem inventa estruturas internas não definidas pelo contrato.

## B→C — Visual Planning v2.0.0
- Módulo: `visual_planning_v2.py`
- Mapeamentos: tempos locais para `start_time/end_time`; `model_id` para `visual_model_id`; aprovação de imagem para `approval_status`.
- Preserva colunas avançadas e marca explicitamente que não são todas executadas.
- Valida modelo único por episódio, base temporal local, intervalos e referências de assets.

## B→C — Vox Delivery v1.1.0
- Módulo: `vox_bc_v1_1.py`
- Faz extração segura, valida manifesto/CSVs, paths, IDs, áudio, hashes, aprovações e arquivos.
- Quando a fonte Visual Planning v2 estiver presente, compara o plano original com o CSV normalizado de entrega.
- O contrato v1.1.0 é candidato e continua exigindo pacote real aprovado para homologação.

## Exportador FASE B → B-C Vox v1.0.0
- Módulo: `vox_bc_export.py`
- Entrada: pacote Visual Planning v2.0.0, manifestos de assets, transcrição com segmentos explicitamente associados às cenas, registros de aprovação/proveniência, WAVs finais e configuração dos gates.
- Saída: ZIP normalizado B→C com manifesto, plano normalizado e fonte v2 preservada, assets e áudios copiados sem transformação, relações N:N, hashes e auditoria.
- Modo dry-run: valida sem escrever arquivos.
- Falha fechado quando faltam aprovações, hashes, direitos verificados, áudio WAV, timestamps, segmentos de narração ou correspondência textual.
- Não gera aprovações, não edita áudio, não inventa timestamps, não converte prosa de animação em comandos e não renderiza.
- Fixtures de teste são marcados como sintéticos e nunca como episódio real aprovado.

## Semântica importante
Importar ou preservar um campo não significa interpretá-lo ou executá-lo. Cada capacidade precisa de implementação e teste próprios. O adapter não autoriza render, não aprova conteúdo e não altera áudio.

## B→C — Structured Scene Visual Specs v1.0.0
- Módulo: scene_visual_specs_v1_0.py.
- Converte o sidecar aprovado em arquivos nativos visual_specs/SCENE_ID.json e mapping JSON consumido pelo Execution Core.
- Preserva layers/camera/transition/text e normaliza keyframes de câmera/camada para a lista nativa com target explícito.
- Valida proveniência, cena/capítulo/tempo/modelo e asset-to-scene links; requer validação prévia do schema e do handoff.
- Resultado: RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED; não cria comandos de renderer nem aprova capacidades.
