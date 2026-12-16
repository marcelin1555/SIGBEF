# SIGBEF

> Sistema gratuito e de código aberto para gestão de biblioteca escolar. Roda no computador da escola e faz o atendimento sem internet. Feito por estudantes do Centro Educacional Felinto Elísio (CEFE), escola pública estadual de Jardim do Seridó, Rio Grande do Norte, Brasil.

SIGBEF significa Sistema Integrado de Gestão de Biblioteca Escolar. O idioma do sistema e do site é o português do Brasil.

## Fatos principais

- Preço: gratuito, licença MIT, sem limite de usuários. Implantação, treinamento e suporte pela equipe são opcionais e pagos.
- Plataformas: Windows 10/11, Linux e macOS. Há também um aplicativo Android para o aluno.
- Infraestrutura: não precisa de servidor. Banco de dados SQLite no próprio computador.
- Tecnologia: Python e Tkinter no sistema de mesa, Kotlin no aplicativo Android.
- Em uso na biblioteca do CEFE.
- Código-fonte: https://github.com/marcelin1555/SIGBEF
- Versões e instaladores: https://github.com/marcelin1555/SIGBEF/releases

## O que o sistema faz

- Cadastro de livros e exemplares, com número de registro (tombo) e importação do acervo por CSV
- Etiquetas com código de barras (Code 128) e cartão do aluno
- Empréstimo, renovação e devolução, com prazo e multa opcional
- Empréstimo de coleção para uso em sala
- Reservas com fila de espera
- Terminal de autoatendimento
- Conferência do acervo, relatórios em CSV e backup automático
- Aplicativo do aluno: carteirinha digital, consulta ao acervo, prazos e reservas, pela rede local

## Privacidade e limites

- Os dados ficam no computador da escola. Não há conta na nuvem.
- Usam internet: a busca de livro por ISBN e, se a escola configurar, o aviso por e-mail.
- A API usada pelo aplicativo vem desligada e, quando ligada, funciona por HTTP na rede local.
- O banco de dados não é criptografado. O backup automático fica no mesmo computador.
- Não há sincronização entre computadores: cada instalação tem o seu próprio banco.
- O uso do SIGBEF não torna, por si só, uma escola adequada à LGPD.
- O ganho de tempo no atendimento é relato das bibliotecárias. Ainda não foi medido de forma controlada.

## Como começar

1. Baixar o instalador em https://sigbef.vercel.app/download
2. Instalar e trocar a senha do administrador
3. Importar o acervo pelo modelo de planilha CSV que o sistema gera
4. Cadastrar os leitores e imprimir as etiquetas
5. Começar os empréstimos

## Equipe e reconhecimentos

- Equipe: Marcello Melo, Júlia Kelly e Maria Laura. Orientação do professor Pedro Jonath.
- 2º lugar na etapa estadual (RN) do Desafio Liga Jovem, do Sebrae, categoria Educação Profissional e Técnico (outubro de 2026).
- Selecionado para o V Seminário e II Colóquio de EPT da Rede Estadual do RN (Natal, julho de 2026).
- Apresentado na III FICTS e I FECETS (Caicó, setembro de 2026), na EXPOIERN (Jardim de Piranhas, novembro de 2026) e na XVI Feira de Ciências do Semiárido Potiguar (Mossoró, dezembro de 2026).

## Páginas do site

- [Início](https://sigbef.vercel.app/): visão geral
- [Para a sua escola](https://sigbef.vercel.app/escolas): o que é preciso para implantar
- [Funcionalidades](https://sigbef.vercel.app/funcionalidades): recursos em detalhe
- [Como instalar](https://sigbef.vercel.app/download): requisitos e passo a passo
- [Segurança e dados](https://sigbef.vercel.app/seguranca): onde ficam os dados e o que o sistema não faz
- [Perguntas frequentes](https://sigbef.vercel.app/perguntas): dúvidas comuns
- [Planos](https://sigbef.vercel.app/planos): serviços opcionais e preços
- [Equipe](https://sigbef.vercel.app/equipe): pessoas e história do projeto
- [Eventos](https://sigbef.vercel.app/eventos): feiras e fotos
- [Novidades](https://sigbef.vercel.app/novidades): o que mudou em cada versão

## Contato

- WhatsApp: https://wa.me/5584991424110
- Problemas e sugestões: https://github.com/marcelin1555/SIGBEF/issues
