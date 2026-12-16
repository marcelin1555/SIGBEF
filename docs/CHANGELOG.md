# Changelog

Todas as mudanças relevantes deste projeto serão documentadas aqui.

## [1.15.0] — 2026-12-16

Correções de segurança, o aplicativo Android com visual novo e um
script para passar a ficha de empréstimos em planilha para o sistema.

### Segurança (16/12)

- **O bloqueio por senha errada vale com tentativas em paralelo.** A
  tentativa passa a ser contada antes de a senha ser conferida. Antes,
  vinte tentativas simultâneas passavam todas pelo limite de cinco
- **O envio de e-mail valida o certificado do servidor** e não manda a
  senha se o servidor não oferecer STARTTLS
- **A API derruba conexão parada em 15 segundos**, que antes prendia
  uma thread indefinidamente
- Testes de regressão para injeção de SQL no login e nas buscas

### Corrigido (16/12)

- A busca do acervo dava erro de sintaxe quando um código com hífen
  vinha junto de outra palavra ("machado 978-85")

### Novo (16/12)

- `tools/importar_ficha.py` passa para o banco os empréstimos anotados
  na ficha em planilha, com as datas originais. Tem prévia, faz backup
  antes de gravar e lista as linhas que precisam de conferência

### Corrigido (03/11)

- **Renovar não encurta mais o prazo.** A renovação contava sempre a
  partir de hoje: quem renovava cedo gastava uma renovação sem ganhar
  nenhum dia, e um exemplar de coleção (60 dias) voltava para o prazo
  de 14. Agora o prazo é somado à data prevista atual, ou a hoje se o
  empréstimo já venceu, e exemplar de coleção usa o prazo de coleção
- **Dois pedidos ao mesmo tempo não furam mais o limite.** Empréstimo,
  coleção e reserva conferem e gravam numa única transação
  (`BEGIN IMMEDIATE`). Antes, o `sqlite3` só abria a transação na hora
  de gravar, depois da conferência, e dois pedidos simultâneos podiam
  passar do limite de empréstimos ou duplicar uma reserva
- **O login do aplicativo aceita só leitores** (aluno e professor).
  Errar a senha da bibliotecária pela rede não trava mais a conta dela
  no balcão. Para a equipe, `POST /api/v1/login` responde **401**
- O teste de restauração de backup não quebra mais ao rodar duas vezes
  na mesma pasta

### Aplicativo Android (06/11)

- Visual novo: cabeçalho branco com divisória fina, barra de navegação
  do Material 3, cartões sem sombra, botões em pílula e ação em azul.
  **Nenhuma regra mudou**: empréstimo, reserva e renovação seguem iguais
- As janelas de diálogo voltaram ao canto de 28dp; com o canto em 50%
  viravam uma cápsula e cortavam título e botões
- O guia visual do aplicativo passou a ser `sigbef-mobile/DESIGN.md`

### Por dentro (07/11)

- As regras de negócio saíram de um arquivo de 3.168 linhas
  (`servicos.py`) para o pacote `sigbef/servicos/`, com um módulo por
  assunto. Quem usa `servicos.nome_da_funcao` não precisa mudar nada
- As dependências só descem: telas e API → `servicos` → `reservas` →
  `database`. Nenhuma tela fala mais direto com o banco, e
  `tests/test_camadas.py` falha se alguma voltar a falar
- `RegraNegocioError` mora em `sigbef/erros.py`; a leitura de
  configuração numérica é `database.get_config_int` e `get_config_float`
- 746 testes no desktop (3 novos, os das camadas)

### Site e documentação

- Site: números com a fonte citada, imagens mais leves, seção de
  reconhecimentos, página de eventos, fonte e cores do guia da marca
  (26/10 e 03/11)
- Créditos da Morrow Studio no diálogo Sobre e no rodapé do site
- README reorganizado por público, com a arquitetura e o modelo de
  dados de hoje

## [1.14.1] — 2026-09-26

Mesmo conteúdo da 1.14.0, agora **com o instalador do Windows**.

O instalador da 1.14.0 não foi gerado: um teste novo, o que confere o
tamanho do texto, comparava a escala com três casas decimais, e o Tk
do Windows usado na compilação arredonda esse número por dentro (1,15
virou 1,1485). O sistema estava certo; o teste era exigente demais. Ele
agora aceita 1% de diferença — ainda pega o defeito que existe para
pegar, que é o fator se acumular (daria 1,32).

Tudo o que mudou na 1.14.0 está logo abaixo.

## [1.14.0] — 2026-09-26

Três mudanças para quem usa o sistema todo dia: a **busca** passa a
achar o que se digita, sem se preocupar com acento; a **tela** ficou
com um botão principal por seção e um passo a passo na primeira vez; e
dá para usar o SIGBEF **sem mouse**, com texto maior e cores com
contraste de verdade.

### Busca que acha o que o aluno digita

A busca era um `LIKE`, e o `LIKE` do SQLite só ignora maiúscula em
ASCII: `Á` e `á` eram letras diferentes, e `ã` não era `a`. Medido no
acervo real do CEFE:

| O aluno digita | Achava | Com o acento certo |
|---|---|---|
| `joao` | 0 | `João` → 61 |
| `memorias` | 0 | `Memórias` → 27 |
| `coracao` | 0 | `Coração` → 14 |
| `matematica` | 0 | `Matemática` → 6 |
| `machado casmurro` | 0 | — |

Quem digita no celular quase nunca põe acento. E a planilha importada
veio metade sem acento, então o contrário também acontecia: `portugues`
achava 23 livros e `Português` só 2. Quem escrevia certo era punido.

- A busca agora usa o **FTS5** do próprio SQLite, com o tokenizador que
  tira acento. Sem dependência nova: vem junto com o Python
- **Acento e maiúscula não importam mais**, nos dois sentidos
- **Palavras em qualquer ordem e em qualquer campo**: `machado casmurro`
  acha o livro pelo autor e pelo título ao mesmo tempo
- **Prefixo enquanto digita**: `casm` acha *Dom Casmurro*
- **Busca por tombo**, que o README prometia e não existia. E ISBN com
  ou sem hífen acham o mesmo livro
- **O mais relevante primeiro**: quem digita `1984` recebe o livro
  *1984* no topo, e não o que vier antes em ordem alfabética

Vale para todas as buscas: acervo da bibliotecária, pesquisa do aluno,
seletor do empréstimo de coleção e a API — então o **aplicativo Android
melhora sem mudar uma linha de Kotlin**.

### E ficou mais rápida — muito, no caso que mais importava

Medido com 250 mil livros:

| Busca | Antes | Depois |
|---|---|---|
| `historia` | **0 livros em 5,2 s** | 25.370 em 125 ms |
| `joao` | **0 livros em 6,6 s** | 31.250 em 166 ms |
| `História` | 25.370 em 306 ms | 25.370 em 143 ms |

A busca antiga era **mais lenta justamente quando não achava nada**:
sem casar no título, o `OR` descia na subconsulta de autores linha por
linha, 250 mil vezes. O aluno sem acento esperava seis segundos para
ouvir "nada encontrado".

### Mudança de comportamento, deliberada

**Pedaço do meio de uma palavra não acha mais.** O `LIKE` achava
`ética` dentro de *Poética* e *Aritmética* — no acervo do CEFE, 8 dos 9
resultados eram ruído; o único livro de fato sobre ética era *PCN
Transversais e Ética*, que continua aparecendo. Busca por prefixo de
palavra é o que qualquer buscador faz.

### Como o índice fica certo

- **Mantido por gatilhos no banco**, e não por chamadas espalhadas no
  código. Cadastro, edição, importação, tombo, exclusão e reset mexem
  no acervo por caminhos diferentes; um índice que depende de cada um
  lembrar de avisá-lo fica desatualizado no primeiro que esquecer
- **Empréstimo não custa nada à busca**: os gatilhos de exemplar só
  olham tombo, então mudar o status numa devolução não reindexa
- **O banco da escola se atualiza sozinho** na primeira subida: 54 ms
  para o acervo do CEFE, 3,2 s para 250 mil livros, uma vez só. Se o
  índice estiver incompleto — subida interrompida, backup antigo
  restaurado —, ele se refaz
- **Entrada hostil não derruba**: aspas, parênteses, dois-pontos,
  asterisco e `AND`/`OR`/`NOT` são operadores do FTS5, e digitados crus
  dariam erro de sintaxe. Só letras e números chegam à consulta
- **SQLite sem FTS5 não derruba o sistema**: volta a busca antiga

### Testes

- 696 no desktop (40 novos). Com a busca antiga forçada, **20 dos 40
  falham** — o que prova que pegam o defeito. O de relevância foi
  refeito depois de passar por coincidência: o livro concorrente agora
  vem antes em ordem alfabética, então só a relevância explica o
  resultado

### Menos botões, e um passo a passo na primeira vez

**Cada tela ficou com um botão colorido só** — a ação do dia a dia. O
resto foi para onde faz sentido:

| Tela | Antes | Agora |
|---|---|---|
| Livros | 7 botões + Pesquisar | **Cadastrar livro** + menu **Mais** (importar planilha, etiquetas em massa). Ver, editar e excluir estão na linha |
| Usuários | 5 botões + Pesquisar | **Cadastrar usuário**. Editar, cartão, ativar e excluir estão na linha |
| Empréstimos | 10 botões, cartões empilhados | Emprestar e Devolver **lado a lado** (a tabela ganhou altura); **Devolver selecionado** + **Mais ações**; lote e coleções no **Mais** |
| Detalhes do livro | 6 botões em duas faixas | **Imprimir etiquetas**, **+ Adicionar exemplares** e o menu **Exemplar marcado** |
| Pesquisa do aluno | Buscar, Ver detalhes, Pegar emprestado, Reservar | **Um botão** que vira "Entrar na fila de espera" quando não há exemplar |
| Configurações | uma página longa com 19 botões | **Abas**: Regras, Backup e dados, Celular e internet, Aparência, Avançado |
| Fila de espera, Conferir acervo, Uso | 2 botões cada | menu na linha ou um menu só |

- **Ações de uma linha ficam na linha**: Enter ou duplo clique abre;
  **botão direito** (ou Shift+F10) mostra editar, excluir, renovar,
  imprimir cartão...; **Delete** exclui, sempre com confirmação
- **A busca acontece enquanto se digita** — os botões Pesquisar/Buscar
  saíram de todas as telas. Enter continua pesquisando na hora
- Botões secundários ganharam aparência discreta (fundo branco), para o
  olho achar logo o botão que importa
- **"Dar baixa"** continua separado das correções — agora por uma linha
  no menu — e ainda passa pela confirmação com motivo. Foi o botão que
  já causou estrago quando ficava encostado em "Corrigir tombo"
- **Aluno e professor não veem mais** as ações de acervo (baixa, tombo,
  prateleira) na janela de detalhes do livro
- Na Aparência, as cinco predefinições viraram uma lista e a própria
  amostra de cor abre o seletor (sem os quatro "Escolher")

**Boas-vindas.** Na primeira vez que cada pessoa entra, um passo a passo
curto explica o sistema: cinco passos para a equipe da biblioteca (o
menu, o balcão, onde ficaram as ações, atalhos) e três para aluno e
professor (pesquisar, pegar emprestado, fila). Dá para pular, navegar
pelas setas do teclado e rever a qualquer hora no botão **Como usar** do
cabeçalho ou com **F1**.

- 737 testes (15 novos em `test_interface_enxuta.py`), incluindo um que
  confere que o texto de cada passo cabe acima dos botões — o passo 4
  foi cortado na primeira versão

### Acessibilidade no desktop

**Dá para usar o SIGBEF sem mouse.** Antes, várias coisas só
funcionavam com clique:

| O quê | Antes | Agora |
|---|---|---|
| Abrir livro, editar usuário, devolver, pegar emprestado | só duplo clique | **Enter** na linha também |
| Fechar uma janela | só o X | **Esc** (faz o mesmo que o X; nunca fecha a janela principal) |
| Botão com foco | só barra de espaço | **Enter** também |
| Trocar de seção | só clicando no menu | **Ctrl+1** a **Ctrl+9**, na ordem do menu |
| Chegar numa tabela pelo Tab | nenhuma linha marcada, setas não faziam nada | a primeira linha fica marcada |
| Tab num formulário longo | o foco ia para um campo fora da vista | a tela rola até o campo |
| Cartões do autoatendimento | só toque/clique | Tab + Enter, com moldura de foco |

**Dá para ver onde o teclado está.** O menu lateral escondia o anel de
foco de propósito; agora o item focado fica mais claro e com anel
branco. Botões coloridos ganharam anel branco (o escuro de antes sumia
no azul), e o campo em foco ganha fundo levemente colorido além da
borda.

**Contraste.** Medido pela fórmula da WCAG (mínimo 4,5:1 para texto):

| Cor | Antes | Agora |
|---|---|---|
| Laranja de aviso, como texto | 2,9:1 | 4,9:1 |
| Texto branco no botão laranja | 3,1:1 | 5,9:1 |
| Verde de sucesso no fundo Roxo | 4,2:1 | 5,4:1 |
| Botões na predefinição Verde Floresta | 3,3:1 | 4,5:1 ou mais |
| Linhas de empréstimo devolvido | 3,5:1 | 4,8:1 |

Cor personalizada clara demais para texto branco não é recusada: o
sistema usa um tom mais escuro dela só onde há texto por cima.

**Tamanho do texto** em Configurações → Aparência: Normal, Grande
(+15%) e Muito grande (+30%). Aumenta todas as letras de uma vez e as
janelas crescem junto, sem passar do tamanho da tela. As faixas de
botões de Livros e Empréstimos agora **quebram linha** quando falta
largura — antes o botão da ponta era espremido até sumir.

Conferido tela por tela numa janela de 1366×720: em Grande, tudo
cabe. Em Muito grande, Empréstimos fica apertado na altura, e a própria
tela de configuração avisa isso.

**O que não dá:** leitor de tela (NVDA, Narrador). O Tkinter no Windows
não expõe os controles para eles — é limite da biblioteca, não algo que
se conserte tela a tela.

- 722 testes no desktop (26 novos em `test_acessibilidade.py`: contraste
  de toda cor fixa em toda predefinição, tamanho do texto, Esc, Enter,
  foco na tabela, faixa que quebra linha)

## [1.13.0] — 2026-09-10

Pedido da bibliotecária, e o mesmo padrão dos últimos três: a função já
existia em `servicos`, com teste, e **nenhum botão chegava até ela**.

### Acrescentar exemplares a um livro já cadastrado

Chega a segunda leva do mesmo livro-texto — dez cópias a mais de um
título que já está no acervo. O único caminho na tela era cadastrar
tudo de novo, e aí o mesmo livro fica duas vezes na busca, o acervo
conta dois títulos onde há um, e a fila de espera fica dividida entre
dois registros que ninguém concilia depois.

- **Detalhes do livro → "Adicionar exemplares"**. Pergunta quantos, a
  prateleira e, opcional, os números de tombo já escritos nas cópias
  novas — o mesmo formato do cadastro (separados por `;`)
- Fica na faixa das **correções**, longe de "Dar baixa": é a única ação
  daquela tela que trata do título e não do exemplar marcado na lista,
  e o diálogo diz isso
- Exemplar novo de livro com fila **já sai separado** para quem espera.
  Esse comportamento existia no serviço desde sempre e nunca tinha sido
  alcançável pela tela

### Tombo gerado podia repetir (achado ao ligar o botão)

A numeração automática usava a **contagem** de exemplares do livro, não
o maior número já usado. Um tombo corrigido na mão para o número
seguinte — `00012-004` num livro com três exemplares — fazia a próxima
leva gerar `00012-004` de novo.

Tombo repetido é o defeito que a v1.10.1 fechou no cadastro e que a
v1.12.2 evitou na exclusão: o balcão acha o exemplar por
`codigo_barras OR numero_tombo` com LIMIT 1, então a dupla faz emprestar
a cópia errada, calada. A sequência agora pula número ocupado, e a
checagem de tombo repetido — que só o cadastro fazia — passou a valer
também aqui.

### Correções de tela minhas, achadas medindo

- A faixa de correções passou a pedir 729 px e a janela dava 752 úteis.
  Vinte e três pixels de folga é o que uma fonte um pouco maior come, e
  esta já era a terceira vez que uma faixa de botões dessa tela
  estourava: a janela subiu de 800 para 880
- O diálogo novo nasceu com 430 px de altura para 460 px de conteúdo, e
  **Adicionar e Cancelar ficaram com 17 px** — `side="bottom"` escolhe o
  lado, não a prioridade. Medido e corrigido para 500

### Testes

- 656 no desktop (17 novos). O tombo repetido foi reintroduzido de
  propósito para confirmar que o teste novo falha

## [1.12.2] — 2026-09-04

Continuação do mesmo caso. A bibliotecária queria **reaproveitar um
número de tombo** — foi isso que ela tentou fazer desde o começo. Deu
baixa achando que era o caminho, o número continuou preso; excluiu o
livro, o número continuou preso, e agora o livro tinha sumido de todas
as telas.

### Liberar um tombo

A função já existia e ninguém achava. Apagar o campo em "Corrigir
tombo" sempre liberou o número, com o exemplar seguindo no acervo — mas
isso estava dito como *"deixe em branco para tirar o tombo"*, em letra
de apoio, e ninguém liga "tirar" a "usar em outro exemplar".

- **Corrigir tombo** ganhou um botão **"Liberar este tombo para outro
  exemplar"**, com a explicação de que o exemplar continua no acervo
- A janela subiu de 300 para 430 px. O conteúdo pedia 413, e Salvar e
  Cancelar estavam sendo cortados fora

### Excluir um livro deixava tombos presos para sempre

A checagem de tombo repetido não olha status nem se o livro está ativo.
Um título excluído sumia de todas as telas com os números dele
ocupados, e não havia como chegar naqueles exemplares nem para
soltá-los.

- Ao excluir, o sistema **pergunta** se os números devem ficar livres,
  com **não** por padrão. Vale para exclusão de um livro e em lote
- Nasce desligado pelo mesmo motivo da caixa equivalente na baixa:
  enquanto dois exemplares puderem ter o mesmo tombo, mesmo que por um
  instante, o balcão pode achar a cópia errada

### O que **não** mudou, de propósito

Dar baixa continua **sem** liberar o tombo sozinha. Não é esquecimento:
é a regra que impede a dupla de números. Quem quer o número usa a caixa
da tela de baixa, ou agora o botão em "Corrigir tombo", que é mais
direto e não tira o livro do acervo.

### Testes

- 639 no desktop (13 novos). Os três caminhos foram medidos antes e
  depois: baixa não libera, exclusão não liberava, corrigir tombo com o
  campo vazio sempre liberou

## [1.12.1] — 2026-09-04

Correção de emergência. A bibliotecária deu baixa num exemplar por
engano e descobriu que não havia volta.

### Desfazer uma baixa

Na tela de detalhes do livro, **"Dar baixa no exemplar" ficava encostado
em "Corrigir tombo" e "Mudar prateleira"**, com a mesma aparência. Ela
clicou no errado. E a baixa não é só o exemplar: quando o livro está com
alguém, ela **encerra o empréstimo e lança a multa de atraso**. Um clique
tirou um livro do acervo, fechou um empréstimo que continuava de pé — o
livro segue na mochila da aluna — e cobrou dela R$ 13,50 que não existiam.

- **Detalhes do livro → "Reverter baixa"**. O exemplar volta ao acervo
  com a situação certa: EMPRESTADO se o livro está com alguém,
  DISPONIVEL se estava na estante. A multa lançada pela baixa é apagada,
  porque ela nunca deveria ter sido lançada
- A tela diz **o que vai voltar antes de perguntar** qualquer coisa — o
  contrário da que causou o problema, onde o efeito só apareceu depois.
  A justificativa é obrigatória e fica no histórico do exemplar
- **Quem perdeu a reserva volta para a fila**, na mesma posição. Quando a
  baixa deixa o título sem nenhum exemplar, ela cancela as reservas — e
  essas pessoas perderam o lugar por causa do clique, não por decisão
  delas. Era o estrago que não aparecia em tela nenhuma
- **A reserva que já ganhou outro exemplar não é mexida**: tirar isso de
  quem já foi legitimamente atendido seria trocar um erro por outro
- Se a multa já foi quitada ou isentada, a reversão é recusada com o
  motivo. Mexer num valor já movimentado é problema de gente, não de
  sistema

### O botão que causou o engano

- "Dar baixa no exemplar" ganhou **cor de perigo** e saiu de perto dos
  botões inofensivos. As ações agora estão em duas faixas: o que
  **corrige** (etiquetas, tombo, prateleira) numa, o que **tira ou
  devolve o exemplar ao acervo** na outra
- De quebra, a faixa de botões daquela tela estava sendo esmagada pela
  tabela — dava para ver a cor de cada botão e nada mais. É o mesmo
  defeito de `pack` de sempre, e agora as faixas são reservadas antes da
  tabela

### Para as baixas antigas

Baixas dadas antes desta versão não registram qual empréstimo
encerraram, e o único indício é a data. **Indício não é prova**: um livro
devolvido normalmente e baixado no mesmo dia casa pela data do mesmo
jeito, e reabrir por conta própria inventaria um empréstimo para quem já
entregou o livro. Então o sistema mostra o candidato — com nome e data —
e espera alguém confirmar. Da versão nova em diante o vínculo fica
registrado e não há pergunta nenhuma.

### Testes

- 626 no desktop (20 novos). O defeito foi reintroduzido de propósito
  para confirmar que cada teste falha
- Um dos testes existe por um erro cometido durante esta própria
  correção: a primeira versão casava o empréstimo pela data e reabriu um
  que tinha sido **devolvido de verdade**. O teste
  `test_nao_ressuscita_emprestimo_devolvido_de_verdade` trava isso

### Verificado rodando

A baixa foi reproduzida no banco de teste e revertida pela tela:
exemplar de BAIXADO para EMPRESTADO, acervo de 142 para 143, e a aluna
de R$ 13,50 em multa para zero, com o empréstimo dela de pé.

## [1.12.0] — 2026-09-03

Primeira rodada depois da FICTS, com o sistema descongelado. Duas
funções que estavam paradas no roadmap desde o começo do ano, cinco
defeitos de tela e o aplicativo ganhando o tema escuro que ele fingia
ter.

### Restaurar uma cópia de segurança pela tela

O sistema fazia backup todo dia desde a primeira versão e não sabia usar
nenhum deles. Recuperar exigia fechar o programa, achar a pasta e
sobrescrever o `.db` no Explorador — e com o banco em WAL é assim que se
produz uma cópia que abre e está pela metade, que é o pior tipo de
defeito. O roteiro de apresentação já registrava isso como limitação
conhecida.

- **Configurações → Ferramentas → "Restaurar backup..."**. O arquivo é
  conferido em modo somente leitura antes de qualquer coisa: o que não
  for banco do SIGBEF é recusado com o acervo de hoje intacto
- A confirmação mostra os dois lados com número na frente — quantos
  livros, exemplares, usuários e empréstimos em aberto há **hoje** e
  quantos há **no arquivo**, com o que muda em destaque — e exige a
  palavra RESTAURAR digitada, como a de apagar tudo. É a segunda
  operação mais destrutiva do sistema e a única feita sob pressão,
  quando algo já deu errado, que é justamente quando ninguém lê caixa de
  diálogo
- **Guarda o banco de hoje antes de trocar**, com o prefixo
  `sigbef_antes_da_restauracao_`, que a limpeza automática de backups
  não apaga. Sem isso, restaurar o arquivo errado seria irreversível
- Roda a migração de schema depois de restaurar: um backup de meses
  atrás pode ser anterior a colunas que o sistema de hoje usa

### Empréstimo de coleção para a turma

Trinta exemplares do mesmo livro-texto saem no começo do bimestre e
voltam no fim. Um por um são trinta linhas iguais na tela e trinta
devoluções — e era por isso que esse tipo de saída acabava registrado em
papel, fora do sistema.

A dúvida que segurava a função era em nome de quem fica o exemplar. Fica
com quem responde por ele.

- **Empréstimos → "Emprestar coleção..."**: escolha o livro (a janela
  mostra quantos exemplares estão livres agora), a matrícula do
  professor e a turma
- Na lista, a coleção ocupa **uma linha**, em negrito e com a palavra
  "coleção" na primeira coluna. "Devolver coleção" — ou duplo clique na
  linha — recebe tudo de volta, inclusive quando parte já voltou avulsa
  pelo balcão
- Prazo de bimestre (`PRAZO_COLECAO_DIAS`, 60 dias) e **fora do limite
  de empréstimos simultâneos**: o limite existe para ninguém monopolizar
  o acervo, e livro-texto da turma é o oposto disso. Multa em aberto
  continua bloqueando — essa regra é sobre responsabilidade, e trinta
  livros pesam mais, não menos
- Exemplar reservado não entra na coleção: ele já está separado para
  alguém da fila
- No banco continua sendo uma linha por exemplar, amarradas por
  `colecao_id`. A conferência de estante precisa saber que aqueles
  trinta não estão lá; o que muda é a apresentação. A API também vê os
  trinta, pelo mesmo motivo

### Isentar multa, com motivo

Antes só existia quitar. Perdoar uma multa obrigava a bibliotecária a
registrar como paga — ou seja, a gravar no histórico um dinheiro que
nunca entrou. Agora o motivo é obrigatório, e o valor lançado continua
no histórico e no relatório da direção.

### Correções

- **Cadastro pela tela aceitava o que a planilha recusava.** A
  importação de CSV conferia ano e ISBN repetido desde sempre; digitar
  na tela não conferia nada. Dava para gravar um livro do ano 202 ou o
  mesmo ISBN em dois registros — e é assim que o acervo ganha títulos
  duplicados que ninguém concilia depois. A regra passou para a camada
  de serviço e vale também na edição
- **Cartão de alerta preso no vermelho.** Ele só trocava de cor quando
  recebia uma; com o atraso zerado a chamada vinha sem cor e o vermelho
  permanecia. Alerta que nunca apaga deixa de ser alerta
- **Catorze tabelas e nenhuma barra de rolagem.** Numa tela pequena, o
  que passava do fim da lista simplesmente não existia. As tabelas agora
  nascem com barra vertical, e a horizontal aparece sozinha quando as
  colunas não cabem
- **Exportar com o arquivo aberto no Excel não dizia nada.** O erro
  subia até o laço do Tk e morria no console, que num programa empacotado
  não existe: a bibliotecária clicava e não acontecia nada. Os seis
  relatórios passaram a avisar por um caminho só — dois deles nem
  confirmavam que tinham salvado
- **A lista do acervo não recarregava depois da baixa.** A tela de
  detalhes dá baixa, corrige tombo e muda prateleira; a lista atrás
  continuava mostrando o exemplar recém-baixado, e a bibliotecária
  procurava na prateleira um livro que o sistema já sabia que não existia
- **Migração de multa abortava pela metade.** Conferia só `multa_paga` e
  adicionava as quatro colunas. Um banco com parte delas — migração
  interrompida, ou backup antigo restaurado — derrubava a migração
  inteira com "duplicate column name", e a partir daí o sistema não
  subia. Agora é coluna a coluna

### Aplicativo Android

- **Tema escuro, que não existia.** `MyApplicationTheme` recebia
  `darkTheme`, calculava, e usava o esquema claro de qualquer jeito. Quem
  estivesse com o celular no escuro — a maioria, e este é um app de
  consulta rápida no corredor — levava uma tela branca na cara
- **As telas não liam o tema.** Importavam `SigbefNavy` e `SigbefMuted`
  direto do arquivo de paleta, que são os valores do tema *claro*: 316
  usos em 14 arquivos. Sem migrar isso, ligar o tema escuro não mudaria
  nada. As cores agora vêm de `SigbefCores.atual.*`, com nomes de papel
  em vez de nomes de cor
- **A marca tem dois papéis, e agora são dois tokens.** Como frente
  (texto, ícone) ela clareia no escuro; como fundo (botão, medalhão do
  logo, cabeçalho do cartão) continua navy, senão o bloco viraria azul
  claro com texto branco em cima
- **O que não pode mudar com o tema ficou em `SigbefFixo`**: código de
  barras e QR precisam de preto sobre branco de verdade, senão o leitor
  do balcão não enxerga
- **Escala tipográfica.** `Type.kt` tinha um estilo definido e o resto
  comentado, do jeito que o assistente do Android gera. O resultado
  medido eram 27 combinações de tamanho e peso para 91 textos. Os
  tamanhos da escala nova saíram do uso real; os cinco pesos viraram
  dois, que é o que o guia da marca manda desde o começo
- `dynamicColor` continua na assinatura, mas agora é explicitamente
  ignorado: um app que muda de cor conforme o papel de parede de cada
  aluno deixa de ser reconhecível como o sistema da biblioteca

### Testes

- 606 no desktop (83 novos) e 53 na JVM do aplicativo (7 novos). Cada
  correção teve o defeito reintroduzido de propósito para confirmar que o
  teste novo realmente falha
- `TemaTest.kt` recusa cor, tamanho de fonte ou peso escritos na mão nas
  telas do app, e recusa importar a paleta clara — foi assim que o tema
  escuro deixou de ser possível de quebrar por descuido
- `test_bugs_de_tela.py` cobre disposição de widget lendo a árvore
  sintática: toda tabela com barra de rolagem, nenhuma gravação sem
  aviso de erro

### Verificado rodando

Painel aberto com dados de verdade a 1366x730, e o aplicativo instalado
num emulador Android 14, nos dois temas. Cinco defeitos apareceram aí —
quatro deles introduzidos nesta mesma rodada — e estão corrigidos. O que
**não** foi verificado continua sendo aparelho físico: câmera,
notificação no Android 7 e o fluxo de logout seguem só com teste de JVM.

## [1.11.0] — 2026-08-27

Rodada de correções encontrada numa varredura do projeto inteiro, antes
da FICTS. O achado que reorganizou tudo: **duas funções que o changelog
já anunciava como entregues não funcionavam.**

### Devolução em lote passou a funcionar (nunca funcionou antes)

- Anunciada na v1.9.0, em 28/07. O botão existia, a classe do diálogo
  existia, mas `ui_painel.py` nunca importou o nome — clicar levantava
  `NameError`. Como o executável empacotado não tem console, o botão
  simplesmente não fazia nada, e ficou quase um mês assim
- A causa de ter passado tanto tempo: `ui_painel.py` e `ui_dialogos.py`
  somam cerca de 4.700 linhas sem um único teste. `tests/test_ui_nomes.py`
  passa a percorrer a árvore sintática de todos os módulos de interface e
  recusa nome usado que não exista no módulo

### Multa deixou de apagar o próprio histórico

- `quitar_multa` fazia `UPDATE emprestimo SET multa = 0`. Depois de
  receber, não restava registro de que a multa existiu: não dava para
  conferir caixa nem responder quanto a biblioteca arrecadou no ano
- Pior: o relatório da direção somava essa mesma coluna sob o rótulo
  **"Multas lançadas"**. Como quitar zerava, o número mostrado era, na
  verdade, "multas que ninguém pagou" — e diminuía toda vez que alguém
  pagava
- Agora `multa` é o valor lançado e nunca muda. O recebimento vai em
  `multa_paga`, e o relatório mostra os quatro números separados:
  lançado, recebido, isento e ainda em aberto

### Isenção de multa (nova)

- Perdoar uma multa só era possível fingindo que ela nunca existiu, pelo
  botão de quitar — ou seja, registrando que a escola recebeu um dinheiro
  que nunca entrou
- Isentar virou ação própria, com **motivo obrigatório** e registro
  separado na auditoria. Isenção sem justificativa escrita é exatamente o
  registro que ninguém consegue defender depois

### Configurações pararam de mentir

- A tela gravava sem validar e respondia "Salvo com sucesso" para
  qualquer coisa. Digitar `0,50` na multa por dia — a forma normal de
  escrever meio real — era aceito na tela, mas o sistema não converte
  vírgula: caía no valor padrão e seguia cobrando R$ 1,50 por dia, sem
  nenhum aviso
- Agora valida antes de gravar, aceita vírgula, e recusa com mensagem
  apontando qual campo está errado
- Prazo, limite, multa, cores do tema, senha do SMTP e porta da API
  gravavam direto no banco, pulando a camada de serviço: **mudança de
  configuração não deixava rastro nenhum na auditoria**. Agora todas
  passam por lá, e valor de chave sigilosa nunca vai para o detalhe
- Bancos que já rodam na escola podem estar com `0,50` gravado. A subida
  conserta uma vez, trocando vírgula por ponto e só quando o resultado
  vira número — chutar um valor de multa seria pior que não mexer

### Janela travada maior que a tela

- A v1.10.4 limitou a geometria à tela, mas o `minsize()` logo abaixo
  desfazia isso em quatro arquivos. No laboratório da escola (1366x768 a
  125%, cerca de 1093x614 úteis) o painel era forçado a 1180x700 e a
  linha de botões ficava fora da tela, sem rolagem
- O mínimo passou a ser do próprio `centralizar_janela`, e um teste
  recusa `minsize()` chamado por fora dele

### Autoatendimento: um Enter, uma ação

- O Enter no campo do cartão subia para a janela e disparava também o
  login por senha. Cartão recusado gerava dois avisos seguidos; cartão
  aceito trocava de tela e o segundo tratador lia um campo já destruído

### Aplicativo do aluno

- **Quebrava no Android 7.** O aviso de devolução usava `java.time`, que
  só existe a partir da API 26, com `minSdk 24` e sem desugaring. Era o
  aparelho antigo, justamente o público do app. Reescrito na convenção
  que o resto do app já usava, e um teste novo recusa API acima do minSdk
  em código de produção
- **Câmera ficava aberta** ao sair do leitor de QR, com o analisador
  ainda recebendo quadros e entregando cada um a um leitor já fechado
- **"Em dia" num livro vencido.** O atraso era gravado na sincronização e
  ficava congelado: quem passasse dias sem rede via selo verde num livro
  vencido, e "prazo vencido" na tela inicial ao mesmo tempo. Agora é
  calculado na leitura, e as três telas concordam
- **Dados do aluno anterior reaparecendo.** Sair da conta limpava o cache
  sem cancelar a sincronização em voo, que voltava e regravava tudo no
  banco recém-limpo. Num celular compartilhado, o aluno seguinte via a
  carteirinha do anterior

### Testes

- 523 no desktop (30 novos) e 46 na JVM do aplicativo (8 novos). Cada
  correção teve o defeito reintroduzido de propósito para confirmar que o
  teste novo realmente falha

## [1.10.4] — 2026-08-18

Correção reportada direto do uso real: na escola, a janela de cadastrar
livro nascia maior que a tela do computador, com os botões Salvar e
Cancelar fora da área visível.

### Formulário de cadastrar livro mais compacto

- Editora/Categoria, Ano/Edição e Localização/Quantidade passam a ficar
  lado a lado, em vez de uma linha por campo
- Sinopse cai de 6 para 3 linhas visíveis; a dica do campo Tombo fica
  mais curta, cabendo numa linha só
- A janela cai de 790 para 600 pixels de altura

### Nenhuma janela nasce maior que a tela

- `centralizar_janela`, usada por 14 diálogos diferentes no sistema,
  nunca conferia se o tamanho pedido cabia na tela do computador. Agora
  trava no que a tela realmente comporta, com folga para a barra de
  tarefas — protege qualquer diálogo do mesmo problema, não só o de
  cadastro
- De segurança, o formulário de cadastrar livro ganhou rolagem com os
  botões sempre visíveis fora da área rolável: mesmo numa tela ainda
  menor, dá para rolar até o fim em vez de perder o acesso a Salvar

## [1.10.3] — 2026-08-12

Tela de auditoria: a única entrada do roadmap liberada antes da FICTS,
por ser leitura pura.

### Auditoria

- Seção nova, visível para bibliotecário e admin, no mesmo nível de
  Relatórios. `registrar_auditoria` grava desde a v1.0; até agora não
  havia como ler
- Busca livre por ação, detalhes ou nome de quem fez, mais filtro por uma
  ação exata. Paginada com "Carregar mais", no mesmo padrão da tela de
  Livros
- O filtro de ação é lido do banco, não fixo no código: uma lista fixa
  ficaria desatualizada a cada ação nova, o mesmo defeito que o manual do
  usuário teve por seis versões num ponto parecido

## [1.10.2] — 2026-08-12

O tombo agora pode ser informado na hora de cadastrar o livro, e não só
corrigido depois.

### Tombo no cadastro do livro

- Campo **Tombo(s)** na tela de cadastrar livro. O livro físico costuma
  chegar com o número já escrito, e antes era preciso cadastrar, deixar o
  sistema gerar um número e corrigir em seguida, um exemplar por vez
- **Opcional.** Em branco, nada muda: o sistema gera como sempre
- Para vários exemplares, separe por `;` na ordem, do mesmo jeito que na
  importação por planilha
- Tombo repetido continua sendo recusado, dizendo qual livro já está com
  o número

### Por trás

- A checagem de tombo repetido saiu do laço da importação por planilha e
  passou para dentro da função que grava o livro. Agora vale para todo
  mundo que cadastra, e não só para quem importa. Sem essa mudança, o
  campo novo teria reaberto o defeito corrigido na 1.10.1: o balcão casa
  o exemplar por código de barras **ou** por tombo e usa o primeiro que
  encontra, então dois iguais fazem o empréstimo registrar a cópia errada
  sem avisar

## [1.10.1] — 2026-08-12

Mais duas da lista da bibliotecária Laiane, ambas sobre a mesma dor: o
acervo veio da planilha com número errado, e a etiqueta é o que conserta
isso no livro físico.

### Corrigir o tombo do exemplar

- Botão **Corrigir tombo** nos detalhes do livro. O exemplar mantém o
  código de barras, os empréstimos e o histórico: só o número muda
- **O tombo não pode repetir.** O balcão procura o exemplar por código de
  barras ou por tombo e usa o primeiro que encontra, então dois iguais
  fariam o empréstimo registrar o livro errado, sem avisar. O banco não
  tem restrição de unicidade nessa coluna, então quem recusa é o serviço,
  dizendo qual livro já está com aquele número
- O tombo novo sai na próxima etiqueta

### Imprimir etiqueta só dos livros escolhidos

- **Etiquetas em massa** passa a respeitar o que está marcado na lista.
  Chegaram seis livros novos: marca os seis e imprime seis
- Sem nada marcado, continua como era: a busca atual, ou o acervo inteiro
  se a busca estiver vazia
- A janela de confirmação diz qual dos três casos vai imprimir, para não
  gastar papel por engano

### Correção na documentação

- O manual dizia que a impressão em massa era "planejada para a 1.1". Ela
  existe desde a 1.4.0, e a resposta ficou desatualizada por seis
  versões. Agora descreve o comportamento real, com os três casos

## [1.10.0] — 2026-08-11

Cinco funções pedidas pela bibliotecária Laiane Ramos, todas nascidas de
uma coisa que só aparece com o sistema em uso: o acervo importado da
planilha veio com erro junto, e não tinha como consertar pela tela.

### Editar livros do acervo

- Botão **Editar** em Livros e exemplares. Corrige título, autores, ISBN,
  editora, categoria, ano, edição e sinopse de um livro já cadastrado
- Os exemplares e o histórico de empréstimo do livro são preservados: a
  edição mexe na ficha da obra, não nas cópias físicas
- A validação é a mesma do cadastro. Título vazio ou livro sem nenhum
  autor continuam sendo recusados

### Exclusão em massa

- **Excluir do acervo** passa a aceitar vários livros selecionados de uma
  vez, em vez de um por vez
- **Um livro recusado não cancela os outros.** Livro com exemplar
  emprestado é barrado individualmente, e no fim aparece um resumo do que
  saiu e do que ficou, com o motivo

### Localização do exemplar

- Dá para editar a prateleira de um exemplar sem recadastrar nada
- A **etiqueta de código de barras passa a imprimir a localização**, o que
  significa que a estante certa vai colada no próprio livro

### Reiniciar o sistema

Para quem terminou de testar e quer começar a usar de verdade, ou para
instalar numa escola nova sem carregar dado de demonstração.

- Apaga acervo, usuários, empréstimos, reservas e auditoria, e devolve as
  configurações ao padrão de fábrica. Na abertura seguinte o sistema cai
  no assistente de primeira configuração, como numa instalação nova
- É a operação mais destrutiva do sistema, e o cuidado é proporcional:
  exige digitar **APAGAR TUDO** por extenso e faz uma cópia de segurança
  antes
- **Se o backup falhar, nada é apagado.** É o oposto do backup automático
  do fechamento, que nunca interrompe nada de propósito: aqui, sem cópia
  válida, a operação não começa

### Também nesta versão

- Página de **Eventos** do site ganha a seção "Próximos eventos", com a
  III FICTS e I FECETS de 16 de setembro, em Caicó
- A linha do tempo da página Equipe vai até agosto de 2026

## [1.9.0] — 2026-07-27

Duas funções para os dois extremos do ano letivo: a pilha de devoluções
do fim de ano, e o aluno que esquece o prazo o ano inteiro.

### Devolução em lote

- Botão novo em **Empréstimos abertos**. Vai passando o leitor: cada
  leitura devolve na hora, sem uma janela de confirmação por livro
- A lista mostra título, de quem era, o atraso e a multa conforme
  aparecem; o resumo com o total sai no fim
- **Um livro recusado não para a pilha.** Código errado ou exemplar que
  não estava emprestado viram um aviso na tela, e a bibliotecária segue
  devolvendo os outros
- No fim, os livros com fila de espera aparecem numa lista à parte: são
  os que não podem voltar para a estante
- A devolução passou a informar **de quem era o livro**. Numa devolução
  avulsa a bibliotecária tem o aluno na frente; numa pilha de trinta,
  não

### Aviso de devolução no celular (aplicativo v0.2)

- O app avisa quando o prazo está chegando. A verificação é **local**, a
  partir dos prazos que ele já guarda: funciona em casa, no fim de
  semana, sem internet e com a biblioteca fechada
- Um livro: diz qual e quando vence. Vários: diz quantos, porque a
  notificação não comporta a lista
- Livro já atrasado também entra — quem esqueceu ontem precisa mais do
  lembrete que quem vence amanhã
- **Nasce desligado**, com o interruptor na tela do cartão. A permissão
  de notificação é pedida ao ligar, não na abertura do app
- Limite conhecido: se o aluno renovar no balcão, o app só descobre na
  próxima sincronização e pode avisar sem necessidade. Avisar demais é
  melhor que avisar tarde

## [1.8.0] — 2026-07-27

Quatro funções que não estavam em requisito nenhum, mas que a operação
diária da biblioteca pedia. Nenhuma delas muda o que já existia de
lugar.

### Relatórios por período

- Faixa de datas no topo da tela de **Relatórios**, com atalhos para
  **este mês**, **este bimestre** e **este ano** — que é onde a
  bibliotecária vai clicar; os campos ficam para o intervalo específico
- **Movimentação do período**, relatório novo: empréstimos, devoluções,
  atrasos, multas e leitores diferentes, com a quebra por mês e por
  turma. É o número que a direção pede no fim do bimestre, e que antes
  só saía exportando tudo e filtrando no Excel
- "Mais emprestados" passa a respeitar o período. Acervo, usuários e
  pendências ignoram as datas de propósito: são uma fotografia de
  agora, não um histórico

### Baixa de exemplar

- Um exemplar pode sair do acervo **sem levar o título junto**. Antes só
  existia excluir o livro inteiro: um exemplar rasgado obrigava a
  escolher entre sumir com a obra toda ou deixar o sistema dizendo que
  ela está na estante
- Quatro motivos, porque a diferença importa na hora de repor:
  extraviado, danificado, descartado ou doado
- **Exemplar emprestado também pode ser baixado**, e é o caso mais
  comum: o aluno perdeu o livro. Exigir a devolução primeiro seria
  exigir o impossível, então o empréstimo é encerrado junto, com a
  multa de atraso se houver. O histórico de quem leu continua guardado
- A contagem de exemplares na tela deixa de somar os baixados: a
  pergunta ali é quantos a biblioteca tem, e o que foi extraviado não
  está mais lá

### Conferência do acervo

Toda biblioteca escolar bate estante contra cadastro no fim do ano. Até
agora isso era feito no papel e o resultado nunca voltava para o sistema.

- Nova seção **Conferir acervo**: abre a conferência, passa o leitor em
  cada exemplar, encerra. O campo volta a focar sozinho a cada leitura,
  para trabalhar com as duas mãos na estante
- Passar o mesmo livro duas vezes avisa e não conta em dobro — acontece
  o tempo todo, e virar erro só ensinaria a ignorar o aviso
- O resultado sai em três listas, cada uma com uma ação diferente: o que
  **não foi encontrado** (procurar, depois dar baixa), o que está
  **emprestado** (nada a fazer) e o que **apareceu** sem estar previsto
  (corrigir o cadastro)
- Dá para parar e continuar depois; a conferência só fecha quando a
  bibliotecária encerra. Só uma pode estar aberta por vez, senão as
  leituras se dividiriam entre elas e as duas acusariam sumiço

### Cópia de segurança automática

- Acontece sozinha ao **fechar o sistema**, uma vez por dia, guardando
  as últimas 7 cópias. O botão manual continua onde estava
- **Correção no backup manual:** ele copiava o arquivo com
  `shutil.copy2`, e o banco roda em WAL — parte das transações vive num
  arquivo separado até o checkpoint, então copiar o `.db` durante uma
  escrita podia gerar uma cópia que abre mas está desatualizada. Agora
  usa a API de backup do próprio SQLite, que leva um retrato
  consistente mesmo com o balcão trabalhando
- Falha no backup (pendrive removido, disco cheio) não trava o
  fechamento: fica registrada na auditoria e a bibliotecária vai embora

## [1.7.1] — 2026-07-27

Versão de desempenho: nenhuma função nova, nada mudou de lugar na tela.
O sistema passou a aguentar **250 mil livros** onde antes começava a
doer em 100 mil — e em 25 mil, se a turma inteira estivesse no celular
ao mesmo tempo.

**Atenção a quem integra outro sistema:** `GET /api/v1/livros` passou a
responder em páginas. Quem varria o acervo numa chamada só precisa
iterar `pagina` até `paginas`. Detalhes em `docs/API.md`.

### O acervo deixa de ser carregado inteiro

Um teste de estresse mediu o teto do sistema: **100 mil livros sozinho,
25 mil com uma turma inteira no celular ao mesmo tempo**. O que segurava
esse número era sempre a mesma coisa — nada limitava o tamanho do
resultado, então cada tela, cada resposta da API e cada sincronização do
app carregava o acervo completo para mostrar as vinte linhas visíveis.

Depois das mudanças abaixo, **250 mil livros passam em tudo**, inclusive
com 40 alunos buscando no mesmo instante.

- **Listagem por páginas** (`servicos.listar_livros` ganhou `limite` e
  `offset`, e há um `contar_livros` novo). Cada linha da listagem carrega
  três subconsultas, então o custo é por linha devolvida: pedir 50 de um
  acervo de 250 mil passou de 7,2 s para 5 ms. Quem exporta CSV continua
  recebendo tudo, porque ali é o que se quer mesmo
- O filtro "apenas disponíveis" migrou para o SQL. Era aplicado em
  Python depois da consulta, e com o limite isso cortaria a página antes
  de saber quais linhas sobrevivem
- **`GET /api/v1/livros` responde em páginas** (`pagina` e `limite`, até
  500 por vez), com `total` e `paginas` na resposta. Antes serializava o
  acervo inteiro: 57 MB num JSON só, com 250 mil livros
- **O aplicativo sincroniza o acervo em blocos**, e a lista fica usável
  enquanto o resto ainda baixa. O catálogo antigo só é apagado depois
  que a primeira página nova chega, para uma queda de rede no meio não
  deixar o aluno sem catálogo nenhum
- **As telas de acervo carregam 500 livros por vez**, com a contagem do
  que ficou de fora e um botão para trazer mais. A lista era preenchida
  linha a linha na mesma thread que desenha a janela: 250 mil livros
  davam 9,8 segundos de tela congelada, agora são 0,11 s sem
  travamento nenhum

### Empréstimo de balcão deixa de varrer a tabela

- **Índice novo em `exemplar(numero_tombo)`.** O empréstimo procura o
  exemplar por código de barras **ou** tombo; o código já era indexado
  pela restrição UNIQUE, o tombo não, e com um lado sem índice o SQLite
  varria a tabela inteira a cada atendimento. Com 500 mil exemplares
  isso custava 1,3 segundo por empréstimo — agora são 3 ms. O índice é
  criado sozinho na primeira abertura, sem migração manual

### A turma inteira consegue abrir o app junto

- **Fila de conexões da API subiu de 5 para 128.** O padrão herdado do
  Python deixa cinco conexões esperando para serem aceitas, e a sexta
  leva recusa do sistema operacional. Com 80 aparelhos abrindo o app no
  mesmo minuto, 42 recebiam "sem conexão com a biblioteca" — com a
  biblioteca no ar. Agora nenhum

## [1.7.0] — 2026-07-26

A biblioteca sai do computador da bibliotecária. Até aqui o aluno só
tinha o balcão e o terminal de autoatendimento; agora ele resolve no
próprio celular o que antes exigia pedir para alguém — e ela ganha as
telas para enxergar o que passou a acontecer sem a mão dela.

O aplicativo estreia com numeração própria, **0.1**: ele evolui em
ritmo diferente do desktop e não faz sentido amarrar os dois.

### Pendências dos leitores (RF-052)

Último requisito funcional da versão 1.0 que seguia em aberto. O sistema
já bloqueava o leitor inadimplente e mostrava a multa na ficha dele, mas
não havia como perguntar "quem está devendo?" sem abrir usuário por
usuário.

- Novo relatório em **Relatórios → Pendências dos leitores**, exportado
  em CSV com nome, matrícula, turma, e-mail, exemplares em atraso, dias
  do atraso mais antigo e multa
- Cobre as **duas** causas de bloqueio, não só a multa: quem ainda está
  com o livro da escola em casa aparece na lista mesmo sem multa lançada
  — ela só nasce na devolução
- Ordenado pelo atraso mais antigo, que é por onde a cobrança começa

### Reserva e renovação pelo celular

O aluno passa a resolver sozinho o que antes exigia ir ao balcão para
pedir. São as **três únicas** gravações que a API aceita, sempre nos
dados do próprio aluno logado — o acervo continua intocável pela rede, e
emprestar/devolver seguem sendo do balcão porque exigem o livro na mão.

- **Entrar e sair da fila de espera** pelo app, direto na ficha do livro.
  A fila, o aviso por e-mail e a separação do exemplar já existiam no
  desktop desde a 1.6.0; o que faltava era o aluno alcançá-los
- **Renovar o empréstimo** pelo app, com o novo prazo aparecendo na hora
- **Regras de renovação explícitas** (`servicos.pode_renovar`): não renova
  livro atrasado, livro com alguém na fila, nem depois do limite de
  renovações (`LIMITE_RENOVACOES`, padrão 2, novo). Antes não havia regra
  nenhuma — quem julgava era a bibliotecária, olhando o caso. **No balcão
  isso não muda**: ela continua podendo renovar em qualquer situação,
  porque tem o aluno na frente e o contexto que o sistema não tem
- A recusa vem do servidor já escrita para o aluno ("Outro leitor está
  esperando por este livro"), em vez de o app inventar a explicação
- Empréstimos passam a contar quantas vezes foram renovados
- **Fila de espera no painel** (Bibliotecário → Fila de espera): quem
  está esperando cada livro, a posição de cada um e quais exemplares já
  estão separados aguardando retirada, com o prazo e o tombo. É a
  contrapartida da reserva pelo celular: enquanto reservar exigia ir ao
  balcão, a bibliotecária sabia da fila porque ela mesma a criava; agora
  o aluno entra sozinho, e ela precisava de onde consultar. Dá para
  cancelar uma reserva por ali, com registro em auditoria

### Leitura do QR pela câmera

- O app lê o QR de pareamento apontando a câmera, em vez de exigir que o
  aluno digite o IP. A permissão é pedida na hora de escanear, não na
  abertura; a imagem é analisada em memória e descartada, nada é gravado
  nem enviado
- Digitar o endereço continua disponível o tempo todo — aparelho sem
  câmera ou QR ilegível não podem deixar ninguém sem saída
- O leitor é embarcado no APK, sem depender do Google Play Services, que
  nem sempre está presente nos aparelhos dos alunos. Em troca ele traz um
  motor nativo pesado, então o release passou a gerar **um APK por
  arquitetura**: o aluno instala 19 MB em vez de 35 MB
- Verificado em aparelho real (Xiaomi, Android 15) contra o acervo de
  verdade: ler o QR, parear, entrar, consultar os 2.867 livros, reservar
  e renovar

### Histórico de empréstimos no app

- A rota do leitor passa a devolver `historico` com os empréstimos já
  devolvidos (os 20 mais recentes — quem estuda há anos acumula
  centenas, e a tela mostra só os últimos). A tela do app já tinha a
  seção pronta e um botão "Ver todo o histórico" que **não fazia nada**:
  o dado nunca chegava. O botão saiu; o histórico chegou

### Empacotamento do app

- `docs/COMO_GERAR_APK.md`: como gerar a chave, assinar e qual dos APKs
  entregar. A chave e as senhas ficam fora do repositório, em variável
  de ambiente
- `.gitignore` do app passa a barrar `*.jks`, `*.keystore` e
  `keystore.properties`. Uma chave versionada por acidente permitiria a
  qualquer um publicar atualização no lugar da escola — e chave vazada
  não se revoga, só se troca, obrigando todo aluno a reinstalar
- Build de release com a chave presente mas sem as senhas agora falha
  dizendo exatamente o que falta, em vez de quebrar lá na frente

### Documentação revisada de ponta a ponta

- **Documento de Requisitos v2.0**: a versão 1.0 (abril) era um plano —
  propunha duas pilhas tecnológicas, listava o aplicativo móvel como fora
  de escopo e trazia um cronograma em fases. A nova versão registra o que
  existe, com a **situação de cada um dos 40 requisitos** conferida
  contra o código, e a comparação entre o que foi proposto e o que foi
  implementado em tecnologia. O planejamento original ficou preservado
  como `SIGBEF_Documento_Requisitos_v1.0_abril2026.docx`
- Dois requisitos da v1.0 continuam **em aberto**, e agora estão
  registrados como tal: RF-052 (relatório de inadimplência) e RNF-10
  (internacionalização)
- README, manual do usuário, roteiro de treinamento e README do
  aplicativo atualizados: badge de versão, funcionalidades novas, árvore
  do projeto, como rodar os testes, e as telas de fila de espera e uso do
  acervo, que não estavam documentadas em lugar nenhum

### Requisito de rede para implantar

O teste em celular revelou algo que vale conferir em **cada escola**
antes de instalar: o Wi-Fi não pode ter **isolamento de clientes** (o
mesmo recurso chamado de "AP isolation" ou "modo visitante"). Com ele
ligado, o celular enxerga a internet mas não enxerga o computador da
biblioteca, e o app não consegue parear — mesmo com o endereço certo e
os dois na mesma rede. Como reconhecer e como resolver: `docs/SIGBEF_MOBILE.md` §7.

### Aplicativo de celular (base no desktop)
- **Parear celular**: novo botão em Configurações → Integrações que mostra
  um QR code com o endereço do servidor na rede da escola. O QR **não
  carrega senha nem token** — ele fica exposto na tela, então quem
  fotografasse ganharia acesso aos dados de todos os leitores. Também
  mostra o endereço em texto, para digitar quando a câmera falhar
- **Login pelo aplicativo** (`POST /api/v1/login`): o aluno entra com a
  mesma matrícula e senha do sistema e recebe um acesso preso a ele, com
  validade. Pedir os empréstimos de outro aluno agora devolve erro — antes,
  quem tivesse o token do sistema via a vida de leitura de todo mundo
- Contador de celulares pareados e botão para desconectar todos de uma
  vez (aparelho perdido, fim de ano letivo)
- Gerador de QR Code próprio, escrito em Python puro: o sistema continua
  sem nenhuma dependência externa para funcionar
- A situação do leitor (`/usuarios/{matricula}/emprestimos`) passa a
  informar o limite de empréstimos do perfil, para o app mostrar quantos
  livros ainda cabem

### Aplicativo Android (sigbef-mobile)

O aplicativo, que era uma demonstração com dados fictícios, passou a
funcionar de verdade contra a biblioteca:

- Conecta na API real da escola (busca no acervo, ficha do livro com
  tombo e sinopse, empréstimos do próprio aluno), com o Room servindo só
  de cache para o uso offline
- Login de verdade com matrícula e senha; o endereço da biblioteca vem do
  pareamento e é validado como rede local antes de aceitar (o app não fala
  com host arbitrário da internet, já que a senha trafega em rede local)
- Cartão de biblioteca com **código de barras Code 128 real**, lido pelo
  mesmo leitor do balcão (antes era um desenho que nenhum leitor decifrava)
- Removidos todos os dados de exemplo embutidos. Os botões de reservar e
  renovar, que fingiam funcionar (a bibliotecária nunca recebia o pedido),
  foram refeitos para valer — ver "Reserva e renovação pelo celular"
- Botão de sair da conta e de trocar de biblioteca, com limpeza do que
  ficava guardado no aparelho

### Interface
- Ícones nos 3 cards grandes do menu principal do autoatendimento
  (Pegar emprestado, Devolver, Meus empréstimos), que tinham ficado
  de fora da rodada anterior de identidade visual

### Site
- Página **Eventos** (`/eventos`) com galeria de fotos e lightbox,
  estreando com o V Seminário e II Colóquio de EPT da Rede Estadual
  do RN (Natal, jul/2026), onde o SIGBEF foi apresentado

## [1.6.2] — 2026-07-19

### Interface
- Identidade visual completa em todas as telas: logo do SIGBEF (em
  plaqueta branca, legível sobre qualquer paleta) no login, no
  assistente de primeira execução, no autoatendimento e no diálogo
  Sobre; brasão da instituição também no autoatendimento; e a logo
  como ícone das janelas (barra de título e barra de tarefas), no
  lugar do ícone padrão do Tk
- Paletas de verdade: os textos secundários sobre a cor primária
  (subtítulos de cabeçalho, versão no login, avisos do kiosk) agora
  derivam da paleta escolhida, em vez dos tons de azul fixos que
  destoavam em temas como o marrom; o efeito de clique dos botões do
  kiosk também acompanha a paleta
- Botões de ação com ícones vetoriais no lugar de símbolos de texto
  (cadastrar, registrar empréstimo, devolução, aviso de sessão do
  kiosk)
- Brasão da instituição: em Configurações, Aparência, o administrador
  pode escolher uma imagem (PNG ou GIF, até 512 KB) que passa a
  aparecer na tela de login e no cabeçalho do painel. A imagem fica
  guardada dentro do próprio banco, então o backup de 1 arquivo
  continua levando tudo junto
- Aparência protegida contra cor ilegível: ao escolher uma cor
  primária clara demais (onde o texto e os ícones brancos do menu e
  do cabeçalho sumiriam), o sistema avisa na hora e não deixa salvar,
  usando a razão de contraste do padrão WCAG
- Logo institucional (a mesma do site) no cabeçalho do aplicativo,
  ao lado do nome SIGBEF
- Ícones vetoriais (Font Awesome) na sidebar, no botão Sair e nos
  cards do painel inicial, alinhando o aplicativo à identidade visual
  do site. Sem emojis e sem dependência nova: os PNGs são gerados em
  tempo de desenvolvimento (tools/gerar_icones.js) e embutidos em
  base64; em runtime é só tk.PhotoImage, biblioteca padrão. Cores
  fixas à prova de paleta personalizada (branco na sidebar, cinza
  neutro nos cards, verde/vermelho apenas nos cards de convenção
  universal)

## [1.6.1] — 2026-07-18

### Avisos por e-mail (opt-in)
- Novo aviso: quando um livro reservado fica separado para o aluno, ele
  recebe e-mail avisando que pode retirar (prazo de retirada incluído)
- O botão "Enviar avisos agora" passa a cobrir os dois tipos de aviso
  (vencimento próximo e reserva disponível)

### Acervo
- Busca avançada: filtro por categoria (combo) na pesquisa de livros da
  bibliotecária e do aluno, além da busca por texto livre
- Importação CSV com número de tombo: a coluna `tombo` (aliases:
  `numero_tombo`, `nº de registro`, `registro`) preserva o número do
  livro de tombo em papel; um por exemplar, separados por `/` quando a
  quantidade for maior que 1. Como o empréstimo já aceita o tombo como
  identificador, a bibliotecária pode emprestar digitando o número que
  está escrito no livro físico. Tombos repetidos viram erro de linha

### Interface
- Tela de Configurações sem bordas duplicadas: os blocos internos de
  SMTP, API e predefinições de cor não desenham mais "card dentro de
  card" (novo estilo interno sem borda, aplicado também no assistente
  de primeira execução)
- Botões "Salvar aparência" e "Restaurar padrão" agora acompanham a
  rolagem da tela, em vez de flutuarem fora da área de conteúdo

### Qualidade
- Diálogos de seleção (exemplar e usuário) unificados numa base
  reutilizável, eliminando a duplicação apontada na auditoria
- Suíte com 223 testes automatizados

## [1.6.0] — 2026-07-10

### API REST somente leitura (opt-in)
- Outros sistemas da escola consultam acervo, disponibilidade e
  situação de empréstimos pela rede local, sem tocar no banco
- 100% biblioteca padrão (`http.server`), zero dependência nova
- Token de acesso obrigatório (gerado via `secrets`, comparação em
  tempo constante), com regeneração pela tela de Configurações
- Nasce desligada; ligada, sobe junto com o aplicativo ou roda sem
  interface com `python sigbef.py --api`
- 6 rotas GET (ping, estatísticas, livros, detalhes, situação do
  leitor, circulação); nenhuma rota de escrita; guia em `docs/API.md`

### Reservas com fila de espera
- Aluno/professor reserva um livro sem exemplar disponível (botão
  "Reservar" na pesquisa); fila por ordem de chegada
- Exemplar devolvido de livro com fila fica **separado** pro primeiro
  da fila por 2 dias (configurável), em vez de voltar pra prateleira
- Só o dono da vez consegue emprestar o exemplar separado; prazo
  vencido passa a vez pro próximo automaticamente
- "Meus empréstimos" mostra as reservas (posição na fila ou prazo de
  retirada) com cancelamento; balcão e kiosk avisam quando a devolução
  tem fila esperando

### Avisos de vencimento por e-mail (opt-in)
- Lembrete único por empréstimo para usuários com e-mail cadastrado,
  alguns dias antes do prazo (janela configurável)
- Configuração completa em Configurações → Integrações (servidor SMTP,
  porta, credenciais, remetente) com botão "Enviar avisos agora"
- Desligado por padrão: o sistema continua 100% offline pra quem não usar
- Envio tudo-ou-nada: falha de rede não marca aviso como enviado, a
  próxima tentativa reenvia

### Segurança e robustez
- Verificação de senha em tempo constante e proteção contra
  enumeração de matrículas por tempo de resposta
- Tentativas de login falhas registradas na auditoria (LOGIN_FALHA)
- Auditoria de ativar/desativar usuário registra quem executou
- SQLite em modo WAL: balcão e kiosk simultâneos sem travamentos

### Experiência de uso
- **Devolução com um clique**: duplo clique (ou botão) na linha do
  empréstimo aberto devolve o livro, com confirmação; sem digitar código
- Valores vazios nas tabelas ficam em branco e travessões foram
  removidos de toda a interface (títulos, mensagens e dados de exemplo)
- Suíte com 189 testes automatizados cobrindo as regras de negócio
- F5 recarrega a seção, Ctrl+F foca a busca, sidebar destaca a seção ativa
- Balcão: devolução em série sem janelinha a cada livro; foco volta
  sozinho pro próximo atendimento
- Kiosk avisa 15 segundos antes de encerrar a sessão por inatividade

## [1.5.1] — 2026-07-08

### Manutenção interna (sem mudança de comportamento)
- Limpeza de código guiada por auditoria de complexidade: remoção de seis
  funções nunca utilizadas em `servicos.py` (upsert/listagem de editoras,
  categorias e autores), unificação do parsing de datas em `formato.py` e
  das telas de empréstimo/devolução do autoatendimento num único
  construtor parametrizado, e correção de um import duplicado
- Alinhamento da versão interna do pacote (`__version__`) com a linha de
  release 1.5.x
- Saldo: 105 linhas a menos, mesmo comportamento (validado com testes de
  cadastro, detalhes de livro, empréstimo e devolução)

## [1.5.0] — 2026-07-08

### Distribuição multiplataforma
- **GitHub Actions** (`.github/workflows/build.yml`): cada tag `v*` gera
  automaticamente os pacotes para Windows (instalador + portátil),
  Linux (`.tar.gz`) e macOS (`.app` em `.zip`), anexados na release
- **`build.sh`**: build local em Linux/macOS, equivalente ao `build.bat`
- **`sigbef.spec`**: no macOS o resultado agora é um bundle `SIGBEF.app`
  clicável no Finder
- **Instalador Inno**: versão parametrizável via `/DMyAppVersion` (CI)
- **Site**: requisitos e FAQ atualizados (Linux e macOS suportados)

O código do aplicativo não mudou: ele sempre foi Python + Tkinter +
SQLite portáveis; o que faltava era o empacotamento por plataforma.

## [1.4.0] — 2026-07-02

### Acervo
- **Importação em massa via CSV**: cadastro de milhares de livros a partir
  de planilha, com modelo pronto, detecção automática de separador (`;`/`,`)
  e codificação (UTF-8/Windows-1252), e proteção contra ISBN duplicado.
  Inserção em transação única (~12 mil livros/s)
- **Etiquetas em massa**: impressão dos códigos de barras de todo o acervo
  (ou de uma busca) numa página só
- **Exclusão de livros** do acervo, preservando o histórico de empréstimos

### Usuários
- **Edição de usuários**: nome, contato, perfil e série/turma (útil na
  virada de ano letivo), com matrícula fixa
- **Exclusão de usuários** sem histórico, com bloqueio contra auto-exclusão
  e auto-rebaixamento de perfil
- **Impressão de cartão** de biblioteca com código de barras, no tamanho
  padrão de crachá (85,6 × 54 mm)

### Interface
- Tema refinado: tabelas com linhas zebradas, destaque de foco nos campos
  e efeitos de hover — derivados da paleta ativa, adaptando-se a qualquer
  personalização de cores

### Robustez
- Correção de condição de corrida em empréstimos/devoluções simultâneos
  (trava atômica no exemplar)
- Índices de banco adicionais: busca no acervo até ~260× mais rápida em
  acervos grandes
- Geração de código de barras à prova de colisão em cadastros em lote

### Site
- Contato direto por **WhatsApp** (botão flutuante, planos e rodapé)

## 1.3.0 — 2026-06-25

### Site oficial (React + Vite)

**Multi-página com React Router**
- Migração de landing page única para 5 páginas com HashRouter (compatível com GitHub Pages sem configuração de servidor)
- Rotas: `/` (home), `/#/funcionalidades`, `/#/download`, `/#/planos`, `/#/equipe`
- `ScrollToTop` automático em cada mudança de rota
- `NavLink` com destaque de rota ativa

**Hero aprimorado**
- Layout de 2 colunas no desktop (texto + mockup CSS)
- Mockup CSS puro do painel do SIGBEF: janela escura com stats e tabela de empréstimos simulada
- Nenhuma imagem externa

**Ícones Font Awesome**
- Substituição de todos os emojis por ícones SVG do Font Awesome 6 via `@fortawesome/react-fontawesome`
- Componentes atualizados: `Problema`, `Funcionalidades`, `Equipe`, `ODS`, `Home`
- Tree-shaking automático pelo Vite — apenas os ícones usados entram no bundle

**Novas páginas**
- `FuncionalidadesPage` — funcionalidades completas por perfil + tabela comparativa + CTA
- `DownloadPage` — requisitos de sistema, 4 passos detalhados, FAQ de instalação (6 perguntas)
- `PlanosPage` — pricing completo + FAQ de preços (5 perguntas) + contato
- `EquipePage` — equipe + linha do tempo do projeto + blockquote da missão

**Footer aprimorado**
- 4 colunas: marca, produto, projeto, CTA de download
- Links internos via `react-router-dom Link`

**Infra e repositório**
- `site/README.md` reescrito (era template padrão Vite)
- Badge do site GitHub Pages adicionado ao `README.md` principal
- Repositório Bitbucket configurado: `bitbucket.org/workspacemarcellomelo/sigbef-sistema-de-biblioteca`
- Push inicial para Bitbucket com 40 arquivos

## 1.2.0 — 2026-05-24

Pedido vindo da própria biblioteca do CEFE durante a apresentação do
sistema ao orientador do projeto: incluir série e turma na
identificação do aluno.

### Adicionado

- **Campo "Série / Turma" no cadastro de usuário.** Coluna nova
  `turma` na tabela `usuario` (TEXT, opcional). Aparece como um
  campo a mais no diálogo de cadastro logo abaixo de Telefone, com
  hint embaixo sugerindo o formato ("Ex.: 3º Ano Técnico em
  Informática"). É opcional pra todos os perfis, mas faz sentido
  principalmente pra Aluno.
- **Migração automática de banco existente.** A função
  `init_database()` agora chama `_migrar_schema()`, que detecta se
  a coluna `turma` está faltando e aplica `ALTER TABLE` em bancos
  antigos. Bancos novos já são criados com a coluna.
- **Listagem de usuários passa a aceitar busca por turma.** O termo
  de busca em `listar_usuarios()` agora compara com nome, matrícula,
  e-mail e turma.

### Alterado

- **Dados de demonstração** (seed) atualizados com turma plausível
  pros dois alunos: Lucas Pereira Santos = "3º Ano Técnico em
  Informática", Beatriz Almeida Rocha = "2º Ano Técnico em
  Administração". Staff (admin, bibliotecárias, professora) fica
  com turma vazia.
- Tela de cadastro de usuário aumentou de 520x520 para 520x600 pra
  acomodar o novo campo sem cortar conteúdo.

## 1.1.0 — 2026-05-22

Refino estrutural e visual para a submissão no Desafio Liga Jovem do
Sebrae.

### Adicionado

- **Personalização de cores em Configurações → Aparência**: o
  administrador pode escolher entre 5 paletas predefinidas (CEFE
  padrão, Verde Floresta, Roxo Universitário, Vermelho Acadêmico e
  Marrom Biblioteca) ou definir cada uma das 4 cores principais
  (primária, secundária, destaque e fundo) manualmente, com seletor
  de cor nativo do sistema e campo hex editável. Cada cor tem um
  *swatch* (quadrado de preview) que atualiza em tempo real. As
  alterações são persistidas no banco e aplicadas no próximo boot.
  Cores de sucesso/erro/aviso permanecem fixas (convenção universal
  de UI).
- Novas funções em `sigbef/ui_tema.py`: `PRESETS` (dicionário com 5
  paletas), `carregar_personalizacao()`, `aplicar_preset()`,
  `salvar_cores()`, `restaurar_padrao()`. A função
  `carregar_personalizacao()` é chamada automaticamente no início de
  `aplicar_tema()`, então qualquer entrada do app (login, painel,
  setup, autoatendimento) já reflete a paleta escolhida.
- **Scroll vertical em Configurações** — a tela ganhou rolagem
  automática quando o conteúdo (Configurações + Ferramentas +
  Aparência) ultrapassa a altura da janela. Rolagem pela roda do
  mouse só ativa quando o cursor está sobre a seção (não interfere
  em outras telas).
- **Dados de demonstração com nomes realistas** — o seed inicial
  (carregado em Configurações → Ferramentas → "Carregar dados de
  exemplo") foi reescrito com nomes plausíveis de uma escola real:
  admin "Marcello Melo", bibliotecárias "Laiane Souza" e "Jaqueline
  Dantas", professora "Macilene Lima", alunos "Lucas Pereira
  Santos" (matrícula 2024001) e "Beatriz Almeida Rocha" (2024002).
  Substitui os placeholders genéricos anteriores (Maria Bibliotecária,
  João Professor, Ana Aluna, Pedro Aluno) que prejudicavam a
  apresentação em demos ao vivo.

### Alterado

- **Reorganização da estrutura de pastas** para padrão profissional:
  - Toda a documentação (`MANUAL_DO_USUARIO.md`, `CHANGELOG.md`,
    `COMO_GERAR_EXECUTAVEL.md`, `PUBLICAR_NO_GITHUB.md`,
    `SIGBEF_Documento_Requisitos.docx`) consolidada em `docs/`.
  - `setup_github.bat` movido para `tools/` (com ajuste de `cd` para
    voltar à raiz).
  - `apresentacao/` agora tem subpastas: `pptx/` (artefatos prontos),
    `geradores/` (scripts) e `sebrae/` (material do Liga Jovem).
  - README atualizado refletindo a nova árvore.
- `.gitignore` ampliado: ignora `.claude/`, `skills-lock.json` e
  artefatos locais.

## [1.0.0] — 2026-05-05

Primeira versão estável do **SIGBEF — Sistema Integrado de Gestão da
Biblioteca do CEFE**. Pronto para uso em produção.

### Transição protótipo → produção

- **Removidas credenciais de demonstração da tela de login**
  (vulnerabilidade) — agora mostra apenas o nome da instituição.
- **Assistente de primeira execução** (`sigbef/ui_setup.py`): quando o
  banco está vazio, guia o admin na criação da conta inicial e nome da
  instituição.
- **Auto-seed removido** — em produção o banco começa vazio. O admin
  carrega dados de demo opcionalmente em Configurações → Ferramentas.
- **Diálogo "Sobre"** com versão, licença e autor (Configurações).
- **Backup do banco** com um clique (Configurações → Ferramentas).
- **Argumento `--demo`** para popular dados de exemplo no boot
  (útil em testes/CI).
- **Manual do usuário** (`MANUAL_DO_USUARIO.md`) com fluxos passo a
  passo separados por perfil de usuário.

### Adicionado

#### Núcleo do sistema
- Banco SQLite com 10 tabelas (`livro`, `exemplar`, `usuario`, `emprestimo`,
  `categoria`, `editora`, `autor`, `livro_autor`, `configuracao`, `auditoria`)
- Camada de serviços com regras de negócio isoladas da UI
- Hash de senhas com PBKDF2-HMAC-SHA256 (200 mil iterações + sal aleatório)
- Auditoria automática de operações relevantes
- Configurações dinâmicas (prazos, limites, multas) editáveis pelo Admin
- Banco persistido em `%APPDATA%\SIGBEF\` quando empacotado
- Variável de ambiente `SIGBEF_DB_PATH` para sobrescrever o caminho

#### Cadastros
- CRUD de livros com múltiplos autores, ISBN, editora, categoria, sinopse
- Geração automática de exemplares com código de barras único
  (`EXyymmddHHMMSS####`)
- CRUD de usuários com 4 perfis (Aluno, Professor, Bibliotecário, Admin)
- Geração automática de cartão (código de barras) para cada usuário

#### Empréstimos
- Empréstimo de balcão com seletor de exemplares disponíveis
- Empréstimo direto na pesquisa para alunos/professores
- Aceita **código de barras OU número de tombo** (busca tolerante)
- Aceita **matrícula OU código de barras do cartão**
- Devolução com cálculo automático de multa por atraso
- Renovação respeitando reservas e perfil
- Quitação manual de multa
- Bloqueio automático por inadimplência ou atraso

#### Autoatendimento (kiosk)
- Login por matrícula+senha ou código de barras do cartão
- Empréstimo e devolução autônomos
- Comprovante na tela com data prevista
- Encerramento automático de sessão após 90 segundos de inatividade
- Argumento de linha de comando `--autoatendimento` para abrir direto

#### Relatórios
- Acervo completo (CSV)
- Empréstimos em aberto (CSV)
- Usuários cadastrados (CSV)
- Top livros mais emprestados (CSV)
- Datas em formato brasileiro (dd/mm/yyyy) e valores em R$

#### Interface
- Tema visual institucional (azul CEFE) com Tkinter/ttk
- Sidebar com navegação contextual por perfil
- Dashboard com 6 indicadores em tempo real e top 10 mais emprestados
- Diálogos de seleção de exemplar e usuário com busca embutida
- Destaque visual para empréstimos atrasados (vermelho) e devolvidos (cinza)
- Mensagens inline de sucesso/erro (não só popups)

#### Empacotamento e distribuição
- `build.bat` — gera executável Windows com PyInstaller automaticamente
- `sigbef.spec` — configuração otimizada (excludes de libs não usadas)
- `tools/gerar_icone.py` — gera `.ico` a partir de SVG
- `tools/sigbef_installer.iss` — script Inno Setup para instalador
  profissional `SIGBEF_Setup.exe` com atalhos no menu Iniciar e
  desinstalador
- `setup_github.bat` — automatiza publicação no GitHub

#### Documentação
- README profissional com badges, mockups SVG, diagramas Mermaid
  (arquitetura e ER), modelo de dados, regras de negócio, roadmap
- 5 mockups SVG das principais telas em `docs/screenshots/`
- Logo institucional em `assets/sigbef.svg`
- Documento de requisitos (.docx) com 12 seções técnicas
- Guias separados: `COMO_GERAR_EXECUTAVEL.md` e `PUBLICAR_NO_GITHUB.md`
- Licença MIT com `Copyright (c) 2026 Marcello`
- Cabeçalhos SPDX nos pontos de entrada do código

### Regras de negócio padrão

| Regra | Valor |
|---|---|
| Prazo aluno | 7 dias |
| Prazo professor | 14 dias |
| Limite aluno | 3 empréstimos simultâneos |
| Limite professor | 5 empréstimos simultâneos |
| Multa por dia | R$ 1,50 |
| Teto de multa | R$ 60,00 |

### Dados de demonstração (seed inicial)

- **5 usuários:** admin, bibliotecaria, prof, aluna, pedro
- **10 livros** com múltiplos exemplares em 6 categorias
  (Literatura Brasileira, Computação, História, etc.)

## Versões futuras (roadmap)

Itens previstos para versões posteriores — ver
[README#roadmap](../README.md#roadmap):

- API REST para integração com outros sistemas
- Aplicativo móvel (Android/iOS) para consulta do acervo
- Camada de engajamento de leitura para alunos, com estatísticas
  pessoais, recomendações por categoria e possível gamificação leve
  (medalhas, metas mensais). Pensado pra rodar dentro do app móvel
  como evolução natural do consumo do acervo, não como obrigação
- Suporte a múltiplos idiomas (i18n), priorizando português,
  inglês e espanhol na primeira leva. Outros idiomas (francês,
  russo, etc.) entram conforme demanda real
- Importação de acervo a partir de Excel/CSV
- Notificações por e-mail antes do vencimento
- Reservas online com fila de espera
- Suporte a múltiplas unidades / bibliotecas
- Migração para PostgreSQL em ambientes em rede

[1.6.2]: https://github.com/marcelin1555/SIGBEF/releases/tag/v1.6.2
[1.6.1]: https://github.com/marcelin1555/SIGBEF/releases/tag/v1.6.1
[1.6.0]: https://github.com/marcelin1555/SIGBEF/releases/tag/v1.6.0
[1.5.1]: https://github.com/marcelin1555/SIGBEF/releases/tag/v1.5.1
[1.5.0]: https://github.com/marcelin1555/SIGBEF/releases/tag/v1.5.0
[1.4.0]: https://github.com/marcelin1555/SIGBEF/releases/tag/V.1.4.0
[1.0.0]: https://github.com/marcelin1555/SIGBEF/releases/tag/V1.0.0
