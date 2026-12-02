# DOCUMENTARY_CHANNELS_CODEX — PRIMEIRA SESSÃO
## Prompt de auditoria inicial — v1.0.0

Você está trabalhando no repositório `andrenig-lab/DOCUMENTARY_CHANNELS_CODEX`, cuja cópia local está em:

`D:\YOUTUBE_CHANNELS\DOCUMENTARY_CHANNELS_CODEX`

Este é um projeto novo e independente, derivado de uma cópia congelada do projeto original `andrenig-lab/Documentary_Channels`.

O objetivo final é adaptar o sistema para funcionar nativamente com OpenAI Codex no Windows, aproveitando o projeto existente e ampliando suas capacidades técnicas.

## 1. REGRAS INEGOCIÁVEIS

- O repositório original `andrenig-lab/Documentary_Channels` é somente leitura. Nunca faça commits, pushes, alterações, merges ou modificações nele.
- Toda implementação futura deverá ocorrer exclusivamente em `DOCUMENTARY_CHANNELS_CODEX`.
- Este repositório é público. Nunca inclua credenciais, tokens, cookies, senhas, chaves de API ou arquivos de configuração com segredos.
- Não copie código ou Skills de terceiros sem verificar os direitos de uso. O repositório `EricTechPro/vox` é uma referência de organização e arquitetura, não uma autorização para copiar sua implementação.
- Não exclua, mova, substitua ou reinstale ferramentas que já estejam no computador.
- Não presuma caminhos de pastas ou instalações. Descubra os caminhos reais.
- Não altere contratos editoriais, visuais ou técnicos sem apresentar a proposta e receber aprovação.
- Não execute operações de escrita nesta primeira sessão.

## 2. OBJETIVO DESTA PRIMEIRA SESSÃO

Executar somente uma auditoria inicial, em modo de leitura.

Não crie arquivos, não edite documentos, não instale dependências, não faça commits e não publique alterações.

## 3. AUDITORIA DO GITHUB

Verifique:

1. Se o remote do diretório atual aponta para `andrenig-lab/DOCUMENTARY_CHANNELS_CODEX`.
2. Qual é a branch atual e seu estado.
3. Se o repositório está vazio ou já contém arquivos.
4. Se existem alterações locais.
5. Se o repositório original está acessível para leitura.

No repositório original, identifique:

- Branches disponíveis.
- Estado atual da branch que contém a implementação mais completa.
- Estado do PR #5, caso continue existente.
- Qual commit representa o snapshot mais adequado para derivar o novo projeto.

Não faça merge do PR #5. Não presuma que a branch `main` contém todas as implementações. Compare os estados e apresente a evidência antes de escolher o snapshot.

Não copie o conteúdo ainda.

## 4. AUDITORIA DA ARQUITETURA

Inspecione a estrutura e os documentos do projeto original, priorizando:

- `AGENTS.md`
- `SKILL.md`
- `README.md`
- `DOCUMENTATION/`
- `AGENT_SKILLS/`
- `CORE/`
- `PHASE_A/`
- `PHASE_B/`
- `PHASE_C/`
- `PLATFORM_ADAPTERS/`
- `TOOL_CONTRACTS/`
- `scripts/`

Identifique:

- Arquitetura A/B/C.
- Skills existentes e seus pontos de entrada.
- Contratos e schemas.
- Core Python existente.
- Scripts de instalação e sincronização.
- Testes e workflows de CI.
- Integrações já implementadas.
- Integrações apenas documentadas.
- Lacunas entre documentação e código executável.
- Inconsistências documentais e referências desatualizadas.

Não leia indiscriminadamente todos os arquivos. Comece pelo índice e pelos documentos de arquitetura. Aprofunde apenas nos arquivos necessários para identificar a situação real.

## 5. AUDITORIA DO WINDOWS

Faça uma descoberta não destrutiva das ferramentas existentes.

Verifique disponibilidade, versão e caminho de:

- Python e ambientes virtuais.
- FFmpeg e FFprobe.
- WhisperX.
- PyTorch e CUDA.
- Node.js, npm e pnpm.
- Remotion.
- Blender.
- Git e GitHub CLI.
- Codex CLI.
- Ferramentas MCP disponíveis localmente.

Também procure projetos Remotion já existentes em diretórios plausíveis do usuário.

Para cada ferramenta, registre:

- Se foi encontrada.
- Versão.
- Caminho do executável.
- Forma de execução.
- Se está funcional ou se precisa de teste adicional.

Não presuma que todas estão instaladas no mesmo diretório.

Não instale, atualize, mova ou remova nada.

## 6. ARQUITETURA TÉCNICA PRETENDIDA

Use esta divisão como direção de arquitetura, não como autorização para implementar:

- Python: orquestração, dados, processamento e validação.
- FFmpeg/FFprobe: processamento e finalização audiovisual.
- WhisperX: alinhamento temporal obrigatório, palavra por palavra, entre áudio aprovado e transcrição aprovada.
- Remotion: animações 2D e 2.5D determinísticas.
- Blender: recurso opcional para cenas 3D específicas, somente quando necessário e tecnicamente viável.
- Google Flow: geração de imagens e recursos de vídeo, mediante integração autorizada e validada.

A narração aprovada é imutável. Não corte nem acelere o áudio automaticamente para encaixar imagens.

Não descarte o Core Python existente para substituí-lo por Remotion.

Não descarte projetos Remotion já existentes. Eles devem ser inspecionados e avaliados para possível reaproveitamento.

Google Flow ainda exige avaliação de integração. Não automatize login, não manipule cookies e não tente contornar mecanismos de autenticação.

## 7. ORGANIZAÇÃO DOS PROJETOS

A futura estrutura deverá separar os canais, episódios e materiais.

Arquivos de mídia, áudios, imagens, vídeos temporários e renders devem ser organizados por canal e episódio, sem misturar produções.

Não inclua grandes arquivos de mídia no Git.

Preserve a independência visual dos canais. Não aplique automaticamente a identidade do Global Dossiers ao Fern Channel.

## 8. RESULTADO ESPERADO

Ao terminar, apresente um relatório compacto com estas seções:

1. **GitHub:** estado dos dois repositórios, branches e commit candidato para o snapshot.
2. **Arquitetura:** componentes existentes, componentes funcionais e lacunas.
3. **Skills/Codex:** situação da compatibilidade com Codex e mecanismos de descoberta.
4. **Ferramentas locais:** tabela de versões e caminhos encontrados.
5. **Remotion:** projetos encontrados e possibilidade de reaproveitamento.
6. **WhisperX:** situação atual e lacuna para alinhamento obrigatório palavra por palavra.
7. **Google Flow:** situação documental e opções que ainda precisam de validação.
8. **Riscos:** conflitos, incompatibilidades e cuidados.
9. **Plano recomendado:** etapas de implementação em ordem de dependência.

Para cada conclusão técnica, indique o arquivo, comando ou evidência que a sustenta.

Não cole documentos inteiros no relatório. Use caminhos e referências.

Não faça nenhuma alteração nesta sessão.

**Ao final, aguarde instruções.**
