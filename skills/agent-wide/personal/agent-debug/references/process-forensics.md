# Forense de processos e sessões para loops de agentes

## Fronteira de evidência

Resolva o usuário afetado, a janela de tempo, o host, o workspace, o sintoma e a permissão para
inspecionar metadados locais de processo/sessão. Preserve corpos de mensagem, texto de prompt, valores
de segredo e atividade não relacionada do usuário. Registre comandos exatos, cwd, exit e metadados
decisivos sem despejar ambientes inteiros.

## Atribuir o produtor

Construa a ancestralidade (process ancestry) e os descendentes relevantes do processo. Para cada suspeito, registre PID,
PID pai, horário de início, tempo decorrido, identidade do executável, argv, cwd, caminhos de destino abertos,
crescimento de recursos e sessão ou serviço dono, quando observável. Correlacione essa evidência
com invocações recentes de ferramentas do agente e timestamps do sistema de arquivos dentro da janela declarada.

Inspecione os donos de persistência que podem recriar o processo: arquivos de inicialização de shell,
carregadores de ambiente, shims de executáveis, units de serviço ou de usuário, timers, cron,
hooks de login/sessão, hooks de editor/provider e runtime declarado do projeto. Um
executável apagado não prova que o produtor sumiu se um dono de inicialização o recriar.

## Contenção e correção

Antes de efeitos, identifique PIDs exatos e arquivos-fonte canônicos exatos. Não mate todos os
processos que compartilham um nome de interpretador e não apague recursivamente um diretório amplo de binários
ou configuração. Pare apenas o produtor estreito quando a solicitação ativa
autoriza contenção e seu impacto é conhecido.

Corrija o dono canônico persistente, não um carregador gerado ou um sintoma em execução.
Remova apenas resíduos gerados atribuíveis por meio do seu dono de limpeza. Preserve a primeira
falha e todo processo/arquivo não relacionado.

## Prova

Exercite o caminho de inicialização ou invocação corrigido, verifique que o carregador não entra em
recursão nem reexecuta o processo, observe a árvore de processos na janela relevante e prove que uma segunda invocação
é estável. Relate produtor, dono de persistência, correção, PIDs/arquivos contidos, evidência de
runtime, processos restantes e qualquer fronteira que não pôde ser inspecionada. CPU estável
sozinha não é prova de causa raiz.
