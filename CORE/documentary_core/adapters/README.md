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

## Semântica importante
Importar ou preservar um campo não significa interpretá-lo ou executá-lo. Cada capacidade precisa de implementação e teste próprios. O adapter não autoriza render, não aprova conteúdo e não altera áudio.
