# Segurança

Achou uma falha? Obrigado por avisar antes de divulgar.

## Como reportar

Abra um relato privado em **[Security → Report a vulnerability](https://github.com/TheDougg/TheDougg/security/advisories/new)**. Só eu vejo o conteúdo. Não abra issue pública para falha de segurança.

Ajuda muito se o relato trouxer:

- o que você encontrou e onde (URL, arquivo ou endpoint);
- os passos para reproduzir;
- o impacto que você enxerga.

Respondo assim que possível e te mantenho a par da correção. Se você quiser, o crédito vai no commit que corrige.

## O que entra

- Este repositório: o README, os workflows em [`.github/workflows`](.github/workflows) e o Worker do jogo da velha em [`worker/`](worker/src/index.mjs).
- Os plugins do Camunda Modeler: [re-xlsx](https://github.com/TheDougg/camunda-modeler-re-xlsx), [re-lint](https://github.com/TheDougg/camunda-modeler-re-lint) e [re-docs](https://github.com/TheDougg/camunda-modeler-re-docs).
- Falhas nos produtos (SimulAI Academy, DataLock, Dividiu) também podem chegar por aqui.

## O que peço

- Teste só com as suas próprias contas e dados.
- Nada de negação de serviço, spam ou engenharia social.
- Me dê um prazo razoável para corrigir antes de publicar.

## O que protege este perfil

- O Worker só aceita jogada que venha de um clique no perfil, com limite por IP, limite geral e reserva da cota da API.
- As GitHub Actions são fixadas por commit, e o job que roda código de terceiros não tem permissão de escrita.
- A `main` não aceita force-push nem pode ser apagada.

---

**English:** found a vulnerability? Please report it privately through [Security → Report a vulnerability](https://github.com/TheDougg/TheDougg/security/advisories/new) instead of opening a public issue. Include what you found, steps to reproduce and the impact you see. Test only with your own accounts and data, and give me reasonable time to fix it before disclosing.
