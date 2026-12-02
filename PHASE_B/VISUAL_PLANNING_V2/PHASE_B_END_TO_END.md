# WORKFLOW OPERACIONAL — VOX / FASE B

## Entrada obrigatória da FASE A

- Narração final e arquivos de áudio por capítulo.
- Transcrição exata alinhada ao áudio, com timestamps quando disponíveis.
- Lista e ordem dos capítulos.
- Dossiê de pesquisa e fontes.
- Idioma, restrições editoriais, fatos sensíveis à precisão e nomes próprios.
- Duração real dos arquivos de áudio.

Se algum item essencial faltar, registrar a lacuna. Não inventar fatos nem assumir que um roteiro preliminar é a narração final.

## Etapa 1 — Ingestão e integridade

1. Conferir nomes, formatos e existência dos arquivos.
2. Registrar duração, tamanho e hash dos áudios.
3. Confirmar correspondência entre capítulo, áudio e transcrição.
4. Não alterar áudio.
5. Marcar lacunas e divergências para correção na FASE A.

## Etapa 2 — Diagnóstico visual e escolha de modelo

1. Identificar argumento central, mecanismos, lugares, atores, evidências e transformações.
2. Pontuar cinco modelos pela matriz oficial.
3. Recomendar um modelo e justificar.
4. Obter aprovação quando o fluxo exigir.
5. Bloquear `visual_model_id` e registrar `visual_module_ids`.

## Etapa 3 — Decupagem sem limite artificial

1. Dividir a narração por mudança de ideia/função.
2. Identificar o trecho exato de áudio e transcrição.
3. Definir função visual conforme o vocabulário da versão de workflow utilizada.
4. Escolher asset e estratégia visual.
5. Definir o que o espectador deve entender.
6. Marcar cenas que precisam de pesquisa adicional.

## Etapa 4 — Pesquisa visual

1. Pesquisar cada afirmação que dependa de localização, documento, objeto, pessoa, data, estatística ou configuração espacial.
2. Priorizar fontes primárias e institucionais.
3. Registrar origem, URL/ID, licença e status.
4. Separar assets autênticos de ilustrações, reconstruções e geração IA.
5. Criar asset quando não existir referência adequada; não simular autenticidade.

## Etapa 5 — Planejamento de cenas

Para cada cena, preencher todos os campos do template:
- trecho exato de narração;
- tempo local ao capítulo em segundos;
- função visual;
- modelo bloqueado;
- composição;
- asset IDs;
- continuidade;
- ação;
- câmera;
- transições;
- texto que será inserido na pós;
- riscos e critério de aprovação.

## Etapa 6 — Prompts de imagem

- Um prompt completo por imagem/cena ou por asset reutilizável.
- Descrever o resultado visual, não apenas adjetivos.
- Definir composição, escala, foco, paleta, material, luz, proporção e restrições.
- Manter identidade e continuidade.
- Para Google Flow: formato obrigatório `INSERT ALL SCENES`, cenas numeradas e separadas por linha em branco, instrução final de renomeação.

## Etapa 7 — Aprovação de imagens

- Registrar status por asset/cena.
- Não gerar prompts de animação antes da aprovação explícita das imagens correspondentes.
- Revisões recebem nova versão e registro de motivo.

## Etapa 8 — Prompts de animação

- Somente para imagens aprovadas.
- Uma ação principal por clipe.
- Máximo 5s por geração.
- Estado inicial, ação, câmera, ritmo, estado final e restrições.
- Não repetir gesto em cenas consecutivas sem razão narrativa.

## Etapa 9 — Aprovação de animação

Verificar movimento, estabilidade, continuidade, legibilidade, fidelidade à imagem aprovada e relação com a narração. Reprovar movimentos que deformem objetos, alterem texto, mudem mapa, inventem detalhes ou cortem informação.

## Etapa 10 — QC e handoff

Conferir cobertura completa, continuidade, fontes, aprovações, hashes, tempos e estrutura do pacote. Gerar `delivery_manifest.json` e os três CSVs no formato do contrato v1.1.0. Só definir `delivery_status = approved` quando a entrega estiver completa e aprovada.

## Nota de versão

Este documento é preservado como workflow histórico end-to-end. Para campos, funções controladas, storyboard e QC, a versão Visual Planning v2.0.0 e seus arquivos especializados são a referência mais específica. Não misturar silenciosamente vocabulários de versões diferentes.
