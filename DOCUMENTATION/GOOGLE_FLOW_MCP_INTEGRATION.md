# Integração Google Flow MCP — revisão e decisão

**Data de revisão:** 2026-12-02  
**Estado:** `BLOCKED_AGE_ELIGIBILITY`; nenhum MCP Flow foi instalado, ativado ou autenticado.  
**Fase:** fornecedor de mídia da FASE C, sempre subordinado à direção visual aprovada da FASE B.

## Decisão operacional

A ajuda oficial do Google exige idade verificada de **18 anos ou mais** para usar o Google Flow. Este projeto está sendo operado por uma pessoa na faixa de 13–17 anos. Por isso, esta tarefa não pode iniciar login, conectar uma conta, habilitar ferramentas MCP de Flow ou gerar mídia. A regra não será contornada com cookies, outra conta, outro endpoint ou automação.

O Flow permanece um fornecedor opcional e substituível no desenho do projeto. A retomada exige um operador elegível que use sua própria conta, esteja numa região aceita e concorde com os termos atuais. Este registro não autoriza esse uso nem altera a idade mínima do serviço.

Fonte oficial consultada em 2026-12-02: [requisitos de acesso ao Flow](https://support.google.com/flow/answer/16353333?hl=en) e [FAQ do Labs](https://labs.google/fx/faq).

## Auditoria dos repositórios solicitados

O código foi clonado em pasta temporária e inspecionado, incluindo licença, package/lockfiles, handlers de ferramentas, login/browser e busca de endpoints, leitura de cookies e mecanismos anti-bot. Nenhum código de terceiros foi copiado para o repositório.

| Repositório | Licença / revisão | Compatibilidade e operações | Segurança, limitações e decisão |
|---|---|---|---|
| [QueirozSan/flow-mcp](https://github.com/QueirozSan/flow-mcp) | MIT; `main` em `42377d0` (2026-11-16), sem tag/release observada; pacote declara 1.0.0, mas `npm view flow-mcp@1.0.0` retornou 404. Testes do projeto: 9 aprovados após `npm ci --ignore-scripts`. | Node 20+, Chrome, declara Windows e Codex. Gera imagem/vídeo pela interface Flow; download/upload; healthcheck. Interface depende do compositor em português pt-BR. | Usa perfil Chrome dedicado e login normal do usuário; não há senha digitada pelo MCP, nem endpoint privado de Flow detectado no código revisto. O login consulta a API de cookies do navegador e usa somente nomes de cookies para detectar sessão; os valores não são exportados deliberadamente. Geração de vídeo exige `maxCredits` explicitamente suficiente e a tool documenta erros/bloqueios. Candidato tecnicamente mais compatível, mas não instalado nem habilitado por causa do requisito oficial de idade. Clone Git, não distribuição npm. |
| [ParkSangGwon/google-flow-mcp](https://github.com/ParkSangGwon/google-flow-mcp) | MIT; package `0.3.1`, lockfile e projetos unit/contract/E2E. Commit de `main` observado: `bb7b130`, datado de 2026-12-03, posterior à data local desta revisão; versão publicada no npm informa outro `gitHead`. | Node 20+, MCP stdio, geração de imagens/vídeos, downloads e scene builder; UI inglês/coreano e Chrome com porta/configuração local. | O download chama `labs.google/fx/api/trpc/media.getMediaUrlRedirect`, endpoint não documentado. Rejeitado pelo limite da tarefa contra endpoints privados. Não configurado. |
| [Youseefee/google-flow-mcp](https://github.com/Youseefee/google-flow-mcp) | MIT; `main` em `af96b7f` (2026-10-29), um commit observado e sem release. package-lock presente. | Node/Playwright, declara Windows, imagem/vídeo, personagens/cenas e download. | O código acessa `localStorage`/sessão, modifica a detecção `navigator.webdriver` e chama o endpoint tRPC não documentado de download. Rejeitado pelos limites de segurança e endpoints. |

## Alternativas públicas pesquisadas

- [RohaanA/google-flow-mcp](https://github.com/RohaanA/google-flow-mcp): projeto adicional encontrado na pesquisa. README descreve leitura por web API própria do Flow e geração por interface; não foi escolhido. A API de leitura é privada/não documentada para este projeto, então requer revisão adicional antes de qualquer uso.
- [ffroliva/gflow-cli](https://github.com/ffroliva/gflow-cli): alternativa mais ampla com CLI/MCP para Codex e múltiplos modelos. Não é API oficial do Flow; a documentação descreve sessão autenticada de Flow e driver de navegador. Não foi instalado nem auditado em profundidade nesta tarefa e não remove a restrição etária do serviço.
- [Veo MCP via AceDataCloud](https://github.com/AceDataCloud/VeoMCP): acessa serviço/API de terceiro com token ou OAuth e medição própria; não é Google Flow e não é uma substituição silenciosa autorizada.
- A API de vídeo de Veo na Google Cloud é um produto diferente do Flow. A arquitetura não troca de fornecedor sem decisão explícita e verificação de custo, acesso e direitos.

## Compatibilidade Codex e configuração

A documentação oficial do Codex consultada confirma suporte a MCP stdio no aplicativo desktop e a configuração compartilhada em `~/.codex/config.toml`; projetos confiáveis também podem usar `.codex/config.toml`. A aplicação requer reinício para recarregar mudanças. Fonte: [MCP no Codex](https://developers.openai.com/codex/mcp).

**Nenhuma entrada `mcp_servers.google_flow` foi gravada.** Isso evita expor ferramentas que permitem entrar no serviço que o operador atual não pode usar. O MCP instalado não pode ser marcado como disponível, autenticado ou pronto para o piloto. Após uma revisão de elegibilidade e segurança, a configuração deve:

1. apontar para um checkout local de commit revisado, não para `@latest`;
2. usar perfil Chrome dedicado e caminho de mídia de staging fora do Git;
3. permitir apenas healthcheck, geração e download necessários;
4. usar aprovação `prompt` e timeout adequado;
5. nunca passar `maxCredits` sem aprovação específica de custo;
6. não expor ferramentas de upload, gerenciamento de conta ou vídeo se não forem necessárias;
7. registrar arquivos gerados como `AI_GENERATED` / `PENDING_REVIEW` com prompt, settings, projeto/job e SHA-256, sem tratar como arquivo histórico.

## Evidência e pendências

- Fonte do repositório selecionado foi testada localmente (`npm ci --ignore-scripts`; `npm test`: 9/9). Isso testa somente a implementação do MCP, não a conexão à conta, UI, geração, download ou reinício do Codex.
- Nenhum Chrome foi aberto por esta integração, conta conectada ou crédito consumido.
- O perfil legítimo de usuário, geração de imagem, integridade do download e reconexão após reinício permanecem não testados.
- A disponibilidade regional e a conta são verificações do operador elegível, não inferências deste documento.
