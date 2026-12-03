# Contrato geral FASE A → B → C — v1.2.0

**Status:** candidato versionado para o gate obrigatório WhisperX. Preserva a autoridade A/B/C e complementa, sem reescrever, `CONTRATO_GERAL_A_B_C_v1.1.0.md`.

## Autoridade por fase

- **FASE A** conserva autoridade editorial: texto, evidências, roteiro, narração/áudio aprovado, SEO e decisões sobre divergências entre roteiro e áudio.
- **FASE B** conserva autoridade visual: direção, cenas, prompts, ativos, continuidade e aprovação visual.
- **FASE C** executa tecnicamente apenas o pacote aprovado e não reescreve nem altera a narração.
- **CORE** valida proveniência, hashes, gates e rastreabilidade entre fases.

O operador técnico da FASE C executa o processamento WhisperX do áudio recebido como pré-requisito técnico anterior ao início do planejamento visual. Esse gate antecipado não inicia montagem/render da FASE C nem transfere para C a autoridade editorial: FASE A continua responsável por aprovar a narração e decidir divergências textuais.

## Gate obrigatório antes de FASE B

FASE B só começa quando o áudio final aprovado foi recebido e bloqueado contra alterações e o gate `scripts/validate_whisperx_alignment.py` retorna `READY_FOR_PHASE_B` para o episódio e a versão exatos. A análise deve transcrever o áudio recebido com WhisperX, alinhar cada palavra reconhecida ao próprio áudio e comparar o texto reconhecido com o texto aprovado pela FASE A. Não alinhar o texto do roteiro como se fosse transcrição.

O pacote `SCHEMAS/audio/v1.0.0/whisperx-alignment-package.schema.json` mantém os hashes do áudio, script, transcrição, alinhamento e comparação. Timestamp ausente não pode ser inventado: palavra sem alinhamento mantém `start/end=null`, e qualquer alinhamento incompleto bloqueia o gate. Divergência substantiva entre roteiro e áudio exige decisão humana explícita. A pode aprovar correspondência, aceitar o áudio como está vinculando uma nova referência textual aprovada por A, pedir regeneração de áudio ou devolver à A. Nenhuma opção altera automaticamente o áudio ou roteiro já aprovado.

Alteração de qualquer áudio invalida os hashes e o pacote de alinhamento anterior; WhisperX e a decisão editorial devem ser refeitos para os novos bytes antes de liberar B.

## Handoff A→B

O contrato `1.2.0` requer todos os áudios finais aprovados, hash SHA-256 por capítulo, duração medida, versão/hash do script aprovado e referência ao pacote WhisperX liberado. A validação é contra arquivos existentes em `episode_root`, e não apenas contra campos JSON. O validador rejeita pacote ausente, outro episódio/script, hash divergente, conjunto incompleto de capítulos, palavra sem timestamp, artefato alterado, divergência não resolvida ou aprovação ausente.

## Handoff B→C e imutabilidade

B→C transporta a mesma referência e os mesmos bytes do pacote WhisperX e revalida os hashes contra os áudios entregues. C consome a transcrição/alinhamento e o áudio recebidos, sem executar um novo gate editorial nem recalibrar a narração. Qualquer alteração posterior do áudio invalida o pacote e exige retorno à A/B para nova aprovação e planejamento visual.

## Estados de evidência

O gate de código e seus testes sintéticos comprovam validação estrutural/criptográfica; não comprovam execução de transcrição em áudio real. Registrar execução, versões WhisperX/modelo, parâmetros, datas e decisões humanas no pacote. Usar `VERIFIED`, `PENDING`, `BLOCKED` e `NOT_TESTED` somente conforme evidência observada.
