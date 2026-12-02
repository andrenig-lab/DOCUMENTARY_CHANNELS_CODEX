# Integração Google Flow MCP e Google AI Studio TTS

**Data da atualização:** 2026-12-02  
**Servidor MCP escolhido:** [GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp)  
**Estado da escolha:** selecionado pelo usuário para instalação no ambiente local do Codex.  
**Estado da instalação/conexão:** não inferir; registrar somente após evidência do ambiente local.  
**Escopo:** Flow/Nano Banana para imagens na FASE B; Google AI Studio TTS para narração na FASE A.

## 1. Autoridade das fases — invariável

A integração de ferramentas não altera a ordem nem a responsabilidade das fases do DOCUMENTARY_CHANNELS.

- **FASE A — PRODUÇÃO EDITORIAL:** autoridade editorial. Produz pesquisa, tese, evidências, claims, cronologia, arquitetura narrativa, roteiro e narração. A narração é gerada, revisada e aprovada nesta fase.
- **FASE B — MONTAGEM VISUAL PLANEJADA:** autoridade visual. Recebe roteiro e narração aprovados e imutáveis; planeja cenas, decupagem, identidade visual, composição, prompts, imagens, mapas, documentos e demais ativos visuais. Google Flow/Nano Banana é um provedor de geração de imagens que pode ser usado nesta fase.
- **FASE C — EXECUÇÃO TÉCNICA:** recebe o pacote editorial e visual aprovado; faz intake, validação, alinhamento, montagem, animação, renderização e QC. Não gera, reescreve, substitui, acelera, encurta, estica, corta ou reordena a narração aprovada.

O MCP é apenas um adaptador de ferramentas. Não assume autoridade editorial da FASE A nem autoridade visual da FASE B.

## 2. Estado de elegibilidade e acesso do Google Flow

Correção documental registrada em 2026-12-02:

- A afirmação anterior de que o projeto era operado por pessoa de 13–17 anos foi originada pelo contexto de uma sessão anterior do assistente. Não era evidência independente sobre o operador nem sobre o projeto como um todo.
- O usuário informa que as configurações atuais da conta OpenAI mostram classificação 18+. Isso é informação sobre a conta OpenAI, não prova de verificação de idade pelo Google.
- O usuário realizou login diretamente no site oficial do Flow e a lista autenticada de projetos foi exibida. Isso comprova que o acesso ao Flow foi permitido naquele momento.
- A página observada não mostrou confirmação explícita da verificação de idade Google. Portanto, **Google-verified age permanece PENDING / não confirmada**.
- O Brasil consta na lista pública de regiões suportadas consultada em 2026-12-02; isso não prova a região real da conta.

Não inferir a verificação de idade Google a partir da classificação OpenAI ou do acesso observado. Não registrar bloqueio de elegibilidade com base na sessão anterior.

## 3. Provedor Google Flow — FASE B

O usuário escolheu [GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp) como repositório MCP para a integração local do Codex. A escolha substitui o candidato anterior. Não trocar por outro provedor sem decisão explícita do usuário.

Escopo pretendido:
- geração de imagens estáticas com o compositor padrão do Flow;
- selecionar Nano Banana visível no seletor do Flow;
- usar `flow_generate` com `type: "image"`;
- usar `max_credits: 0` como limite configurado;
- não usar Flow Agent;
- baixar o original e encaminhar ao Asset Intelligence;
- registrar ativos gerados como `AI_GENERATED` / `PENDING_REVIEW`, nunca automaticamente aprovados.

Fora do escopo:
- geração de vídeo, image-to-video, continuação ou edição de vídeo;
- `flow_agent_images` e qualquer geração por Agent;
- ferramentas de upload, gestão de conta, personagem, narração nativa do Flow ou montagem do Flow, salvo autorização posterior explícita;
- qualquer operação cujo custo não esteja claramente identificado como zero.

O usuário já autorizou a substituição do repositório escolhido, mas isso não é evidência de instalação, autenticação ou execução local. Não declarar essas etapas concluídas sem relatório do Codex/ambiente Windows.

## 4. Provedor de narração — Google AI Studio TTS / FASE A

O fluxo editorial atual do usuário utiliza o modelo **Gemini 2.5 Flash Preview TTS** no Google AI Studio, com a voz **Charon**, no nível gratuito.

A narração deve permanecer na FASE A:
1. fechar o texto editorial aprovado para narração;
2. preparar direção de interpretação sem reescrever o texto;
3. gerar no Google AI Studio TTS com Charon;
4. ouvir, revisar e aprovar o áudio;
5. congelar texto e áudio aprovados, identificando versão, hash e duração;
6. entregar à FASE B como referência temporal e narrativa imutável.

A FASE B planeja todos os visuais em função do áudio aprovado. A FASE C executa a montagem respeitando a duração e a sequência desse áudio.

### Recursos do GTAI-1/flow-mcp relacionados à voz

O código do repositório consultado expõe:
- `flow_narrate`, com `engine: "gemini"`;
- seleção de voz Gemini, incluindo Charon;
- campo textual `style` para orientação breve de interpretação;
- `flow_voices` para listar vozes e disponibilidade;
- gravação do áudio localmente em M4A, com processamento FFmpeg.

O código consultado chama o endpoint Gemini TTS usando uma chave Google AI Studio armazenada localmente em `~/.flow-mcp/gemini-key` ou fornecida por variável de ambiente. A chave nunca deve ser enviada em chat, commit, logs ou arquivos do repositório.

**Limitação importante:** o schema atual de `flow_narrate` limita `text` a 3.000 caracteres e possui somente uma orientação textual curta em `style`. O código chama `Say {style}: {text}`; não implementa os blocos expressivos completos, tags de emoção estruturadas ou múltiplos speakers do Playground TTS mostrado pelo usuário.

**Fallback Kokoro:** o código atual troca automaticamente para Kokoro quando Gemini retorna erro de quota/429. Isso não pode ser aceito silenciosamente para a narração principal, pois a voz Charon aprovada não pode ser substituída. Para a produção editorial, qualquer falha ou quota esgotada deve interromper a geração e pedir decisão do usuário; não aceitar fallback automático. A alternativa é usar diretamente o AI Studio manualmente, mantendo o mesmo modelo/voz.

O uso de API TTS possui cotas próprias, independentes dos créditos do Google Flow. Não prometer uso ilimitado. Confirmar o nível de acesso, limites e termos atuais antes de lotes extensos. A documentação de preço/uso gratuito também pode ter implicações próprias de privacidade e uso de dados; não tratar como equivalente a uma interface web sem revisar a política aplicável.

## 5. Direção expressiva da narração — FASE A

A FASE A pode manter uma camada de direção de voz separada do texto falado:
- emoção/intenção narrativa;
- intensidade;
- entonação;
- ritmo pretendido;
- pausas e ênfases;
- pronúncia de nomes próprios;
- mudança de intenção entre parágrafos/trechos.

Essa camada não altera o roteiro aprovado. Marcadores como `[amused]`, `[laughs]`, `[aggression]` e outros observados no Playground são instruções expressivas, não palavras a serem incorporadas ao texto narrado.

Não presumir que a API usada por `flow_narrate` reproduz integralmente os controles e blocos do Playground. Para usar esses recursos avançados, verificar o formato efetivamente suportado pela API/modelo ou manter a geração no Playground do AI Studio. Não declarar equivalência sem teste real.

## 6. Imutabilidade e contrato de handoff do áudio

O áudio aprovado pela FASE A é um artefato editorial imutável para as fases seguintes.

Metadados mínimos:
- episode_id;
- script_version e script_hash;
- narration_asset_id e narration_version;
- arquivo original aprovado;
- SHA-256;
- formato, sample rate, canais e duração;
- modelo TTS e versão identificável;
- voz (Charon);
- idioma;
- parâmetros/direção expressiva utilizados;
- data de geração e aprovação;
- status editorial de aprovação.

Se houver qualquer alteração de texto, voz ou áudio, isso exige nova versão e nova aprovação na FASE A. FASE B e FASE C não podem modificar o artefato aprovado para acomodar visuais ou montagem.

## 7. Asset Intelligence e estados

- Imagens do Flow: `AI_GENERATED` / `PENDING_REVIEW` até revisão e aprovação visual da FASE B.
- Narração: ativo editorial produzido e aprovado pela FASE A; não classificar como ativo visual pendente da FASE B.
- Proveniência deve registrar provedor, modelo, prompt/configuração, timestamp, arquivo original e SHA-256 quando aplicável.
- Não marcar automaticamente nenhum ativo como aprovado.

## 8. Configuração e operação Codex

A instalação local do `GTAI-1/flow-mcp` e seu registro no `%USERPROFILE%\.codex\config.toml` são tarefas do ambiente Windows/Codex. Preservar entradas existentes e não sobrescrever o arquivo completo.

A configuração MCP deve ser mínima e o escopo operacional do projeto deve restringir a utilização às operações explicitamente autorizadas acima. Ferramentas MCP que não sejam necessárias à tarefa não devem ser chamadas. Segredos e perfis do Chrome permanecem fora do Git.

## 9. Fontes e limites de evidência

- Código e documentação do provedor escolhido: https://github.com/GTAI-1/flow-mcp
- Google Flow: https://support.google.com/flow/answer/16353333
- Google AI Studio TTS: https://ai.google.dev/gemini-api/docs/speech-generation
- Preços/limites Gemini API: https://ai.google.dev/gemini-api/docs/pricing

Separar sempre: (a) recursos descritos no código/documentação, (b) comportamento efetivamente testado, (c) configuração local instalada e (d) uso real em produção. Não promover um estado para outro sem evidência.
