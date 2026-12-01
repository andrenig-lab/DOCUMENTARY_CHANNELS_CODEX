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
- O Execution Core v0.1.0 e o Production System v1.0.2 são pacotes-fonte distintos. Consulte `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md` e `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` antes de interpretar capacidades ou executar o probe.
- O Visual Intent Bridge é um patch separado. O bridge estruturado v1.4 exige marcadores da v1.3; não aplicar à fonte pristine nem à instalação Windows sem identificação, backup e auditoria de compatibilidade.
- Nenhuma homologação de instalação Windows, engine 2D/2.5D/3D, animação, render final, mux ou QC audiovisual real é declarada aqui.

## Instalação e testes do pacote Core

Python 3.11 ou superior. A partir desta pasta:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Evidência de CI

- Core Tests run [#790 / 46635907572](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46635907572): **153/153 no Windows e 153/153 no Ubuntu**, Python 3.12. Inclui o teste de validação do mapping/index/specs usado pelo source probe e a geração do artefato estruturado.
- Agent Skills Validation run [#580 / 46635907566](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46635907566): **todos os três jobs passaram** — validação geral e visual-spec tests no Ubuntu e Windows.
- Artefato estruturado gerado no CI: `vox-bc-export-structured-sidecar.zip`, 35 entradas, duas cenas aprovadas, Visual Handoff Index COMPLETE, hashes do mapping/index/specs/áudio verificados e nenhum vídeo renderizado. SHA-256 do ZIP: `e209c743758fd3da0705e44ad4cff349e65536156948a4566238d17670ae9a8f`.
- As execuções anteriores #774 e #569 foram supersedidas pelos resultados acima.

O workflow Core Tests e o workflow Agent Skills Validation permitem execução manual; o de Skills também roda no branch `architecture/portable-agent-skills`.

O teste integrado `test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow` percorre A→B adapter → Visual Planning v2 → Vox exporter → B→C extraction/validation → Skill handoff validator/Core state. Usa fixtures sintéticas e verifica a integridade do áudio. Não executa os arquivos Markdown das Skills em um runtime de agente, não chama providers externos, não roda os pacotes externos Preflight/Execution Core dentro desse teste e não renderiza.

O probe com os pacotes-fonte FASE C é reproduzível por `CORE/scripts/verify_vox_export_against_fase_c.py`; o runbook e o wrapper Windows estão em `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.1.0.md` e `CORE/scripts/run_fase_c_source_probe.ps1`. Os ZIPs originais permanecem externos ao repositório. O probe anterior termina em `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` e não executa renderer.

## Próximos limites técnicos

1. The structured-sidecar ZIP is generated and independently verified. The source-probe harness now validates its mapping/provenance/timing/spec hashes, applies the v1.3/v1.4 bridges to an extracted exact-source copy, runs that copy's tests and passes the mapping into the runtime.
2. Run the full exact-source probe using the verified artifact and exact Execution Core v0.1.0 ZIP. The exact Preflight v0.2.2 source ZIP is not present in the active workspace or searched Library results; it must be reattached before the full probe can run.
3. Confirm the index is COMPLETE, mapping/spec hashes match, and the Visual Interpreter/Composition Engine receive the authored layers, camera, text overlays and keyframes. Keep `render_ready=false`; this is not a render test.
4. Execute the wrapper PowerShell on the Windows target only when the user authorizes it; Linux/source-level validation does not homologate the local Windows environment.
5. Implement and homologate engines for the five Global Dossiers models, then animation, render, assembly, mux and audiovisual QC on a real episode, only after editorial/visual approvals.
6. Do not start Codex or production rendering before explicit user authorization.
