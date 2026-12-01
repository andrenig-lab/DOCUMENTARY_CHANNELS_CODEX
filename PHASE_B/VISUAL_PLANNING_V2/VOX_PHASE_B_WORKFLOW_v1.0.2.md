# WORKFLOW — FASE B / LABORATÓRIO VOX

## Entrada da FASE A

Narração final e áudio por capítulo; transcrição; timestamps; capítulos; dossiê de pesquisa/fontes; idioma e restrições editoriais. Se timestamps faltarem, segmentação preliminar deve ser validada contra áudio real.

## Processo

1. **Ingestão:** conferir integridade, duração e correspondência áudio/transcrição. Não editar áudio.
2. **Identidade:** validar o `visual_model_id` selecionado e bloqueado durante o intake do episódio. A FASE B não deve reescolher o modelo silenciosamente. Se não houver lock, solicitar a escolha do usuário; se houver incompatibilidade com a história, explicar e pedir decisão explícita.
3. **Decupagem:** segmentar por ideias e funções visuais, não por contagem mecânica de palavras.
4. **Pesquisa:** decidir asset necessário e registrar origem/natureza.
5. **Planejamento:** composição, continuidade, legibilidade, câmera, ação e transições.
6. **Imagens:** prompts completos e autossuficientes. Google Flow usa `INSERT ALL SCENES`, cenas numeradas por ID e prompts separados por linha em branco; incluir regra de renomeação sequencial.
7. **Aprovação:** só depois da aprovação explícita das imagens criar prompts de animação.
8. **Animação:** até 5s por geração; especificar ação/câmera/ritmo/continuidade; evitar prompt universal indiscriminado.
9. **Aprovação:** validar movimento, composição, legibilidade e coerência narrativa.
10. **Handoff:** plano visual, manifestos, assets aprovados, prompts, fontes, continuidade, timestamps e especificações. O adaptador da FASE C valida o contrato técnico.

## Campos obrigatórios para compatibilidade B→C

Ao preparar o pacote de handoff, preencher os campos abaixo exatamente como o consumidor da FASE C espera:

- `approval_log_template.v1.0.2.csv`: incluir `version` e `approved_at_utc` (UTC/ISO 8601), além de `approval_id`, `episode_id`, `scene_id`, `asset_id`, `stage`, `status` e `reviewer`. Os campos históricos `reviewed_at` e `revision` podem permanecer para rastreabilidade, mas não substituem os nomes canônicos.
- `image_approvals.csv`: preencher `generated_file` com o caminho relativo exato do arquivo entregue, `review_status`, `approved_by`, `approval_date` e `approved_sha256`. O hash deve ser calculado sobre os bytes finais do asset aprovado. Se o arquivo mudar depois da aprovação, a aprovação/hash deixam de corresponder e o asset precisa de nova revisão.
- `source_register.csv`: preencher `source_reference`, `license_status` e `verification_status`, além dos dados bibliográficos e URLs.
- `asset_manifest_template.v1.0.2.csv`: manter `relative_path`, `sha256`, `approval_status`, `license_status`, `source_id` e `provenance` preenchidos para cada asset local. O `source_id` deve corresponder a um registro em `source_register.csv`; `scene_ids` pode registrar relações adicionais.
- Se um mesmo asset for reutilizado em mais de uma cena, preencher `asset_scene_links_template.v1.1.0.csv` e exportar a tabela como `planning/asset_scene_links.csv`; não duplicar o mesmo `asset_id` no manifesto de assets.

A existência de um SHA-256 no manifesto prova integridade do arquivo, não aprovação. A FASE C só considera imagem elegível para render quando o registro de aprovação está vinculado ao mesmo SHA-256 do arquivo entregue.

## Proveniência do handoff A→B

Preservar no pacote de trabalho da FASE B o envelope aprovado recebido da FASE A em `handoff/a_to_b_handoff.json`. O arquivo deve manter `from_phase=A`, `to_phase=B`, `editorial_package_status=APPROVED_FOR_PHASE_B`, `episode_id`, `channel_id` e `handoff_id` originais. A FASE B não deve reconstruir nem inferir `channel_id` a partir do projeto ou modelo visual. O Exporter Vox B→C v1.1.0 valida o envelope, confere o `episode_id` com a configuração de exportação e copia a identidade do canal e o ID do handoff para o manifesto de entrega.

## Exportação B→C

Quando todos os gates editoriais, de áudio, de plano visual e de handoff estiverem efetivamente aprovados, utilizar o Exporter Vox B→C v1.1.0 documentado em `CORE/VOX_BC_EXPORTER_v1.1.0.md`.

A primeira execução deve ser sempre em modo `--dry-run`. Só gerar o ZIP após a auditoria não apresentar bloqueios. O exportador mede WAVs finais, verifica hashes e aprovações existentes, compara texto de narração com os segmentos explicitamente referenciados e gera as relações N:N asset→scene. Não cria aprovações nem corrige divergências.

A configuração de gates segue `SCHEMAS/core/v1.0.0/vox-bc-export-config.schema.json`. Não usar `test_fixture=true` em qualquer pacote de produção. Pacotes de teste recebem classificação sintética e não são episódios reais aprovados.
