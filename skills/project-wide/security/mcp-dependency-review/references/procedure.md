# Procedimento

## 1. Localize

Procure dentro do repositório por `.mcp.json`, `.github/mcp.json`, `.cursor/mcp.json`,
`.vscode/mcp.json`, `.windsurf/mcp.json` e equivalentes rastreados, exemplos incluídos,
mais qualquer caminho que o operador nomeie.

## 2. Isole o seletor

Leia o JSON como texto e liste cada servidor. Separe o seletor de pacote das opções e do
executável:

- `npx`, `npm exec`, `bunx`, `pnpm dlx`, `yarn dlx`: o seletor é o pacote, inclusive o
  dado por `--package`. `-y` é contexto, não achado.
- `uvx`/`uv tool run`: com `--from`, o pacote vem desse valor e o nome seguinte é o
  executável; sem `--from`, o nome seguinte é pacote e executável.
- `pipx run`: com `--spec`, o pacote vem desse valor e o nome seguinte é o executável;
  sem `--spec`, o nome seguinte é pacote e executável.
- `docker run`: a imagem fica depois das opções e antes do comando do contêiner; volume,
  variável e argumento de opção não são a imagem.

Invocação ambígua ou não suportada vira REVISAR com o servidor listado; nunca adivinhe o
pacote nem execute para descobrir.

## 3. Classifique

| Seletor                                                 | Resultado | Motivo                               |
| ------------------------------------------------------- | --------- | ------------------------------------ |
| versão exata (`pkg@1.2.3`, `pkg==1.2.3`)                | SEGURO    | fixa só o seletor direto             |
| digest `@sha256:` completo (com ou sem tag)             | SEGURO    | fixa o conteúdo da imagem            |
| sem versão, `@latest`, outra dist-tag, `uvx pkg@latest` | ALTO      | resolve para código futuro           |
| imagem com tag ou sem tag, sem digest                   | ALTO      | toda tag pode mover                  |
| `^`, `~`, intervalo, curinga, `>=`, `==1.*`             | MÉDIO     | admite mais de uma versão            |
| caminho local, script, binário, editável, URL, VCS      | REVISAR   | exige revisão de fonte e integridade |

SEGURO vale só para o seletor direto: não prova integridade, procedência nem a árvore
transitiva sem lockfile ou controle equivalente. Não há veredito de segurança completo.

## 4. Recomende

Para pacote mutável, recomende a versão exata que o time revisou; para imagem, o digest
completo revisado, pois uma tag exata ainda pode mover. Não invente um pin com a última
versão do registro; a consulta de histórico é outra operação de rede e só ocorre a
pedido. Uma versão fixada ainda respeita o cooldown e a resolução congelada de
`rules/security/supply-chain.md`.

## 5. Relate

Uma tabela compacta: servidor | executor | seletor | classificação | correção sugerida,
mais o que não foi possível classificar e por quê. Sem credenciais e sem trechos de
configuração além do seletor.
