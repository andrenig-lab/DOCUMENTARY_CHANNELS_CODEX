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
`ESTABLISH`, `IDENTIFY`, `EVIDENCE`, `EXPLAIN`, `COMPARE`, `SEQUENCE`, `LOCATE`, `CONTEXTUALIZE`, `TRANSITION`, `EMPHASIZE`, `HOLD` ou `RECAP`.

Uma cena pode ter função secundária, mas não deve tentar ilustrar tudo ao mesmo tempo.

### D. Escolha do recurso

Escolher entre arquivo autêntico, fotografia, documento, mapa, gráfico, visualização programática, composição editorial, ilustração ou reconstrução identificada. Preferir evidência direta quando ela existe e é licenciável. Reconstruções não podem ser apresentadas como arquivo autêntico.

### E. Composição e storyboard

Definir foco principal, hierarquia, escala, posição, camadas, texto na tela, superfície, paleta, espaço negativo e relação com o modelo visual. Mapas/documentos/gráficos podem ser elementos dentro de qualquer modelo sem trocar a identidade do episódio.

### F. Continuidade

Registrar regras persistentes de personagens não identificáveis, objetos, lugares, paleta, textura, escala, documentos, mapas, tipografia e orientação espacial. Reutilizar assets quando isso reforçar compreensão, evitando repetição mecânica.

### G. Revisão antes de prompts

Aprovar cobertura narrativa, exatidão factual, adequação do asset, identidade visual, continuidade, texto e timestamps. Só depois da aprovação da imagem-base podem ser preparados prompts de animação.

### H. Handoff

Entregar scene plan, storyboard, continuity bible, asset manifest, source register, approval log e planos de movimento. Preservar os arquivos originais e os dados estendidos; o preflight atual da FASE C não consome todos esses campos.
