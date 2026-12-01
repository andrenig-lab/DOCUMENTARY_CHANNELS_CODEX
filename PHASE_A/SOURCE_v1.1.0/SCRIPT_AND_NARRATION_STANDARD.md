# SCRIPT & NARRATION STANDARD
**v1.1.0**

## Roteiro
- Escrever para ser ouvido, não apenas lido.
- Frases claras e ritmo oral natural.
- Explicar termos antes de exigir que o público os acompanhe.
- Evitar parágrafos com várias afirmações independentes sem atribuição.
- Marcar claims com IDs do ledger durante revisão.
- Distinguir narração, citação direta, fala de entrevista e texto de tela.
- Não criar diálogos, pensamentos privados ou cenas como se fossem registros.
- Se houver reconstituição, identificar a natureza representativa no pacote editorial.

## Capítulos e duração
Padrão do projeto: até 12 minutos totais. Estimar palavras usando a velocidade realista da voz escolhida, mas confirmar pela duração do áudio. Não adotar 2,7x ou outra aceleração como mecanismo para cumprir duração. Se a versão textual ultrapassar o limite, editar o roteiro antes de aprovar a narração.

## Arquivos de narração
Nome sugerido: `EPISODEID_CH01_NARRATION_v01.wav` (ou extensão real). Registrar versão, idioma, duração, sample rate/canais se conhecidos e status.

## Áudio como fonte temporal
O arquivo aprovado é a referência temporal. Não cortar, acelerar, encurtar silêncio significativo ou reordenar trechos sem aprovação editorial. A FASE B/C adapta duração e composição visual ao áudio.

## Segmentação
Cada segmento deve corresponder a uma unidade semântica e visualizável, sem fragmentar frases arbitrariamente. Timecodes só são preenchidos após análise do áudio real. Se o áudio ainda não existe, deixar campos de tempo vazios e status `PENDING_AUDIO`.

## Mudanças
Qualquer alteração de roteiro após a geração do áudio deve gerar nova versão e indicar se exige regeneração do áudio. Nunca substituir áudio aprovado silenciosamente.
