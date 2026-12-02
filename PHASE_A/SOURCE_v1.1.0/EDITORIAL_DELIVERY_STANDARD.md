# EDITORIAL DELIVERY STANDARD
**Contrato de saída da FASE A · v1.1.0**

## Pacote obrigatório
1. `00_EDITORIAL_BRIEF.md`
2. `01_PITCH_AND_THESIS.md`
3. `02_RESEARCH_DOSSIER.md`
4. `03_SOURCE_REGISTER.csv`
5. `04_CHRONOLOGY.csv`
6. `05_CLAIM_LEDGER.csv`
7. `06_NARRATIVE_ARCHITECTURE.md`
8. `07_CHAPTER_OUTLINE.csv`
9. `08_FULL_SCRIPT.md`
10. `09_NARRATION/` — textos finais por capítulo e áudios, quando disponíveis.
11. `10_AUDIO_MANIFEST.csv`
12. `11_NARRATION_SEGMENTS.csv` — timecodes reais quando áudio existir.
13. `12_VISUAL_EDITORIAL_BRIEF.csv`
14. `13_SEO_METADATA.md`
15. `14_EDITORIAL_APPROVAL.md`
16. `15_CHANGELOG.md`

## Convenção de IDs
- Episódio: `GD-YYYY-NNN` ou identificador definido pelo canal.
- Capítulo: `CH01`, `CH02`...
- Segmento: `SEG001`, `SEG002`...
- Claim: `CLM001`, `CLM002`...
- Fonte: `SRC001`, `SRC002`...
- Asset visual pertence à FASE B e recebe ID próprio; não antecipar IDs de asset na FASE A.

IDs não mudam quando um segmento é reordenado; segmentos removidos ficam marcados como `RETIRED`, não reutilizados.

## Áudio e timecodes
Timecodes devem derivar do arquivo de áudio real. Se ainda não houver áudio, usar `PENDING_AUDIO` e deixar timecodes vazios. Não simular duração ou precisão temporal.

## Estado do pacote
`DRAFT` → `RESEARCH_COMPLETE` → `SCRIPT_REVIEW` → `APPROVED_FOR_NARRATION` → `AUDIO_PENDING`/`AUDIO_READY` → `APPROVED_FOR_PHASE_B`.

A aprovação editorial não representa aprovação visual ou técnica.
