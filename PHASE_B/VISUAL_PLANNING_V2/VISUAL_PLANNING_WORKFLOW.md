# Visual Planning Workflow

## Entrada obrigatória

1. Roteiro/narração final aprovada pela FASE A.
2. Áudios finais separados por capítulo.
3. Transcrição fiel com timestamps por capítulo.
4. Configuração do episódio com um dos cinco modelos visuais canônicos Global Dossiers.
5. Pesquisa visual aprovada ou em estado claramente identificado.

Se áudio e transcrição divergirem, sinalizar e solicitar correção na FASE A. Não corrigir o áudio nem inventar sincronização.

## Etapas

### A. Ingestão e trava editorial

Registrar duração real de cada áudio, hash, taxa de amostragem, canais e nome. Manter originais somente leitura. Definir `timestamp_basis=CHAPTER_LOCAL_SECONDS`. Calcular `episode_offset_seconds` pela soma das durações reais anteriores. Não transformar o offset em timestamp local.

### B. Segmentação narrativa

Dividir a narração em unidades visuais segundo mudança de ideia, evidência, lugar, tempo, escala ou explicação. Não impor duração padrão nem quantidade fixa de cenas. Cada cena recebe excerto exato e intervalo que permaneça dentro do capítulo correspondente.

### C. Função visual

Classificar a função principal:
`ESTABLISH`, `IDENTIFY`, `EVIDENCE`, `EXPLAIN`, `COMPARE`, `SEQUENCE`, `LOCATE`, `CONTEXTUALIZE`, `TRANSITION`, `EMPHASIZE`, `HOLD` ou `RECAP`. Usar exatamente esses tokens em maiúsculas; referência normativa e definições em `VISUAL_TAXONOMY_v1.0.0.md`.

Uma cena pode ter função secundária, mas não deve tentar ilustrar tudo ao mesmo tempo.

### D. Escolha do recurso

Escolher entre arquivo autêntico, fotografia, documento, mapa, gráfico, visualização programática, composição editorial, ilustração ou reconstrução identificada. Registrar `visual_method` usando os tokens `ARCHIVE`, `PHOTOGRAPH`, `DOCUMENT`, `MAP`, `CHART`, `PROGRAMMATIC_VISUALIZATION`, `EDITORIAL_COMPOSITION`, `ILLUSTRATION` ou `RECONSTRUCTION`, conforme `VISUAL_TAXONOMY_v1.0.0.md`. Preferir evidência direta quando ela existe e é licenciável. Reconstruções não podem ser apresentadas como arquivo autêntico.

### E. Composição e storyboard

Definir foco principal, hierarquia, escala, posição, camadas, texto na tela, superfície, paleta, espaço negativo e relação com o modelo visual. Mapas/documentos/gráficos podem ser elementos dentro de qualquer modelo sem trocar a identidade do episódio.

### F. Continuidade

Registrar regras persistentes de personagens não identificáveis, objetos, lugares, paleta, textura, escala, documentos, mapas, tipografia e orientação espacial. Reutilizar assets quando isso reforçar compreensão, evitando repetição mecânica.

### G. Revisão, método de movimento e gates

Antes da geração/execução, revisar cobertura narrativa, exatidão factual, adequação do asset, identidade visual, continuidade, texto e timestamps. Registrar o método de movimento por cena: `HOLD`, animação procedural/código 2D, composição 2.5D, 3D real, composição híbrida ou Image-to-Video seletivo. O método deve decorrer da intenção narrativa e da capacidade que a FASE C conseguir verificar.

O gate de aprovação da imagem-base aplica-se especificamente a Image-to-Video: só preparar/submeter uma solicitação I2V depois da aprovação explícita do still exato. Especificações de movimento procedural, 2.5D e 3D podem ser planejadas nesta fase sem depender de um prompt I2V; sua execução continua condicionada à aprovação do plano/ativos e à verificação de capacidade pela FASE C. Text-to-Video não é permitido.

### H. Handoff

Entregar scene plan, storyboard, continuity bible, asset manifest, source register, approval log e planos de movimento. Preservar os arquivos originais e os dados estendidos; o preflight atual da FASE C não consome todos esses campos.
# Mandatory audio gate before visual planning

Before creating any FASE B visual plan or submitting image-generation requests, validate the received and locked chapter audio using the released WhisperX package. Run `scripts/validate_whisperx_alignment.py` with the episode root, package and episode ID. The package must contain transcription from actual audio, complete word-level alignment, script/audio comparison, human disposition, and current SHA-256 bindings. A transcript imported from the script or segment-level timestamps alone do not satisfy this gate. Stop B if any word is unaligned, hashes differ, audio is missing, or a substantive discrepancy lacks an explicit FASE A decision. Do not modify the approved audio or script. Flow batch initialization and every image submission repeat this validation.
