# DOCUMENTARY_CHANNELS — Arquitetura Consolidada
**Etapa 1 · Baseline arquitetural · 30/11/2026 · Status: concluída para aprovação**

## 1. Decisão central

DOCUMENTARY_CHANNELS será uma plataforma modular de inteligência e produção documental. Não será apenas uma Skill que gera prompts, procura imagens ou monta vídeos.

**Regra mandatória:** a inteligência deve compreender o que precisa ser mostrado, por que precisa ser mostrado, onde encontrar ou como produzir essa representação audiovisual e qual motor é adequado para transformá-la em uma narrativa coerente.

A arquitetura deve permitir pesquisar, planejar, produzir e entregar episódios para canais diferentes, preservando princípios editoriais compartilhados e identidades audiovisuais independentes.

## 2. Escopo do sistema

### Núcleo compartilhado
Pesquisa e verificação factual; princípios de narrativa, roteiro e narração; integridade editorial, direitos e proveniência; gestão de episódios, estados, versões, arquivos e aprovações; inteligência de assets; coordenação entre fases, ferramentas e motores; rastreabilidade e critérios gerais de QC.

### Especialização por canal
Cada canal possui configuração própria: identidade e manual visual, modelos autorizados, paleta, tipografia, composição, movimento, ritmo, transições, prompts, templates, motores e regras de publicação específicas.

Canais previstos:
- **Global Dossiers:** documentários em inglês, identidade audiovisual própria derivada das referências Vox.
- **Fern Channel:** identidade audiovisual própria, estudada a partir do acervo Fern. Não herda automaticamente decisões visuais do Global Dossiers.

Pesquisa e fatos podem ser compartilhados quando apropriado; isso não autoriza transformar um canal em cópia editorial ou visual do outro.

## 3. Arquitetura funcional A/B/C

As fases colaboram desde o planejamento, mas preservam autoridade e gates distintos.

### FASE A — Produção Editorial
Responsável por descoberta e seleção de pautas; pergunta central, tese, ângulo e promessa; pesquisa, dossier, fontes e evidências; claim ledger, incertezas e cronologia; arquitetura narrativa e capítulos; roteiro, revisões e narração; SEO e embalagem editorial; aprovação e pacote editorial A→B.

A autoridade sobre fatos, tese, roteiro e narração é da FASE A. B pode apontar falta de evidência ou impossibilidade de representação, mas não corrigir silenciosamente o conteúdo editorial.

### FASE B — Inteligência e Direção Visual
Responsável por ler o pacote editorial aprovado e a narração integral; identificar beats semânticos, argumentos, evidências, mudanças de escala, mecanismos, lugares e consequências; recomendar e bloquear um modelo visual por episódio; construir bíblia visual e continuidade; decidir o que mostrar, por que, quando e com qual função narrativa; pesquisar assets reais; decidir entre footage, fotografia, documento, mapa, gráfico, ilustração, composição, animação ou reconstrução editorial; definir enquadramento, camadas, textos, movimento, holds e transições; controlar proveniência, licença, aprovações e rejeições; emitir pacote B→C executável.

B não reescreve tese, roteiro ou narração aprovados. Escolhe e controla a direção visual.

### FASE C — Execução Técnica
Responsável por importar e preservar o pacote; validar schemas, caminhos, IDs, hashes, aprovações e dependências; medir áudios e construir timeline; verificar capacidades dos motores por cena; compor camadas, executar animações e montar cenas; renderizar, concatenar, mixar/muxar, exportar e executar QC técnico.

C não cria tese, não substitui A na pesquisa factual, não escolhe modelo visual e não muda storyboard ou intenção criativa aprovada. Se não puder executar o plano, declara incompatibilidade e devolve a decisão à fase competente.

### Regra temporal soberana
A narração/áudio final aprovado é imutável. Não cortar, acelerar, esticar, encurtar, reordenar ou substituir para caber em imagens. Visuais, cenas, holds e montagem adaptam-se à duração real do áudio. Alterações editoriais voltam à FASE A.

## 4. Núcleo de coordenação e estado

O núcleo persistente deve manter:
- canal, episódio e identificadores estáveis;
- estado atual e histórico de transições;
- versões de briefing, pesquisa, roteiro, áudio, direção visual, handoff e render;
- contratos e schemas versionados;
- decisões, responsáveis, aprovações, rejeições e justificativas;
- dependências, bloqueios, warnings e capacidades requeridas;
- localização de arquivos, hashes, metadados e referências externas;
- logs de execução, artefatos e resultados de QC;
- retomada de trabalho sem repetir etapas concluídas.

Estados editoriais existentes na FASE A devem ser preservados: IDEA, PITCH_APPROVED, RESEARCH_IN_PROGRESS, RESEARCH_LOCKED, OUTLINE_APPROVED, SCRIPT_DRAFT, SCRIPT_APPROVED, NARRATION_READY, AUDIO_LOCKED, SEGMENTED, EDITORIAL_PACKAGE_APPROVED e HANDED_TO_PHASE_B.

Estados de episódio, cena, asset, aprovação e execução são entidades distintas. O sistema não apaga histórico nem promove itens automaticamente para APPROVED.

## 5. Inteligência compartilhada de assets

A pesquisa audiovisual é um serviço compartilhado, mas a seleção e a função narrativa são contextualizadas pela FASE B.

Cada candidato registra:
- relevância factual e função narrativa: evidência direta, contexto, explicação, ilustração editorial ou reconstrução;
- qualidade visual e adequação ao modelo;
- procedência, autenticidade e contexto;
- direitos, licença, atribuição e possibilidade de uso comercial;
- provedor, URL original, autor/instituição, trecho/timecode e arquivo local;
- status de aprovação/rejeição, substituições e hash do arquivo adquirido.

A arquitetura deve ser independente de provedores. Pode integrar arquivos históricos, instituições, órgãos oficiais, bibliotecas, bancos de imagens/footage, plataformas de vídeo, PDFs, documentos, mapas, gráficos e geração original.

**Regra de direitos:** a licença do software de busca não licencia o asset encontrado. Encontrar, baixar ou visualizar não significa ter direito de publicar. Ausência de licença comprovada permanece pendência/bloqueio conforme política; nunca é presumida como permissão.

Se o material não puder ser baixado, entregar links rastreáveis, identificados por cena e uso pretendido. PDFs devem poder ser analisados para extração de imagens, mapas, gráficos e documentos.

## 6. Direção visual e catálogo

A seleção é feita uma vez por episódio e bloqueada. Não alternar modelos por capítulo/clipe por conveniência nem criar subestilos que descaracterizem o modelo.

Catálogo vigente do Global Dossiers:
1. ARCHIVAL INVESTIGATION
2. CARTOGRAPHIC EDITORIAL
3. PAPER COLLAGE DOCUMENTARY
4. MIXED MEDIA MOTION GRAPHICS
5. CINEMATIC PAPER DIORAMA

FLAT VECTOR EXPLAINER é legado histórico; FLAT_VECTOR_2D é módulo interno de MIXED_MEDIA_MOTION_GRAPHICS conforme governança mais recente registrada. Não é sexto modelo, salvo decisão futura explícita de reabrir o catálogo.

Os cinco modelos são identidades independentes, cada um com gramática própria de composição, materiais, tipografia, cor, tratamento de assets, ritmo, movimento, transições e padrões de cena. Não reduzir a biblioteca a um genérico “estilo Vox”.

O canal Fern terá biblioteca visual independente, a ser construída a partir do seu próprio acervo e aprovações.

## 7. Pipeline integrado por episódio

1. **Descoberta:** A propõe pauta e ângulo; B avalia potencial de representação; C avalia viabilidade técnica preliminar.
2. **Planejamento integrado:** confirmar promessa, fontes, riscos, modelo visual candidato e capacidade dos motores.
3. **Produção editorial:** A pesquisa, valida, escreve, narra e aprova.
4. **Planejamento visual:** B lê a narração inteira, seleciona/bloqueia modelo, planeja beats, cenas, assets, composição, movimento e continuidade.
5. **Handoff:** B valida completude, proveniência, aprovações, IDs, arquivos e requisitos técnicos.
6. **Execução:** C importa, mede áudio, valida, constrói timeline, seleciona motores compatíveis, compõe, anima e renderiza.
7. **QC e entrega:** QC técnico automatizado + revisão audiovisual humana; problemas retornam à fase responsável sem correção silenciosa.

Densidade visual acompanha mudanças semânticas e necessidades narrativas. Métricas de beats/minuto ou duração média são referências diagnósticas, não metas rígidas. Capítulos, sequências, cenas, beats, assets e estados de animação são entidades distintas.

## 8. Arquitetura de motores

O sistema não depende de um único motor nem confunde capacidade declarada com integração executável.

Camadas funcionais:
- orquestração e seleção de ferramentas;
- pesquisa, recuperação, extração e download de assets;
- composição 2D de documentos, fotografias, mapas, vetores, textos e diagramas;
- animação 2D e motion graphics;
- profundidade 2.5D/3D com camadas/depth explícitos;
- Image-to-Video para imagens aprovadas quando adequado;
- mapas/GIS;
- timeline, montagem, sincronização e transições;
- render/export;
- QC técnico e inspeção audiovisual humana.

Python/Pillow/FFmpeg é a base atualmente comprovada para um subconjunto do handoff. Remotion pode complementar quando houver integração real e teste; perfil declarado não significa instalação ou execução. ComfyUI, GIS, I2V e outros motores entram por adapters conforme necessidade e disponibilidade.

Não usar Text-to-Video na produção atual. Quando houver geração de vídeo, priorizar Image-to-Video a partir de imagem aprovada; clipes generativos até 5 segundos conforme regra vigente. Nem toda imagem precisa ser animada. Movimento deve ter função narrativa, sem zooms genéricos repetidos para preencher duração.

## 9. Contratos e handoffs

Contratos versionados e separados:
- pacote editorial A→B;
- pacote visual B→C;
- interface do núcleo/orquestrador;
- registro de assets e proveniência;
- requisitos/capacidades de motores;
- execução, render e QC.

O contrato B→C v1.1.0 localizado é candidato operacional documentado, não homologação integral. v1.2.0 não foi confirmado como aprovado. A FASE C atual reconhece um subconjunto do pacote e preserva artefatos estendidos que não interpreta. A arquitetura exige schemas canônicos e adapters explícitos; não fingir compatibilidade total.

Cada handoff registra versão do schema, IDs estáveis, caminhos relativos, hashes, aprovação, base temporal, dependências, fontes/licenças, requisitos visuais/técnicos e relatório de validação. Dados não interpretados são preservados e marcados como não executados.

## 10. Auditoria das referências — conclusões

### OpenMontage
Referência de arquitetura agentic e retrieval-first: etapas separadas, planejamento de cenas, recuperação de footage, manifest de assets com provedor/URL original/licença, checkpoints humanos, registry de ferramentas/capacidades e seleção explícita de runtime. Aproveitar padrões, não importar como solução pronta.

### FootageFlow e Clypmint B-Roll
Referências para pesquisa de footage, múltiplos provedores, busca orientada por texto/narração, workspace, localização de trechos e download. Clypmint pode depender de API paga apesar do código cliente aberto. Separar código, serviço externo, custo, termos e licença do asset. Nenhuma integração está homologada.

### OpenChatCut e AI Video Production Editor
Referências de workspace/editor e interação com timeline. Não aprovados como editor central nem substitutos do pipeline determinístico. Adoção depende de auditoria de schemas, extensibilidade, controle por código, persistência e import/export.

### Quote Finder
Auxiliar para indexar transcrições, buscar citações e localizar trechos. Não substitui pesquisa factual, verificação de origem, direitos ou planejamento visual.

### Vox repository e materiais Vox
Referência de direção visual e orquestração: Style Key, through-line object, reference assets, roteiro por blocos, storyboard e manifests. Não cobre sozinho os cinco modelos. A auditoria integral do código do repositório não foi concluída; não tratá-lo como solução técnica validada.

### AI GEEK Documentary
Referência de Skill + engines separados: composição de documentos/cartões, motor 2D vintage, alinhamento temporal aproximado, sound bed e scripts FFmpeg. Útil como precedente, mas a identidade principal é investigativa e não resolve os cinco modelos. O alinhamento temporal existente não equivale a forced alignment fonético universal.

## 11. Estado técnico real da FASE C

Base ativa: DOCUMENTARY_PRODUCTION_SYSTEM v1.0.2; Python 3.14.4; Pillow 13.0.0; FFmpeg/FFprobe 7.1.1. Evidência registrada: 49/49 testes unitários informados pelo usuário e cinco smoke renders sintéticos de 1 segundo.

Fluxo: importer → asset registry → timeline builder → visual interpreter → engine adapters → composition engine → Pillow/FFmpeg renderer → concatenação/mux/QC.

Capacidades documentadas: importação segura de ZIP/manifest; validação de assets, IDs, hashes e aprovações; medição de áudio e offsets; interpretação de subset de visual specs; camadas básicas; movimentos de câmera limitados; cortes/fades; render e QC técnico.

Limites:
- nenhum episódio real completo homologado;
- Remotion não executado;
- Map/GIS especializado não implementado;
- I2V não é gerador integrado, somente consumo de clipe aprovado;
- sem parallax real automático de imagem achatada;
- sem rig 2D universal ou keyframes vetoriais arbitrários;
- sem cinco renderers completos e independentes;
- continuity bible não é interpretada semanticamente pelo renderer;
- QC automático não julga estética, repetição, legibilidade percebida ou coerência narrativa;
- cache, retomada e escalabilidade de episódio longo não homologados.

Testes unitários e smoke renders não equivalem a homologação. Exige-se pacote B→C real, execução no Windows, MP4 completo, relatório, inspeção de frames e áudio e aprovação estética.

## 12. Regras de qualidade e prevenção de erros

- Não criar centenas de imagens apenas para cumprir densidade numérica.
- Não deixar imagem estática cobrir longos trechos sem função narrativa.
- Não repetir zoom, pan, transição ou frase de encerramento como fórmula.
- Não concentrar animações apenas no fim dos capítulos.
- Não cortar textos, mapas, documentos ou elementos importantes.
- Não presumir que imagem achatada contém layers ou profundidade.
- Não confundir timestamp com compreensão semântica da narração.
- Não usar footage sem verificar conteúdo, origem, contexto e direitos.
- Não reutilizar asset rejeitado sem nova aprovação.
- Não confundir importação com interpretação nem adapter profile com integração.
- Não aprovar render apenas porque FFmpeg gerou MP4 ou QC técnico passou.
- Não solicitar aprovações repetidas sem necessidade.
- Preservar logs, hashes, versões e artefatos para diagnóstico e rollback.

## 13. Estrutura do repositório

- README.md, SKILL.md, CHANGELOG.md
- CORE/ — contexto, estado, contratos, orquestração, versionamento e eventos
- PHASE_A/, PHASE_B/, PHASE_C/ — especializações e adapters de fase
- ASSET_INTELLIGENCE/ — provedores, pesquisa, proveniência, direitos e registry
- VISUAL_MODELS/ — cinco modelos do Global Dossiers e bibliotecas independentes de outros canais
- ENGINES/ — composição, animação, mapas, I2V, timeline, render e QC
- CHANNELS/GLOBAL_DOSSIERS/ e CHANNELS/FERN_CHANNEL/ — identidade, episódios, projetos, assets e publicação
- SCHEMAS/, TESTS/, RESEARCH/, DOCUMENTATION/

Git armazena código, contratos, prompts, documentação, manifests, índices e metadados. Vídeos, renders, datasets e assets pesados ficam em armazenamento/entrega de arquivos. O pacote final poderá ser entregue em ZIP. Git LFS só será adotado se fizer sentido e seus limites/custos forem conhecidos.

## 14. Critérios de aceite da Etapa 1

A Etapa 1 consolida:
- responsabilidades e autoridade A/B/C;
- núcleo, canais, assets, modelos, motores e contratos;
- limitações técnicas e lacunas explícitas;
- padrões reutilizáveis das referências separados de dependências não aprovadas;
- regras temporais, de direitos, aprovação e QC;
- backlog técnico ordenado.

**Conclusão não significa** que todos os repositórios externos foram auditados linha a linha, que todos os adapters estão implementados ou que um episódio real foi homologado.

## 15. Backlog de entrada da Etapa 2

1. Criar modelo de dados canônico: Channel, Episode, EditorialPackage, VisualPlan, Scene, Beat, Asset, Source, Approval, EngineRequirement, Execution, Render e QCReport.
2. Definir schemas versionados A→B, B→C e núcleo, incluindo estados, IDs, timebase, hashes, proveniência e validação.
3. Implementar núcleo persistente, event log, versionamento, retomada e workspace por episódio.
4. Implementar registry de capabilities reais e seleção de motores sem fallback silencioso.
5. Construir adapters de pesquisa/asset providers com política de direitos e armazenamento.
6. Mapear campo a campo Vox Delivery v1.6, Visual Handoff v1.7 e B-C v1.1 com FASE C v1.0.2, sem alterar pacotes de origem.
7. Obter e auditar schemas completos do Visual Planning System v2.0.0.
8. Auditar código/licenças de OpenMontage, FootageFlow, Clypmint, OpenChatCut, AI Video Production Editor e Vox em profundidade antes de reutilizar módulos.
9. Preparar teste de episódio real end-to-end; não declarar homologação antes de cumprir os gates.

## 16. Precedência

Em conflito, prevalece:
1. decisão explícita mais recente do usuário;
2. arquitetura DOCUMENTARY_CHANNELS aprovada;
3. contratos A/B/C vigentes;
4. governança atual do canal/modelo;
5. manual visual e especificação técnica;
6. exemplos e documentos históricos.

Material antigo divergente permanece como histórico; não é silenciosamente apagado nem tratado como vigente.

---
**Resultado:** baseline arquitetural consolidado, limites técnicos registrados e backlog de implementação definido. A Etapa 2 começa após aprovação desta arquitetura pelo usuário.
