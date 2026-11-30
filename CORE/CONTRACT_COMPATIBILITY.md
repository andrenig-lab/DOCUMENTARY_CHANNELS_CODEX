# Compatibilidade de contratos — Core v1.0.0

## Autoridade
Fonte normativa geral: DOCUMENTARY_CHANNELS, CONTRATO GERAL DE INTEGRAÇÃO v1.1.0.
Fonte do B→C: Vox DELIVERY_CONTRACT v1.1.0, status operacional candidato e sujeito a teste com entrega real.
O desenho B→C v1.2.0 permanece DRAFT e não substitui v1.1.0.

## A→B — contrato geral v1.1.0
FASE A entrega pacote com status APPROVED_FOR_PHASE_B. Conteúdo mínimo identificado nos documentos disponíveis:
- episode_id, canal e idioma;
- tese e dossier/fontes;
- claim ledger e cronologia;
- capítulos ordenados;
- roteiro aprovado;
- briefing visual informativo;
- narração/áudio original por capítulo ou arquivo único com mapeamento, quando disponível;
- segmentos/timecodes reais quando disponíveis;
- IDs, versão, data e changelog do handoff.

O contrato geral disponível não contém schema JSON completo nem nomes normativos de todos os campos internos do pacote editorial. Portanto, o Core define um envelope de validação, mas preserva o payload editorial original sem reserializar ou descartar campos. Áudio ainda não bloqueado permite planejamento semântico inicial em B; não autoriza fechar timing visual nem entregar B→C.

## B→C — Vox Delivery Contract v1.1.0 candidato
Estrutura esperada inclui:
- delivery_manifest.json;
- narration/ com áudio original por capítulo;
- planning/scene_plan.csv;
- planning/asset_manifest.csv;
- planning/transcript_timestamps.csv;
- planning/approval_log.csv;
- planning/continuity_bible.csv;
- planning/source_register.csv;
- assets/, prompts/ e reports/ quando aplicável.

Campos mínimos:
- Manifest: schema_version, project_id, episode_id, visual_model_id, chapters, scene_plan_path, asset_manifest_path, transcript_path, delivery_status.
- Chapters: chapter_id, audio_path, duration_seconds; audio_sha256 é recomendado no contrato candidato.
- Scene: scene_id, chapter_id, sequence, start_time, end_time, narration_text_exact, visual_function, visual_model_id, approval_status.
- Asset: asset_id, scene_id, asset_type, relative_path, approval_status, sha256.
- Transcript: chapter_id, segment_id, start_time, end_time, text_exact.

## Semântica temporal
Base canônica: CHAPTER_LOCAL_SECONDS. Tempos locais começam no áudio do capítulo correspondente. Offset global deriva da soma das durações reais anteriores. Não alterar o áudio aprovado. Tempos devem ficar dentro da duração real medida. O importer do Core compara duração declarada e medida quando FFprobe está disponível; sem probe, usa a duração declarada e emite warning.

## Compatibilidade e preservação
- O preflight v0.2.2 lê apenas subset mínimo; não valida JSON Schema, direitos, waveform, codec, fps, resolução ou estética.
- O Visual Planning System v2.0.0 contém semântica mais rica que os CSVs mínimos do B→C.
- Campos avançados como evidence_required, visual_claim, composition_id, camera_spec, motion rationale, animation_spec, transition, text_legibility, continuity_refs e research_status não podem ser descartados.
- O adapter preserva colunas desconhecidas e os arquivos de origem. Importar não significa interpretar ou executar.
- A relação interna Asset↔Scene deve suportar N:N, embora o CSV legado use scene_id singular.
- Licença declarada não é validação jurídica. A importação verifica presença de dados e hashes; não concede direito de publicação.
- Correspondência literal entre narração, transcript e waveform, e legibilidade/coerência estética continuam fora da validação automática atual.

## Adapter implementado
CORE/documentary_core/adapters/vox_bc_v1_1.py:
- extração segura de ZIP com rejeição de traversal e symlink;
- validação de manifesto, capítulos, caminhos, IDs, status, timebase, bounds temporais, scene/model consistency;
- verificação SHA-256 de assets e áudio quando informado;
- medição de duração via FFprobe quando disponível;
- validação de approval log atual ou preservado legacy image_approvals;
- preservação de colunas desconhecidas e demais arquivos.

## Pendências explícitas
- Schema editorial completo A→B: não existe no pacote fonte disponível; não inventar.
- Field mapping final de Visual Planning v2.0.0 para o modelo canônico.
- Adapter semântico de composition/motion/animation/continuity; hoje esses dados são preservados, não todos executados.
- Teste com ZIP Vox real e homologação no Windows do usuário.
