// Páginas de informação: Para a sua escola, Segurança e dados, Perguntas frequentes.
// As três são cabeçalho + blocos de pergunta e resposta, então dividem o mesmo molde.
import { Link } from 'react-router-dom'
import { LINKS } from '../config'
import { CabecalhoPagina } from '../components/ui'

function Pagina({ titulo, subtitulo, secoes, fecho }) {
  return (
    <>
      <CabecalhoPagina titulo={titulo}>{subtitulo}</CabecalhoPagina>
      <div className="bg-gray-50 py-16 px-4">
        <div className="max-w-3xl mx-auto space-y-14">
          {secoes.map(s => (
            <section key={s.titulo}>
              <h2 className="text-2xl font-bold text-dark mb-6">{s.titulo}</h2>
              <div className="space-y-4">
                {s.itens.map(([q, r]) => (
                  <div key={q} className="bg-white rounded-xl border border-gray-200 px-6 py-5">
                    <h3 className="font-semibold text-gray-800 mb-2">{q}</h3>
                    <p className="text-gray-600 leading-relaxed">{r}</p>
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      </div>
      <section className="py-14 px-4 bg-dark text-white text-center">
        <div className="max-w-2xl mx-auto">
          <h2 className="text-2xl font-bold mb-2">{fecho.titulo}</h2>
          <p className="text-blue-200 mb-6">{fecho.texto}</p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <a href={LINKS.whatsapp} target="_blank" rel="noopener noreferrer"
              className="bg-ambar text-dark font-bold px-8 py-3.5 rounded-xl hover:bg-ambar-claro transition-colors">
              Falar com a equipe
            </a>
            <Link to={fecho.para}
              className="border-2 border-white/40 font-semibold px-8 py-3.5 rounded-xl hover:border-white transition-colors">
              {fecho.rotulo}
            </Link>
          </div>
        </div>
      </section>
    </>
  )
}

export function EscolasPage() {
  return <Pagina
    titulo="Para a sua escola"
    subtitulo="O que é preciso para colocar o SIGBEF na sua biblioteca, do primeiro computador ao primeiro empréstimo."
    secoes={[
      { titulo: 'O que você precisa ter', itens: [
        ['Um computador', 'Windows 10 ou 11, Linux ou macOS. Pode ser o que a biblioteca já usa. Não precisa de servidor.'],
        ['Uma impressora comum (opcional)', 'Para imprimir as etiquetas com código de barras dos livros e o cartão dos alunos.'],
        ['Um leitor de código de barras USB (opcional)', 'Acelera o balcão. Sem ele, o sistema funciona digitando o código ou o número de registro do livro.'],
        ['Internet só para baixar', 'Depois de instalado, cadastro, empréstimo e devolução funcionam sem conexão.'],
      ]},
      { titulo: 'O caminho até o primeiro empréstimo', itens: [
        ['1. Instale', 'Baixe o instalador e abra. Na primeira entrada, troque a senha do administrador.'],
        ['2. Traga o acervo', 'Se os livros estão numa planilha, o SIGBEF dá um modelo em CSV: você passa os dados para ele e importa tudo de uma vez. O número de registro que já está escrito no livro pode ser mantido.'],
        ['3. Cadastre os leitores', 'Alunos com série e turma, professores e quem vai atender na biblioteca, cada um com o seu nível de acesso.'],
        ['4. Etiquete', 'Imprima as etiquetas e cole nos livros. Dá para fazer aos poucos, uma estante por vez.'],
        ['5. Empreste', 'Faça os primeiros empréstimos com poucas turmas. Na biblioteca do CEFE, o sistema rodou um tempo junto com a planilha antes de assumir mais coisa, e recomendamos o mesmo.'],
      ]},
      { titulo: 'Quanto custa', itens: [
        ['O sistema', 'Nada. É gratuito, de código aberto e sem limite de usuários.'],
        ['Ajuda para implantar', 'É opcional. Se a escola quiser implantação, treinamento ou suporte da equipe, os valores estão na página de planos.'],
      ]},
    ]}
    fecho={{ titulo: 'Quer ver funcionando antes?', texto: 'Mostramos o sistema por chamada de vídeo, sem compromisso.', para: '/download', rotulo: 'Como instalar' }}
  />
}

export function SegurancaPage() {
  return <Pagina
    titulo="Segurança e dados dos alunos"
    subtitulo="Onde os dados ficam, o que o sistema faz para protegê-los e o que continua sendo responsabilidade da escola."
    secoes={[
      { titulo: 'Onde os dados ficam', itens: [
        ['No computador da escola', 'Acervo, leitores e empréstimos ficam num banco de dados no próprio computador. Não existe conta na nuvem e a equipe do SIGBEF não recebe nem enxerga esses dados.'],
        ['O que usa internet ou rede', 'A busca de um livro pelo ISBN consulta um serviço externo. O aviso por e-mail só funciona se a escola configurar uma conta, e aí a mensagem sai por ela. O aplicativo do aluno conversa com o computador pela rede local, e só depois que a escola liga a API, que vem desligada.'],
      ]},
      { titulo: 'O que o sistema faz', itens: [
        ['Senhas', 'São guardadas como hash (PBKDF2-SHA256, com sal). O sistema não armazena a senha em si.'],
        ['Tentativas de invasão', 'Depois de cinco senhas erradas, a conta fica bloqueada por um tempo.'],
        ['Níveis de acesso', 'Cada pessoa entra com o seu perfil. O aluno não vê o painel da bibliotecária.'],
        ['Registro de ações', 'Logins e operações importantes ficam registrados, com usuário e data.'],
        ['Cópia de segurança', 'O sistema faz backup automático, guarda as sete cópias mais recentes e permite restaurar pela própria tela.'],
        ['Código aberto', 'Qualquer pessoa, inclusive o técnico da sua rede, pode ler o código e conferir o que está escrito aqui.'],
      ]},
      { titulo: 'O que ele não faz', itens: [
        ['O banco de dados não é criptografado', 'Quem tem acesso aos arquivos do computador pode ler os dados. Use senha no Windows e não deixe a máquina da biblioteca aberta para qualquer um.'],
        ['A rede local não é criptografada', 'A conexão com o aplicativo usa HTTP. Ligue a API só numa rede em que a escola confia, e deixe desligada se não for usar o aplicativo.'],
        ['O backup fica no mesmo computador', 'Se a máquina queimar ou for furtada, ele vai junto. Copie o backup para um pen drive ou HD externo de tempos em tempos.'],
      ]},
      { titulo: 'E a LGPD?', itens: [
        ['Quem responde pelos dados', 'A escola, ou a secretaria de educação a que ela pertence. O SIGBEF é a ferramenta: usá-lo não torna ninguém adequado à LGPD por si só.'],
        ['Na prática', 'Cadastre só o que a biblioteca precisa, limite quem tem acesso, proteja o computador e os backups, e siga as orientações da sua rede de ensino.'],
      ]},
    ]}
    fecho={{ titulo: 'Achou um problema de segurança?', texto: 'Conte para a equipe. Preferimos saber.', para: '/perguntas', rotulo: 'Perguntas frequentes' }}
  />
}

export function PerguntasPage() {
  return <Pagina
    titulo="Perguntas frequentes"
    subtitulo="As dúvidas de quem está pensando em usar o SIGBEF na biblioteca."
    secoes={[
      { titulo: 'No dia a dia', itens: [
        ['Precisa de internet?', 'Não para atender. Cadastro, empréstimo, devolução, reservas e relatórios funcionam sem conexão.'],
        ['Precisa de leitor de código de barras?', 'Não. Ele acelera o balcão, mas dá para digitar o código ou o número de registro do livro.'],
        ['E se o aluno não tem celular?', 'Não muda nada. O aplicativo é um extra: o empréstimo é feito no balcão ou no terminal de autoatendimento.'],
        ['Dá para emprestar livro para uma turma inteira?', 'Sim. Existe o empréstimo de coleção, em que o professor leva vários exemplares para a sala.'],
        ['E se o aluno atrasar?', 'O sistema mostra o atraso e calcula a multa, se a escola usar multa. A bibliotecária pode isentar.'],
      ]},
      { titulo: 'Quando algo dá errado', itens: [
        ['E se o computador queimar?', 'Com uma cópia do backup fora dele, você instala o SIGBEF em outra máquina e restaura. Sem essa cópia, os dados vão com o computador, por isso vale guardar o backup num pen drive.'],
        ['E se faltar energia?', 'O que já foi registrado está gravado no banco. Quando a luz voltar, é abrir o sistema de novo.'],
        ['Dei baixa num livro por engano.', 'A baixa de um exemplar pode ser revertida pelo painel.'],
        ['Vou perder os dados ao atualizar?', 'Não. O banco fica separado do programa. Mesmo assim, faça um backup antes de atualizar.'],
      ]},
      { titulo: 'Sobre adotar', itens: [
        ['É gratuito mesmo?', 'Sim, com licença MIT. O que é pago é opcional: implantação, treinamento e suporte.'],
        ['Serve para escola municipal ou particular?', 'Sim. Nasceu numa escola estadual, mas nada nele é exclusivo dela, e a licença permite o uso por qualquer escola.'],
        ['Funciona em mais de um computador?', 'Pode instalar em quantos quiser, mas cada um tem o seu próprio banco. Ainda não há sincronização entre máquinas, então o balcão deve ser um só.'],
        ['Já tenho tudo numa planilha.', 'O acervo entra por importação em CSV, a partir de um modelo que o próprio sistema gera.'],
        ['Quem dá suporte se ninguém da escola é de informática?', 'O manual é aberto e gratuito. Para acompanhamento da equipe, há o plano de suporte, ou é só chamar no WhatsApp para conversar.'],
      ]},
    ]}
    fecho={{ titulo: 'Sua pergunta não está aqui?', texto: 'Manda para a gente no WhatsApp.', para: '/escolas', rotulo: 'Para a sua escola' }}
  />
}
