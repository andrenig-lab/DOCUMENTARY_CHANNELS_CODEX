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

## Contratos e limites

- Vox B→C v1.1.0 é o contrato operacional de entrega atual para Global Dossiers. Os schemas de Scene Composition e os sidecars estruturados são extensões de design/execução; não substituem silenciosamente o contrato B→C ativo.
- O exporter atual suporta WAV no caminho v1.1.0; outros formatos devem bloquear até existir suporte e medição verificados.
- O Core valida e constrói um plano de composição. O resultado `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` não é um vídeo e não significa `render_ready`.
- O Execution Core v0.1.0 e o Production System v1.0.2 são pacotes-fonte distintos. Consulte `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.5.0.md` e `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.0.0.md` antes de interpretar capacidades ou executar o probe.
- O Visual Intent Bridge é um patch separado. O bridge estruturado v1.4 exige marcadores da v1.3; não aplicar à fonte pristine nem à instalação Windows sem identificação, backup e auditoria de compatibilidade.
- Nenhuma homologação de instalação Windows, engine 2D/2.5D/3D, animação, render final, mux ou QC audiovisual real é declarada aqui.

## Instalação e testes do pacote Core

Python 3.11 ou superior. A partir desta pasta:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Evidência de CI

No commit de código/autoridade `f1c346373f216c5ca595fba4266ecdb7ef675d14`:

- Core Tests run [#46580646003](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46580646003): **93/93 no Windows e 93/93 no Ubuntu**, Python 3.12.
- Agent Skills Validation run [#496](https://github.com/andrenig-lab/Documentary_Channels/actions/runs/46626224616): 22 Skills, zero lacunas de autoria, 63 referências, zero ausentes; validação estruturada visual e homologação estática da FASE B aprovadas.

O teste integrado `test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow` percorre A→B adapter → Visual Planning v2 → Vox exporter → B→C extraction/validation → Skill handoff validator/Core state. Usa fixtures sintéticas e verifica a integridade do áudio. Não executa os arquivos Markdown das Skills em um runtime de agente, não chama providers externos, não roda os pacotes externos Preflight/Execution Core dentro desse teste e não renderiza.

O probe com os pacotes-fonte FASE C é reproduzível por `CORE/scripts/verify_vox_export_against_fase_c.py`; o runbook e o wrapper Windows estão em `CORE/FASE_C_SOURCE_PROBE_RUNBOOK_v1.0.0.md` e `CORE/scripts/run_fase_c_source_probe.ps1`. Os ZIPs originais permanecem externos ao repositório. O probe termina em `COMPOSITION_PLAN_VALIDATED_NOT_RENDERED` e não executa renderer.

## Próximos limites técnicos

1. Integrar o adaptador de `scene_visual_specs.json` ao fluxo do Vox exporter para que o mesmo conjunto de especificações por cena gere o Visual Handoff Index e seja empacotado com o mapping nativo do Execution Core. O indexador e o adaptador já existem; falta orquestrar a passagem entre eles. Consulte `CORE/PHASE_C_EXECUTION_CORE_GAP_RECONCILIATION_v1.6.0.md`.
2. Reexecutar o pacote sintético exportado pela integração completa contra os ZIPs-fonte exatos do Preflight v0.2.2 e Execution Core v0.1.0. O probe v1.5 usou um ZIP anterior, sem index/specs; seu resultado não deve ser generalizado para o código posterior.
3. Os gates de `CHAPTER_LOCAL_SECONDS`, duração WAV medida, segmentos de transcrição e alinhamento dos segmentos às cenas já existem no adapter/exporter e possuem testes de regressão. Não substituir esses controles por inferência do Preflight externo.
4. Executar o wrapper PowerShell no Windows-alvo somente quando o usuário autorizar; a validação Linux/source-level não homologa o ambiente Windows local.
5. Implementar e homologar engines reais para os cinco modelos Global Dossiers, depois animação, render, assembly, mux e QC audiovisual em episódio real, somente após aprovações editoriais/visuais.
6. Não iniciar Codex nem render de produção antes de autorização explícita do usuário.
