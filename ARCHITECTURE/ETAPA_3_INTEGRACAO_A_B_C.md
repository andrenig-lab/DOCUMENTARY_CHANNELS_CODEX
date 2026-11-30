# ETAPA 3 — Integração operacional A/B/C
**Status:** integração-base documentada; conclusão operacional condicionada aos contratos e adapters de produção.
**Plataforma-alvo:** Windows 10/11, Python 3.12. Linux/WSL2 é ambiente opcional separado.

## 1. Objetivo
Conectar FASE A, FASE B e FASE C ao núcleo sem fundir suas autoridades, sem perda de payload e sem presumir que importar um arquivo equivale a interpretar seu conteúdo.

## 2. Responsabilidades e autoridade
| Interface | Autoridade | Responsabilidade receptora | Gate |
|---|---|---|---|
| A → Core | FASE A | Registrar pacote editorial, versão, artefatos, fontes, áudio e aprovações preservando payload original | Pacote editorial aprovado |
| Core → B | A mantém autoridade editorial | B interpreta material aprovado e cria plano visual sem reescrever tese, roteiro ou narração | A→B |
| B → Core | FASE B | Registrar modelo visual, bíblia, beats, cenas, assets, direitos, continuidade e aprovações | Plano visual aprovado |
| Core → C | B mantém autoridade visual | C valida e executa o plano aprovado, registrando engines, timeline, render e QC | B→C |
| C → Core/A/B | FASE C | Registrar resultados, falhas, hashes, relatórios e consultas; devolver problemas à fase proprietária | QC e aceite |

## 3. Regras invariantes
1. O áudio aprovado é imutável: nenhuma fase pode cortar, acelerar, esticar, encurtar, reordenar ou substituir a narração para acomodar imagens.
2. A decide conteúdo editorial; B decide modelo e direção visual; C decide meios técnicos de execução dentro do plano aprovado.
3. Um modelo visual é escolhido uma vez por episódio e permanece bloqueado durante a produção, salvo reabertura formal aprovada.
4. Os cinco modelos oficiais são independentes: ARCHIVAL INVESTIGATION, CARTOGRAPHIC EDITORIAL, PAPER COLLAGE DOCUMENTARY, MIXED MEDIA MOTION GRAPHICS e CINEMATIC PAPER DIORAMA. FLAT VECTOR 2D é módulo de MIXED MEDIA MOTION GRAPHICS, não sexto modelo.
5. Campos e arquivos desconhecidos devem ser preservados no intake. Nenhum adapter pode descartá-los silenciosamente.
6. Nenhum motor pode ser selecionado por fallback silencioso. Capabilities precisam de estado verificável, custo e restrições.
7. Aprovação e handoff são eventos explícitos, versionados e rastreáveis.
8. Episódio, capítulo, sequência, beat, cena, asset, camada, estado de animação e render são unidades distintas.

## 4. Matriz de integração e estado de evidência
| Integração | Base existente | Situação | Evidência/limite |
|---|---|---|---|
| Core: entidades, estados, eventos, snapshots, workspace e hashes | Core v0.1.0 / schemas core v1.0.0 | Implementado na Etapa 2 | 18 testes unitários previamente reportados; execução Windows/Ubuntu verificada nesta Etapa |
| Gate A→B | Gate do Core + adapter editorial v1.1 | Implementado para o contrato documentado | Valida estado e campos exigidos; não inventa schema interno editorial |
| Adapter editorial A→B | `editorial_a_b_v1_1.py` + CoreService | Implementado como intake lossless | Envelope explícito e preservação integral do payload; serialização interna de artefatos depende de schema oficial adicional |
| Plano visual B | `visual_planning_v2.py` | Adapter de campos implementado parcialmente | Mapeia tempos locais, modelo e aprovação; preserva campos avançados sem alegar execução audiovisual |
| Gate B→C | Gate do Core | Parcial | Exige plano aprovado, modelo bloqueado, áudio imutável com hash/duração, scene plan, aprovações de assets e direitos |
| Vox B→C v1.1.0 | `vox_bc_v1_1.py` + cross-check Visual Planning v2 | Adapter implementado; contrato segue candidato | Validação estrutural reforçada; exige pacote real aprovado para homologação |
| FASE C Preflight v0.2.2 | Projeto local documentado | Não comparado nesta auditoria | Falta execução comparativa lado a lado com fontes originais |
| Engines, assets e render | Registry e base técnica parcial | Não é integração audiovisual completa | Registry não prova instalação, operação, qualidade ou suporte a GPU |
| CI multiplataforma | Workflow Python 3.12 | Core base verificado; adapters em nova execução | Windows e Ubuntu passaram na execução 46532658670; execução com novos adapters em andamento |

## 5. Contrato mínimo de transporte — sem inventar schema editorial
Até que os schemas oficiais completos sejam incorporados, os pacotes de origem devem ser tratados como payload opaco e imutável, acompanhados de envelope de rastreabilidade do Core:
- identificador do canal e episódio;
- identificador e versão do pacote de origem;
- fase e versão do contrato declaradas pela origem;
- estado/aprovação explícita e ator/data/justificativa;
- referências a artefatos com caminho relativo seguro, tamanho e SHA-256;
- relação entre artefatos e entidades afetadas;
- idioma e timebase quando declarados pela origem;
- avisos, campos não interpretados e validações executadas.
Este envelope é transporte/orquestração; não substitui nem redefine os contratos A→B ou B→C.

## 6. Política de adapters
1. Validar versão e estrutura declaradas.
2. Preservar arquivos originais e payload integral.
3. Mapear somente campos cuja semântica esteja documentada.
4. Classificar cada campo como MAPPED, PRESERVED_UNINTERPRETED, EXTENSION_REQUIRED, UNSUPPORTED ou INVALID.
5. Rejeitar path traversal, hashes divergentes, IDs duplicados e time ranges inválidos.
6. Emitir relatório de importação com avisos e erros.
7. Não promover estados nem aprovar handoffs por conta própria.
8. Manter compatibilidade explícita por versão, sem aceitar versões futuras silenciosamente.

## 7. Windows e ambientes virtuais
- Ambiente oficial de produção: Windows 10/11 com Python 3.12 e ambiente virtual criado pelo interpretador Windows.
- WSL2/Linux pode ser usado como ambiente auxiliar, com seu próprio Python, dependências e ambiente virtual Linux. Ambientes virtuais não são portáveis nem compartilháveis entre Windows e Linux.
- Código compartilhado deve usar pathlib, subprocess com lista de argumentos, UTF-8 explícito, caminhos relativos ao workspace e gravação atômica.
- FFmpeg/FFprobe, codecs, permissões, NVENC e motores externos precisam de testes nativos Windows. CI Linux não substitui esses testes.
- Nunca presumir suporte NVENC: detectar e validar no host; manter execução CPU como caminho explícito quando suportado e autorizado.

## 8. Critérios para declarar a Etapa 3 operacionalmente concluída
- [ ] Contrato oficial A→B completo incorporado e mapeado campo a campo.
- [x] Adapter A→B implementado com preservação integral e testes de contrato (sem schema interno editorial presumido).
- [x] Mapeamento inicial do Visual Planning v2.0.0 implementado para equivalências documentadas; campos avançados preservados e classificados como não interpretados.
- [x] Contrato B→C v1.1.0 comparado ao preflight v0.2.2 por código, documentação e matriz de compatibilidade.
- [ ] Adapter testado com ZIP aprovado real de episódio; fixtures atuais são testes sintéticos/de contrato, não homologação de episódio.
- [ ] Importação, validação, aprovações e handoffs executados de ponta a ponta.
- [ ] Engines conectados por capabilities verificadas, sem fallback silencioso.
- [ ] Smoke test Windows com FFmpeg/FFprobe e render, sem alegar homologação audiovisual completa.
- [ ] Relatório de rastreabilidade confirma ausência de perda de campos/arquivos.

## 9. Decisão de engenharia
Não declarar a integração A/B/C completa enquanto os itens acima não tiverem evidência. A Etapa 3 pode avançar sem homologação audiovisual final, mas não pode transformar lacunas de contrato ou falta de fontes em compatibilidade presumida. A homologação audiovisual geral permanece para a etapa final.