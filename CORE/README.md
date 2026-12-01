# DOCUMENTARY_CHANNELS — Core de Coordenação e Adaptadores

**Escopo:** coordenação persistente, validação de handoffs e adapters de dados entre FASE A, B e C. O Core do repositório não é, por si só, o renderer final.

## Componentes centrais

- `documentary_core.models`: registros canônicos de canal, episódio, artefatos, fontes, assets, cenas, aprovações, execuções, renders, QC e eventos.
- `documentary_core.states`: transições explícitas de estado.
- `documentary_core.event_store`: histórico append-only.
- `documentary_core.service`: criação/consulta de entidades, eventos, aprovações e handoffs.
- `documentary_core.workspace`: workspace por episódio e persistência atômica com hashes.
- `documentary_core.capabilities`: catálogo e seleção de engines com gates de capability/custo; sem fallback silencioso.
- `documentary_core.handoff`: validação dos gates A→B e B→C.
- `documentary_core.validation`: validações estruturais, hashes e segurança de caminhos.

## Adaptadores

- `adapters/editorial_a_b_v1_1.py`: valida e preserva o pacote editorial A→B v1.1.0.
- `adapters/visual_planning_v2.py`: mapeia os campos comprovadamente equivalentes do Visual Planning v2.0.0 para o intake B→C, preservando campos avançados que ainda não são executados.
- `adapters/vox_bc_v1_1.py`: extrai e valida o pacote Vox B→C v1.1.0.
- `adapters/vox_bc_export.py`: exporta o planejamento Phase B Global Dossiers para um pacote B→C v1.1.0, com gates fail-closed, áudio WAV medido, hashes, direitos/proveniência, aprovação vinculada ao hash e ZIP determinístico.
- `adapters/scene_visual_specs_v1_0.py`: prepara especificações visuais estruturadas por cena para o runtime compatível; não executa renderer.
- Contrato do sidecar: `TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.1.md` e schema `TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json`; cenas aprovadas exigem `composition_type` explícito.
- `scripts/export_phase_b_with_visual_specs.py`: orquestração candidata que prepara o sidecar estruturado em uma cópia isolada, chama o Vox exporter e verifica o Visual Handoff Index/mapping; ainda aguarda execução dos testes.

## Contratos e limites

- Vox B→C v1.1.0 é o contrato operacional de entrega atual para Global Dossiers. Os schemas de Scene Composition e os sidecars estruturados são extensões de design/execução; não substituem silenciosamente o contrato B→C ativo.
- O exporter atual suporta WAV no caminho v1.1.0; outros formatos devem bloquear até existir suporte e medição verificados.
- O Core valida e constrói um plano de composição. O resultado `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` não é um vídeo e não significa `render_ready`.
- O Execution Core v0.1.0 e o Production System v1.0.2 são pacotes-fonte distintos. Consulte `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md` e `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.0.0.md` antes de interpretar capacidades ou executar o probe.
- O Visual Intent Bridge é um patch separado. O bridge estruturado v1.4 exige marcadores da v1.3; não aplicar à fonte pristine nem à instalação Windows sem identificação, backup e auditoria de compatibilidade.
- Nenhuma homologação de instalação Windows, engine 2D/2.5D/3D, animação, render final, mux ou QC audiovisual real é declarada aqui.

## Instalação e testes do pacote Core

Python 3.11 ou superior. A partir desta pasta:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Evidência de CI

- Core Tests run [#739 / 46633221742](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46633221742): **153/153 no Windows e 153/153 no Ubuntu**, Python 3.12. Inclui os testes de integração do sidecar estruturado, preservação da origem, index/mapping/hash, compatibilidade B→C legada sem opt-in e bloqueio de especificações sem index.
- Agent Skills Validation run [#545 / 46633221605](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46633221605): os dois jobs de visual-spec cross-platform passaram; o job geral falhou na homologação por duas questões documentais: verificação da versão do template v1.0.1 e sequência de escape literal no manual do runtime adapter. O código/template foram corrigidos depois dessa execução, mas ainda não há uma nova execução confirmando o resultado.
- Agent Skills Validation run [#496 / 46626224616](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46626224616) continua sendo a última homologação integral aprovada antes do novo schema v1.0.1.

Os workflows Core Tests e Agent Skills Validation agora permitem execução manual; o workflow de Skills também inclui o branch `architecture/portable-agent-skills`. O conector não disponibilizou uma ação de dispatch nesta sessão. Portanto, o resultado geral das Skills deve ser confirmado por uma nova execução no GitHub Actions antes de declarar a homologação completa.

O teste integrado `test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow` percorre A→B adapter → Visual Planning v2 → Vox exporter → B→C extraction/validation → Skill handoff validator/Core state. Usa fixtures sintéticas e verifica a integridade do áudio. Não executa os arquivos Markdown das Skills em um runtime de agente, não chama providers externos, não roda os pacotes externos Preflight/Execution Core dentro desse teste e não renderiza.

O probe com os pacotes-fonte FASE C é reproduzível por `CORE/scripts/verify_vox_export_against_fase_c.py`; o runbook e o wrapper Windows estão em `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.0.0.md` e `CORE/scripts/run_fase_c_source_probe.ps1`. Os ZIPs originais permanecem externos ao repositório. O probe anterior termina em `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` e não executa renderer.

## Próximos limites técnicos

1. Rerun Agent Skills Validation after the v1.0.1 template/manual corrections. Core Tests are already green at 153/153 on Windows and Ubuntu; do not repeat them unless code changes.
2. After Skills validation passes, generate a synthetic B→C ZIP through the orchestration candidate and pass that exact artifact through the exact Preflight v0.2.2 and Execution Core v0.1.0 source packages. The Preflight v0.2.2 ZIP is not currently present in the active workspace and must be supplied again if unavailable in the next session.
3. Confirm the index is COMPLETE, mapping/spec hashes match, and the Visual Interpreter/Composition Engine receive the authored layers, camera, text overlays and keyframes. Keep `render_ready=false`; this is not a render test.
4. Execute the wrapper PowerShell on the Windows target only when the user authorizes it; Linux/source-level validation does not homologate the local Windows environment.
5. Implement and homologate engines for the five Global Dossiers models, then animation, render, assembly, mux and audiovisual QC on a real episode, only after editorial/visual approvals.
6. Do not start Codex or production rendering before explicit user authorization.
