# Relatório de fechamento Git e homologação da recuperação — 2026-12-02

## Resultado

A recuperação arquitetural está publicada em `origin/main` no commit `c8a186627ed7c77413033dffe7f2fe37efba7faa`. Os testes solicitados passaram nesta revalidação local, incluindo Core, contratos/schemas, Asset Intelligence, FFmpeg/FFprobe, Remotion e WhisperX CPU/CUDA. As provas WhisperX e Remotion usaram material sintético e não homologam um episódio real.

Durante a auditoria, encontrei seis manuais do Global Dossiers que estavam presentes no snapshot e no disco, mas fora do commit por causa de uma regra ampla `models/` no `.gitignore`. Os seis arquivos correspondem ao snapshot após normalização de fim de linha do Git. A regra foi delimitada e os manuais foram incluídos nesta entrega para manter os destinos do README disponíveis. O cache real de WhisperX continua ignorado.

## 1. Auditoria Git

### Estado e publicação

No início da auditoria:

- `git status --short --branch`: `## main...origin/main` (árvore rastreada limpa).
- `git log -5 --oneline --decorate`: `c8a1866 (HEAD -> main, origin/main, origin/HEAD) Restore documentary architecture and prepare media environment`, seguido por `ff0736d`, `fbb6723`, `a6c0c20` e `73744d6`.
- `git remote -v`: `origin` aponta para `https://github.com/andrenig-lab/DOCUMENTARY_CHANNELS_CODEX.git` em fetch e push.
- `git diff` e `git diff --cached`: vazios antes das mudanças desta homologação.
- `HEAD` e `origin/main` resolviam para o mesmo hash completo acima. A recuperação já estava publicada; não havia commits de recuperação pendentes.

O commit diretamente responsável pela recuperação consolidada é `c8a186627ed7c77413033dffe7f2fe37efba7faa`. O histórico anterior contém commits de construção/restauração da arquitetura, mas não há outro commit local pendente a publicar. Este relatório registra o commit de recuperação; o commit desta entrega documental e a correção do `.gitignore` ficam visíveis no histórico após o push desta tarefa.

### Arquivos locais ignorados e segurança do push

Foram encontrados ambientes Python `.venv*`, `ENGINES/REMOTION/node_modules`, caches/modelos WhisperX, caches `__pycache__` e saídas de teste/render. Eles permanecem ignorados e não estão no índice Git. A consulta dos arquivos rastreados por nomes de credenciais, tokens, chaves, ambientes virtuais, caches ou modelos não encontrou correspondências. Os lockfiles de dependências são arquivos-fonte de reprodução e permanecem rastreados; nenhum modelo binário, mídia ou credencial foi incluído.

A regra genérica `models/` também escondia manuais Markdown em `VISUAL_MODELS/GLOBAL_DOSSIERS/MODELS/`. Ela foi substituída por `/models/`, mantendo o cache de máquina na raiz ignorado e explicitando `ENGINES/WHISPERX/models/`. Os seis manuais locais foram comparados por hash de blob normalizado com o snapshot e coincidem. A lista arquivo a arquivo está em [RECOVERY_FILE_INVENTORY_2026-12-02.csv](RECOVERY_FILE_INVENTORY_2026-12-02.csv).

## 2. Proveniência da arquitetura

Fonte comparada: snapshot `d90c89d876afb633ace7652196b5b275e5ff8e26` (`origin/architecture/portable-agent-skills`). Inventário: 298 caminhos do snapshot.

| Classificação | Quantidade | Observação |
|---|---:|---|
| Copiados sem alteração | 296 | Igualdade do blob Git, incluindo os seis manuais liberados da regra incorreta de ignore. |
| Adaptados | 2 | `PHASE_C_EXECUTION/PATCHES/VISUAL_INTENT_BRIDGE.md` (formatação) e `TOOL_CONTRACTS/GOOGLE_FLOW_MCP_PROVIDER_REVIEW.md` (registro da revisão de provedor de 2026-12-02). |
| Excluídos do snapshot | 0 | Nenhum dos 298 caminhos foi descartado nesta entrega. |
| Novos fora do snapshot | 36 | Inclui sincronização das 22 Skills, lockfiles e scaffolding local de Remotion/WhisperX, probe de alinhamento e documentação de ambiente. |
| Preexistente preservado | 1 | `BOOTSTRAP/CODEX_INITIAL_AUDIT_PROMPT_v1.0.0.md`, ausente do snapshot e mantido no projeto. |

Os nomes e hashes de todos os caminhos estão no CSV vinculado acima. A recuperação não escreveu no repositório original `Documentary_Channels`; o único remoto usado foi `DOCUMENTARY_CHANNELS_CODEX`.

### Core Python e contratos

O Core Python recuperado corresponde ao snapshot; não há adaptação local divergente do código Python em relação a essa fonte. Em comparação ao commit anterior à recuperação, o fechamento adiciona os adaptadores de entrega visual estruturada, exportação Vox B→C e ponte de renderer, além de atualizar os adaptadores de planejamento visual e Vox. `CORE/pyproject.toml` mantém pacote `documentary-channels-core` 0.1.0, Python `>=3.11` e nenhuma dependência de runtime. Remotion continua um renderer complementar; não substitui o Core.

Os contratos gerais A/B/C v1.1.0 continuam com a divisão de autoridade. A recuperação acrescentou contratos e relatórios técnicos aditivos no Core para renderer, preflight, probes sintéticas, especificações visuais e exportação Vox; não encontrei evidência de que esses documentos revoguem as autoridades das fases ou a imutabilidade do áudio.

## 3. Skills

- 22 Skills canônicas em `AGENT_SKILLS/` e 22 sincronizadas em `.agents/skills/`.
- Hashes dos arquivos sincronizados correspondem à origem. `scripts/sync_agent_skills.py --target codex --dry-run` retornou `unchanged=22`, `conflicts=0`, sem cópias ou atualizações necessárias.
- Validação de metadados: 22 pacotes aprovados.
- Auditoria estática de pacotes: PASS, 22 pacotes e zero lacunas de autoria.
- Auditoria de referências: PASS, 22 Skills, 68 referências e zero ausências.
- O catálogo de Skills entregue ao Codex nesta sessão expôs as 22 Skills do projeto; a descoberta em runtime está confirmada para esta sessão, além da correspondência estática de arquivos.
- `validate_skill_handoff.py` foi exercitado pela suíte de testes (e sua interface CLI foi inspecionada); não foi criado um handoff de episódio real.

## 4. Revalidação técnica

| Área | Comando/prova executada | Resultado |
|---|---|---|
| Core | `.venv\Scripts\python.exe -m unittest discover -s CORE/tests -v` — Python 3.12.10 | 172 testes passaram. |
| Contratos, schemas e Skills | `python -m unittest discover -s tests -v` — Python 3.14.4 | 64 testes passaram. |
| Asset Intelligence | `.venv\Scripts\python.exe -m unittest discover -s ASSET_INTELLIGENCE -p 'test_*.py' -v` — Python 3.12.10 | 16 testes passaram. |
| Skills | `python scripts/validate_agent_skills.py`; `python scripts/validate_skill_packages.py`; `python scripts/validate_skill_references.py` | 22 válidas; pacote PASS; 68 referências PASS. Dry-run de sync: 22 inalteradas, zero conflitos. |
| FFmpeg/FFprobe | `ffmpeg` gerou MP4 sintético H.264/AAC de 1 s; `ffprobe` leu codecs, dimensões, áudio e duração | PASS; FFmpeg e FFprobe 9.0.2. |
| Remotion | `remotion render src/index.jsx DocumentaryDemo output/documentary-demo-revalidation.mp4` | PASS; Remotion 4.0.548, 90 quadros, 1280×720, H.264. Arquivo ignorado. |
| WhisperX CPU | `scripts/whisperx_alignment_probe.py` no WAV sintético com transcrição fornecida, `--device cpu` | PASS; WhisperX 3.8.6, PyTorch 2.8.0+cpu, 6 palavras em áudio de 2,40375 s. |
| WhisperX GTX 970 CUDA | Mesmo probe e WAV, `--device cuda` | PASS; WhisperX 3.4.5, PyTorch 2.5.1+cu121, CUDA disponível, NVIDIA GTX 970, 6 palavras. |

Versões auxiliares detectadas: Node.js 24.15.0 e npm 11.12.1. Os resultados WhisperX são classificados pelo próprio probe como `SYNTHETIC_ALIGNMENT_PROBE_NOT_PRODUCTION`. O alinhador recebe áudio e transcrição explícita, grava somente JSON de alinhamento e não edita o áudio nem a transcrição aprovada.

## 5. Integridade dos contratos e limites

- FASE A segue autoridade editorial; FASE B planeja e aprova a interpretação visual; FASE C executa tecnicamente.
- Áudio/narração aprovados permanecem imutáveis. Os contratos exigem que o visual se ajuste à duração medida.
- WhisperX produz alinhamento temporal para revisão; não altera áudio e não reescreve o texto de entrada.
- Remotion é complementar e não substitui o Core Python.
- Global Dossiers continua com cinco modelos independentes: ARCHIVAL INVESTIGATION, CARTOGRAPHIC EDITORIAL, PAPER COLLAGE DOCUMENTARY, MIXED MEDIA MOTION GRAPHICS e CINEMATIC PAPER DIORAMA. FLAT VECTOR 2D permanece módulo de MIXED MEDIA.
- A identidade visual Fern continua NÃO DEFINIDA / NÃO APROVADA e não herda o catálogo Global Dossiers.
- Não há integração Google Flow em código executável. A revisão no contrato registra Flow como não integrado; não encontrei cliente, endpoint ou automação no código-fonte.
- Não houve episódio real, áudio aprovado real, geração de ativos para episódio, render de produção ou revisão audiovisual. As provas são sintéticas e locais.

## 6. Pendências e limitações

- Homologar um episódio real continua pendente; este fechamento prova apenas os caminhos técnicos pequenos acima.
- A pilha WhisperX da GTX 970 é uma configuração de compatibilidade antiga e isolada. O teste não mede duração longa, qualidade de diarização ou estabilidade de produção.
- Python 3.12.10 foi o ambiente local do Core/WhisperX; a versão suportada para implantação deve ser reavaliada antes de produção.
- A revisão de Google Flow é documental e limitada; não avalia MCPs de terceiros e não autoriza integração.
- O teste Remotion prova somente uma composição sintética de 90 quadros; não verifica cenas aprovadas nem sincronização com narração de episódio.

## 7. Próxima etapa recomendada

Iniciar o próximo episódio pelo `documentary-orchestrator`, após confirmar canal, tópico, duração e aprovações editoriais usuais; usar esta homologação apenas como evidência de prontidão técnica local, sem tratá-la como aprovação de produção.
