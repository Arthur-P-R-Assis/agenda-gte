# agenda/tutoriais_data.py
"""
Base de conhecimento completa e cenários realistas de atendimento da
Gerência de Tecnologias Educacionais (GTE - SEDU Serra).

Versão 2: módulos reescritos a partir do Guia Prático de Rotinas e Procedimentos da GTE
(e das imagens do guia: formulário de assessoramento, termo de transferência, inventário).
Mesmo esquema da versão anterior (drop-in): categoria, nivel, tempo_estimado, guia{objetivo, passos},
simulador{cliente_*, canal, etapas[opcoes{texto, correta, feedback, reacao_cliente}]}.
O tempo_estimado é calculado pelo volume de leitura do módulo (guia + etapas).
Versão 3 (cena dinâmica e artefatos): cada etapa do simulador aceita, além dos campos originais,
  - "cena": {interlocutor_nome, interlocutor_cargo, interlocutor_unidade, interlocutor_iniciais,
             tipo_interlocutor ("externo" | "interno"), canal, canal_icone, momento, mensagem,
             mensagem_tipo ("fala" | "resumo", opcional), contexto_extra (opcional)}
    Campos ausentes herdam da etapa anterior (e, na primeira, dos dados raiz de "simulador").
  - "artefato": {tipo: "chamado_glpi" | "terminal_cmd" | "sistema" | "documento" | "template", ...}
    Blocos aceitos: campos, tabela, itens, corpo, barras, indicadores, linhas, cabecalho, secoes, badge, legenda.
A raiz de "simulador" ganhou "tipo_interlocutor" e "momento" (cena inicial); nada foi removido.
"""

CATEGORIAS_TUTORIAIS = [
    {
        "slug": "todas",
        "nome": "Todas as Rotinas",
        "icone": "bi-grid"
    },
    {
        "slug": "Sistemas & Chamados",
        "nome": "Sistemas & Chamados",
        "icone": "bi-headset"
    },
    {
        "slug": "Hardware & Oficina",
        "nome": "Hardware & Oficina",
        "icone": "bi-tools"
    },
    {
        "slug": "Gestão & Patrimônio",
        "nome": "Gestão & Patrimônio",
        "icone": "bi-clipboard-data"
    },
    {
        "slug": "Contas & E-mail",
        "nome": "Contas & E-mail",
        "icone": "bi-person-badge"
    },
    {
        "slug": "Infraestrutura & Rede",
        "nome": "Infraestrutura & Rede",
        "icone": "bi-hdd-network"
    }
]


TUTORIAIS = [
    {
        "slug": "gestao-chamados-glpi",
        "numero": 1,
        "titulo": "Fluxo Completo GLPI, Assessoramento e Visitas",
        "subtitulo": "Triagem seletiva da fila geral, planilha de visitas, fechamento em 7 passos e os registros paralelos que ninguém pode esquecer.",
        "categoria": "Sistemas & Chamados",
        "icone": "bi-ticket-perforated",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "30 min",
        "resumo": "Um dia inteiro de GTE: puxar só o que é nosso da fila geral, registrar visita técnica sem erro de data, fechar chamado na ordem certa e decidir o que vai para o GLPI, o Assessoramento e a Agenda do Setor.",
        "tags": ["glpi", "chamados", "solucionado", "fechado", "assessoramento", "visitas técnicas", "gte bot", "agenda do setor"],
        "guia": {
            "objetivo": "Conduzir um dia completo de atendimento sem deixar nenhum registro obrigatório para trás: triagem ativa no GLPI, encaminhamento correto para visita técnica, fechamento de chamado na ordem exata dos 7 passos e lançamento de tudo o que não virou chamado no Formulário de Assessoramento e na Agenda do Setor.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Triagem matinal: busca ativa na lista geral do GLPI",
                    "descricao": "O GLPI (sistema de chamados do site da Prefeitura) é a base da organização da GTE. Ao iniciar o dia você faz duas coisas: confere os chamados já atribuídos ao setor e percorre a lista geral procurando demandas que são nossas mas caíram em outra categoria. É muito comum o usuário escolher a categoria errada, e aí o chamado nunca chega até nós. O trabalho é puxar o que é responsabilidade da GTE e atribuir ao setor, sem pedir que a escola refaça nada.",
                    "itens": [
                        "É da GTE: computadores, notebooks, Chromebooks, rede/internet, impressoras, contas de usuário (AD), e-mail institucional, telefonia fixa, sistemas e acessos.",
                        "Não é da GTE: assuntos de manutenção predial, compras e materiais. Deixe onde estão; puxar o que não é nosso só gera retrabalho para outro setor.",
                        "Leia a descrição, não só o título: “formatar notebook da coordenação” é da GTE mesmo sem a palavra “computador”."
                    ],
                    "callout": {
                        "tipo": "dica",
                        "titulo": "GTE Bot no WhatsApp",
                        "texto": "O número do setor tem um bot com mais de 48 respostas automáticas. Além de ajudar quem escreve, ele é um guia para você descobrir como resolver problemas comuns."
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Canais que chegam sem chamado: WhatsApp e e-mail do suporte",
                    "descricao": "Nem tudo entra pelo GLPI. Diretores e secretárias escrevem no WhatsApp do setor, e o e-mail do suporte é monitorado principalmente para dois tipos de pedido: criação de e-mail institucional e liberação de acesso a pastas de scanners. Se o pedido vem pelo canal errado, oriente o caminho certo; se você resolveu na hora, o registro continua obrigatório (passo 5).",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Na dúvida, pergunte",
                        "texto": "Nunca hesite em tirar dúvidas com técnicos, assessores ou outros estagiários. O trabalho é em equipe e ninguém espera que você saiba tudo no primeiro mês."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Encaminhamento para visita técnica (Planilha de Chamados Visitas Técnicas)",
                    "descricao": "Quando a demanda exige deslocamento até a escola, ela é registrada na Planilha de Chamados Visitas Técnicas. Cada linha leva: data da solicitação, número do chamado, assunto, nome do solicitante, escola, descrição do problema e técnico responsável. O campo do técnico fica normalmente em branco, porque os próprios técnicos escolhem quais atendimentos vão assumir.",
                    "itens": [
                        "Data da solicitação = o dia em que a escola pediu (data de abertura do chamado), não o dia em que você está lançando.",
                        "Sempre copie o número do GLPI: é ele que liga a linha da planilha ao chamado.",
                        "Estagiário só vai à escola acompanhando um técnico. Nunca prometa visita nem data à escola."
                    ],
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Técnico Responsável fica em branco",
                        "texto": "Preencher o nome de um técnico “para garantir” atropela a escolha dos próprios técnicos e quebra a distribuição das demandas."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Protocolo de 7 passos para fechar um chamado",
                    "descricao": "Depois da solução aplicada, execute exatamente esta sequência dentro do chamado. A ordem importa: o chamado primeiro vira SOLUCIONADO (com atores e tempos preenchidos), só depois o solicitante recebe o retorno e o status muda para FECHADO.",
                    "itens": [
                        "1. Selecionar o TIPO e a CATEGORIA do chamado como SOLUCIONADO.",
                        "2. Na aba ATORES, adicionar SEDU (GTE) e o seu nome.",
                        "3. Preencher os tempos de atendimento e de solução clicando apenas em AGORA nos campos correspondentes.",
                        "4. Clicar em SALVAR.",
                        "5. Enviar uma mensagem informando o retorno ou a solução do chamado.",
                        "6. Alterar a CATEGORIA para FECHADO.",
                        "7. Clicar novamente em SALVAR."
                    ]
                },
                {
                    "numero": 5,
                    "titulo": "Formulário de Assessoramento: todo atendimento sem chamado",
                    "descricao": "Sempre que você atender alguém, seja presencialmente, por ligação ou por mensagem, e não existir chamado no GLPI, a ação vai para o Formulário de Assessoramento. É assim que o trabalho invisível do setor vira número. O formulário pede a Unidade de Ensino ou Setor atendido, a data, a origem do atendimento (por exemplo, Presencial) e a descrição das atividades, que é uma lista de caixas (AD, Chromebook, Computadores, Impressoras, Transferência de Equipamento, Orientação ao servidor sobre sistema/aplicativo, entre outras), com opções “Outras demandas” e “Outro” para o que não se encaixa.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "IMPORTANTÍSSIMO",
                        "texto": "Atendeu sem chamado? Vai para o formulário. Atendeu com chamado no GLPI? O chamado já é o registro: não duplique."
                    }
                },
                {
                    "numero": 6,
                    "titulo": "Agenda do Setor: o diário de bordo",
                    "descricao": "A Agenda do Setor registra todas as atividades realizadas ao longo do dia, mesmo as simples. Ela é preenchida todos os dias, para que nada se perca. Ela não substitui o Formulário de Assessoramento nem o GLPI: cada um responde a uma pergunta diferente (o que o setor fez hoje x quantos atendimentos fora do GLPI tivemos).",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Anote no fim de cada bloco de trabalho",
                        "texto": "Esperar a sexta-feira para lembrar da semana inteira é o caminho mais rápido para esquecer metade das atividades."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Juliana Martins",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Feu Rosa",
            "cliente_avatar_iniciais": "JM",
            "canal": "GLPI + WhatsApp GTE",
            "canal_icone": "bi-ticket-perforated",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira, 12/11 • 08:05",
            "mensagem_inicial": "Bom dia, equipe GTE! Ontem (11/11) abri um chamado no portal da Prefeitura: os computadores da sala de informática estão sem rede e um ponto físico da secretaria está danificado, mas ninguém respondeu ainda. Também mandei mensagem no WhatsApp perguntando como redefinir a senha do e-mail de uma professora. E aproveitando: entrou uma secretária nova e precisamos liberar a pasta do scanner para ela.",
            "contexto_extra": "Quinta-feira, 12/11/2026, 08:05. Você acabou de abrir o GLPI, o WhatsApp Web da GTE e as planilhas do setor. Hoje o dia vai ter de tudo um pouco.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Triagem seletiva na lista geral do GLPI",
                    "cena": {
                        "interlocutor_nome": "Juliana Martins",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "JM",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + WhatsApp GTE",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Quinta-feira, 12/11 • 08:05",
                        "mensagem": "Bom dia, equipe GTE! Ontem (11/11) abri um chamado no portal da Prefeitura: os computadores da sala de informática estão sem rede e um ponto físico da secretaria está danificado, mas ninguém respondeu ainda. Também mandei mensagem no WhatsApp perguntando como redefinir a senha do e-mail de uma professora. E aproveitando: entrou uma secretária nova e precisamos liberar a pasta do scanner para ela.",
                    },
                    "artefato": {
                        "tipo": "chamado_glpi",
                        "titulo": "Lista geral de chamados",
                        "filtro": "Abertos em 11/11 · Escolas",
                        "chamados": [
                            {
                                "numero": "#48219",
                                "titulo": "Computadores da sala de informática sem rede e ponto físico danificado",
                                "status": "Novo",
                                "categoria": "Infraestrutura Geral",
                                "unidade": "EMEF Feu Rosa",
                                "aberto_em": "11/11/2026",
                            },
                            {
                                "numero": "#48224",
                                "titulo": "Lâmpadas queimadas no pátio coberto",
                                "status": "Novo",
                                "categoria": "Manutenção Predial",
                                "unidade": "CMEI Pequeno Polegar",
                                "aberto_em": "11/11/2026",
                            },
                            {
                                "numero": "#48231",
                                "titulo": "Notebook da coordenação lento, muito travado, precisa formatar",
                                "status": "Novo",
                                "categoria": "Outros",
                                "unidade": "EMEF Maria Helena Baioco Vasconcelos",
                                "aberto_em": "11/11/2026",
                            },
                            {
                                "numero": "#48236",
                                "titulo": "Solicitação de resmas de papel",
                                "status": "Novo",
                                "categoria": "Almoxarifado",
                                "unidade": "Outro CMEI",
                                "aberto_em": "11/11/2026",
                            },
                        ],
                        "legenda": "Quatro destes chamados estão na lista geral, fora da fila da SEDU (GTE).",
                    },
                    "situacao": "Você abre a lista geral do GLPI e filtra os chamados abertos ontem por escolas. Quatro estão fora da fila da SEDU (GTE) e aparecem na tela abaixo. Quais você atribui à SEDU (GTE)?",
                    "opcoes": [
                        {
                            "texto": "Nenhum: pedir pelo WhatsApp que cada escola reabra o chamado na categoria certa, para ficar tudo padronizado.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento da GTE é buscar na lista geral e atribuir ao setor, sem obrigar a escola a refazer o pedido."
                        },
                        {
                            "texto": "Somente o #48219 e o #48231: ambos são equipamentos e rede, e a lâmpada e o papel pertencem a outros setores.",
                            "correta": True,
                            "feedback": "Exato! A busca é ativa, mas seletiva: você puxa o que é responsabilidade da GTE e deixa o resto onde está. O #48231 só aparece se você ler a descrição, já que o título não cita “computador”.",
                            "reacao_cliente": "Chamados #48219 e #48231 atribuídos à SEDU (GTE). Os outros dois ficaram com os setores corretos."
                        },
                        {
                            "texto": "Os quatro, para garantir que nada fique parado; depois, se algum não for nosso, a gente repassa.",
                            "correta": False,
                            "feedback": "Incorreto. Puxar o que não é da GTE só empurra retrabalho para outro setor e polui a nossa fila. Lâmpada queimada e resma de papel não têm relação com tecnologia."
                        },
                        {
                            "texto": "Só o #48219, porque é o único que cita rede e computador no título, e deixar o resto para a triagem central.",
                            "correta": False,
                            "feedback": "Incorreto. O #48231 pede formatação de notebook e é demanda típica da GTE, mesmo sem a palavra “computador” no título. Triagem boa lê a descrição."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Pedido sem chamado: redefinição de senha pelo WhatsApp",
                    "cena": {
                        "interlocutor_nome": "Juliana Martins",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "JM",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quinta-feira, 12/11 • 08:25",
                        "mensagem": "Consegui, obrigada!",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "WhatsApp Web · GTE",
                        "icone": "bi-whatsapp",
                        "titulo": "Conversa com a EMEF Feu Rosa",
                        "campos": [
                            {
                                "rotulo": "Pedido",
                                "valor": "Como redefinir a senha do e-mail de uma professora",
                            },
                            {
                                "rotulo": "Resolvido com",
                                "valor": "Respostas do GTE Bot",
                            },
                            {
                                "rotulo": "Duração",
                                "valor": "4 minutos",
                            },
                            {
                                "rotulo": "Chamado no GLPI",
                                "valor": "Nenhum",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Juliana perguntou no WhatsApp como redefinir a senha do e-mail de uma professora. Você consultou as respostas do GTE Bot e orientou o passo a passo. Não existe chamado no GLPI para esse pedido, e a conversa levou 4 minutos. O que fazer agora?",
                    "opcoes": [
                        {
                            "texto": "Abrir um chamado no GLPI em nome da Juliana, preencher a solução e fechar na hora com os 7 passos, para que o atendimento fique todo concentrado em um único sistema, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O fluxo definido é: sem chamado no GLPI, registra no Formulário de Assessoramento. Criar chamados retroativos distorce a fila e as estatísticas."
                        },
                        {
                            "texto": "Nada: foi uma orientação rápida de 4 minutos, a dúvida foi resolvida pelo próprio bot e a escola ficou satisfeita, então o formulário fica reservado para atendimentos mais longos e complexos, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O guia não estabelece tempo mínimo: toda ação sem chamado vai para o formulário. É isso que torna visível o trabalho do dia a dia."
                        },
                        {
                            "texto": "Lançar o atendimento no Formulário de Assessoramento, informando a EMEF Feu Rosa, a data de hoje, a origem compatível com o canal (mensagem) e a categoria de atividade que descreve a orientação, e registrar também na Agenda do Setor.",
                            "correta": True,
                            "feedback": "Correto! Atendimento sem chamado no GLPI é contabilizado exclusivamente pelo Formulário de Assessoramento. A Agenda do Setor complementa, mas não substitui.",
                            "reacao_cliente": "Registrado! Esse tipo de atendimento é justamente o que o setor precisa mostrar nos números."
                        },
                        {
                            "texto": "Só anotar na Agenda do Setor, descrevendo a orientação dada, porque ela já é o diário de tudo o que o setor faz ao longo do dia e a equipe consulta ali, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A Agenda do Setor é o diário interno; a contagem oficial de atendimentos fora do GLPI é feita pelo Formulário de Assessoramento."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Liberação de pasta de scanner",
                    "cena": {
                        "interlocutor_nome": "Juliana Martins",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "JM",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quinta-feira, 12/11 • 08:40",
                        "mensagem": "A secretária nova precisa acessar a pasta do scanner da secretaria. Dá para liberar agora por aqui mesmo?",
                    },
                    "situacao": "Ela não mandou nome completo, matrícula nem e-mail da secretária. Qual é a resposta certa?",
                    "opcoes": [
                        {
                            "texto": "Responder que scanner não é atribuição da GTE e sugerir que a escola procure a equipe da Repros, que cuida das máquinas de impressão e digitalização.",
                            "correta": False,
                            "feedback": "Incorreto. A liberação de pasta de scanner é atividade da GTE (via e-mail do suporte). A Repros entra em casos específicos de impressoras."
                        },
                        {
                            "texto": "Pedir para a escola abrir um chamado novo no GLPI e só olhar o assunto depois disso, porque todo pedido da escola precisa ter um número de chamado para ser atendido.",
                            "correta": False,
                            "feedback": "Incorreto. Para esse tipo de pedido existe um canal definido: o e-mail do suporte. Mandar a escola para outro canal gera atrito sem necessidade."
                        },
                        {
                            "texto": "Liberar a pasta agora mesmo pelo WhatsApp, copiando as permissões de outra secretária da escola, para não deixar a servidora nova sem acesso logo no primeiro dia.",
                            "correta": False,
                            "feedback": "Incorreto. Sem identificação da pessoa, você pode liberar acesso à pessoa errada. O pedido precisa chegar formalizado, com dados completos, pelo canal correto."
                        },
                        {
                            "texto": "Orientar que o pedido seja enviado ao e-mail do suporte da GTE, com os dados da servidora (nome, matrícula, e-mail) e qual pasta de scanner deve ser liberada.",
                            "correta": True,
                            "feedback": "Exato! O e-mail do suporte é o canal monitorado para liberação de pastas de scanners. Ele formaliza o pedido e traz os dados que você precisa para fazer a liberação com segurança.",
                            "reacao_cliente": "Enviado! Vou pedir à secretária os dados e mando o e-mail agora."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Registrando a visita técnica na planilha",
                    "cena": {
                        "interlocutor_nome": "Rotina da GTE",
                        "interlocutor_cargo": "Registro de visitas técnicas",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GT",
                        "tipo_interlocutor": "interno",
                        "canal": "Planilha de Chamados Visitas Técnicas",
                        "canal_icone": "bi-table",
                        "momento": "Quinta-feira, 12/11 • 09:10",
                        "mensagem": "Hoje é 12/11; a escola abriu o chamado em 11/11. A rede da sala de informática você trata remotamente, mas o ponto físico danificado exige um técnico no local.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "chamado_glpi",
                        "titulo": "Chamado na fila da GTE",
                        "chamados": [
                            {
                                "numero": "#48219",
                                "titulo": "Computadores da sala de informática sem rede e ponto físico danificado",
                                "status": "Novo",
                                "status_cor": "verde",
                                "categoria": "Infraestrutura Geral",
                                "solicitante": "Juliana Martins",
                                "unidade": "EMEF Feu Rosa",
                                "aberto_em": "11/11/2026",
                                "destaque": True,
                            },
                        ],
                        "legenda": "O chamado já está na fila da GTE; a visita ainda não tem técnico definido.",
                    },
                    "situacao": "O chamado #48219 já está na fila da GTE. A rede da sala de informática você vai tratar remotamente, mas o ponto físico danificado na secretaria exige um técnico no local. Hoje é 12/11; a escola abriu o chamado em 11/11. Qual linha da Planilha de Chamados Visitas Técnicas está correta?",
                    "opcoes": [
                        {
                            "texto": "Data 11/11/2026 | nº 48219 | assunto: ponto de rede físico danificado | Solicitante: Juliana Martins | EMEF Feu Rosa | descrição do problema | técnico: em branco.",
                            "correta": True,
                            "feedback": "Perfeito! Data da solicitação é o dia em que a escola pediu, o número do GLPI liga a linha ao chamado e o técnico fica em branco para os próprios técnicos escolherem.",
                            "reacao_cliente": "Beleza, vi que o pedido entrou na planilha. Fico no aguardo do contato do técnico."
                        },
                        {
                            "texto": "Data 12/11/2026 (hoje) | nº 48219 | assunto | solicitante | escola | descrição | técnico: em branco.",
                            "correta": False,
                            "feedback": "Incorreto. A coluna é a data da solicitação, e a solicitação foi feita em 11/11. Usar a data de lançamento atrapalha o acompanhamento do tempo de espera da escola."
                        },
                        {
                            "texto": "Data 11/11/2026 | nº 48219 | assunto | solicitante | escola | descrição | técnico: “Carlos”, que costuma atender a região.",
                            "correta": False,
                            "feedback": "Incorreto. O campo do técnico responsável fica em branco: são os próprios técnicos que escolhem as visitas que vão fazer."
                        },
                        {
                            "texto": "Data 11/11/2026 | sem número (o chamado já está no GLPI) | assunto | solicitante | escola | descrição | técnico: em branco.",
                            "correta": False,
                            "feedback": "Incorreto. Sem o número do chamado a planilha perde a ligação com o GLPI. Quem for fazer a visita precisa achar o histórico do atendimento."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Pedido da escola para “mandar o estagiário hoje”",
                    "cena": {
                        "interlocutor_nome": "Juliana Martins",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "JM",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quinta-feira, 12/11 • 11:30",
                        "mensagem": "Dá para vocês mandarem o estagiário aí hoje à tarde? É um pontinho só, é rapidinho. Se puder já resolver, melhor!",
                    },
                    "situacao": "Você é o estagiário. Como responder e o que fazer?",
                    "opcoes": [
                        {
                            "texto": "Confirmar que você vai hoje às 14h para trocar o conector, já que o ponto físico é um reparo simples que você sabe fazer e assim a secretaria volta a funcionar no mesmo dia, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Visitas técnicas só acontecem com um técnico; o estagiário acompanha. Ainda que a tarefa seja simples, a regra vale para todas."
                        },
                        {
                            "texto": "Explicar com educação que visitas à escola são feitas por um técnico, com estagiário apenas acompanhando; que o pedido já está na planilha de visitas e que o técnico fará o agendamento. Sem prometer data nem horário.",
                            "correta": True,
                            "feedback": "Certo! Estagiário só vai à escola acompanhando um técnico, e a distribuição das visitas é dos técnicos. Prometer horário seria assumir uma data que você não controla.",
                            "reacao_cliente": "Entendi! Fico aguardando o contato do técnico, obrigada."
                        },
                        {
                            "texto": "Dizer que o técnico Carlos, que costuma atender a região, vai amanhã de manhã, para tranquilizar a escola e dar uma previsão concreta, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Você não define quem atende nem quando: os técnicos escolhem as visitas pela planilha. Prometer data pode virar uma promessa não cumprida."
                        },
                        {
                            "texto": "Responder que consegue resolver tudo por acesso remoto ainda hoje e que ela não precisa se preocupar nem esperar visita de ninguém no local, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Um ponto de rede danificado é problema físico: acesso remoto não conserta cabo nem conector."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "A ordem exata dos 7 passos de fechamento",
                    "cena": {
                        "interlocutor_nome": "Técnico da visita",
                        "interlocutor_cargo": "Visita à EMEF Feu Rosa",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "TV",
                        "tipo_interlocutor": "interno",
                        "canal": "Retorno da visita técnica",
                        "canal_icone": "bi-tools",
                        "momento": "Quinta-feira, 12/11 • fim da tarde",
                        "mensagem": "Terminei na EMEF Feu Rosa: o ponto foi trocado e a rede da sala de informática voltou.",
                    },
                    "artefato": {
                        "tipo": "chamado_glpi",
                        "titulo": "Chamado a fechar",
                        "chamados": [
                            {
                                "numero": "#48219",
                                "titulo": "Computadores da sala de informática sem rede e ponto físico danificado",
                                "status": "Em atendimento",
                                "status_cor": "azul",
                                "categoria": "Infraestrutura Geral",
                                "unidade": "EMEF Feu Rosa",
                                "aberto_em": "11/11/2026",
                                "atores": [
                                    {
                                        "papel": "Requerente",
                                        "nome": "Juliana Martins",
                                    },
                                ],
                                "tempos": [
                                    {
                                        "rotulo": "Tempo de atendimento",
                                        "valor": "não preenchido",
                                        "cor": "amarelo",
                                    },
                                    {
                                        "rotulo": "Tempo de solução",
                                        "valor": "não preenchido",
                                        "cor": "amarelo",
                                    },
                                ],
                                "destaque": True,
                            },
                        ],
                        "legenda": "Ainda não há atores da SEDU (GTE) nem tempos preenchidos.",
                    },
                    "situacao": "Cabe a você fechar o chamado #48219. O técnico acabou a visita e confirmou o que está no retorno acima. Qual sequência está correta?",
                    "opcoes": [
                        {
                            "texto": "SOLUCIONADO (tipo e categoria) → tempos de atendimento e solução com AGORA → Salvar → mensagem de retorno → categoria FECHADO → Salvar.",
                            "correta": False,
                            "feedback": "Incorreto. Faltou a aba Atores: sem SEDU (GTE) e o seu nome, o chamado fecha sem identificar quem atendeu."
                        },
                        {
                            "texto": "Mensagem de retorno ao solicitante → SOLUCIONADO → aba Atores: SEDU (GTE) e seu nome → tempos com AGORA → Salvar → categoria FECHADO → Salvar.",
                            "correta": False,
                            "feedback": "Incorreto. A mensagem de retorno vem depois do primeiro Salvar, com o chamado já registrado como SOLUCIONADO, atores e tempos preenchidos."
                        },
                        {
                            "texto": "SOLUCIONADO (tipo e categoria) → aba Atores: SEDU (GTE) e seu nome → tempos de atendimento e solução com AGORA → Salvar → mensagem de retorno → categoria FECHADO → Salvar.",
                            "correta": True,
                            "feedback": "Exato! É a sequência dos 7 passos. O SOLUCIONADO é preenchido e salvo antes de qualquer retorno, e o FECHADO é o último movimento.",
                            "reacao_cliente": "Recebi o retorno do chamado, tudo funcionando. Obrigada, GTE!"
                        },
                        {
                            "texto": "SOLUCIONADO → aba Atores: SEDU (GTE) e seu nome → tempos com AGORA → mensagem de retorno → categoria FECHADO → um único Salvar no final.",
                            "correta": False,
                            "feedback": "Incorreto. O protocolo tem dois Salvar: um depois dos tempos, para gravar o SOLUCIONADO, e outro depois do FECHADO. Com um só, você corre o risco de perder o que foi preenchido."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "“Dá no mesmo pular o SOLUCIONADO”",
                    "cena": {
                        "interlocutor_nome": "Rafael",
                        "interlocutor_cargo": "Estagiário",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "interno",
                        "canal": "Mesa do setor",
                        "canal_icone": "bi-people",
                        "momento": "Quinta-feira, 12/11 • 16:40",
                        "mensagem": "Vou direto para FECHADO, que dá no mesmo. SOLUCIONADO é perda de tempo.",
                    },
                    "situacao": "O estagiário Rafael, que está há uma semana no setor, vai fechar um chamado antigo e pede a sua opinião. O que você responde?",
                    "opcoes": [
                        {
                            "texto": "Que o melhor é excluir o chamado antigo da lista, porque assim não precisa preencher nada e a fila da GTE fica limpa e organizada, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Nunca exclua chamados. Eles são o registro oficial do atendimento e precisam ser encerrados corretamente."
                        },
                        {
                            "texto": "Que pode pular sim quando o chamado for muito antigo e já esteja resolvido na prática, porque ninguém mais vai consultar o histórico dele e o objetivo é só limpar a fila.",
                            "correta": False,
                            "feedback": "Incorreto. O protocolo vale para qualquer chamado. Chamados antigos também entram em relatórios e podem ser consultados."
                        },
                        {
                            "texto": "Que pode pular, desde que ele avise a escola por WhatsApp que o chamado foi resolvido, já que o retorno ao solicitante é o que realmente importa, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A mensagem de retorno precisa estar no próprio chamado (passo 5). O WhatsApp não substitui o histórico do GLPI."
                        },
                        {
                            "texto": "Que não dá no mesmo: o passo do SOLUCIONADO é onde entram atores e tempos, e o FECHADO só vem depois da mensagem de retorno ao solicitante. Pular etapas deixa o chamado sem registro de quem atendeu.",
                            "correta": True,
                            "feedback": "Correto! Cada passo existe por um motivo: o SOLUCIONADO guarda quem atendeu, os tempos e o histórico antes do FECHADO. Pular etapas apaga essa informação."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Tempos de atendimento: digitar ou clicar?",
                    "cena": {
                        "interlocutor_nome": "Rafael",
                        "interlocutor_cargo": "Estagiário",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "interno",
                        "canal": "Mesa do setor",
                        "canal_icone": "bi-people",
                        "momento": "Quinta-feira, 12/11 • 16:50",
                        "mensagem": "O atendimento por telefone desse chamado foi ontem às 15h20 e a solução hoje às 9h. Vou digitar os horários reais nos campos de tempo.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "GLPI",
                        "icone": "bi-ticket-perforated",
                        "titulo": "Fechamento · campos de tempo",
                        "campos": [
                            {
                                "rotulo": "Tempo de atendimento",
                                "valor": "__/__/____ __:__",
                                "mono": True,
                            },
                            {
                                "rotulo": "Tempo de solução",
                                "valor": "__/__/____ __:__",
                                "mono": True,
                            },
                        ],
                        "legenda": "Campos ainda vazios no chamado que Rafael vai fechar.",
                    },
                    "situacao": "Rafael continua e pergunta como preencher os campos de tempo. Qual é a orientação do guia?",
                    "opcoes": [
                        {
                            "texto": "Clicar apenas em AGORA nos campos de tempo de atendimento e de solução, como determina o protocolo de fechamento.",
                            "correta": True,
                            "feedback": "Certo! O guia é direto: preencher os tempos de atendimento e de solução clicando apenas em AGORA. Isso mantém todos os fechamentos no mesmo padrão."
                        },
                        {
                            "texto": "Digitar os horários reais nos dois campos, porque o dado fica mais fiel ao que realmente aconteceu e ajuda a medir o tempo de resposta.",
                            "correta": False,
                            "feedback": "Incorreto. O protocolo da GTE pede apenas o clique em AGORA. Se achar que o procedimento deve mudar, a conversa é com a equipe, não com o campo do chamado."
                        },
                        {
                            "texto": "Preencher só o tempo de solução com AGORA, porque o tempo de atendimento o GLPI calcula sozinho a partir da abertura.",
                            "correta": False,
                            "feedback": "Incorreto. Os dois campos precisam ser preenchidos, ambos clicando em AGORA."
                        },
                        {
                            "texto": "Deixar os dois campos em branco e explicar os horários reais na mensagem de retorno, que é o texto que o solicitante efetivamente lê.",
                            "correta": False,
                            "feedback": "Incorreto. Os campos de tempo fazem parte do protocolo e não podem ficar vazios."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "O que vai para o formulário e o que não vai",
                    "cena": {
                        "interlocutor_nome": "Fechamento do turno",
                        "interlocutor_cargo": "Conferência dos registros do dia",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FT",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quinta-feira, 12/11 • 17:30",
                        "mensagem": "Você revisa os quatro atendimentos do dia para decidir o que vai para o Formulário de Assessoramento.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Atendimentos do dia",
                        "subtitulo": "Revisão de fim de expediente",
                        "tabela": {
                            "colunas": ["Item", "Atendimento", "Canal", "Chamado no GLPI"],
                            "linhas": [
                                [
                                    "(a)",
                                    "Chamado #48219, fechado por você",
                                    "GLPI",
                                    {
                                        "texto": "Sim (#48219)",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "(b)",
                                    "Diretor ligou; você explicou como ver uma impressora na rede",
                                    "Telefone",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(c)",
                                    "Servidor de outro setor da SEDU pediu que você trocasse um PC de lugar",
                                    "Presencial (corredor)",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(d)",
                                    "Escola mandou mensagem sobre um Chromebook; você respondeu com o GTE Bot",
                                    "WhatsApp",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "No fim do dia você revisa os quatro atendimentos do quadro abaixo. Quais vão para o Formulário de Assessoramento?",
                    "opcoes": [
                        {
                            "texto": "Somente os que demoraram mais de 10 minutos, para não inflar o formulário com atendimentos rápidos, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Não existe tempo mínimo. Todo atendimento sem chamado deve ser lançado, inclusive os rápidos."
                        },
                        {
                            "texto": "Somente (b), (c) e (d): são atendimentos por ligação, presencial e mensagem sem chamado. O (a) já está registrado no GLPI.",
                            "correta": True,
                            "feedback": "Exato! O formulário é para atendimento que não virou chamado, em qualquer canal: ligação, presencial ou mensagem. O chamado fechado já se registra sozinho."
                        },
                        {
                            "texto": "Os quatro, para que o formulário tenha tudo e a gente possa comparar com o GLPI depois, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Registrar o (a) duplicaria o atendimento nos números. O GLPI já conta o que tem chamado."
                        },
                        {
                            "texto": "Somente (b) e (c), porque telefone e presencial são “de verdade”; mensagem de WhatsApp o bot já contabiliza.",
                            "correta": False,
                            "feedback": "Incorreto. O guia cita presencial, ligação e mensagem. O bot ajuda quem escreve, mas não substitui o formulário."
                        }
                    ]
                },
                {
                    "id": 10,
                    "titulo": "Formulário ou Agenda do Setor? Os dois",
                    "cena": {
                        "interlocutor_nome": "Rafael",
                        "interlocutor_cargo": "Estagiário",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quinta-feira, 12/11 • 17:50",
                        "mensagem": "Se eu já lanço no Formulário de Assessoramento, para que preencher a Agenda do Setor? É a mesma coisa em lugares diferentes. Vou preencher só um dos dois.",
                    },
                    "situacao": "Como você explica a Rafael?",
                    "opcoes": [
                        {
                            "texto": "Que o ideal é preencher a Agenda toda sexta-feira, resumindo a semana inteira, e o formulário só no fim do mês, consolidando tudo de uma vez, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A Agenda é preenchida todos os dias, e o formulário deve ser lançado sem deixar acumular, para não esquecer atendimentos."
                        },
                        {
                            "texto": "Que ele tem razão: como os dois registram praticamente a mesma coisa, ele pode escolher o que acha mais fácil, desde que preencha pelo menos um dos dois todo dia, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Os registros são complementares e nenhum substitui o outro."
                        },
                        {
                            "texto": "São registros diferentes: o formulário conta atendimentos que não viraram chamado, e a Agenda do Setor registra tudo o que foi feito no dia, inclusive tarefas internas e as simples. Os dois são preenchidos diariamente.",
                            "correta": True,
                            "feedback": "Correto! Cada registro tem um propósito. A Agenda guarda o diário completo do dia e o formulário dá visibilidade aos atendimentos sem chamado."
                        },
                        {
                            "texto": "Que a Agenda do Setor só precisa receber as atividades grandes e importantes, porque as pequenas e rápidas já aparecem no Formulário de Assessoramento, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A Agenda registra todas as atividades do dia, mesmo as simples, e inclui tarefas internas que não aparecem em formulário nenhum."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "oficina-manutencao-planejamento-web",
        "numero": 2,
        "titulo": "Oficina de Manutenção & Planejamento Web",
        "subtitulo": "Da porta da oficina ao lançamento semanal: plaqueta, cartão de controle, fotos, assinatura, chamado de 9 campos e levantamento para o Planejamento Web.",
        "categoria": "Hardware & Oficina",
        "icone": "bi-tools",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "25 min",
        "resumo": "O ciclo completo de um equipamento na oficina, com as regras que não admitem exceção (plaqueta, cartão, assinatura) e a papelada que vem depois: chamado no GLPI e levantamento semanal para o Planejamento Web.",
        "tags": ["oficina", "plaqueta", "patrimônio", "cartão de controle", "planejamento web", "laiza", "chromebook", "glpi", "assessoramento"],
        "guia": {
            "objetivo": "Receber, controlar e devolver equipamentos na oficina sem quebrar a cadeia de custódia (plaqueta, cartão e assinatura) e transformar os cartões concluídos em registro: chamado no GLPI com os 9 campos e levantamento semanal por equipamento enviado pelo Formulário de Assessoramento.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "A regra absoluta da oficina",
                    "descricao": "Na oficina fazemos reparos e formatações em computadores, Chromebooks e notebooks. A regra não tem exceção: nenhum equipamento entra sem a etiqueta de patrimônio da Prefeitura e sem o cartão com os dados de quem trouxe. A plaqueta é o que liga o equipamento ao inventário; o cartão é o que liga o equipamento a uma pessoa responsável.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "“Eu sei o número de cabeça” não vale",
                        "texto": "Plaqueta solta ou ilegível significa equipamento sem identificação oficial. Quem recebe sem plaqueta assume um problema que não é seu e que ninguém conseguirá rastrear depois."
                    }
                },
                {
                    "numero": 2,
                    "titulo": "O cartão de controle",
                    "descricao": "Ao receber a máquina, preencha o cartão com: nome da pessoa que trouxe, escola, equipamento e o problema relatado. Escreva o que a pessoa relatou, e não o seu palpite de diagnóstico: o diagnóstico vem depois da bancada, e vai na coluna de solução.",
                    "itens": [
                        "Quem trouxe = a pessoa que está na sua frente, não o diretor que a mandou.",
                        "Problema relatado = com as palavras do usuário (“não liga”, “tela preta”, “muito lento”)."
                    ]
                },
                {
                    "numero": 3,
                    "titulo": "Aviso semanal e retirada assinada",
                    "descricao": "Quando o conserto termina, tire fotos dos equipamentos prontos e envie semanalmente aos diretores avisando que já podem buscar. Na retirada, exija a assinatura da pessoa no cartão de controle. A assinatura é a prova de que o equipamento voltou para quem de direito.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Sem assinatura, sem entrega",
                        "texto": "Ser “só o motorista” ou “mandado pela diretora” não dispensa a assinatura. Quem pega, assina."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Lançamento no GLPI da oficina (9 campos)",
                    "descricao": "Com o tempo, os cartões precisam ser lançados no Planejamento WEB e depois no GLPI, onde criamos um chamado em nome de quem trouxe o equipamento e atribuímos a quem resolveu. O chamado segue um modelo fixo de 9 campos.",
                    "snippet": {
                        "titulo": "Modelo de Chamado: Reparos e Manutenções da Oficina (GTE)",
                        "linguagem": "Texto Padrão",
                        "codigo": """Reparos e Manutenções da Oficina (GTE)
1) Setor: 
2) Servidor: 
3) Telefone: 
4) Equipamento: 
5) Patrimônio: 
6) Recebido por: 
7) Problema: 
8) Solução: 
9) Resolvido por: """
                    }
                },
                {
                    "numero": 5,
                    "titulo": "Planejamento Web: quem faz o quê",
                    "descricao": "Os cartões da oficina são lançados na Plataforma de Planejamento Web pela Laiza, semanalmente. Os estagiários fazem o levantamento dos dados por período, sem deixar acumular, divididos por equipamento (PC/Desktop, Notebook ou Chromebook), e enviam pelo Formulário de Assessoramento marcando “Plataforma de Planejamento WEB: lançamento de dados por período” e preenchendo a caixa “Outro” com o modelo abaixo.",
                    "snippet": {
                        "titulo": "Modelo do campo “Outro”: Planejamento Web",
                        "linguagem": "Texto Padrão",
                        "codigo": """Equipamento: 
Período de dd/mm à dd/mm
Setores/Unidades de Ensino atendidos: 
Quantidade de atendimentos: 

Procedimentos realizados: """
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Carlos Eduardo",
            "cliente_cargo": "Coordenador Administrativo",
            "cliente_unidade": "CMEI Pequeno Polegar",
            "cliente_avatar_iniciais": "CE",
            "canal": "Balcão da Oficina GTE",
            "canal_icone": "bi-tools",
            "tipo_interlocutor": "externo",
            "momento": "Segunda-feira, 02/11 • 08:30",
            "mensagem_inicial": "Bom dia! Vim deixar dois Chromebooks que não ligam e um gabinete da secretaria que está travando. Só um aviso: a plaqueta de patrimônio desse gabinete soltou na limpeza semana passada, mas eu sei o número de cabeça, se vocês quiserem anotar.",
            "contexto_extra": "Atendimento presencial na recepção da Oficina da GTE, segunda-feira de manhã. Os dois Chromebooks estão com plaqueta; o gabinete está sem.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Equipamento sem plaqueta",
                    "cena": {
                        "interlocutor_nome": "Carlos Eduardo",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "CMEI Pequeno Polegar",
                        "interlocutor_iniciais": "CE",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Segunda-feira, 02/11 • 08:30",
                        "mensagem": "Bom dia! Vim deixar dois Chromebooks que não ligam e um gabinete da secretaria que está travando. Só um aviso: a plaqueta de patrimônio desse gabinete soltou na limpeza semana passada, mas eu sei o número de cabeça, se vocês quiserem anotar. Pode anotar 211-034812, tenho certeza, está no inventário da escola.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Conferência no balcão",
                        "subtitulo": "Equipamentos trazidos por Carlos Eduardo",
                        "tabela": {
                            "colunas": ["Equipamento", "Plaqueta de patrimônio"],
                            "linhas": [
                                [
                                    "Chromebook 1",
                                    {
                                        "texto": "Visível",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "Chromebook 2",
                                    {
                                        "texto": "Visível",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "Gabinete da secretaria",
                                    {
                                        "texto": "Sem plaqueta (só um retângulo mais limpo onde a etiqueta estava)",
                                        "cor": "vermelho",
                                    },
                                ],
                            ],
                        },
                        "legenda": "Carlos informa de cabeça o número 211-034812 para o gabinete.",
                    },
                    "situacao": "Carlos já colocou os três equipamentos no balcão (quadro abaixo) e insiste que o número está no inventário da escola. Qual a conduta?",
                    "opcoes": [
                        {
                            "texto": "Receber os três, anotando no cartão o número informado pelo Carlos, já que ele é coordenador e conhece o inventário da escola.",
                            "correta": False,
                            "feedback": "Incorreto. Número dito de cabeça não é identificação oficial; a regra da oficina é nenhum equipamento sem a etiqueta de patrimônio, e a posição do solicitante não muda isso."
                        },
                        {
                            "texto": "Recusar os três equipamentos até o gabinete ter plaqueta, para tratar a situação de forma padronizada e evitar mal-entendido.",
                            "correta": False,
                            "feedback": "Incorreto. Os Chromebooks cumprem as duas exigências (plaqueta e cartão) e devem ser recebidos. Só o equipamento sem plaqueta fica de fora."
                        },
                        {
                            "texto": "Receber os três e colar uma etiqueta provisória feita à mão com o número que o Carlos informou, para regularizar depois.",
                            "correta": False,
                            "feedback": "Incorreto. Etiqueta improvisada é pior que nenhuma: cria uma identificação falsa de patrimônio. A plaqueta é da Prefeitura, e só ela vale."
                        },
                        {
                            "texto": "Receber e abrir cartão para os dois Chromebooks; o gabinete não entra sem plaqueta, e o Carlos deve voltar com ele regularizado.",
                            "correta": True,
                            "feedback": "Correto! A regra da oficina é absoluta: nada entra sem plaqueta. A informação verbal do usuário não substitui a etiqueta oficial.",
                            "reacao_cliente": "Entendi. Vou ver com a escola como regularizar a plaqueta e trago o gabinete depois."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Preenchendo o cartão de controle",
                    "cena": {
                        "interlocutor_nome": "Carlos Eduardo",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "CMEI Pequeno Polegar",
                        "interlocutor_iniciais": "CE",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Segunda-feira, 02/11 • 08:45",
                        "mensagem": "Não liga de jeito nenhum. Acho que a placa queimou, o último técnico que olhou falou isso.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Cartão de controle da oficina",
                        "subtitulo": "Modelo em branco para o primeiro Chromebook",
                        "campos": [
                            {
                                "rotulo": "Quem trouxe",
                                "valor": "—",
                            },
                            {
                                "rotulo": "Escola",
                                "valor": "—",
                            },
                            {
                                "rotulo": "Equipamento",
                                "valor": "—",
                            },
                            {
                                "rotulo": "Problema relatado",
                                "valor": "—",
                                "largo": True,
                            },
                        ],
                    },
                    "situacao": "Você vai preencher o cartão do primeiro Chromebook. O que escrever no campo do problema e quais dados completam o cartão?",
                    "opcoes": [
                        {
                            "texto": "Problema relatado: “não liga”. Cartão com o nome do Carlos, a escola (CMEI Pequeno Polegar), o equipamento (Chromebook) e o problema relatado.",
                            "correta": True,
                            "feedback": "Certo! O cartão registra o que o usuário relatou. “Placa queimada” é um palpite, e o diagnóstico real é feito na bancada."
                        },
                        {
                            "texto": "Nome da diretora da escola como responsável, porque é ela quem vai ser avisada quando o equipamento estiver pronto, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O cartão leva o nome de quem trouxe o equipamento, no caso o Carlos. A diretora é avisada pelo aviso semanal, mas a pessoa do cartão é a que entregou."
                        },
                        {
                            "texto": "Só o número da plaqueta e o nome da escola, porque o problema o técnico descobre ao testar a máquina de qualquer forma, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O cartão leva nome de quem trouxe, escola, equipamento e problema relatado. Sem o problema, o histórico do atendimento fica incompleto."
                        },
                        {
                            "texto": "Problema: “placa queimada”, porque é uma informação técnica mais útil para o técnico que for pegar o equipamento depois, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O cartão guarda o problema relatado. Escrever um diagnóstico não confirmado pode enviesar quem for consertar e gerar registro errado no chamado."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "O aviso semanal com fotos",
                    "cena": {
                        "interlocutor_nome": "Rotina da oficina",
                        "interlocutor_cargo": "Controle de cartões e chamados",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "OF",
                        "tipo_interlocutor": "interno",
                        "canal": "Aviso semanal da oficina",
                        "canal_icone": "bi-camera",
                        "momento": "Sexta-feira, 06/11 • 14:00",
                        "mensagem": "Cinco equipamentos ficaram prontos e você tem as fotos de todos.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Equipamentos prontos na semana",
                        "subtitulo": "Fotos já tiradas",
                        "tabela": {
                            "colunas": ["Escola", "Equipamentos prontos", "Fotos"],
                            "linhas": [
                                [
                                    "EMEF Feu Rosa",
                                    "2",
                                    {
                                        "texto": "Sim",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "CMEI Pequeno Polegar",
                                    "1",
                                    {
                                        "texto": "Sim",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "Terceira escola",
                                    "2",
                                    {
                                        "texto": "Sim",
                                        "cor": "verde",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Sexta-feira. Cinco equipamentos ficaram prontos (quadro abaixo) e você tem as fotos de todos. Qual é a forma correta de avisar?",
                    "opcoes": [
                        {
                            "texto": "Mandar todas as fotos em um único grupo com os diretores, para ganhar tempo, deixando cada um identificar os seus.",
                            "correta": False,
                            "feedback": "Incorreto. Misturar escolas expõe equipamentos que não são do destinatário e confunde a retirada. O aviso é direcionado ao diretor da escola dona do equipamento."
                        },
                        {
                            "texto": "Enviar a cada diretor as fotos dos equipamentos da própria escola, avisando que já podem ser retirados, dentro da rotina semanal.",
                            "correta": True,
                            "feedback": "Exato! A rotina é semanal, com fotos dos equipamentos prontos e aviso a cada diretor de que pode buscar."
                        },
                        {
                            "texto": "Acumular as fotos até completar um mês de equipamentos prontos, para enviar um único aviso consolidado a cada escola.",
                            "correta": False,
                            "feedback": "Incorreto. A rotina é semanal. Equipamento pronto parado na oficina ocupa espaço e deixa a escola sem equipamento."
                        },
                        {
                            "texto": "Esperar o diretor perguntar pelo equipamento, e só então enviar a foto, para não lotar a conversa do WhatsApp deles.",
                            "correta": False,
                            "feedback": "Incorreto. O aviso é ativo e semanal: o setor comunica que o equipamento está pronto, e não espera a escola cobrar."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Retirada: quem pega, assina",
                    "cena": {
                        "interlocutor_nome": "Motorista da Prefeitura",
                        "interlocutor_cargo": "Retirada de equipamentos",
                        "interlocutor_unidade": "Para a EMEF Feu Rosa",
                        "interlocutor_iniciais": "MP",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Sexta-feira • Retirada na oficina",
                        "mensagem": "Só estou levando, quem assina é a diretora quando chegar.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Cartão de controle · retirada",
                        "subtitulo": "Dois Chromebooks da EMEF Feu Rosa",
                        "campos": [
                            {
                                "rotulo": "Equipamentos",
                                "valor": "2 Chromebooks (EMEF Feu Rosa)",
                            },
                            {
                                "rotulo": "Autorização",
                                "valor": "Mensagem da diretora, mostrada no celular",
                            },
                            {
                                "rotulo": "Retirado por (assinatura)",
                                "valor": "em branco",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Uma motorista da prefeitura chega para buscar os dois Chromebooks da EMEF Feu Rosa. Ela mostra no celular a mensagem da diretora autorizando e diz que não é da escola e que não assina nada. O que você faz?",
                    "opcoes": [
                        {
                            "texto": "Assinar você mesmo o cartão como responsável pela entrega, registrando o nome da motorista ao lado, para não atrasar o serviço.",
                            "correta": False,
                            "feedback": "Incorreto. Assinar no lugar de quem retirou apaga a prova de quem levou o equipamento. A assinatura é de quem pega."
                        },
                        {
                            "texto": "Entregar, anexando ao cartão um print da mensagem da diretora autorizando a retirada, para formalizar a entrega, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Um print de mensagem não substitui a assinatura no cartão. A assinatura da pessoa que retira é obrigatória."
                        },
                        {
                            "texto": "Manter a exigência: a pessoa que retira assina o cartão de controle. Se ela não assinar, os equipamentos permanecem na oficina até a assinatura.",
                            "correta": True,
                            "feedback": "Correto! Na retirada exige-se a assinatura da pessoa no cartão, sem exceção. A autorização da diretora é útil, mas não substitui a assinatura de quem recebe fisicamente o equipamento."
                        },
                        {
                            "texto": "Entregar e pedir que a diretora assine o cartão quando a motorista chegar na escola, já que é ela a responsável pelo patrimônio.",
                            "correta": False,
                            "feedback": "Incorreto. O cartão fica na oficina; a assinatura precisa ser feita na hora da retirada, por quem retira."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Montando o chamado de 9 campos",
                    "cena": {
                        "interlocutor_nome": "Rotina da oficina",
                        "interlocutor_cargo": "Controle de cartões e chamados",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "OF",
                        "tipo_interlocutor": "interno",
                        "canal": "Abertura do chamado no GLPI",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Cartão concluído",
                        "mensagem": "O cartão do Chromebook foi concluído e é hora de abrir o chamado no GLPI.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Cartão de controle · concluído",
                        "subtitulo": "Dados para o chamado",
                        "campos": [
                            {
                                "rotulo": "Equipamento",
                                "valor": "Chromebook",
                            },
                            {
                                "rotulo": "Plaqueta",
                                "valor": "211-017345",
                                "mono": True,
                            },
                            {
                                "rotulo": "Trazido por",
                                "valor": "Carlos Eduardo (CMEI Pequeno Polegar), telefone (27) 3000-1122",
                                "largo": True,
                            },
                            {
                                "rotulo": "Recebido na oficina por",
                                "valor": "Você",
                            },
                            {
                                "rotulo": "Problema relatado",
                                "valor": "“não liga”",
                            },
                            {
                                "rotulo": "Solução",
                                "valor": "Troca da fonte de alimentação",
                            },
                            {
                                "rotulo": "Consertado por",
                                "valor": "Técnico Marcos",
                            },
                        ],
                    },
                    "situacao": "O cartão foi concluído (dados abaixo). Qual abertura do chamado no GLPI está correta?",
                    "opcoes": [
                        {
                            "texto": "Chamado em nome do Carlos e atribuído ao Marcos, com 8 campos: o patrimônio fica de fora, porque já consta no cartão de controle arquivado, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O modelo tem 9 campos obrigatórios, e o patrimônio é o que liga o chamado ao equipamento. O cartão fica na pasta física, enquanto o GLPI é o registro consultável."
                        },
                        {
                            "texto": "Chamado em nome do Carlos e atribuído a você, com os 9 campos preenchidos, mas “Resolvido por” em branco, porque a execução ficou na equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O chamado deve ser atribuído a quem resolveu, e o campo “Resolvido por” precisa ser preenchido. Sem o nome do técnico, o atendimento perde autoria."
                        },
                        {
                            "texto": "Chamado aberto em seu nome, já que foi você quem recebeu e registrou o equipamento, atribuído a você para encerrar a ocorrência, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O chamado é aberto em nome de quem trouxe e atribuído a quem resolveu. Seu nome aparece apenas no campo “Recebido por”."
                        },
                        {
                            "texto": "Chamado aberto em nome do Carlos Eduardo e atribuído ao técnico Marcos, com os 9 campos: Setor CMEI Pequeno Polegar, Servidor Carlos, telefone, Chromebook, patrimônio 211-017345, Recebido por (você), Problema, Solução e Resolvido por Marcos.",
                            "correta": True,
                            "feedback": "Perfeito! O chamado nasce em nome de quem trouxe o equipamento e é atribuído a quem resolveu. Os 9 campos contam a história completa.",
                            "reacao_cliente": "Chamado conferido. Agradeço o retorno rápido da oficina!"
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Quem lança o quê no Planejamento Web",
                    "cena": {
                        "interlocutor_nome": "Rafael",
                        "interlocutor_cargo": "Estagiário",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "interno",
                        "canal": "Pasta de cartões concluídos",
                        "canal_icone": "bi-folder2-open",
                        "momento": "Quinta-feira • Pasta de cartões",
                        "mensagem": "A gente mesmo lança os cartões na plataforma de Planejamento Web?",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Oficina GTE",
                        "icone": "bi-folder2-open",
                        "titulo": "Pasta de cartões concluídos",
                        "indicadores": [
                            {
                                "rotulo": "Cartões concluídos na semana",
                                "valor": "14",
                                "cor": "azul",
                            },
                        ],
                    },
                    "situacao": "Na quinta, a pasta de cartões concluídos já tem 14 cartões da semana. Rafael, o outro estagiário, quer saber quem lança os cartões na plataforma de Planejamento Web. Qual é o papel dos estagiários nessa etapa?",
                    "opcoes": [
                        {
                            "texto": "Os cartões são lançados pela Laiza semanalmente; os estagiários fazem o levantamento dos dados por período e enviam pelo Formulário de Assessoramento, sem deixar acumular.",
                            "correta": True,
                            "feedback": "Exato! Laiza lança no Planejamento Web; estagiários levantam os dados e enviam pelo formulário, a cada período."
                        },
                        {
                            "texto": "Os estagiários lançam os cartões na plataforma direto, e a Laiza só revisa o que foi lançado no fim de cada mês, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O lançamento na plataforma é feito pela Laiza, semanalmente. O papel dos estagiários é o levantamento e o envio pelo formulário."
                        },
                        {
                            "texto": "Basta entregar a pasta de cartões para a Laiza, que ela faz o levantamento e o envio do formulário sozinha, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O levantamento dos dados e o envio no Formulário de Assessoramento são tarefas dos estagiários."
                        },
                        {
                            "texto": "Os estagiários esperam acumular pelo menos um mês de cartões para fazer um único levantamento mais completo e evitar retrabalho, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O levantamento não deve acumular: é feito conforme a demanda, sem deixar a pilha crescer."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Enviando o levantamento pelo formulário",
                    "cena": {
                        "interlocutor_nome": "Rotina da oficina",
                        "interlocutor_cargo": "Controle de cartões e chamados",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "OF",
                        "tipo_interlocutor": "interno",
                        "canal": "Formulário de Assessoramento",
                        "canal_icone": "bi-ui-checks",
                        "momento": "Período 02/11 a 06/11",
                        "mensagem": "Você fez o levantamento dos atendimentos de oficina da semana para enviar à Laiza.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Levantamento por período",
                        "subtitulo": "02/11 a 06/11",
                        "tabela": {
                            "colunas": ["Tipo", "Quantidade", "Origem", "Serviço"],
                            "linhas": [
                                [
                                    "Chromebooks",
                                    "6",
                                    "CMEI Pequeno Polegar, EMEF Feu Rosa e EMEF Maria Helena Baioco Vasconcelos",
                                    "Formatação e troca de fonte",
                                ],
                                ["Notebooks", "3", "Outros setores", "—"],
                            ],
                        },
                    },
                    "situacao": "Período 02/11 a 06/11. Você fez o levantamento do quadro abaixo. Como enviar?",
                    "opcoes": [
                        {
                            "texto": "Dois envios, mas escolhendo no formulário apenas a caixa “Outro” e escrevendo o texto, sem marcar a atividade de Planejamento Web, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. É preciso marcar a atividade “Plataforma de Planejamento WEB: lançamento de dados por período” e só então preencher o “Outro” com o modelo."
                        },
                        {
                            "texto": "Dois envios separados: marcar “Plataforma de Planejamento WEB: lançamento de dados por período” e, na caixa “Outro”, preencher o modelo para Chromebooks (6 atendimentos) e depois outro para Notebooks (3).",
                            "correta": True,
                            "feedback": "Correto! Os lançamentos são divididos por equipamento: PC, Notebook ou Chromebook. Cada um recebe seu modelo (equipamento, período, unidades atendidas, quantidade e procedimentos)."
                        },
                        {
                            "texto": "Um único envio, listando no “Outro” os 9 equipamentos juntos, para economizar tempo, com a quantidade total de atendimentos, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O lançamento é dividido por equipamento. Juntar Chromebooks e Notebooks impede a Laiza de lançar cada categoria no Planejamento Web."
                        },
                        {
                            "texto": "Um envio por escola, porque o Planejamento Web é organizado pelas unidades de ensino que foram atendidas na semana, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O critério de divisão é o tipo de equipamento, e as unidades atendidas entram dentro do texto, no campo “Setores/Unidades de Ensino atendidos”."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Cartão sem assinatura na pilha",
                    "cena": {
                        "interlocutor_nome": "Rotina da oficina",
                        "interlocutor_cargo": "Controle de cartões e chamados",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "OF",
                        "tipo_interlocutor": "interno",
                        "canal": "Levantamento semanal",
                        "canal_icone": "bi-clipboard-data",
                        "momento": "Levantamento do período",
                        "mensagem": "Um cartão de Chromebook está com o campo de retirada em branco, e o equipamento não está mais na oficina.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Cartão de controle · Chromebook",
                        "subtitulo": "Encontrado na pilha durante o levantamento",
                        "campos": [
                            {
                                "rotulo": "Retirado por (assinatura)",
                                "valor": "em branco",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Equipamento na oficina",
                                "valor": "Não",
                                "cor": "amarelo",
                            },
                            {
                                "rotulo": "Chamado no GLPI",
                                "valor": "Aberto, marcado como entregue",
                                "cor": "amarelo",
                                "largo": True,
                            },
                        ],
                    },
                    "situacao": "Ao fazer o levantamento você encontra um cartão de Chromebook com o campo de retirada em branco. O equipamento não está mais na oficina, e ninguém lembra quem levou. Já tem o chamado aberto no GLPI, marcado como entregue. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Rasgar o cartão e lançar o equipamento normalmente no levantamento, para a falha não aparecer em auditoria depois, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Destruir o cartão apaga a rastreabilidade do equipamento. A falha deve ser tratada, e não escondida."
                        },
                        {
                            "texto": "Lançar normalmente no levantamento e deixar uma observação na Agenda do Setor, mas sem avisar ninguém para não criar alarme, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Lançar como regular algo sem assinatura mantém a irregularidade. O ponto é comunicar a equipe e regularizar a retirada com a escola."
                        },
                        {
                            "texto": "Não tratar como regularizado: avisar a equipe (técnicos/assessores) e identificar com a escola quem retirou, para colher a assinatura. Só depois lançar o levantamento.",
                            "correta": True,
                            "feedback": "Correto! Entregar sem assinatura quebra a regra. Em vez de esconder a falha, avise a equipe e regularize com a escola, mantendo o registro fiel."
                        },
                        {
                            "texto": "Assinar o cartão em nome da escola, já que o equipamento foi entregue e o chamado está marcado como concluído, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Assinar por outra pessoa é falsificar o registro. A assinatura é de quem retirou, e ninguém mais pode fazê-la."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "transferencia-vs-emprestimo-grm",
        "numero": 3,
        "titulo": "Transferência Definitiva vs. Empréstimo (GRM)",
        "subtitulo": "SMAR, Termo de Transferência (motivos 1.1, 2.1 e 2.2), vias, assinaturas, Inventário e planilhas de empréstimo, onde um detalhe errado vira patrimônio perdido.",
        "categoria": "Gestão & Patrimônio",
        "icone": "bi-arrow-left-right",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "25 min",
        "resumo": "Classifique corretamente cada pedido, confira o bem no SMAR, preencha o termo, colha as assinaturas certas (e só elas) e registre em todos os lugares: inventário, planilhas de empréstimo, pasta da oficina e Assessoramento.",
        "tags": ["grm", "smar", "tombo", "termo de transferência", "empréstimo", "inventário", "notebooks", "chromebooks", "jaciara"],
        "guia": {
            "objetivo": "Distinguir transferência definitiva, empréstimo temporário e manutenção pelo motivo do termo, conferir o patrimônio no SMAR, preencher o Termo de Transferência GRM e fechar toda a cadeia de registros sem assinaturas faltando ou sobrando.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Antes de tudo: qual é o tipo de movimentação?",
                    "descricao": "O Termo de Transferência GRM tem três motivos. O 1.1 é “para utilização definitiva do recebedor” e vale para prazo superior a 30 dias. O 2.1 é “por empréstimo temporário”, para prazo inferior a 30 dias, com data prevista para retorno do bem. O 2.2 é “para manutenção”. O que decide é o prazo, e não o nome que o solicitante dá ao pedido: um “empréstimo” de 45 dias é tratado como transferência definitiva.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "O prazo manda",
                        "texto": "“É só emprestado” não basta. Se o bem vai ficar mais de 30 dias fora, o motivo correto é o 1.1, e o fluxo é o da transferência definitiva (com assinatura do GRM)."
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Conferência do patrimônio no SMAR",
                    "descricao": "Antes de preparar um bem para transferência, pesquise o número de patrimônio no SMAR e confirme que o bem pertence à GTE. Sem essa conferência, você pode transferir algo que não está no nosso inventário.",
                    "itens": [
                        "Abrir o SMAR (materiais.serra.es.gov.br/pms).",
                        "Menu: Patrimônio > Mobiliário > Móvel.",
                        "Digitar o número do patrimônio no campo “Tombo”.",
                        "Teclar Enter e clicar em Aplicar.",
                        "Dar duplo clique no equipamento e verificar se ele pertence à GTE."
                    ]
                },
                {
                    "numero": 3,
                    "titulo": "Transferência definitiva: termo, 3 vias e inventário",
                    "descricao": "Preencha o Termo de Transferência GRM com setor transferidor e recebedor, responsável, matrícula, ramal, data, motivo 1.1, descrição do bem, número da plaqueta e observações (por exemplo, “Funcionando”). A data prevista de retorno fica “Não definido”. Imprima 3 vias, uma para a GTE, uma para o GRM e uma para o recebedor, e colha as assinaturas nas 3 vias.",
                    "itens": [
                        "Entregar o equipamento ao recebedor.",
                        "Registrar na Planilha de Inventário GRM.",
                        "Lançar no Formulário de Assessoramento como “Transferência de equipamento”."
                    ]
                },
                {
                    "numero": 4,
                    "titulo": "Empréstimo temporário: termo, 3 vias e planilhas",
                    "descricao": "No empréstimo o termo leva o motivo 2.1 e a data prevista para retorno. Imprima 3 vias: uma para a GTE, uma para o recebedor e uma extra, para o caso de perda de uma das partes. A assinatura do GRM não é necessária. Depois registre na planilha de empréstimos do tipo de equipamento e arquive a via da GTE na pasta de empréstimos da oficina.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Diferença que derruba muita gente",
                        "texto": "Transferência definitiva: 3 vias e assinaturas na GTE, GRM e recebedor. Empréstimo: 3 vias (GTE, recebedor e extra), sem assinatura do GRM."
                    }
                },
                {
                    "numero": 5,
                    "titulo": "Planilhas de empréstimo: Notebooks e Chromebooks",
                    "descricao": "A planilha de Notebooks tem as abas Notebooks, Empréstimos e Legenda; todo registro vai na aba Empréstimos (patrimônio, data de início, data de retorno prevista, data de devolução, setor de destino, carregador, caixa, motivo). A de Chromebooks é semelhante, mas dividida em Chromebooks CMEI e Chromebooks EMEF; na devolução, localize o equipamento na aba correspondente, confira o patrimônio e registre a data efetiva.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Data prevista x data de devolução",
                        "texto": "A data de devolução só é preenchida quando o equipamento realmente volta. Preencher antes “para adiantar” falsifica o controle."
                    }
                },
                {
                    "numero": 6,
                    "titulo": "Planilha de Inventário GRM",
                    "descricao": "Reúne todos os bens patrimoniados da GTE. Cada movimentação registra data da transferência, para onde foi, de quem foi recebido, se o bem está localizado no setor ou em outro setor, situação de uso (em uso ou ocioso), estado de conservação (excelente, bom, regular, péssimo) e observações. É normalmente atualizada pela assessora Jaciara ou por alguém designado por ela; as colunas de observação dela não são suas.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Não mexa nas colunas da Jaciara",
                        "texto": "“Observação Jaciara” e “Observação Jaciara 2” (como “Não Verificado”) pertencem à conferência da assessora."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Patrícia Souza",
            "cliente_cargo": "Diretora",
            "cliente_unidade": "EMEF Maria Helena Baioco Vasconcelos",
            "cliente_avatar_iniciais": "PS",
            "canal": "Balcão GTE + WhatsApp",
            "canal_icone": "bi-arrow-left-right",
            "tipo_interlocutor": "externo",
            "momento": "Terça-feira, 27/10 • 09:00",
            "mensagem_inicial": "Bom dia! Preciso resolver três coisas com a GTE: um nobreak que vocês têm parado e que eu gostaria de ficar com ele na escola de vez; dois Chromebooks emprestados por uma semana para uma avaliação diagnóstica; e um notebook para o projeto de robótica, que deve durar uns 45 dias. A Jaciara disse que vocês cuidam disso.",
            "contexto_extra": "Terça-feira, 27/10/2026. A diretora está no balcão. Você tem o SMAR aberto, o Termo de Transferência GRM e as planilhas de Inventário e de Empréstimos.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Classificando os três pedidos",
                    "cena": {
                        "interlocutor_nome": "Patrícia Souza",
                        "interlocutor_cargo": "Diretora",
                        "interlocutor_unidade": "EMEF Maria Helena Baioco Vasconcelos",
                        "interlocutor_iniciais": "PS",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão GTE + WhatsApp",
                        "canal_icone": "bi-tools",
                        "momento": "Terça-feira, 27/10 • 09:00",
                        "mensagem": "Bom dia! Preciso resolver três coisas com a GTE: um nobreak que vocês têm parado e que eu gostaria de ficar com ele na escola de vez; dois Chromebooks emprestados por uma semana para uma avaliação diagnóstica; e um notebook para o projeto de robótica, que deve durar uns 45 dias. A Jaciara disse que vocês cuidam disso.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Pedidos da diretora",
                        "subtitulo": "EMEF Maria Helena Baioco Vasconcelos",
                        "tabela": {
                            "colunas": ["", "Pedido", "Prazo dito pela diretora"],
                            "linhas": [
                                ["(A)", "Nobreak parado na GTE", "Ficar na escola “de vez”"],
                                ["(B)", "Dois Chromebooks para avaliação diagnóstica", "7 dias"],
                                [
                                    "(C)",
                                    "Notebook para o projeto de robótica (chamado de “empréstimo”)",
                                    "Cerca de 45 dias",
                                ],
                            ],
                        },
                    },
                    "situacao": "Para cada pedido da diretora (A, B e C, no quadro abaixo), qual é o motivo correto do termo?",
                    "opcoes": [
                        {
                            "texto": "(A) 1.1, transferência definitiva; (B) 2.1, empréstimo temporário; (C) 1.1, porque o prazo de 45 dias é superior a 30.",
                            "correta": True,
                            "feedback": "Exato! O que decide o motivo é o prazo: acima de 30 dias é 1.1, mesmo que a escola chame de “empréstimo”. Abaixo de 30 dias, 2.1.",
                            "reacao_cliente": "Ah, não sabia que passar de 30 dias muda o tratamento. Tudo bem, vou me organizar para assinar o termo definitivo."
                        },
                        {
                            "texto": "(A) 1.1; (B) 1.1, para os Chromebooks não terem risco de sumir; (C) 2.1.",
                            "correta": False,
                            "feedback": "Incorreto. Sete dias é prazo inferior a 30, ou seja, motivo 2.1. Usar 1.1 sem necessidade transfere o bem em definitivo."
                        },
                        {
                            "texto": "(A) 1.1; (B) 2.1; (C) 2.1, porque ela mesma pediu como empréstimo e o projeto tem data para terminar.",
                            "correta": False,
                            "feedback": "Incorreto. O critério é o prazo, não o nome. Um empréstimo de 45 dias ultrapassa 30 dias e entra como transferência definitiva (1.1)."
                        },
                        {
                            "texto": "(A) 2.2, porque o nobreak está parado; (B) 2.1; (C) 2.1, já que notebook costuma ser emprestado.",
                            "correta": False,
                            "feedback": "Incorreto. O 2.2 é para manutenção. O nobreak está parado, mas o pedido é para uso definitivo, o que corresponde ao motivo 1.1."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "A ordem no SMAR",
                    "cena": {
                        "interlocutor_nome": "Conferência no SMAR",
                        "interlocutor_cargo": "Patrimônio da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "SM",
                        "tipo_interlocutor": "interno",
                        "canal": "SMAR",
                        "canal_icone": "bi-pc-display",
                        "momento": "Terça-feira, 27/10 • 09:20",
                        "mensagem": "Antes de preparar o termo do nobreak, você vai conferir o patrimônio 211-035954 no SMAR.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para conferir o patrimônio 211-035954 do nobreak antes de preparar o termo, qual a sequência correta no SMAR?",
                    "opcoes": [
                        {
                            "texto": "Patrimônio > Móvel > Mobiliário → digitar o número em “Tombo” → Aplicar → duplo clique no equipamento → verificar se pertence à GTE.",
                            "correta": False,
                            "feedback": "Incorreto. O caminho é Patrimônio > Mobiliário > Móvel, na ordem exata. Além disso, Enter e Aplicar são passos distintos."
                        },
                        {
                            "texto": "Patrimônio > Mobiliário > Móvel → digitar o número em “Tombo” → Enter → Aplicar → duplo clique no equipamento → verificar se pertence à GTE.",
                            "correta": True,
                            "feedback": "Correto! É a sequência do guia, e a verificação final é a que protege a transferência."
                        },
                        {
                            "texto": "Patrimônio > Mobiliário > Móvel → Aplicar → digitar o número em “Tombo” → Enter → duplo clique no equipamento → verificar se pertence à GTE.",
                            "correta": False,
                            "feedback": "Incorreto. O número precisa ser digitado no campo “Tombo” antes de Aplicar; do contrário, o filtro roda sem o patrimônio."
                        },
                        {
                            "texto": "Patrimônio > Mobiliário > Móvel → digitar o número em “Tombo” → Enter → Aplicar → duplo clique no equipamento → confirmar que está na escola.",
                            "correta": False,
                            "feedback": "Incorreto. O que se verifica é se o bem pertence à GTE, que é a atual detentora. Estar fisicamente na escola não responde à pergunta de quem é o patrimônio."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "O bem não é da GTE",
                    "cena": {
                        "interlocutor_nome": "Patrícia Souza",
                        "interlocutor_cargo": "Diretora",
                        "interlocutor_unidade": "EMEF Maria Helena Baioco Vasconcelos",
                        "interlocutor_iniciais": "PS",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Terça-feira, 27/10 • 09:30",
                        "mensagem": "Está parado aí na oficina, ninguém usa, é só passar para cá.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "SMAR",
                        "icone": "bi-pc-display",
                        "titulo": "Patrimônio · Mobiliário · Móvel",
                        "campos": [
                            {
                                "rotulo": "Tombo",
                                "valor": "211-035954",
                                "mono": True,
                            },
                            {
                                "rotulo": "Descrição",
                                "valor": "Nobreak",
                            },
                            {
                                "rotulo": "Lotação",
                                "valor": "Outro setor da SEDU",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Pertence à GTE",
                                "valor": "Não",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "O SMAR mostra que o nobreak 211-035954 pertence a outro setor da SEDU, e não à GTE (tela abaixo). A diretora insiste que ele está parado na oficina e que é só passar para a escola. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Alterar a lotação direto no SMAR para a GTE e então preparar o termo normal, para regularizar o cadastro, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Você não altera o cadastro patrimonial para viabilizar uma transferência. Mudança de lotação é decisão do setor responsável."
                        },
                        {
                            "texto": "Preparar o termo no nome da GTE e deixar o campo de observação explicando que o bem é de outro setor, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Uma observação não corrige uma transferência indevida: o termo seria um documento assinado por quem não pode transferir o bem."
                        },
                        {
                            "texto": "Não preparar o termo: o bem não pertence à GTE e não cabe a ela transferi-lo. Explicar à diretora e levar a situação a um técnico ou assessora para direcionar ao setor correto.",
                            "correta": True,
                            "feedback": "Certo! A verificação existe justamente para isso. Transferir um bem de outro setor sem autorização é irregularidade patrimonial.",
                            "reacao_cliente": "Entendi, vou procurar o setor responsável então."
                        },
                        {
                            "texto": "Preparar o termo mesmo assim, porque o bem está fisicamente na oficina da GTE e a escola precisa do equipamento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Estar na oficina não torna o bem da GTE. A transferência só vale para bens que pertencem ao setor."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Preenchendo o termo do nobreak",
                    "cena": {
                        "interlocutor_nome": "Preparo do termo",
                        "interlocutor_cargo": "Termo de Transferência GRM",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "TT",
                        "tipo_interlocutor": "interno",
                        "canal": "Termo de Transferência GRM",
                        "canal_icone": "bi-file-earmark-ruled",
                        "momento": "Terça-feira, 27/10 • 10:00",
                        "mensagem": "Outro nobreak (patrimônio 211-035954, funcionando) foi confirmado como da GTE e será transferido definitivamente à EMEF Maria Helena Baioco Vasconcelos.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "template",
                        "titulo": "Termo de Transferência GRM",
                        "subtitulo": "Modelo com os motivos da movimentação",
                        "itens": [
                            {
                                "codigo": "1.1",
                                "texto": "Para utilização definitiva do recebedor (prazo superior a 30 dias)",
                            },
                            {
                                "codigo": "2.1",
                                "texto": "Por empréstimo temporário (prazo inferior a 30 dias, com data prevista de retorno)",
                            },
                            {
                                "codigo": "2.2",
                                "texto": "Para manutenção",
                            },
                        ],
                        "campos": [
                            {
                                "rotulo": "Item",
                                "valor": "Nobreak · plaqueta 211-035954 · funcionando",
                            },
                            {
                                "rotulo": "Recebedor",
                                "valor": "EMEF Maria Helena Baioco Vasconcelos",
                            },
                        ],
                    },
                    "situacao": "Outro nobreak (patrimônio 211-035954, funcionando) foi confirmado como da GTE e será transferido definitivamente à EMEF Maria Helena Baioco Vasconcelos. Qual preenchimento do termo está correto?",
                    "opcoes": [
                        {
                            "texto": "Motivo 1.1 marcado; sem número de plaqueta no item, porque o setor recebedor ainda vai conferir o bem na escola, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O número da plaqueta identifica o bem no termo e é obrigatório."
                        },
                        {
                            "texto": "Motivo 2.1 marcado, com “5 dias”; data prevista de retorno “Não definido”, porque a escola ainda não decidiu quando devolve.",
                            "correta": False,
                            "feedback": "Incorreto. O 2.1 é o empréstimo temporário. Para uso definitivo, o motivo correto é o 1.1."
                        },
                        {
                            "texto": "Motivo 1.1 marcado; data prevista de retorno com 30 dias a partir de hoje, para ter um marco de revisão da transferência.",
                            "correta": False,
                            "feedback": "Incorreto. Na transferência definitiva não existe retorno previsto: o campo fica “Não definido”."
                        },
                        {
                            "texto": "Motivo 1.1 marcado; data prevista de retorno “Não definido”; item com descrição, plaqueta 211-035954, motivo 1.1 e observação “Funcionando”.",
                            "correta": True,
                            "feedback": "Perfeito! Transferência definitiva não tem retorno previsto, e a observação registra o estado do bem na entrega."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Vias e assinaturas da transferência definitiva",
                    "cena": {
                        "interlocutor_nome": "Preparo do termo",
                        "interlocutor_cargo": "Termo de Transferência GRM",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "TT",
                        "tipo_interlocutor": "interno",
                        "canal": "Termo de Transferência GRM",
                        "canal_icone": "bi-file-earmark-ruled",
                        "momento": "Terça-feira, 27/10 • 10:15",
                        "mensagem": "O termo do nobreak está pronto e falta imprimir e colher as assinaturas.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "O termo do nobreak está pronto. Como proceder com impressão e assinaturas?",
                    "opcoes": [
                        {
                            "texto": "Imprimir 3 vias (GTE, GRM e recebedor) e colher as assinaturas nas 3 vias antes de entregar o nobreak.",
                            "correta": True,
                            "feedback": "Correto! Na transferência definitiva o GRM também assina, e cada parte fica com a sua via."
                        },
                        {
                            "texto": "Imprimir 3 vias (GTE, recebedor e uma extra) e colher só as assinaturas da GTE e do recebedor, como no empréstimo.",
                            "correta": False,
                            "feedback": "Incorreto. Esse é o fluxo do empréstimo. Na transferência definitiva, uma das vias é do GRM, e a assinatura do GRM é necessária."
                        },
                        {
                            "texto": "Imprimir 3 vias, entregar o nobreak e colher as assinaturas depois, no mesmo dia, para a diretora não esperar.",
                            "correta": False,
                            "feedback": "Incorreto. As assinaturas fazem parte do procedimento antes da entrega. Entregar sem assinatura deixa o bem em trânsito sem responsável."
                        },
                        {
                            "texto": "Imprimir 2 vias (GTE e recebedor), já que o GRM só toma conhecimento depois pela planilha de inventário.",
                            "correta": False,
                            "feedback": "Incorreto. São 3 vias: GTE, GRM e recebedor, todas assinadas."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "O empréstimo dos dois Chromebooks",
                    "cena": {
                        "interlocutor_nome": "Patrícia Souza",
                        "interlocutor_cargo": "Diretora",
                        "interlocutor_unidade": "EMEF Maria Helena Baioco Vasconcelos",
                        "interlocutor_iniciais": "PS",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Terça-feira, 27/10 • 10:40",
                        "mensagem": "Os dois Chromebooks são para uma semana, e levamos o carregador e a caixa.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Empréstimo temporário",
                        "subtitulo": "Dois Chromebooks · 7 dias",
                        "campos": [
                            {
                                "rotulo": "Itens",
                                "valor": "2 Chromebooks, com carregador e caixa",
                            },
                            {
                                "rotulo": "Prazo",
                                "valor": "7 dias",
                            },
                            {
                                "rotulo": "Recebedor",
                                "valor": "EMEF Maria Helena Baioco Vasconcelos",
                            },
                        ],
                    },
                    "situacao": "Os dois Chromebooks da EMEF ficarão por 7 dias, com carregador e caixa. Como proceder com termo, vias, assinatura do GRM e planilha?",
                    "opcoes": [
                        {
                            "texto": "Termo com motivo 2.1 e data prevista de retorno; 3 vias; registro na planilha de Notebooks, na aba Empréstimos, por serem equipamentos portáteis, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Chromebooks têm planilha própria, dividida em CMEI e EMEF. A planilha de Notebooks é só para notebooks."
                        },
                        {
                            "texto": "Termo com motivo 2.1 e data prevista de retorno; 3 vias (GTE, recebedor e uma extra); sem assinatura do GRM; registro na planilha de Chromebooks, aba EMEF; via da GTE arquivada na pasta de empréstimos da oficina.",
                            "correta": True,
                            "feedback": "Exato! É o fluxo do empréstimo, e o registro vai na aba que corresponde ao tipo de unidade, no caso EMEF.",
                            "reacao_cliente": "Perfeito, devolvemos na data combinada."
                        },
                        {
                            "texto": "Termo com motivo 2.2, por tratar-se de equipamento da oficina; 3 vias; registro na aba CMEI, por serem equipamentos educacionais menores, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O 2.2 é para manutenção. O empréstimo é 2.1, e a aba deve corresponder ao tipo da unidade que recebe: EMEF, e não CMEI."
                        },
                        {
                            "texto": "Termo com motivo 2.1; 3 vias (GTE, GRM e recebedor), com assinatura do GRM; registro na aba EMEF da planilha de Chromebooks, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. No empréstimo não é necessária a assinatura do GRM, e a terceira via é uma via extra, não do GRM."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Registro da transferência no Inventário GRM",
                    "cena": {
                        "interlocutor_nome": "Jaciara",
                        "interlocutor_cargo": "Equipe GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "JA",
                        "tipo_interlocutor": "interno",
                        "canal": "Designação da Jaciara",
                        "canal_icone": "bi-person-check",
                        "momento": "Terça-feira, 27/10 • fim da manhã",
                        "mensagem": "Atualize o inventário do nobreak transferido hoje, 27/10/2026, para a EMEF Maria Helena Baioco Vasconcelos.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Planilha de Inventário GRM",
                        "subtitulo": "Linha do nobreak a atualizar",
                        "tabela": {
                            "colunas": [
                                "Patrimônio",
                                "Descrição",
                                "Data da transferência",
                                "Transferido para",
                                "Localizado em outro setor",
                                "Em uso",
                                "Estado de conservação",
                                "Observações",
                            ],
                            "linhas": [
                                {
                                    "celulas": ["211-035954", "Nobreak", "—", "—", "—", "—", "—", "—"],
                                    "destaque": True,
                                },
                            ],
                            "legenda": "Planilha de Inventário GRM",
                        },
                    },
                    "situacao": "Você foi designado pela Jaciara para atualizar o inventário do nobreak transferido em 27/10/2026 à EMEF Maria Helena Baioco Vasconcelos. Qual preenchimento está correto?",
                    "opcoes": [
                        {
                            "texto": "Data 27/10/2026; transferido para a EMEF; localizado no setor: SIM, porque o patrimônio continua cadastrado em nome da GTE, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O bem foi entregue à escola: está localizado em outro setor, e é isso que a planilha deve refletir."
                        },
                        {
                            "texto": "Data de hoje; transferido para a EMEF; localizado em outro setor: SIM; sem estado de conservação, porque a escola vai avaliar na chegada, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O estado de conservação (excelente, bom, regular ou péssimo) é registrado pela GTE na saída. Além disso, a coluna pede a data da transferência, e não um valor genérico."
                        },
                        {
                            "texto": "Data da transferência 27/10/2026; transferido para a EMEF; localizado em outro setor: SIM; em uso; estado de conservação conforme o bem (por exemplo, Bom); observação como “Oficina - Transf”. Colunas “Observação Jaciara” não são tocadas.",
                            "correta": True,
                            "feedback": "Certo! O bem passa a estar localizado em outro setor, e as colunas da Jaciara pertencem à conferência dela."
                        },
                        {
                            "texto": "Data 27/10/2026; transferido para a EMEF; localizado em outro setor: SIM; e “Observação Jaciara 2” alterada para “Verificado”, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. As colunas “Observação Jaciara” são da assessora e refletem a conferência dela. Alterar o status sem a conferência compromete o inventário."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Devolução de Chromebook na planilha",
                    "cena": {
                        "interlocutor_nome": "Rotina da oficina",
                        "interlocutor_cargo": "Controle de cartões e chamados",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "OF",
                        "tipo_interlocutor": "interno",
                        "canal": "Devolução de Chromebook",
                        "canal_icone": "bi-arrow-return-left",
                        "momento": "Terça-feira, 03/11 • uma semana depois",
                        "mensagem": "Um Chromebook volta ao balcão. Ao ler a plaqueta, a ficha mostra que ele saiu para um CMEI, e não para uma EMEF.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Ficha do empréstimo",
                        "subtitulo": "Conferida pela plaqueta",
                        "campos": [
                            {
                                "rotulo": "Plaqueta",
                                "valor": "lida na etiqueta do equipamento",
                            },
                            {
                                "rotulo": "Destino registrado",
                                "valor": "CMEI (não EMEF)",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Uma semana depois, um Chromebook volta. Você lê a plaqueta e a ficha diz que ele saiu para um CMEI, e não para uma EMEF. Qual é o procedimento de registro da devolução?",
                    "opcoes": [
                        {
                            "texto": "Registrar a devolução na aba CMEI com a data prevista de retorno, já que a data real não faz diferença para o controle.",
                            "correta": False,
                            "feedback": "Incorreto. A data de devolução deve ser a data real. A data prevista já está em outro campo, e a comparação entre as duas é o controle."
                        },
                        {
                            "texto": "Registrar apenas no termo de empréstimo arquivado e deixar a planilha para o fim do mês, quando houver mais devoluções.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha deve refletir a devolução quando ela acontece. Deixar para depois faz o equipamento constar como emprestado."
                        },
                        {
                            "texto": "Procurar na aba EMEF, que é a que está aberta, e, se não achar, criar uma linha nova para o equipamento com a data de devolução.",
                            "correta": False,
                            "feedback": "Incorreto. O equipamento saiu para um CMEI e está na aba Chromebooks CMEI. Criar uma linha nova duplica o registro e perde o histórico do empréstimo."
                        },
                        {
                            "texto": "Confirmar o patrimônio, procurar o equipamento na aba Chromebooks CMEI e registrar a data em que a devolução realmente ocorreu.",
                            "correta": True,
                            "feedback": "Correto! A devolução se registra no equipamento já cadastrado, na aba correspondente, com a data efetiva, depois de conferir o patrimônio."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "Fechando a papelada do dia",
                    "cena": {
                        "interlocutor_nome": "Fechamento do turno",
                        "interlocutor_cargo": "Conferência dos registros do dia",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FT",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Terça-feira, 27/10 • fim do expediente",
                        "mensagem": "Você revisa o que foi feito no dia para fechar a documentação.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Movimentações do dia",
                        "subtitulo": "EMEF Maria Helena Baioco Vasconcelos",
                        "tabela": {
                            "colunas": ["Item", "O que foi feito"],
                            "linhas": [
                                ["Nobreak", "Entregue definitivamente à escola"],
                                ["Dois Chromebooks", "Emprestados"],
                                ["Notebook do projeto de robótica", "Deixado na escola"],
                            ],
                        },
                    },
                    "situacao": "Fim do dia. Você entregou o nobreak (definitivo), emprestou dois Chromebooks e ainda deixou um notebook para o projeto de robótica. Qual conjunto de ações fecha a documentação corretamente?",
                    "opcoes": [
                        {
                            "texto": "Nobreak: inventário e Assessoramento como “Transferência de equipamento”. Chromebooks: planilha de empréstimo e via da GTE arquivada na pasta de empréstimos da oficina. Notebook por 45 dias: tratado como transferência definitiva (1.1) com inventário e Assessoramento.",
                            "correta": True,
                            "feedback": "Excelente! Você cruzou as regras: o 45 dias foi para o fluxo de transferência definitiva, e cada registro foi no lugar certo.",
                            "reacao_cliente": "Tudo certo, obrigada. A GTE é uma referência!"
                        },
                        {
                            "texto": "Tudo na Agenda do Setor, porque é o registro diário de todas as atividades, e o resto o GRM consolida depois, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A Agenda do Setor não substitui inventário, planilhas de empréstimo nem o Assessoramento. Cada registro tem sua finalidade."
                        },
                        {
                            "texto": "Nobreak: só o inventário. Chromebooks: planilha. Notebook: planilha de Notebooks, pois a escola chamou de empréstimo, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Faltou o Assessoramento da transferência, e o notebook por 45 dias não é empréstimo: o prazo superior a 30 dias o leva ao fluxo definitivo."
                        },
                        {
                            "texto": "Nobreak e notebook: inventário. Chromebooks: pasta de empréstimos, sem planilha, porque a via assinada já comprova o empréstimo, para a escola não precisar voltar a pedir a mesma coisa mais tarde, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O empréstimo de Chromebook exige o registro na planilha, e a via arquivada na pasta é o documento físico. As duas coisas são necessárias."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "active-directory-create-users",
        "numero": 4,
        "titulo": "Active Directory, Script Create Users & Permissões",
        "subtitulo": "Do ofício incompleto ao professor imprimindo: conferência dos dados, formatação da lista, script create users, aba “Membro de” e entrega segura dos acessos.",
        "categoria": "Contas & E-mail",
        "icone": "bi-person-badge",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "25 min",
        "resumo": "Criar acessos em lote com o script, tratar dados incompletos, liberar impressoras, scanners e pastas copiando permissões do colega certo e devolver o chamado sem expor senha.",
        "tags": ["active directory", "ad", "create users", "ofício", "membro de", "permissões", "impressora", "scanner", "senha"],
        "guia": {
            "objetivo": "Criar logins no Active Directory a partir de um ofício, tratando dados incompletos, usando corretamente o script create users, liberando impressoras, scanners e pastas pela aba “Membro de” e orientando a escola sobre a senha inicial.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Quem precisa de login e como o pedido chega",
                    "descricao": "Todo servidor da SEDU (professores, pedagogos, diretores) precisa de um login no Active Directory para acessar a rede da Prefeitura, e a criação é responsabilidade da GTE. A escola anexa um ofício ao chamado com os dados de quem vai receber o acesso: normalmente CPF, matrícula e e-mail. Nem sempre mandam tudo, e é por isso que o primeiro passo é conferir o ofício antes de qualquer script.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Ofício incompleto não é “problema a resolver sozinho”",
                        "texto": "Se faltar dado essencial, peça a complementação no próprio chamado. Criar conta com informação chutada gera usuário duplicado ou conta da pessoa errada."
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Preparando a lista",
                    "descricao": "O script lê a lista da área de transferência: uma pessoa por linha, com os valores na ordem Nome, CPF, Matrícula e E-mail, separados por espaço. Campos vazios ou com hífen são omitidos. Para ofícios em imagem ou tabelas grandes, o guia recomenda tirar um print e usar uma IA com o prompt abaixo para extrair o texto já formatado.",
                    "snippet": {
                        "titulo": "Prompt para listas de usuários",
                        "linguagem": "Prompt",
                        "codigo": """Extraia os dados da tabela na imagem em texto simples. Para cada linha, apresenta os valores na ordem: Nome, CPF, Matrícula e E-mail, separados por espaço.
Regras de formatação:
- Retorne apenas uma pessoa por linha;
- Exiba exclusivamente os valores (não inclua rótulos como 'Nome', 'CPF', etc.);
- Omita totalmente campos vazios ou preenchidos com hífens (-)."""
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Executando o create users",
                    "descricao": "O executável create users fica na pasta de utilidades, dentro da pasta da GTE, nos documentos da SEDU. Com a lista copiada, execute-o e informe apenas a escola. O programa verifica se o usuário já existe, habilita contas que estavam desativadas e define a senha padrão inicial. Sempre aconselhe o usuário a trocar essa senha depois do primeiro acesso.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Senha padrão",
                        "texto": "A senha padrão inicial é consultada com a equipe da GTE (não a escreva em material de estudo). Sempre oriente a troca no primeiro acesso e nunca peça ao usuário que envie a senha nova pelo chamado."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Permissões: a aba “Membro de”",
                    "descricao": "Depois da criação, configure as permissões, se necessário. No login da pessoa no Active Directory, abra a aba “Membro de”: é ali que você libera acesso às pastas compartilhadas do setor, aos scanners e às impressoras. Sem isso, a pessoa não consegue imprimir.",
                    "itens": [
                        "Técnica que agiliza: localize o login de outro funcionário da mesma escola ou setor e copie as permissões dele para o novo usuário.",
                        "Escolha como referência alguém com o mesmo tipo de função, para não dar mais acesso do que o necessário."
                    ]
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Sandra Oliveira",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Jardim Tropical",
            "cliente_avatar_iniciais": "SO",
            "canal": "GLPI + Ofício anexo",
            "canal_icone": "bi-person-badge",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira • 14:00",
            "mensagem_inicial": "Bom dia! Abrimos um chamado com o ofício em anexo: cinco professores novos da escola precisam de login na rede. Eles já começam amanhã e a professora Carla, que entrou semana passada, ainda não consegue imprimir nada. Mandei as informações que tinha aqui na secretaria.",
            "contexto_extra": "Quinta-feira, 14h. Você abriu o chamado e o ofício em PDF. Há uma tabela com cinco linhas. Nem todos os campos estão preenchidos.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Ofício incompleto",
                    "cena": {
                        "interlocutor_nome": "Sandra Oliveira",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Jardim Tropical",
                        "interlocutor_iniciais": "SO",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + Ofício anexo",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Quinta-feira • 14:00",
                        "mensagem": "Bom dia! Abrimos um chamado com o ofício em anexo: cinco professores novos da escola precisam de login na rede. Eles já começam amanhã e a professora Carla, que entrou semana passada, ainda não consegue imprimir nada. Mandei as informações que tinha aqui na secretaria.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Ofício anexo ao chamado",
                        "subtitulo": "EMEF Jardim Tropical · cinco professores",
                        "tabela": {
                            "colunas": ["Nome", "CPF", "Matrícula", "E-mail"],
                            "linhas": [
                                ["Ana Paula Ribeiro", "000.000.000-01", "100201", "ana.ribeiro@exemplo.edu.br"],
                                ["Marcos Vinícius Lima", "000.000.000-02", "100202", "marcos.lima@exemplo.edu.br"],
                                ["Fernanda Souza", "000.000.000-03", "100203", "fernanda.souza@exemplo.edu.br"],
                                [
                                    "Luciana Barros",
                                    "000.000.000-04",
                                    "100204",
                                    {
                                        "texto": "—",
                                        "cor": "amarelo",
                                    },
                                ],
                                {
                                    "celulas": [
                                        "Roberto Silva",
                                        {
                                            "texto": "—",
                                            "cor": "vermelho",
                                        },
                                        {
                                            "texto": "—",
                                            "cor": "vermelho",
                                        },
                                        {
                                            "texto": "—",
                                            "cor": "vermelho",
                                        },
                                    ],
                                    "destaque": True,
                                },
                            ],
                            "legenda": "Tabela do ofício",
                        },
                        "legenda": "Dados fictícios, apenas para o treinamento.",
                    },
                    "situacao": "O ofício traz cinco professores, como mostra a tabela abaixo. Uma linha sem e-mail é aceitável para o script. O que você faz?",
                    "opcoes": [
                        {
                            "texto": "Devolve o chamado para a escola inteiro, informando que o ofício está incompleto e que só será atendido quando todos os dados estiverem corretos, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Dados faltantes de um servidor não impedem os demais. Parar tudo prejudica quem está com a ficha completa, que começa amanhã."
                        },
                        {
                            "texto": "Cria o login do Roberto só com o nome, usando o padrão do e-mail institucional da escola, para a equipe não perder tempo com ida e volta, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Sem CPF ou matrícula, não há como garantir a identidade nem checar se o servidor já tem conta. O risco é criar duplicidade ou conta da pessoa errada."
                        },
                        {
                            "texto": "Registra no chamado quais cinco linhas estão completas e pede à secretaria os dados faltantes do Roberto; cria os acessos das demais e só depois trata o Roberto quando os dados chegarem.",
                            "correta": True,
                            "feedback": "Correto! Dados insuficientes são complementados com a escola, no próprio chamado. Os demais não precisam ficar parados.",
                            "reacao_cliente": "Desculpe, esqueci de pedir os dados do Roberto. Mando em seguida pelo chamado."
                        },
                        {
                            "texto": "Procura o Roberto Silva em outras listas do setor e preenche o CPF com o que encontrar, para completar a linha, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Usar dados de outras fontes sem confirmação pode misturar pessoas homônimas. A fonte válida é o ofício da escola."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Formato da lista para o script",
                    "cena": {
                        "interlocutor_nome": "Active Directory",
                        "interlocutor_cargo": "Rotina de criação de usuários",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AD",
                        "tipo_interlocutor": "interno",
                        "canal": "Script de criação de usuários",
                        "canal_icone": "bi-terminal",
                        "momento": "Quinta-feira • 14:15",
                        "mensagem": "Você vai copiar os dados das três linhas completas para a área de transferência.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Você vai copiar os dados das três linhas completas. Qual formato está correto para ir à área de transferência?",
                    "opcoes": [
                        {
                            "texto": "Uma pessoa por linha, com rótulos (“Nome: ... CPF: ...”), para que o script identifique cada campo pelo rótulo.",
                            "correta": False,
                            "feedback": "Incorreto. Rótulos atrapalham a leitura. O formato é de valores puros, na ordem Nome, CPF, Matrícula e E-mail."
                        },
                        {
                            "texto": "Todas as pessoas na mesma linha, separadas por ponto e vírgula, para o script percorrer a lista inteira de uma vez.",
                            "correta": False,
                            "feedback": "Incorreto. O formato exige uma pessoa por linha."
                        },
                        {
                            "texto": "Uma pessoa por linha, na ordem E-mail, Nome, Matrícula e CPF, porque é a ordem em que costumam aparecer nos ofícios.",
                            "correta": False,
                            "feedback": "Incorreto. A ordem esperada é Nome, CPF, Matrícula e E-mail. A ordem dos ofícios varia e não é referência para o script."
                        },
                        {
                            "texto": "Uma pessoa por linha, só os valores, na ordem Nome CPF Matrícula E-mail separados por espaço, sem rótulos e sem campos vazios.",
                            "correta": True,
                            "feedback": "Correto! É exatamente o formato que o script espera, sem rótulos e com campos vazios omitidos."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Lista grande em imagem",
                    "cena": {
                        "interlocutor_nome": "Novo chamado",
                        "interlocutor_cargo": "Ofício escaneado em imagem",
                        "interlocutor_unidade": "GLPI · escola solicitante",
                        "interlocutor_iniciais": "NC",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + Ofício em imagem",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Sexta-feira • 09:00",
                        "mensagem": "Chegou outro chamado com um ofício escaneado em imagem, com uma tabela de 60 linhas.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "chamado_glpi",
                        "titulo": "Chamado do dia seguinte",
                        "chamados": [
                            {
                                "titulo": "Criação de usuários — ofício escaneado",
                                "status": "Novo",
                                "campos": [
                                    {
                                        "rotulo": "Anexo",
                                        "valor": "Ofício escaneado em imagem",
                                    },
                                    {
                                        "rotulo": "Linhas na tabela",
                                        "valor": "60",
                                        "cor": "amarelo",
                                    },
                                ],
                                "destaque": True,
                            },
                        ],
                    },
                    "situacao": "No dia seguinte chega outro chamado, com um ofício escaneado em imagem e uma tabela de 60 linhas. Digitar tudo manualmente é inviável. Qual é a melhor estratégia?",
                    "opcoes": [
                        {
                            "texto": "Tirar um print da tabela e passar para uma IA com o prompt padrão: valores na ordem Nome, CPF, Matrícula e E-mail, uma pessoa por linha, sem rótulos e omitindo campos vazios ou com hífen. Depois conferir o resultado antes de usar.",
                            "correta": True,
                            "feedback": "Certo! É a técnica indicada no guia. A conferência final é importante porque a leitura de imagem pode errar números."
                        },
                        {
                            "texto": "Passar o print para a IA com um pedido livre, como “me dê os dados dessa tabela”, e colar o resultado no script direto, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Sem a padronização do prompt, a saída pode vir com rótulos, colunas fora de ordem ou campos vazios, e o script não leria corretamente."
                        },
                        {
                            "texto": "Pedir à IA os dados em formato de planilha (colunas), e colar a planilha inteira no script, já que o script lê tabelas, para a escola não precisar voltar a pedir a mesma coisa mais tarde, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O script lê texto em lista, com uma pessoa por linha. Um formato de colunas pode quebrar a leitura."
                        },
                        {
                            "texto": "Pedir para a escola redigitar o ofício em Word, e só então iniciar o trabalho, para evitar qualquer erro de leitura, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. É retrabalho desnecessário para a escola. O guia oferece o caminho do print com o prompt padronizado."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Executando o create users",
                    "cena": {
                        "interlocutor_nome": "Active Directory",
                        "interlocutor_cargo": "Rotina de criação de usuários",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AD",
                        "tipo_interlocutor": "interno",
                        "canal": "Script de criação de usuários",
                        "canal_icone": "bi-terminal",
                        "momento": "Sexta-feira • 09:30",
                        "mensagem": "Com a lista de três pessoas na área de transferência, você vai usar o script de criação de usuários.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Com a lista de três pessoas na área de transferência, como você usa o script?",
                    "opcoes": [
                        {
                            "texto": "Rodar o create users sem copiar a lista, porque ele busca os dados do ofício direto no GLPI, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O script lê a lista copiada pela área de transferência. Ele não acessa o GLPI."
                        },
                        {
                            "texto": "Abrir o executável create users na pasta de utilidades da GTE, nos documentos da SEDU, e informar apenas a escola; o programa trata o resto.",
                            "correta": True,
                            "feedback": "Exato! O script só pede a escola. A verificação de usuário existente e a senha padrão ficam por conta do programa."
                        },
                        {
                            "texto": "Abrir o create users, informar escola, CPF e matrícula de cada pessoa, um por vez, e depois conferir a senha padrão no AD.",
                            "correta": False,
                            "feedback": "Incorreto. Os dados já estão na área de transferência. O script só pergunta a escola."
                        },
                        {
                            "texto": "Rodar o create users e, depois de terminar, trocar a senha manualmente de cada usuário para uma senha única da escola, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A senha padrão é definida pelo programa, e a orientação é que o próprio usuário a troque após o primeiro acesso."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Conta já existente, mas desativada",
                    "cena": {
                        "interlocutor_nome": "Sandra Oliveira",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Jardim Tropical",
                        "interlocutor_iniciais": "SO",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + Ofício anexo",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Quinta-feira • 14:40",
                        "mensagem": "Ela vai ficar com duas contas?",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Active Directory",
                        "icone": "bi-diagram-3",
                        "titulo": "Resultado do script",
                        "campos": [
                            {
                                "rotulo": "Situação",
                                "valor": "Conta já existente no AD",
                                "cor": "amarelo",
                            },
                            {
                                "rotulo": "Estado da conta",
                                "valor": "Desativada desde 2023 (saiu da escola)",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Ao rodar o script, uma das professoras já tinha conta no AD, desativada desde que saiu da escola, em 2023. A escola pergunta o que aconteceu: “ela vai ficar com duas contas?”. Qual é a resposta?",
                    "opcoes": [
                        {
                            "texto": "Não, porque você precisa apagar a conta antiga no AD antes de rodar o script, para que o programa crie a nova, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Não é necessário apagar a conta antiga. O script reativa a conta desativada."
                        },
                        {
                            "texto": "Sim, o script cria uma conta nova e a antiga continua desativada, para manter o histórico, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O script não duplica: ele verifica se o usuário existe e reativa a conta."
                        },
                        {
                            "texto": "Não: o script verifica se o usuário já existe e habilita contas desativadas, então ela passa a ter uma única conta, reativada com a senha padrão inicial.",
                            "correta": True,
                            "feedback": "Correto! É exatamente para isso que a verificação serve: evita duplicidade e reaproveita a conta antiga.",
                            "reacao_cliente": "Ótimo, que bom que não criou duplicado."
                        },
                        {
                            "texto": "Ela ficará sem acesso até que a escola abra um novo chamado específico para reativação de conta antiga, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A reativação já faz parte do trabalho do script, na mesma execução."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "A professora Carla não imprime",
                    "cena": {
                        "interlocutor_nome": "Carla",
                        "interlocutor_cargo": "Professora (entrou na semana passada)",
                        "interlocutor_unidade": "EMEF Jardim Tropical",
                        "interlocutor_iniciais": "C",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + Ofício anexo",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Quinta-feira • 15:10",
                        "mensagem": "Eu entro no computador, mas não consigo imprimir e não acesso a pasta do setor.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Active Directory",
                        "icone": "bi-diagram-3",
                        "titulo": "Situação da conta da Carla",
                        "campos": [
                            {
                                "rotulo": "Entrar no computador",
                                "valor": "Funciona",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "Imprimir",
                                "valor": "Não consegue",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Pasta do setor",
                                "valor": "Sem acesso",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Carla, que entrou semana passada, tem login e consegue entrar no computador, mas não imprime e não acessa a pasta do setor. Qual é a causa mais provável e onde você resolve?",
                    "opcoes": [
                        {
                            "texto": "A senha padrão expirou e é preciso redefinir a senha, o que faria o acesso às impressoras voltar ao normal, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Se a senha tivesse expirado, ela nem entraria no computador. O acesso às impressoras e pastas é por permissão na aba “Membro de”."
                        },
                        {
                            "texto": "O script create users não foi executado para ela, e basta rodá-lo de novo com os dados dela, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Se ela consegue entrar, o login existe. O problema é de permissões, e não de criação."
                        },
                        {
                            "texto": "O driver da impressora não está instalado, e é preciso reinstalar o driver no computador dela por acesso remoto, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Se não imprime e também não acessa a pasta do setor, o ponto em comum é a falta de permissões. O driver não explicaria a pasta."
                        },
                        {
                            "texto": "Faltam permissões: no login dela no Active Directory, na aba “Membro de”, é onde se libera acesso a impressoras, scanners e pastas compartilhadas.",
                            "correta": True,
                            "feedback": "Exato! Sem os grupos corretos na aba “Membro de”, a pessoa entra na rede mas não imprime."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Copiando permissões: de quem?",
                    "cena": {
                        "interlocutor_nome": "Active Directory",
                        "interlocutor_cargo": "Rotina de criação de usuários",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AD",
                        "tipo_interlocutor": "interno",
                        "canal": "Active Directory",
                        "canal_icone": "bi-diagram-3",
                        "momento": "Quinta-feira • 15:25",
                        "mensagem": "Para liberar Carla mais rápido, você vai copiar as permissões de alguém da EMEF Jardim Tropical.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Active Directory",
                        "icone": "bi-diagram-3",
                        "titulo": "Candidatos para copiar as permissões",
                        "tabela": {
                            "colunas": ["Pessoa", "Acessos conhecidos"],
                            "linhas": [
                                ["Diretora", "Pastas administrativas e impressora da direção"],
                                ["Professor do mesmo turno da Carla", "—"],
                                ["Secretária", "—"],
                            ],
                        },
                    },
                    "situacao": "Para liberar Carla mais rápido, você vai copiar as permissões de alguém da escola. Na EMEF Jardim Tropical existem: a diretora (acesso a pastas administrativas e à impressora da direção), um professor do mesmo turno da Carla, e a secretária. Qual você usa?",
                    "opcoes": [
                        {
                            "texto": "O login de outro professor da mesma escola, porque tem a mesma função e o mesmo tipo de acesso a impressoras e pastas.",
                            "correta": True,
                            "feedback": "Certo! A técnica é copiar de alguém da mesma escola ou setor. O bom senso é escolher alguém de função equivalente, para não ampliar o acesso além do necessário."
                        },
                        {
                            "texto": "O login da diretora, porque ela tem todos os acessos da escola e assim nenhuma permissão fica faltando.",
                            "correta": False,
                            "feedback": "Incorreto. Copiar da diretora dá acesso a pastas administrativas que uma professora não precisa. O acesso deve ser equivalente à função."
                        },
                        {
                            "texto": "Nenhum: é melhor adicionar um grupo de cada vez, por tentativa, até a impressora funcionar, para garantir o acesso mínimo.",
                            "correta": False,
                            "feedback": "Incorreto. É lento e fácil de errar. A técnica indicada é copiar de um colega da mesma função, e depois ajustar o que for necessário."
                        },
                        {
                            "texto": "O login da secretária, porque é quem mais usa impressora e scanner, e assim Carla já fica com tudo liberado.",
                            "correta": False,
                            "feedback": "Incorreto. A secretária tem acesso a pastas e scanners da secretaria, e copiar isso para uma professora excede o necessário."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Devolvendo o chamado: senha e orientação",
                    "cena": {
                        "interlocutor_nome": "Sandra Oliveira",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Jardim Tropical",
                        "interlocutor_iniciais": "SO",
                        "tipo_interlocutor": "externo",
                        "canal": "GLPI + Ofício anexo",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Quinta-feira • fim da tarde",
                        "mensagem": "Conseguiram criar os acessos dos professores novos? Eles começam amanhã.",
                    },
                    "situacao": "Todos os acessos foram criados. Você vai responder o chamado. Qual resposta está correta?",
                    "opcoes": [
                        {
                            "texto": "Informar os logins e pedir que cada professor escreva no chamado a senha nova que escolheu, para a GTE guardar em caso de esquecimento, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Senhas pessoais são confidenciais e jamais devem ser registradas em chamado."
                        },
                        {
                            "texto": "Informar os logins criados e a senha inicial padrão, orientando que cada professor troque a senha logo no primeiro acesso e sem nunca pedir que a senha nova seja registrada no chamado.",
                            "correta": True,
                            "feedback": "Excelente! Você devolveu o chamado completo e orientou a troca imediata, sem registrar nenhuma senha pessoal.",
                            "reacao_cliente": "Testamos aqui: a professora Carla já imprimiu e os novos já trocaram a senha!"
                        },
                        {
                            "texto": "Informar os logins e orientar que mantenham a senha padrão durante o ano letivo, para que a GTE consiga ajudar se necessário, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A recomendação é a troca da senha padrão após o primeiro acesso. Manter a senha padrão enfraquece a segurança."
                        },
                        {
                            "texto": "Informar apenas que o chamado foi concluído, sem listar os logins, para que cada professor descubra o seu pelo padrão de nomes, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O retorno deve informar os logins criados. Deixar a escola descobrir sozinha gera novos chamados e erros."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "novo-diretor",
        "numero": 5,
        "titulo": "Checklist de Transição: Novo Diretor",
        "subtitulo": "Os 9 passos para trocar um diretor sem deixar rastro do antigo e sem deixar o novo sem acesso: contatos, WhatsApp, e-mail @prof, AD, Tecsystem, Frequência e GLPI.",
        "categoria": "Contas & E-mail",
        "icone": "bi-person-check",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "20 min",
        "resumo": "Um checklist de nove frentes, cada uma com sua armadilha: planilha de contatos, celular da GTE, grupo de diretores, e-mail @prof, pasta do AD e orientações sobre sistemas.",
        "tags": ["novo diretor", "lista de contatos", "edserraon", "grupo diretores", "@prof", "ad", "tecsystem", "frequência", "glpi"],
        "guia": {
            "objetivo": "Executar a troca de diretor de ponta a ponta sem esquecer nenhuma das nove frentes, com atenção ao que se altera (contato, grupo, e-mail, AD) e ao que se orienta (Tecsystem, Frequência e GLPI).",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Atualizar a Lista de Contatos (site EdSerraON)",
                    "descricao": "Acesse o site EdSerraON, abra a pasta GTE e o arquivo “Lista de Contatos SEDU e UE 2025”. Escolha a aba que corresponde ao tipo da unidade (CMEI MÃE, EMEF MÃE, ECBE MÃE ou SEDU MÃE) e altere três campos: Nome do Diretor, Celular Pessoal e E-mail Particular do Diretor.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Três campos, nada mais",
                        "texto": "A troca de diretor muda esses três dados. Nome da escola, telefone da unidade e demais campos continuam como estão."
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Celular da GTE: contatos e grupo “Diretores”",
                    "descricao": "Atualize o contato no celular da GTE. No contato do antigo diretor, tire o “dir” do nome, para que ele não continue sendo identificado como diretor. Depois coloque o novo diretor no grupo “Diretores” e remova o antigo.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Antigo no grupo = aviso oficial indo para a pessoa errada",
                        "texto": "Quem permanece no grupo continua recebendo comunicados internos que não lhe dizem mais respeito."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "E-mail institucional e pasta Diretores no AD",
                    "descricao": "Informe o e-mail institucional ao novo diretor. O e-mail precisa ter @prof. Depois, mova o usuário do AD para a pasta Diretores.",
                    "itens": [
                        "O e-mail institucional é o da conta de trabalho, e não o e-mail pessoal do diretor.",
                        "Mover para a pasta Diretores no AD é o que posiciona o usuário no grupo de acessos correto."
                    ]
                },
                {
                    "numero": 4,
                    "titulo": "Orientações obrigatórias (passos 7 a 9)",
                    "descricao": "Oriente o novo diretor sobre três sistemas. (7) TECSYSTEM: a GTE não presta suporte de software; usuários ligam para 2018-2258 ou usam o chat online do EdSerraON. (8) Sistema Frequência (GRH), onde se acompanha a frequência do servidor. (9) GLPI: ensine como abrir um chamado e explique os tipos de problema que se encaixam em cada tipo de chamado.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "O GLPI é a conversa mais importante",
                        "texto": "Um diretor que sabe abrir o chamado certo evita o problema que a GTE mais combate: chamados na categoria errada."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Ricardo Almeida",
            "cliente_cargo": "Diretor (recém-nomeado)",
            "cliente_unidade": "CMEI Sol Nascente",
            "cliente_avatar_iniciais": "RA",
            "canal": "WhatsApp GTE + Telefone",
            "canal_icone": "bi-person-check",
            "tipo_interlocutor": "externo",
            "momento": "Sexta-feira • 13:00",
            "mensagem_inicial": "Olá, equipe GTE! Fui nomeado diretor do CMEI Sol Nascente, a nomeação saiu hoje no Diário Oficial. A antiga diretora, a Marlene, se aposentou. Me disseram para falar com vocês para eu receber os acessos e não ficar sem informação. Meu e-mail pessoal é ricardo.almeida@gmail.com e meu celular é o mesmo número deste WhatsApp.",
            "contexto_extra": "Sexta-feira, 13h. Você tem o EdSerraON aberto, o celular da GTE ao lado e o AD no computador. A Marlene ainda aparece no grupo de diretores e como “Marlene Dir Sol Nascente” nos contatos.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Planilha de contatos: aba e campos",
                    "cena": {
                        "interlocutor_nome": "Ricardo Almeida",
                        "interlocutor_cargo": "Diretor (recém-nomeado)",
                        "interlocutor_unidade": "CMEI Sol Nascente",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Telefone",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Sexta-feira • 13:00",
                        "mensagem": "Olá, equipe GTE! Fui nomeado diretor do CMEI Sol Nascente, a nomeação saiu hoje no Diário Oficial. A antiga diretora, a Marlene, se aposentou. Me disseram para falar com vocês para eu receber os acessos e não ficar sem informação. Meu e-mail pessoal é ricardo.almeida@gmail.com e meu celular é o mesmo número deste WhatsApp.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Dados da troca de direção",
                        "subtitulo": "CMEI Sol Nascente",
                        "campos": [
                            {
                                "rotulo": "Novo diretor",
                                "valor": "Ricardo Almeida (nomeação no Diário Oficial de hoje)",
                            },
                            {
                                "rotulo": "Diretora anterior",
                                "valor": "Marlene (aposentada)",
                            },
                            {
                                "rotulo": "E-mail pessoal",
                                "valor": "ricardo.almeida@gmail.com",
                                "mono": True,
                            },
                            {
                                "rotulo": "Celular",
                                "valor": "Mesmo número do WhatsApp",
                            },
                        ],
                    },
                    "situacao": "No arquivo “Lista de Contatos SEDU e UE 2025”, em qual aba e quais campos você altera para o CMEI Sol Nascente?",
                    "opcoes": [
                        {
                            "texto": "Aba CMEI MÃE: Nome do Diretor (Ricardo Almeida), Celular Pessoal e E-mail Particular do Diretor (o pessoal informado por ele).",
                            "correta": True,
                            "feedback": "Correto! A aba depende do tipo da unidade (CMEI), e os três campos de diretor são os únicos que mudam."
                        },
                        {
                            "texto": "Aba CMEI MÃE: Nome da escola, Nome do Diretor e telefone da unidade, para refletir a mudança de gestão por completo.",
                            "correta": False,
                            "feedback": "Incorreto. Nome da escola e telefone da unidade não mudam com a troca de diretor. Os campos são Nome do Diretor, Celular Pessoal e E-mail Particular."
                        },
                        {
                            "texto": "Aba EMEF MÃE: Nome do Diretor, Celular Pessoal e E-mail Particular, porque é a aba com maior número de escolas e fica mais fácil de achar.",
                            "correta": False,
                            "feedback": "Incorreto. A escola é um CMEI, e portanto é a aba CMEI MÃE. A organização por tipo de unidade é o que mantém a lista consistente."
                        },
                        {
                            "texto": "Aba CMEI MÃE: apenas o Nome do Diretor, porque o celular e o e-mail pessoal são dados sigilosos que não devem constar na lista.",
                            "correta": False,
                            "feedback": "Incorreto. A lista é atualizada nos três campos. Celular e e-mail do diretor fazem parte dela, e servem para a GTE entrar em contato."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Contato do antigo diretor no celular da GTE",
                    "cena": {
                        "interlocutor_nome": "Checklist de troca de diretor",
                        "interlocutor_cargo": "Rotina da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "CK",
                        "tipo_interlocutor": "interno",
                        "canal": "Celular da GTE",
                        "canal_icone": "bi-phone",
                        "momento": "Sexta-feira • 13:20",
                        "mensagem": "No celular da GTE, o contato da diretora que saiu está como “Marlene Dir Sol Nascente”.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Contatos do celular da GTE",
                        "icone": "bi-person-lines-fill",
                        "campos": [
                            {
                                "rotulo": "Contato atual",
                                "valor": "Marlene Dir Sol Nascente",
                                "cor": "amarelo",
                            },
                            {
                                "rotulo": "Novo diretor",
                                "valor": "Ricardo Almeida (sem contato salvo)",
                            },
                        ],
                    },
                    "situacao": "No celular da GTE, o contato da diretora que saiu está como “Marlene Dir Sol Nascente”. O que fazer com ele e com o contato do Ricardo?",
                    "opcoes": [
                        {
                            "texto": "Excluir o contato da Marlene e criar o do Ricardo, para que a agenda reflita só quem está em exercício.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é retirar o “dir” do nome do antigo diretor, e não excluir o contato."
                        },
                        {
                            "texto": "Salvar o Ricardo como novo diretor e, no contato da Marlene, tirar o “dir” do nome, mantendo o contato salvo.",
                            "correta": True,
                            "feedback": "Certo! Tirar o “dir” desfaz a identificação como diretora. O contato pode continuar existindo, mas com identificação correta."
                        },
                        {
                            "texto": "Renomear o contato da Marlene para “Ricardo Dir Sol Nascente” e trocar só o número, para aproveitar o contato existente.",
                            "correta": False,
                            "feedback": "Incorreto. Reaproveitar o contato apaga o histórico de conversas e confunde. O novo diretor ganha um contato próprio."
                        },
                        {
                            "texto": "Manter o contato da Marlene como está até o fim do mês, para evitar perda de comunicação com a escola durante a transição.",
                            "correta": False,
                            "feedback": "Incorreto. Enquanto houver “dir” no nome, a GTE trata a pessoa como diretora. A atualização é no mesmo dia da troca."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Grupo “Diretores” no WhatsApp",
                    "cena": {
                        "interlocutor_nome": "Checklist de troca de diretor",
                        "interlocutor_cargo": "Rotina da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "CK",
                        "tipo_interlocutor": "interno",
                        "canal": "WhatsApp · grupo Diretores",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Sexta-feira • 13:30",
                        "mensagem": "A Marlene ainda aparece no grupo de diretores, e o Ricardo ainda não está nele.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Qual é a ação correta no grupo “Diretores”?",
                    "opcoes": [
                        {
                            "texto": "Remover a Marlene e esperar o Ricardo pedir para entrar no grupo, para garantir que ele sabe do canal.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE é quem adiciona o novo diretor ao grupo, dentro do checklist de transição."
                        },
                        {
                            "texto": "Adicionar o Ricardo e manter a Marlene, em respeito ao tempo de serviço dela, já que aposentados costumam querer acompanhar avisos.",
                            "correta": False,
                            "feedback": "Incorreto. O grupo recebe comunicados de gestão. Manter a antiga diretora nele expõe informação que não lhe diz mais respeito."
                        },
                        {
                            "texto": "Adicionar o Ricardo ao grupo e remover a Marlene.",
                            "correta": True,
                            "feedback": "Exato! O grupo é dos diretores em exercício. Quem sai é removido, e quem entra é adicionado."
                        },
                        {
                            "texto": "Trocar o nome do grupo para incluir o nome da escola e deixar o Ricardo como administrador, para ele repassar os avisos.",
                            "correta": False,
                            "feedback": "Incorreto. Alterar o grupo ou dar administração a ele não faz parte do procedimento. A ação é adicionar o Ricardo e remover a Marlene."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "E-mail institucional @prof",
                    "cena": {
                        "interlocutor_nome": "Ricardo Almeida",
                        "interlocutor_cargo": "Diretor (recém-nomeado)",
                        "interlocutor_unidade": "CMEI Sol Nascente",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Telefone",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Sexta-feira • 13:45",
                        "mensagem": "Posso usar meu gmail pessoal para receber tudo da SEDU?",
                    },
                    "situacao": "O Ricardo pergunta: “Posso usar meu gmail pessoal para receber tudo da SEDU?”. Que e-mail você informa a ele como institucional?",
                    "opcoes": [
                        {
                            "texto": "Informar o e-mail institucional da escola, com @serra.es.gov.br, que já é utilizado pela secretaria e passa a ser dele também.",
                            "correta": False,
                            "feedback": "Incorreto. O guia é explícito: o e-mail institucional do diretor precisa ter @prof."
                        },
                        {
                            "texto": "Confirmar o gmail pessoal como e-mail institucional, para evitar que o diretor tenha que lidar com mais um login.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail pessoal fica na lista como contato particular. O e-mail institucional é outro, com @prof."
                        },
                        {
                            "texto": "Pedir ao Ricardo que crie a conta @prof sozinho no Google, para ganhar tempo, e depois informe o endereço à GTE.",
                            "correta": False,
                            "feedback": "Incorreto. A criação e a identificação da conta institucional são feitas pela GTE, e não por cada usuário."
                        },
                        {
                            "texto": "Informar o e-mail institucional do diretor, que precisa ter @prof, e orientar que ele seja usado para as comunicações oficiais.",
                            "correta": True,
                            "feedback": "Correto! O e-mail institucional precisa ser @prof. O gmail pessoal fica apenas como contato particular na lista."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Pasta do Active Directory",
                    "cena": {
                        "interlocutor_nome": "Checklist de troca de diretor",
                        "interlocutor_cargo": "Rotina da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "CK",
                        "tipo_interlocutor": "interno",
                        "canal": "Active Directory",
                        "canal_icone": "bi-diagram-3",
                        "momento": "Sexta-feira • 14:10",
                        "mensagem": "O Ricardo já tem usuário no AD, porque era vice-diretor, e a conta está na pasta Professores.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Active Directory",
                        "icone": "bi-diagram-3",
                        "titulo": "Conta do Ricardo Almeida",
                        "campos": [
                            {
                                "rotulo": "Usuário",
                                "valor": "Ricardo Almeida",
                            },
                            {
                                "rotulo": "Cargo anterior",
                                "valor": "Vice-diretor",
                            },
                            {
                                "rotulo": "Pasta atual",
                                "valor": "Professores",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "O Ricardo já tem usuário no AD (era vice-diretor), e a conta está na pasta Professores. O que você faz?",
                    "opcoes": [
                        {
                            "texto": "Mover o usuário do AD para a pasta Diretores.",
                            "correta": True,
                            "feedback": "Certo! É o passo 6 do checklist. A pasta define o conjunto de acessos do perfil de diretor."
                        },
                        {
                            "texto": "Criar um novo usuário na pasta Diretores com o nome dele, e desativar o antigo para que não haja duplicidade.",
                            "correta": False,
                            "feedback": "Incorreto. Criar outra conta gera duplicidade. O usuário existente é apenas movido de pasta."
                        },
                        {
                            "texto": "Manter na pasta Professores e adicionar manualmente as permissões de diretor, uma por uma, para evitar mudar o cadastro.",
                            "correta": False,
                            "feedback": "Incorreto. A forma correta é mover o usuário para a pasta Diretores."
                        },
                        {
                            "texto": "Mover o usuário da Marlene para a pasta Diretores do Ricardo, para ele herdar o que ela tinha.",
                            "correta": False,
                            "feedback": "Incorreto. A conta da Marlene não é reaproveitada. Cada pessoa tem seu usuário, e o do Ricardo é movido."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Dúvida sobre o Tecsystem",
                    "cena": {
                        "interlocutor_nome": "Ricardo Almeida",
                        "interlocutor_cargo": "Diretor (recém-nomeado)",
                        "interlocutor_unidade": "CMEI Sol Nascente",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone",
                        "canal_icone": "bi-telephone",
                        "momento": "Sexta-feira • mais tarde",
                        "mensagem": "Estou tentando fazer uma matrícula no School+ e dá erro. Vocês resolvem?",
                    },
                    "situacao": "Já com tudo configurado, o Ricardo liga com o problema acima. Qual orientação o checklist prevê?",
                    "opcoes": [
                        {
                            "texto": "Pedir que aguarde: o Tecsystem costuma instabilizar nas primeiras semanas de mudança de diretor, e se resolve sozinho, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Não há essa regra, e a orientação é dar o canal de suporte. Esperar atrasa a matrícula."
                        },
                        {
                            "texto": "Explicar que a GTE não presta suporte de software do Tecsystem e orientar que ligue para 2018-2258 ou abra o chat online no site EdSerraON.",
                            "correta": True,
                            "feedback": "Correto! É exatamente a orientação do passo 7. Exceção: só computadores que funcionam como servidores do School+ têm atendimento imediato.",
                            "reacao_cliente": "Entendi, vou ligar agora para o número de suporte."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI em nome dele para que o setor responsável pela matrícula assuma a demanda, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O encaminhamento é pelo telefone 2018-2258 ou pelo chat do EdSerraON, e não por um chamado de GLPI."
                        },
                        {
                            "texto": "Pedir acesso remoto ao computador dele e tentar reproduzir o erro, para identificar se o problema é local ou do sistema.",
                            "correta": False,
                            "feedback": "Incorreto. O suporte de software do Tecsystem não é da GTE. Cabe orientar o canal certo."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Ensinar o GLPI ao novo diretor",
                    "cena": {
                        "interlocutor_nome": "Ricardo Almeida",
                        "interlocutor_cargo": "Diretor (recém-nomeado)",
                        "interlocutor_unidade": "CMEI Sol Nascente",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Sexta-feira • fim da tarde",
                        "mensagem": "Sempre falei direto com a GTE pelo WhatsApp, não gosto desses sistemas. Posso continuar assim?",
                    },
                    "situacao": "Qual é a resposta correta ao Ricardo?",
                    "opcoes": [
                        {
                            "texto": "Deve usar só o GLPI e parar de mandar mensagem no WhatsApp, que não será mais respondido para diretores, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE atende diretores e escolas pelo WhatsApp, e o canal continua ativo. O ponto é saber usar os dois."
                        },
                        {
                            "texto": "Basta enviar o link do portal da Prefeitura por mensagem, que ele descobre como usar sozinho com a prática, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O passo é ensinar a abrir o chamado e explicar os problemas de cada tipo. Mandar só o link não cumpre isso."
                        },
                        {
                            "texto": "O WhatsApp continua sendo um canal de apoio, mas ele deve aprender a abrir chamado no GLPI e saber qual tipo de problema vai em cada categoria, para o pedido chegar direto à GTE.",
                            "correta": True,
                            "feedback": "Exato! Um chamado aberto na categoria certa evita que o pedido fique parado em outra fila, e é o registro oficial do atendimento.",
                            "reacao_cliente": "Faz sentido. Pode me mostrar como se abre um chamado?"
                        },
                        {
                            "texto": "Pode continuar só pelo WhatsApp, o GLPI é opcional para diretores, que têm prioridade no atendimento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O passo 9 é justamente ensinar o novo diretor a abrir chamado no GLPI. O chamado é a base do atendimento."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Auditoria do checklist",
                    "cena": {
                        "interlocutor_nome": "Assessora da GTE",
                        "interlocutor_cargo": "Equipe GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AG",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Sexta-feira • fim da tarde",
                        "mensagem": "Fechamos a troca do Sol Nascente?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Checklist da troca de diretor",
                        "subtitulo": "O que você já fez",
                        "itens": [
                            {
                                "texto": "Lista de contatos atualizada",
                                "marcado": True,
                            },
                            {
                                "texto": "Grupo de diretores trocado",
                                "marcado": True,
                            },
                            {
                                "texto": "E-mail @prof informado ao Ricardo",
                                "marcado": True,
                            },
                            {
                                "texto": "Usuário do AD movido para a pasta Diretores",
                                "marcado": True,
                            },
                        ],
                    },
                    "situacao": "Sua assessora pergunta ao fim da tarde se vocês fecharam a troca do Sol Nascente. Você já fez os itens do checklist abaixo. O que ainda falta?",
                    "opcoes": [
                        {
                            "texto": "Falta criar um novo usuário no AD com o nome do Ricardo, para garantir que o acesso dele seja independente do da Marlene.",
                            "correta": False,
                            "feedback": "Incorreto. O usuário dele já existe e foi movido para a pasta Diretores. Não se cria uma nova conta."
                        },
                        {
                            "texto": "Falta apenas orientar o GLPI, que é o sistema mais importante. Tecsystem e Frequência ele aprende com a escola.",
                            "correta": False,
                            "feedback": "Incorreto. O checklist prevê orientar os três sistemas. Além disso, o contato no celular da GTE também ficou pendente."
                        },
                        {
                            "texto": "Nada falta: contatos, grupo, e-mail e AD são os passos técnicos, e as orientações são opcionais e dependem de o diretor pedir.",
                            "correta": False,
                            "feedback": "Incorreto. As orientações sobre Tecsystem, Frequência e GLPI são parte do checklist, e não são opcionais."
                        },
                        {
                            "texto": "Atualizar o contato no celular da GTE (tirar o “dir” da Marlene) e orientar o Ricardo sobre Tecsystem, Frequência (GRH) e GLPI.",
                            "correta": True,
                            "feedback": "Correto! Faltam o passo 2 e 3 (celular da GTE) e as orientações dos passos 7, 8 e 9. Fechar o checklist é conferir as nove frentes.",
                            "reacao_cliente": "Tudo certo, então. Obrigado pela atenção da equipe."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "impressoras-repros-escola",
        "numero": 6,
        "titulo": "Suporte e Instalação de Impressoras (Repros & Escola)",
        "subtitulo": "IP para acesso remoto, plaqueta REP, servidores vmps-040 e vmps-043, erro “Acesso negado” e compartilhamento da impressora própria da escola.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-printer",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "25 min",
        "resumo": "Dois mundos de impressora (terceirizada da Repros e da própria escola), cada um com seu caminho. Decida pela plaqueta, instale pela rede ou compartilhe por outro PC e saiba quando o caso deixa de ser seu.",
        "tags": ["impressoras", "repros", "vmps-040", "vmps-043", "acesso negado", "compartilhamento", "ip", "driver"],
        "guia": {
            "objetivo": "Identificar de quem é a impressora, instalá-la corretamente pela rede (Repros) ou por driver e compartilhamento (escola), reconhecer o erro “Acesso negado” como o ponto em que o atendimento passa para a empresa terceirizada e validar tudo com uma página de teste.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Antes de qualquer instalação: IP e dono da impressora",
                    "descricao": "A instalação de drivers é feita por acesso remoto. Peça ao usuário o IP do computador dele, que costuma ficar no canto superior da área de trabalho. Se não aparecer, oriente-o a abrir o CMD, digitar ipconfig e informar o endereço IP exibido. Depois descubra de quem é a impressora: se for da Repros, existe uma placa de identificação no padrão REP, seguida de uma letra e três números (exemplo: REP-P597). Sem placa REP, a impressora é da própria escola.",
                    "snippet": {
                        "titulo": "Descobrindo o IP do computador do usuário",
                        "linguagem": "CMD",
                        "codigo": "ipconfig"
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Impressoras da Repros pela rede",
                    "descricao": "Na barra de pesquisa do Windows, digite o caminho do servidor de impressão: para o prédio da SEDU, \\\\vmps-040; para as escolas, \\\\vmps-043. Se a impressora não for encontrada em um, tente o outro. Na janela do Explorador de Arquivos, pesquise pelo número da impressora e dê dois cliques para instalar pela rede. Se o sistema solicitar credenciais de administrador, use as autorizadas pela equipe de TI (consulte a GTE; não escreva credenciais em material de estudo).",
                    "snippet": {
                        "titulo": "Servidores de impressão Repros",
                        "linguagem": "Caminho de Rede",
                        "codigo": """Prédio da SEDU: \\\\vmps-040
Escolas:        \\\\vmps-043"""
                    },
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "“Acesso negado” muda o dono do problema",
                        "texto": "Se aparecer “Acesso negado”, o atendimento deve ser direcionado à empresa terceirizada. Oriente o usuário a escanear o QR Code da placa da impressora e abrir chamado direto com a Repros."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Impressoras da própria escola: driver e compartilhamento",
                    "descricao": "Peça o modelo exato do equipamento, acesse a máquina remotamente, baixe o driver oficial na internet e siga o instalador padrão. Em alguns casos será preciso compartilhar a impressora por meio de outro PC que já tenha acesso a ela. Nesses casos, pergunte o modelo e SEMPRE peça ao solicitante que confira se a impressora está ligada e conectada à internet ou ligada por cabo a um PC.",
                    "itens": [
                        "No PC que tem acesso à impressora: Impressoras e scanners > selecionar a impressora > Propriedades > aba Compartilhamento > marcar “Compartilhar esta impressora” > login de administrador, se pedir > Aplicar > OK.",
                        "IMPORTANTE: anote o IP do PC que compartilha.",
                        "No PC que deseja acessar: digitar o IP do PC compartilhador na barra de pesquisa, botão direito na impressora compartilhada > Conectar > conferir em Impressoras e scanners > imprimir uma página de teste."
                    ]
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Elaine Costa",
            "cliente_cargo": "Pedagoga",
            "cliente_unidade": "EMEF Padre Anchieta",
            "cliente_avatar_iniciais": "EC",
            "canal": "Chamado GLPI + Acesso remoto",
            "canal_icone": "bi-printer",
            "tipo_interlocutor": "externo",
            "momento": "Terça-feira • 15:00",
            "mensagem_inicial": "Boa tarde! Na nossa escola há três impressoras: uma grande na secretaria, uma na sala dos professores e uma pequena na coordenação. Meu computador não está achando nenhuma e eu preciso imprimir as provas até amanhã. Vocês conseguem instalar? Não sei o que é IP, pode mandar o passo a passo.",
            "contexto_extra": "Terça-feira, 15h. A pedagoga já abriu o chamado e está aguardando no WhatsApp. Você vai usar o acesso remoto assim que tiver o IP do computador dela.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Pedindo o IP",
                    "cena": {
                        "interlocutor_nome": "Elaine Costa",
                        "interlocutor_cargo": "Pedagoga",
                        "interlocutor_unidade": "EMEF Padre Anchieta",
                        "interlocutor_iniciais": "EC",
                        "tipo_interlocutor": "externo",
                        "canal": "Chamado GLPI + Acesso remoto",
                        "canal_icone": "bi-ticket-perforated",
                        "momento": "Terça-feira • 15:00",
                        "mensagem": "Boa tarde! Na nossa escola há três impressoras: uma grande na secretaria, uma na sala dos professores e uma pequena na coordenação. Meu computador não está achando nenhuma e eu preciso imprimir as provas até amanhã. Vocês conseguem instalar? Não sei o que é IP, pode mandar o passo a passo.",
                    },
                    "situacao": "Você precisa do IP do computador da Elaine para o acesso remoto. Ela não sabe o que é. O que você orienta?",
                    "opcoes": [
                        {
                            "texto": "Que olhe o canto superior da área de trabalho, onde o IP costuma aparecer; se não aparecer, abrir o CMD, digitar ipconfig e informar o endereço exibido.",
                            "correta": True,
                            "feedback": "Certo! São as duas formas do guia, da mais simples (área de trabalho) à alternativa (CMD).",
                            "reacao_cliente": "Achei no canto da tela, é 10.40.12.87!"
                        },
                        {
                            "texto": "Que abra o Painel de Controle, entre nas configurações de impressora e tire um print da tela para você identificar o IP, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Essa tela não mostra o IP do computador. O caminho indicado é a área de trabalho ou o CMD com ipconfig."
                        },
                        {
                            "texto": "Que ligue para a GTE e informe o nome do computador, que o setor localiza o IP no inventário da escola, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O IP do computador é obtido pelo usuário, pela área de trabalho ou pelo comando ipconfig."
                        },
                        {
                            "texto": "Que abra o navegador e digite “qual é o meu IP” em um site de busca, que mostra o número do computador, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Um site de busca mostra o IP externo da rede, e não o IP interno do computador, que é o que o acesso remoto precisa."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Quais impressoras são da Repros?",
                    "cena": {
                        "interlocutor_nome": "Elaine Costa",
                        "interlocutor_cargo": "Pedagoga",
                        "interlocutor_unidade": "EMEF Padre Anchieta",
                        "interlocutor_iniciais": "EC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Terça-feira • 15:10",
                        "mensagem": "Mandei as fotos das etiquetas das três impressoras.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Fotos das etiquetas",
                        "subtitulo": "Enviadas pela Elaine",
                        "tabela": {
                            "colunas": ["Local", "Etiqueta", "Observação"],
                            "linhas": [
                                ["Secretaria (grande)", "REP-P597", ""],
                                ["Sala dos professores", "REP-M204", ""],
                                [
                                    "Coordenação (pequena)",
                                    {
                                        "texto": "Sem plaqueta",
                                        "cor": "amarelo",
                                    },
                                    "Modelo doméstico",
                                ],
                            ],
                        },
                    },
                    "situacao": "Em acesso remoto, você lê as etiquetas pelas fotos que a Elaine mandou (quadro abaixo). Como você classifica?",
                    "opcoes": [
                        {
                            "texto": "A da coordenação é da Repros também, porque não ter plaqueta significa que a placa se soltou, e não que a impressora é da escola.",
                            "correta": False,
                            "feedback": "Incorreto. Impressora sem placa REP é tratada como da própria escola. Ausência de placa não prova que era da Repros."
                        },
                        {
                            "texto": "A da secretaria e a da sala dos professores são da Repros (padrão REP + letra + 3 números); a da coordenação é da própria escola.",
                            "correta": True,
                            "feedback": "Exato! O padrão REP seguido de uma letra e três números identifica a impressora da Repros. Sem placa, é da escola."
                        },
                        {
                            "texto": "Só a da secretaria é da Repros, por ser a maior e ficar no setor administrativo; as outras duas são da escola.",
                            "correta": False,
                            "feedback": "Incorreto. Porte e local não definem a titularidade. A placa REP-M204 também indica impressora da Repros."
                        },
                        {
                            "texto": "As três são da Repros, porque a Repros fornece as impressoras de todas as escolas da rede e a pequena deve ser um modelo menor.",
                            "correta": False,
                            "feedback": "Incorreto. A identificação é pela placa. A impressora sem placa é da própria escola."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Qual servidor?",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Instalação de impressoras",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 15:25",
                        "mensagem": "Para instalar a REP-P597 no computador da Elaine, você pesquisa o servidor pela barra do Windows.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Windows · barra de pesquisa",
                        "linhas": [
                            {
                                "texto": "Caminho: \\\\vmps-043",
                                "tipo": "prompt",
                            },
                            {
                                "texto": "Pesquisar: REP-P597",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Nenhum item corresponde à sua pesquisa.",
                                "tipo": "erro",
                            },
                        ],
                    },
                    "situacao": "Para instalar a REP-P597 no computador da Elaine, que está em uma escola, você digita na barra de pesquisa do Windows \\\\vmps-043 e pesquisa pelo número da impressora, mas ela não aparece. O que faz?",
                    "opcoes": [
                        {
                            "texto": "Concluir que a impressora não está cadastrada e abrir um chamado para a Repros cadastrá-la no servidor das escolas.",
                            "correta": False,
                            "feedback": "Incorreto. Antes disso é preciso tentar o outro servidor, \\\\vmps-040. Muitas vezes a impressora está cadastrada nele."
                        },
                        {
                            "texto": "Pedir à Elaine que reinicie o computador e tente de novo no mesmo caminho, porque o servidor pode ter ficado indisponível.",
                            "correta": False,
                            "feedback": "Incorreto. A orientação do guia é tentar o outro caminho, e não repetir o mesmo."
                        },
                        {
                            "texto": "Tentar o outro caminho, \\\\vmps-040, pesquisando pela numeração da impressora, antes de concluir que ela não está disponível.",
                            "correta": True,
                            "feedback": "Correto! O guia manda tentar o outro caminho caso não encontre no primeiro."
                        },
                        {
                            "texto": "Reinstalar o driver por acesso remoto, baixando o modelo no site do fabricante, porque o servidor pode estar sem o driver.",
                            "correta": False,
                            "feedback": "Incorreto. Impressora da Repros é instalada pela rede. Baixar driver é o procedimento da impressora própria da escola."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Pedido de credenciais",
                    "cena": {
                        "interlocutor_nome": "Elaine Costa",
                        "interlocutor_cargo": "Pedagoga",
                        "interlocutor_unidade": "EMEF Padre Anchieta",
                        "interlocutor_iniciais": "EC",
                        "tipo_interlocutor": "externo",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 15:40",
                        "mensagem": "Não tenho isso, nunca me deram.",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Windows · \\\\vmps-040",
                        "linhas": [
                            {
                                "texto": "Caminho: \\\\vmps-040",
                                "tipo": "prompt",
                            },
                            {
                                "texto": "REP-P597 (impressora)",
                                "tipo": "ok",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Segurança do Windows: digite usuário e senha de administrador.",
                                "tipo": "aviso",
                            },
                        ],
                    },
                    "situacao": "No caminho \\\\vmps-040 a REP-P597 aparece. Ao dar dois cliques, o Windows pede usuário e senha de administrador (tela abaixo). Como você procede?",
                    "opcoes": [
                        {
                            "texto": "Cancela o pedido e instala por driver do site do fabricante, para fugir do pedido de credencial, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Impressora da Repros é instalada pela rede. Contornar o procedimento com um driver avulso pode criar conflitos."
                        },
                        {
                            "texto": "Tenta usar o login e a senha da própria Elaine, que é pedagoga e deve ter permissão de instalar impressoras na rede.",
                            "correta": False,
                            "feedback": "Incorreto. O sistema pede credenciais de administrador. A conta da usuária não tem esse nível de permissão."
                        },
                        {
                            "texto": "Pede à Elaine que procure a credencial com a diretora ou com a secretária da escola e te informe, para você concluir a instalação.",
                            "correta": False,
                            "feedback": "Incorreto. As credenciais de administrador são da TI, e não são distribuídas às escolas."
                        },
                        {
                            "texto": "Usa, na própria sessão remota, as credenciais de administrador autorizadas pela equipe de TI, sem repassá-las à usuária.",
                            "correta": True,
                            "feedback": "Certo! Quem insere a credencial é o atendente, que a consulta com a equipe. A usuária nunca precisa conhecê-la.",
                            "reacao_cliente": "Instalou! Obrigada, ficou rápido."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "O erro “Acesso negado”",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Instalação de impressoras",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 16:00",
                        "mensagem": "Mesmo com as credenciais autorizadas, a REP-M204 devolve um erro ao conectar.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Windows · REP-M204",
                        "linhas": [
                            {
                                "texto": "Conectando a REP-M204...",
                            },
                            {
                                "texto": "Acesso negado.",
                                "tipo": "erro",
                            },
                        ],
                    },
                    "situacao": "Mesmo com as credenciais autorizadas, a REP-M204 (sala dos professores) devolve “Acesso negado”. Qual é a conduta?",
                    "opcoes": [
                        {
                            "texto": "Direcionar o atendimento à Repros: orientar a Elaine a escanear o QR Code da placa da impressora e abrir o chamado direto com a empresa.",
                            "correta": True,
                            "feedback": "Exato! “Acesso negado” indica que a questão está do lado da empresa terceirizada, e o canal é o QR Code da placa.",
                            "reacao_cliente": "Escaneei o QR Code e abri o chamado, obrigada."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI para a GTE da própria escola investigar o servidor de impressão e liberar a permissão, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A permissão é controlada pela Repros. A orientação é que a usuária abra chamado direto com a empresa pelo QR Code."
                        },
                        {
                            "texto": "Tentar outras contas administrativas da GTE até uma delas permitir a instalação da impressora, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Ficar tentando contas não é o procedimento, e pode gerar bloqueios. O caminho é a Repros."
                        },
                        {
                            "texto": "Instalar a impressora por driver do fabricante, já que a rede está negando o acesso, e resolver rápido para a escola.",
                            "correta": False,
                            "feedback": "Incorreto. É impressora da Repros, e o procedimento do guia é encaminhar à empresa."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "A impressora da coordenação",
                    "cena": {
                        "interlocutor_nome": "Elaine Costa",
                        "interlocutor_cargo": "Pedagoga",
                        "interlocutor_unidade": "EMEF Padre Anchieta",
                        "interlocutor_iniciais": "EC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Terça-feira • 16:15",
                        "mensagem": "É uma Epson pequena, branca, tem uma luz azul.",
                    },
                    "situacao": "Para a impressora da coordenação (sem placa), a Elaine descreve o equipamento (mensagem acima). O que você faz antes de baixar o driver?",
                    "opcoes": [
                        {
                            "texto": "Baixar o driver de uma Epson de mesma linha que costuma ser usada em escolas, e testar se funciona.",
                            "correta": False,
                            "feedback": "Incorreto. Sem o modelo exato o driver pode ser incompatível. O procedimento pede o modelo exato antes do download."
                        },
                        {
                            "texto": "Pedir o modelo exato, lendo o que está escrito na impressora, para só então baixar o driver oficial correto.",
                            "correta": True,
                            "feedback": "Correto! O guia pede o modelo exato. Driver de modelo parecido pode instalar mas não funcionar direito."
                        },
                        {
                            "texto": "Pedir a ela que desconecte a impressora do computador e tente instalar pela rede, no servidor \\\\vmps-043.",
                            "correta": False,
                            "feedback": "Incorreto. O servidor vmps é para impressoras da Repros. A impressora da escola segue outro processo."
                        },
                        {
                            "texto": "Abrir chamado para a Repros, já que é uma impressora Epson e esse tipo de equipamento costuma ser da empresa terceirizada.",
                            "correta": False,
                            "feedback": "Incorreto. Sem placa REP, a impressora é da escola. A Repros não faz atendimento dessa impressora."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Conferir antes de compartilhar",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Instalação de impressoras",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 16:30",
                        "mensagem": "A impressora da coordenação está conectada por cabo USB ao computador da coordenadora, e o computador da Elaine vai imprimir nela por compartilhamento.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A impressora da coordenação está conectada por cabo USB ao computador da coordenadora, e a ideia é que o computador da Elaine imprima nela por compartilhamento. Antes de iniciar o compartilhamento, qual é o passo que o guia determina como obrigatório?",
                    "opcoes": [
                        {
                            "texto": "Reiniciar o computador da coordenação, para limpar a fila de impressão e garantir um compartilhamento sem pendências.",
                            "correta": False,
                            "feedback": "Incorreto. Reiniciar não é um passo do procedimento. A checagem é de que a impressora está ligada e conectada."
                        },
                        {
                            "texto": "Anotar o IP do computador da Elaine, que será o servidor do compartilhamento da impressora, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O IP que se anota é o do PC que compartilha a impressora, e não do que vai acessar."
                        },
                        {
                            "texto": "Pedir ao solicitante que confirme se a impressora está ligada e conectada, seja à internet ou ao PC por cabo.",
                            "correta": True,
                            "feedback": "Certo! O guia diz SEMPRE pedir essa checagem. Boa parte dos “problemas de impressora” é equipamento desligado ou cabo solto."
                        },
                        {
                            "texto": "Desinstalar qualquer driver antigo da impressora no computador da Elaine, para evitar conflito com o novo.",
                            "correta": False,
                            "feedback": "Incorreto. Não é um passo do procedimento. O passo obrigatório é conferir se a impressora está ligada e conectada."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Compartilhando no PC que tem acesso à impressora",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Instalação de impressoras",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto · computador da coordenadora",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 16:45",
                        "mensagem": "Você está no computador da coordenadora, que tem acesso à impressora por USB.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "No computador da coordenadora, qual é a sequência correta?",
                    "opcoes": [
                        {
                            "texto": "Pesquisar “Impressoras e scanners” → selecionar a impressora → Propriedades → aba Segurança → liberar “Todos” → Aplicar e OK.",
                            "correta": False,
                            "feedback": "Incorreto. O compartilhamento está na aba Compartilhamento, com a caixa “Compartilhar esta impressora”."
                        },
                        {
                            "texto": "Pesquisar “Impressoras e scanners” → Propriedades → marcar “Compartilhar esta impressora” → Aplicar e OK, sem anotar o IP porque o Windows envia sozinho.",
                            "correta": False,
                            "feedback": "Incorreto. O IP do PC compartilhador é essencial para conectar o outro computador e precisa ser anotado."
                        },
                        {
                            "texto": "Abrir o CMD e digitar ipconfig → copiar o IP → ir em Propriedades da impressora e colar o IP no campo de compartilhamento.",
                            "correta": False,
                            "feedback": "Incorreto. O IP é para anotar e passar ao outro computador, e não para colar nas propriedades da impressora."
                        },
                        {
                            "texto": "Pesquisar “Impressoras e scanners” → selecionar a impressora → Propriedades → aba Compartilhamento → marcar “Compartilhar esta impressora” → login de administrador, se pedir → Aplicar e OK → anotar o IP deste PC.",
                            "correta": True,
                            "feedback": "Perfeito! E a anotação do IP é a parte que mais é esquecida, e sem ela o outro computador não encontra a impressora."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "Conectando o computador da Elaine",
                    "cena": {
                        "interlocutor_nome": "Elaine Costa",
                        "interlocutor_cargo": "Pedagoga",
                        "interlocutor_unidade": "EMEF Padre Anchieta",
                        "interlocutor_iniciais": "EC",
                        "tipo_interlocutor": "externo",
                        "canal": "Acesso remoto · computador da Elaine",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • 17:00",
                        "mensagem": "Agora é o meu computador. Preciso imprimir as provas até amanhã.",
                    },
                    "situacao": "Agora, no computador da Elaine, qual é a sequência que fecha o trabalho?",
                    "opcoes": [
                        {
                            "texto": "Digitar o IP do PC compartilhador na barra de pesquisa → botão direito na impressora compartilhada → Conectar → conferir em “Impressoras e scanners” → imprimir uma página de teste.",
                            "correta": True,
                            "feedback": "Excelente! A página de teste é a prova de que deu certo, e sem ela você só tem a impressora aparecendo na lista.",
                            "reacao_cliente": "Imprimiu! A prova saiu perfeita. Muito obrigada!"
                        },
                        {
                            "texto": "Pesquisar o nome da impressora no Windows → Adicionar impressora → imprimir uma página de teste, sem usar o IP.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento usa o IP do PC que compartilha. Pelo nome nem sempre a impressora é localizada."
                        },
                        {
                            "texto": "Digitar o IP do PC da Elaine na barra de pesquisa do outro computador → Conectar → página de teste.",
                            "correta": False,
                            "feedback": "Incorreto. O IP a ser digitado é o do PC que compartilha a impressora, e não o do computador que vai acessar."
                        },
                        {
                            "texto": "Digitar o IP do PC compartilhador → botão direito na impressora → Conectar → encerrar o atendimento, já que a impressora aparece na lista.",
                            "correta": False,
                            "feedback": "Incorreto. Aparecer na lista não garante que imprime. Falta a página de teste."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "monitoramento-rede-zabbix",
        "numero": 7,
        "titulo": "Monitoramento de Rede (Zabbix) & Diagnóstico Local",
        "subtitulo": "Verde ou vermelho? Rompimento de fibra, switch, nobreak, Wi-Fi particular e a regra de ouro do suporte: duvide do usuário e confirme passo a passo.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-hdd-network",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "25 min",
        "resumo": "Diagnosticar “escola sem internet” começando pelo Zabbix, separar problema de fibra de problema local, desmontar a rede particular que se passa por internet da Prefeitura e registrar o resultado no Parque Tecnológico 2026.",
        "tags": ["zabbix", "internet", "fibra", "nobreak", "rack", "switch", "rede", "parque tecnológico"],
        "guia": {
            "objetivo": "Conduzir o diagnóstico de queda de internet sem enviar técnico à toa: consultar o Zabbix primeiro, interpretar vermelho e verde, confirmar passo a passo com o usuário e saber quando orientar reinício do nobreak, pedir fotos ou encaminhar visita.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Primeiro passo, sempre: o Zabbix",
                    "descricao": "Quando uma escola ligar relatando falta de internet, a primeira ação é verificar o monitoramento no Zabbix. Pressione Ctrl + F e busque o nome da escola. O status diz em qual dos dois caminhos você está.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Não comece pelo “reinicie o computador”",
                        "texto": "Reiniciar às cegas gasta o tempo da escola e não responde à pergunta: o link da escola está de pé ou não?"
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Status VERMELHO",
                    "descricao": "Se o status estiver vermelho, consulte os técnicos para saber se há algum rompimento de fibra na região e informe a escola. Se não houver problema na região, o defeito pode estar em um switch ou nobreak queimado, o que exige a visita de um técnico.",
                    "itens": [
                        "Vermelho + rompimento na região: informar a escola sobre a causa.",
                        "Vermelho + sem rompimento: suspeita de switch ou nobreak queimado e encaminhamento para visita técnica."
                    ]
                },
                {
                    "numero": 3,
                    "titulo": "Status VERDE: a regra básica do suporte",
                    "descricao": "Se o status no Zabbix estiver verde, mas o usuário insiste que está sem internet, aplique a regra básica do suporte: duvide do usuário e confirme tudo passo a passo. Muitas vezes eles estão tentando conectar em uma rede particular da escola que não tem relação com a fibra da prefeitura. Se for o caso da fibra, oriente a pessoa a reiniciar o nobreak do rack, reiniciar o computador e peça fotos do equipamento para ter certeza do que está acontecendo no local.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "“Duvidar” não é desrespeitar",
                        "texto": "É checar cada informação em vez de assumi-la: em qual rede está conectado, o que aparece na tela, que equipamentos têm luz. Não se trata de acusar ninguém."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Parque Tecnológico 2026",
                    "descricao": "A planilha do Parque Tecnológico registra o inventário tecnológico das escolas: quantidade de computadores, Chromebooks e notebooks existentes em cada sala, estado de conservação e funcionamento, se há problemas e se estão vinculados a alguma companhia telefônica. É atualizada com base nas informações dos técnicos ou diretamente por eles.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Fonte primeiro, planilha depois",
                        "texto": "Atualize com o que o técnico informou ou com o que ele mesmo lançou. Chute e “média” não entram no Parque Tecnológico."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Wellington Prado",
            "cliente_cargo": "Diretor",
            "cliente_unidade": "EMEF Santa Luzia",
            "cliente_avatar_iniciais": "WP",
            "canal": "Telefone + WhatsApp GTE",
            "canal_icone": "bi-hdd-network",
            "tipo_interlocutor": "externo",
            "momento": "Segunda-feira • 08:40",
            "mensagem_inicial": "Bom dia! Estamos sem internet na escola desde cedo. Nem a secretaria nem a sala dos professores estão acessando nada. Já reiniciei o computador da secretaria duas vezes. Preciso lançar a frequência hoje e não consigo. Mandem um técnico, por favor!",
            "contexto_extra": "Segunda-feira, 08:40. O diretor está no telefone. Você tem o Zabbix aberto em outra janela.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Primeira ação",
                    "cena": {
                        "interlocutor_nome": "Wellington Prado",
                        "interlocutor_cargo": "Diretor",
                        "interlocutor_unidade": "EMEF Santa Luzia",
                        "interlocutor_iniciais": "WP",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone + WhatsApp GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Segunda-feira • 08:40",
                        "mensagem": "Bom dia! Estamos sem internet na escola desde cedo. Nem a secretaria nem a sala dos professores estão acessando nada. Já reiniciei o computador da secretaria duas vezes. Preciso lançar a frequência hoje e não consigo. Mandem um técnico, por favor!",
                    },
                    "situacao": "Com o diretor no telefone pedindo técnico, qual é a sua primeira ação?",
                    "opcoes": [
                        {
                            "texto": "Perguntar ao diretor se a internet de outras escolas da região também caiu, para saber se é problema geral.",
                            "correta": False,
                            "feedback": "Incorreto. O diretor não tem como saber. Quem tem essa informação é o monitoramento no Zabbix."
                        },
                        {
                            "texto": "Pedir ao diretor que reinicie o roteador, o switch e o nobreak, porque a maioria das quedas se resolve com reinício.",
                            "correta": False,
                            "feedback": "Incorreto. O reinício do nobreak só é orientado no caso de fibra, depois da verificação. Antes, é preciso saber se o link está caído."
                        },
                        {
                            "texto": "Abrir o Zabbix, usar Ctrl + F e buscar o nome da EMEF Santa Luzia para ver o status do link da escola.",
                            "correta": True,
                            "feedback": "Correto! Antes de qualquer visita ou orientação, o status do Zabbix diz se o problema está no link."
                        },
                        {
                            "texto": "Registrar o pedido de visita técnica na planilha, porque o diretor já reiniciou o computador e a rede não voltou.",
                            "correta": False,
                            "feedback": "Incorreto. Mandar técnico sem diagnosticar gasta uma visita que pode ser desnecessária. O Zabbix vem primeiro."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Zabbix vermelho",
                    "cena": {
                        "interlocutor_nome": "Monitoramento (Zabbix)",
                        "interlocutor_cargo": "Rotina de rede da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "ZB",
                        "tipo_interlocutor": "interno",
                        "canal": "Zabbix",
                        "canal_icone": "bi-activity",
                        "momento": "Segunda-feira • 08:45",
                        "mensagem": "No Zabbix, a EMEF Santa Luzia aparece em vermelho.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Zabbix",
                        "icone": "bi-activity",
                        "titulo": "Monitoramento de links das escolas",
                        "badge": {
                            "texto": "EMEF Santa Luzia · Problema",
                            "cor": "vermelho",
                        },
                        "campos": [
                            {
                                "rotulo": "Escola",
                                "valor": "EMEF Santa Luzia",
                            },
                            {
                                "rotulo": "Link",
                                "valor": "Vermelho",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "No Zabbix, a EMEF Santa Luzia aparece em vermelho. O que você faz?",
                    "opcoes": [
                        {
                            "texto": "Pedir que reinicie o nobreak do rack e o computador e, se não voltar, aí sim consultar os técnicos.",
                            "correta": False,
                            "feedback": "Incorreto. Com o link vermelho, reiniciar equipamentos da escola não tem efeito. A consulta aos técnicos vem primeiro."
                        },
                        {
                            "texto": "Registrar imediatamente a visita técnica, porque vermelho significa que algum equipamento da escola queimou.",
                            "correta": False,
                            "feedback": "Incorreto. Vermelho pode ser rompimento de fibra, que não se resolve na escola. Só se não houver rompimento a suspeita recai em switch ou nobreak."
                        },
                        {
                            "texto": "Informar ao diretor que o problema é da empresa de internet e que ele deve aguardar a normalização sem previsão.",
                            "correta": False,
                            "feedback": "Incorreto. Você ainda não sabe se há rompimento regional. A resposta correta depende de consultar os técnicos."
                        },
                        {
                            "texto": "Consultar os técnicos para saber se há rompimento de fibra na região e, com a resposta, informar a escola.",
                            "correta": True,
                            "feedback": "Certo! O vermelho aponta queda do link. O passo seguinte é descobrir se a causa é regional, e só os técnicos têm essa informação."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Vermelho sem rompimento",
                    "cena": {
                        "interlocutor_nome": "Técnico de campo",
                        "interlocutor_cargo": "Retorno da visita",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "interno",
                        "canal": "Retorno dos técnicos",
                        "canal_icone": "bi-tools",
                        "momento": "Segunda-feira • retorno dos técnicos",
                        "mensagem": "Não há rompimento de fibra na região de Santa Luzia.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Zabbix",
                        "icone": "bi-activity",
                        "titulo": "Monitoramento de links das escolas",
                        "badge": {
                            "texto": "EMEF Santa Luzia · Problema",
                            "cor": "vermelho",
                        },
                        "campos": [
                            {
                                "rotulo": "Escola",
                                "valor": "EMEF Santa Luzia",
                            },
                            {
                                "rotulo": "Link",
                                "valor": "Vermelho",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Rompimento de fibra",
                                "valor": "Não confirmado pelos técnicos",
                                "cor": "amarelo",
                                "largo": True,
                            },
                        ],
                    },
                    "situacao": "Os técnicos confirmam: não há rompimento de fibra na região de Santa Luzia, e o Zabbix continua vermelho. Qual é a hipótese e a conduta?",
                    "opcoes": [
                        {
                            "texto": "Pode ser um switch ou nobreak queimado na escola, o que exige visita de um técnico; registrar na planilha de visitas e informar o diretor.",
                            "correta": True,
                            "feedback": "Exato! Sem rompimento regional, a suspeita é de equipamento queimado no rack da escola, e nesse caso a visita é necessária.",
                            "reacao_cliente": "Entendi, aguardo o técnico. Vocês me avisam quando ele marcar?"
                        },
                        {
                            "texto": "O problema é do computador da secretaria, e o certo é formatar o computador por acesso remoto, para restabelecer a conexão.",
                            "correta": False,
                            "feedback": "Incorreto. Com o link da escola vermelho, nenhum computador acessa a internet. O defeito está na infraestrutura."
                        },
                        {
                            "texto": "Pedir que a escola abra um chamado direto com a operadora de fibra, já que o problema é externo, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O problema não é de rompimento regional. É interno, e a visita da GTE é o caminho."
                        },
                        {
                            "texto": "Pedir ao diretor que aguarde 24 horas, porque quedas sem rompimento costumam se normalizar sozinhas, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Sem rompimento, a suspeita é equipamento queimado, que não se normaliza sozinho."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Mesmo diretor, outro dia: Zabbix verde",
                    "cena": {
                        "interlocutor_nome": "Wellington Prado",
                        "interlocutor_cargo": "Diretor",
                        "interlocutor_unidade": "EMEF Santa Luzia",
                        "interlocutor_iniciais": "WP",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone",
                        "canal_icone": "bi-telephone",
                        "momento": "Quarta-feira • Novo contato",
                        "mensagem": "Estamos sem internet!",
                        "contexto_extra": "Quarta-feira. O mesmo diretor liga de novo, e o Zabbix da escola mostra outro estado.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Zabbix",
                        "icone": "bi-activity",
                        "titulo": "Monitoramento de links das escolas",
                        "badge": {
                            "texto": "EMEF Santa Luzia · OK",
                            "cor": "verde",
                        },
                        "campos": [
                            {
                                "rotulo": "Escola",
                                "valor": "EMEF Santa Luzia",
                            },
                            {
                                "rotulo": "Link",
                                "valor": "Verde",
                                "cor": "verde",
                            },
                        ],
                    },
                    "situacao": "Na quarta-feira o diretor liga de novo dizendo que estão sem internet. Dessa vez, o Zabbix da EMEF Santa Luzia está verde (tela abaixo). Qual é a postura?",
                    "opcoes": [
                        {
                            "texto": "Dizer que a internet da escola está funcionando normalmente e encerrar o atendimento, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. “Duvidar do usuário” não é encerrar. É investigar passo a passo até achar onde está a diferença entre o que ele vê e o que o Zabbix mostra."
                        },
                        {
                            "texto": "Aplicar a regra básica do suporte: duvidar com educação e confirmar tudo passo a passo, começando por em qual rede de Wi-Fi ou cabo o equipamento está conectado.",
                            "correta": True,
                            "feedback": "Correto! Com o link verde, a fibra da Prefeitura está funcionando. A causa precisa ser achada no que o usuário está usando."
                        },
                        {
                            "texto": "Pedir ao diretor que reinicie o nobreak do rack, e só depois verificar a rede, para ter certeza de que não é o equipamento, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O reinício do nobreak é orientado quando a fibra for realmente a suspeita. Com o Zabbix verde, a primeira etapa é conferir a rede em uso."
                        },
                        {
                            "texto": "Mandar o técnico imediatamente, porque o diretor insiste e é autoridade da escola, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Com o Zabbix verde o link está funcionando, e a visita pode ser desnecessária. A regra é confirmar passo a passo."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "A rede particular",
                    "cena": {
                        "interlocutor_nome": "Wellington Prado",
                        "interlocutor_cargo": "Diretor",
                        "interlocutor_unidade": "EMEF Santa Luzia",
                        "interlocutor_iniciais": "WP",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone",
                        "canal_icone": "bi-telephone",
                        "momento": "Quarta-feira • Investigando a rede",
                        "mensagem": "Estou conectado em Escola_Santa_Luzia_Wifi e não abre nada.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Redes Wi-Fi da escola",
                        "icone": "bi-wifi",
                        "titulo": "Rede conectada pelo diretor",
                        "tabela": {
                            "colunas": ["Rede", "Origem", "Estado hoje"],
                            "linhas": [
                                [
                                    "Escola_Santa_Luzia_Wifi",
                                    "Roteador comprado pela escola, com plano de internet próprio",
                                    {
                                        "texto": "Sem internet",
                                        "cor": "vermelho",
                                    },
                                ],
                                [
                                    "Rede da Prefeitura",
                                    "Fibra da Prefeitura",
                                    {
                                        "texto": "Funcionando",
                                        "cor": "verde",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Passo a passo, você descobre que o diretor está conectado a “Escola_Santa_Luzia_Wifi”, um roteador comprado pela escola com um plano de internet próprio, que caiu hoje. A fibra da Prefeitura está funcionando. O que você diz e faz?",
                    "opcoes": [
                        {
                            "texto": "Pedir ao diretor que ligue para a operadora do plano particular e depois abra chamado na GTE com o número do protocolo, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O chamado na GTE não resolve um plano particular. A orientação é voltar à rede da Prefeitura."
                        },
                        {
                            "texto": "Dizer que ele estava errado e que o Zabbix mostra que o problema é da escola e não da Prefeitura, para a escola não precisar voltar a pedir a mesma coisa mais tarde, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Duvidar é um método, e não uma acusação. Explique com educação e ajude a resolver."
                        },
                        {
                            "texto": "Explicar que o problema está na rede particular da escola, que não tem relação com a fibra da Prefeitura; orientar a conectar na rede da Prefeitura (ou por cabo) e deixar claro que a rede particular é de responsabilidade da escola.",
                            "correta": True,
                            "feedback": "Certo! É a situação mais comum no “Zabbix verde”: a pessoa está em uma rede que não pertence à infraestrutura da Prefeitura.",
                            "reacao_cliente": "Ah, era o Wi-Fi do roteador antigo! Conectei pelo cabo e já funcionou."
                        },
                        {
                            "texto": "Configurar o roteador particular por acesso remoto e restabelecer o plano de internet, para a escola não ficar sem serviço, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O roteador e o plano são da escola, e não da GTE. A orientação é conectar na rede da Prefeitura."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Caso de fibra: reinício e fotos",
                    "cena": {
                        "interlocutor_nome": "Servidor de outra escola",
                        "interlocutor_cargo": "Chamado de rede",
                        "interlocutor_unidade": "Outra escola",
                        "interlocutor_iniciais": "OE",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone",
                        "canal_icone": "bi-telephone",
                        "momento": "Outro dia • Outra escola",
                        "mensagem": "Conectei na rede da Prefeitura e mesmo assim não tem internet.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Zabbix",
                        "icone": "bi-activity",
                        "titulo": "Monitoramento de links das escolas",
                        "badge": {
                            "texto": "Outra escola · OK",
                            "cor": "verde",
                        },
                        "campos": [
                            {
                                "rotulo": "Escola",
                                "valor": "Outra escola",
                            },
                            {
                                "rotulo": "Link",
                                "valor": "Verde",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "Rede usada",
                                "valor": "Rede da Prefeitura",
                            },
                        ],
                    },
                    "situacao": "Em outra escola, o Zabbix está verde, a pessoa conectou na rede da Prefeitura e mesmo assim não tem internet. Qual orientação o guia dá?",
                    "opcoes": [
                        {
                            "texto": "Pedir que abram o rack e conectem os cabos em outras portas do switch, para testar as portas disponíveis, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Mexer nos cabos do rack sem acompanhamento técnico pode piorar o quadro. O guia pede reinício e fotos."
                        },
                        {
                            "texto": "Pedir que enviem um vídeo da tela do computador mostrando o erro, porque a causa está sempre no sistema operacional.",
                            "correta": False,
                            "feedback": "Incorreto. As fotos pedidas são do equipamento (rack, nobreak, switch), onde está o problema de fibra."
                        },
                        {
                            "texto": "Orientar a trocar o cabo de rede do computador por um novo, e só depois reiniciar o nobreak do rack, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. A orientação é reiniciar o nobreak e o computador e pedir fotos. Trocar cabos às cegas não é o passo."
                        },
                        {
                            "texto": "Orientar a reiniciar o nobreak do rack e o computador, e pedir fotos do equipamento para entender o que está acontecendo no local.",
                            "correta": True,
                            "feedback": "Correto! As fotos permitem ver luzes, cabos e estado do rack antes de decidir pela visita."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Atualizando o Parque Tecnológico",
                    "cena": {
                        "interlocutor_nome": "Técnico de campo",
                        "interlocutor_cargo": "Retorno da visita",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "interno",
                        "canal": "Retorno da visita",
                        "canal_icone": "bi-tools",
                        "momento": "Depois da visita",
                        "mensagem": "Sala de informática da EMEF Santa Luzia: 12 desktops, sendo 10 funcionando e 2 com defeito de fonte, e 4 Chromebooks em bom estado.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Parque Tecnológico 2026",
                        "subtitulo": "EMEF Santa Luzia · sala de informática",
                        "tabela": {
                            "colunas": ["Equipamento", "Total", "Funcionando", "Observação"],
                            "linhas": [
                                ["Desktops", "12", "10", "2 com defeito de fonte"],
                                ["Chromebooks", "4", "4", "Em bom estado"],
                            ],
                        },
                    },
                    "situacao": "Depois da visita, o técnico informa os dados do quadro abaixo. Como você atualiza o Parque Tecnológico 2026?",
                    "opcoes": [
                        {
                            "texto": "Lançar na planilha exatamente o que o técnico informou: quantidades por tipo, na sala de informática, estado de funcionamento (10 funcionando, 2 com problema) e observações.",
                            "correta": True,
                            "feedback": "Certo! A planilha é atualizada com base nas informações dos técnicos, sem inventar nem arredondar."
                        },
                        {
                            "texto": "Esperar o técnico preencher a planilha sozinho e não fazer nada, porque os registros do parque técnico são exclusivos de técnicos, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha é atualizada com base nas informações dos técnicos, e você pode lançar o que eles informam."
                        },
                        {
                            "texto": "Lançar 12 desktops funcionando, porque os 2 com defeito serão consertados em breve e a planilha deve mostrar o parque completo, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha registra o estado real. Equipamento com defeito consta como com problema."
                        },
                        {
                            "texto": "Lançar os 4 Chromebooks como notebooks, para simplificar a contagem total, já que ambos são portáteis, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha separa computadores, Chromebooks e notebooks. Juntá-los distorce o inventário."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Duas escolas ao mesmo tempo",
                    "cena": {
                        "interlocutor_nome": "Rafael",
                        "interlocutor_cargo": "Estagiário",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RA",
                        "tipo_interlocutor": "interno",
                        "canal": "Telefone + Zabbix",
                        "canal_icone": "bi-hdd-network",
                        "momento": "Segunda-feira • duas ligações em 10 minutos",
                        "mensagem": "Manda técnico nas duas.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Zabbix",
                        "icone": "bi-activity",
                        "titulo": "Monitoramento de links das escolas",
                        "badge": {
                            "texto": "Duas escolas sem internet",
                            "cor": "amarelo",
                        },
                        "campos": [],
                        "tabela": {
                            "colunas": ["Escola", "Zabbix", "Relato"],
                            "linhas": [
                                [
                                    "EMEF Alfa",
                                    {
                                        "texto": "Vermelho",
                                        "cor": "vermelho",
                                    },
                                    "Sem internet",
                                ],
                                [
                                    "EMEF Beta",
                                    {
                                        "texto": "Verde",
                                        "cor": "verde",
                                    },
                                    "A coordenadora diz que não abre nenhum site",
                                ],
                            ],
                        },
                    },
                    "situacao": "Em dez minutos, duas escolas ligam sem internet (quadro abaixo). O estagiário Rafael sugere mandar técnico nas duas. Qual é o plano correto?",
                    "opcoes": [
                        {
                            "texto": "Alfa: pedir reinício do nobreak; Beta: consultar os técnicos sobre rompimento de fibra, já que ela é mais crítica, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Você inverteu as trilhas: vermelho é o que leva a consultar sobre rompimento, e verde é o que pede confirmação passo a passo."
                        },
                        {
                            "texto": "Alfa: consultar os técnicos sobre rompimento de fibra na região, informar a escola e, sem rompimento, encaminhar visita por suspeita de switch ou nobreak. Beta: duvidar com método, conferir a rede em uso e, só persistindo, seguir com reinício e fotos.",
                            "correta": True,
                            "feedback": "Excelente! Cada status tem sua trilha, e o Zabbix evita visitas desnecessárias.",
                            "reacao_cliente": "Atendimento claro. A Beta já voltou, era o Wi-Fi particular!"
                        },
                        {
                            "texto": "Alfa e Beta: encaminhar visita técnica para as duas escolas, porque duas ocorrências simultâneas indicam falha maior, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O Zabbix diz que a Beta está com o link funcionando. Visita nas duas seria desperdício."
                        },
                        {
                            "texto": "Alfa e Beta: pedir que cada diretor reinicie o computador e retorne depois, para ver quem normaliza sozinho, pois assim o atendimento não fica parado e a escola é atendida mais rápido, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Reinício às cegas não substitui a verificação no Zabbix, e atrasa a escola que está de fato sem link."
                        }
                    ]
                }
            ]
        }
    },
    # ====================================================================
    # PARTE 2: módulos 8 a 13 (continuação da lista TUTORIAIS)
    # ====================================================================
    {
        "slug": "limpeza-computador",
        "numero": 8,
        "titulo": "Limpeza Profunda de Computador (HD Cheio)",
        "subtitulo": "Temporários, prefetch, logs do Windows, Limpeza de Disco e o passo que realmente libera espaço: perfis de usuário antigos, que exigem conversar com a escola.",
        "categoria": "Hardware & Oficina",
        "icone": "bi-pc-display",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "20 min",
        "resumo": "Rotina padrão de limpeza em quatro etapas, com a ordem, os detalhes de execução e o ponto em que não se decide sozinho: apagar usuários antigos.",
        "tags": ["limpeza", "hd cheio", "temp", "prefetch", "logs", "limpeza de disco", "perfis", "lentidão"],
        "guia": {
            "objetivo": "Executar a rotina padrão de limpeza em um computador com HD cheio ou lento, na ordem correta, tratando arquivos em uso e envolvendo a escola antes de apagar perfis de usuário.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Temporários: temp, %temp% e prefetch",
                    "descricao": "Pressione Windows + R para abrir a janela Executar. Você acessará três pastas diferentes, abrindo uma de cada vez: temp, %temp% e prefetch. Dentro de cada uma, selecione tudo com Ctrl + A e apague. Se o Windows avisar que algum arquivo está em uso e não pode ser apagado, ignore e pule esses arquivos.",
                    "snippet": {
                        "titulo": "Pastas temporárias do sistema (Executar: Win + R)",
                        "linguagem": "Comandos Windows",
                        "codigo": """temp
%temp%
prefetch"""
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Logs do Visualizador de Eventos",
                    "descricao": "Os logs acumulam bastante espaço com o tempo. Pesquise por Visualizador de Eventos no menu Iniciar, expanda Logs do Windows e, nas quatro categorias (Aplicativo, Segurança, Instalação e Sistema), clique com o botão direito, escolha Limpar Log e confirme apenas em Limpar (não é necessário salvar)."
                },
                {
                    "numero": 3,
                    "titulo": "Limpeza de Disco",
                    "descricao": "Pesquise por Limpeza de Disco no menu Iniciar, selecione a unidade principal (geralmente C:), marque as caixas dos arquivos que podem ser excluídos (Lixeira, Arquivos Temporários de Internet etc.) e confirme a exclusão."
                },
                {
                    "numero": 4,
                    "titulo": "Perfis antigos: a etapa que mais libera espaço",
                    "descricao": "No Explorador de Arquivos, vá até C:\\Usuários. Se o computador tiver muitos usuários criados, entre em contato com a escola. Verifique com a equipe a possibilidade de apagar usuários antigos que não usam mais aquela máquina ou de funcionários que já não trabalham lá. Deletar perfis inativos é o que mais desocupa o HD.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Quem decide é a escola, não você",
                        "texto": "Um perfil pode conter documentos de alguém que ainda usa o computador. Apagar sem confirmar é o erro mais caro desta rotina, porque não tem volta."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Cláudia Ramos",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Vale Verde",
            "cliente_avatar_iniciais": "CR",
            "canal": "WhatsApp GTE + Acesso remoto",
            "canal_icone": "bi-pc-display",
            "tipo_interlocutor": "externo",
            "momento": "Quarta-feira • 14:00",
            "mensagem_inicial": "Boa tarde, GTE! O computador da secretaria está super lento e o Windows avisa que o disco está quase cheio. Ele é usado por várias pessoas aqui, ao longo dos anos. Dá para vocês limparem? Pode acessar remotamente, só avisa antes de mexer nas pastas das pessoas.",
            "contexto_extra": "Quarta-feira, 14h. Você já está conectado por acesso remoto ao computador. O disco C: está com 3% livres.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Ordem da rotina",
                    "cena": {
                        "interlocutor_nome": "Cláudia Ramos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Vale Verde",
                        "interlocutor_iniciais": "CR",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quarta-feira • 14:00",
                        "mensagem": "Boa tarde, GTE! O computador da secretaria está super lento e o Windows avisa que o disco está quase cheio. Ele é usado por várias pessoas aqui, ao longo dos anos. Dá para vocês limparem? Pode acessar remotamente, só avisa antes de mexer nas pastas das pessoas.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · Disco local (C:)",
                        "barras": [
                            {
                                "rotulo": "Disco C:",
                                "percentual": 97,
                                "texto": "3% livres",
                            },
                        ],
                        "legenda": "Aviso do Windows: o disco está quase cheio.",
                    },
                    "situacao": "Qual é a sequência correta das quatro etapas da rotina padrão de limpeza?",
                    "opcoes": [
                        {
                            "texto": "Limpeza de Disco → temporários → perfis antigos → logs, porque a ferramenta nativa do Windows cobre tudo o que for seguro.",
                            "correta": False,
                            "feedback": "Incorreto. A ordem do guia é temporários, logs, Limpeza de Disco e perfis. A Limpeza de Disco não substitui as demais."
                        },
                        {
                            "texto": "Temporários (temp, %temp%, prefetch) → logs do Visualizador de Eventos → Limpeza de Disco → perfis antigos de usuário.",
                            "correta": True,
                            "feedback": "Correto! A ordem vai das ações simples e seguras até a que exige consultar a escola e mais libera espaço."
                        },
                        {
                            "texto": "Logs → perfis antigos → Limpeza de Disco → temporários, para liberar espaço nos logs antes de abrir as pastas de usuários.",
                            "correta": False,
                            "feedback": "Incorreto. A rotina começa pelos temporários (Win + R) e termina nos perfis antigos."
                        },
                        {
                            "texto": "Perfis antigos → temporários → logs → Limpeza de Disco, porque o que mais libera espaço deve vir primeiro.",
                            "correta": False,
                            "feedback": "Incorreto. Apesar de liberar mais espaço, apagar perfis exige contato com a escola e deve ficar por último."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Os três comandos do Executar",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você já está conectado ao computador da secretaria e vai abrir o Executar com Windows + R.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Você abre o Executar com Windows + R. Qual é o procedimento correto?",
                    "opcoes": [
                        {
                            "texto": "Digitar temp, %temp% e prefetch de uma só vez no campo do Executar, separados por vírgula, para abrir as três juntas.",
                            "correta": False,
                            "feedback": "Incorreto. O Executar abre um caminho de cada vez."
                        },
                        {
                            "texto": "Abrir temp, %temp% e prefetch, mas apagar somente os arquivos mais antigos de cada pasta, para não afetar o funcionamento atual.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é selecionar tudo (Ctrl + A) e apagar, pulando apenas o que estiver em uso."
                        },
                        {
                            "texto": "Abrir temp, depois %temp%, depois prefetch, sempre uma pasta de cada vez; em cada uma, Ctrl + A e apagar.",
                            "correta": True,
                            "feedback": "Exato! São três pastas diferentes, abertas uma de cada vez, e cada uma é esvaziada por completo."
                        },
                        {
                            "texto": "Abrir só a pasta %temp%, que é a dos arquivos temporários do usuário, porque as outras duas são do sistema e não podem ser mexidas.",
                            "correta": False,
                            "feedback": "Incorreto. As três pastas fazem parte da rotina: temp, %temp% e prefetch."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Arquivo em uso",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Ao apagar a pasta %temp%, o Windows exibe um aviso de arquivo em uso.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Windows · Excluir pasta %temp%",
                        "linhas": [
                            {
                                "texto": "O arquivo está em uso e não pode ser excluído.",
                                "tipo": "erro",
                            },
                        ],
                    },
                    "situacao": "Ao apagar a pasta %temp%, o Windows exibe o aviso mostrado abaixo. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Encerrar à força os processos do Gerenciador de Tarefas até o arquivo ser liberado, para apagar tudo sem deixar sobras.",
                            "correta": False,
                            "feedback": "Incorreto. Forçar o encerramento de processos pode travar programas da secretaria. O procedimento é pular o arquivo."
                        },
                        {
                            "texto": "Parar a limpeza dessa pasta e reiniciar o computador, para só então tentar de novo com tudo desbloqueado.",
                            "correta": False,
                            "feedback": "Incorreto. Não é preciso interromper. O Windows avisa, você pula e segue com o restante."
                        },
                        {
                            "texto": "Mover o arquivo em uso para outra pasta, para esvaziar a pasta original e concluir a limpeza.",
                            "correta": False,
                            "feedback": "Incorreto. Mover um arquivo em uso também não é possível, e não resolve o problema do espaço."
                        },
                        {
                            "texto": "Ignorar e pular esse arquivo, continuando a exclusão do restante.",
                            "correta": True,
                            "feedback": "Correto! O guia manda pular os arquivos em uso. Eles pertencem a programas abertos e serão apagados depois, em outra limpeza."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Limpando os logs",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você abre o Visualizador de Eventos para limpar os logs.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Visualizador de Eventos",
                        "icone": "bi-journal-text",
                        "titulo": "Logs do Windows",
                        "itens": ["Aplicativo", "Segurança", "Instalação", "Sistema", "Eventos Encaminhados"],
                    },
                    "situacao": "No Visualizador de Eventos, em Logs do Windows, quais logs você limpa e como?",
                    "opcoes": [
                        {
                            "texto": "Aplicativo, Segurança, Instalação e Sistema: em cada um, botão direito > Limpar Log > confirmar apenas em Limpar, sem salvar.",
                            "correta": True,
                            "feedback": "Certo! São as quatro categorias, cada uma limpa sem a necessidade de salvar."
                        },
                        {
                            "texto": "Somente Aplicativo e Sistema, que são os que mais crescem, deixando Segurança e Instalação intactos por cautela.",
                            "correta": False,
                            "feedback": "Incorreto. O guia manda limpar as quatro categorias."
                        },
                        {
                            "texto": "Apagar a pasta Logs do Windows direto no Explorador de Arquivos, que é mais rápido do que limpar um por um.",
                            "correta": False,
                            "feedback": "Incorreto. A limpeza é feita pelo Visualizador de Eventos. Apagar a pasta no Explorador pode corromper o sistema."
                        },
                        {
                            "texto": "As quatro categorias, mas escolhendo “Salvar e Limpar” em cada uma, para ter cópia caso a GTE precise consultar depois.",
                            "correta": False,
                            "feedback": "Incorreto. Não é necessário salvar, e salvar ocuparia justamente o espaço que você quer liberar."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Limpeza de Disco",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você abre a ferramenta Limpeza de Disco.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Qual é o procedimento correto na ferramenta Limpeza de Disco?",
                    "opcoes": [
                        {
                            "texto": "Pular essa ferramenta, porque ela só repete o que já foi feito nos temporários e nos logs, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A Limpeza de Disco é a terceira etapa da rotina e limpa itens que as anteriores não cobrem."
                        },
                        {
                            "texto": "Pesquisar Limpeza de Disco, selecionar a unidade principal (C:), marcar os arquivos que podem ser excluídos (como Lixeira e Arquivos Temporários de Internet) e confirmar.",
                            "correta": True,
                            "feedback": "Correto! É uma ferramenta nativa, e a seleção dos itens é consciente, e não “marcar tudo”."
                        },
                        {
                            "texto": "Marcar absolutamente todas as caixas, inclusive as que o Windows alerta como necessárias, para garantir uma limpeza completa, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Marque os itens que podem ser excluídos, e não tudo cegamente."
                        },
                        {
                            "texto": "Selecionar todas as unidades do computador, incluindo pendrives e unidades de rede, para liberar o máximo de espaço possível, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A unidade correta é a principal, geralmente C:."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Descobrindo os perfis antigos",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Depois das três primeiras etapas, o disco subiu apenas de 3% para 9% livres.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-folder2-open",
                        "titulo": "C:\\Usuários",
                        "barras": [
                            {
                                "rotulo": "Disco C:",
                                "percentual": 91,
                                "texto": "9% livres",
                            },
                        ],
                        "tabela": {
                            "colunas": ["Pasta de usuário", "Última modificação"],
                            "linhas": [
                                ["Pasta com nome que você não reconhece", "—"],
                                ["Pasta com nome que você não reconhece", "—"],
                                [
                                    "Pasta antiga",
                                    {
                                        "texto": "2019",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "Pasta antiga",
                                    {
                                        "texto": "2019",
                                        "cor": "amarelo",
                                    },
                                ],
                                ["... mais 27 pastas", ""],
                            ],
                            "legenda": "Amostra das pastas de usuários",
                        },
                        "legenda": "Há 31 pastas de usuários no total; a tabela mostra uma amostra.",
                    },
                    "situacao": "Depois das três primeiras etapas, o disco só subiu de 3% para 9% livres. Em C:\\Usuários há 31 pastas de usuários (amostra abaixo), algumas com nomes que você não reconhece e outras com datas de 2019. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Deixar os perfis como estão e informar à escola que a limpeza foi concluída, porque o espaço liberado foi suficiente, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. 9% livres ainda é pouco, e o que mais desocupa o HD é justamente a limpeza dos perfis antigos."
                        },
                        {
                            "texto": "Apagar apenas os perfis com datas de 2019 ou anteriores, já que são os mais antigos e dificilmente alguém ainda precisa deles.",
                            "correta": False,
                            "feedback": "Incorreto. A data da pasta não prova que ninguém usa o perfil. Quem confirma é a equipe da escola."
                        },
                        {
                            "texto": "Entrar em contato com a escola, mostrar a lista de usuários e confirmar quais não usam mais a máquina ou são de funcionários que já saíram.",
                            "correta": True,
                            "feedback": "Exato! O guia manda contatar a escola. Os perfis antigos são a maior fonte de espaço, mas a decisão de apagar é deles.",
                            "reacao_cliente": "Posso ver essa lista? Tem gente que nem trabalha mais aqui."
                        },
                        {
                            "texto": "Apagar todos os usuários que você não reconhece, porque são certamente de funcionários antigos e o espaço é prioridade.",
                            "correta": False,
                            "feedback": "Incorreto. Nomes desconhecidos para você podem ser de pessoas que ainda usam a máquina. A confirmação é da escola."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "“Apaga todos, menos o meu”",
                    "cena": {
                        "interlocutor_nome": "Cláudia Ramos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Vale Verde",
                        "interlocutor_iniciais": "CR",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Dessa lista, só o meu e o da diretora ainda usam. Apaga todo o resto.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-folder2-open",
                        "titulo": "C:\\Usuários",
                        "tabela": {
                            "colunas": ["Pasta de usuário", "Situação"],
                            "linhas": [
                                [
                                    "Pasta da Cláudia",
                                    {
                                        "texto": "Em uso",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "Pasta da diretora",
                                    {
                                        "texto": "Em uso",
                                        "cor": "verde",
                                    },
                                ],
                                {
                                    "celulas": [
                                        "Professora_Mari",
                                        {
                                            "texto": "Cláudia disse que a professora Mari usa o computador às sextas",
                                            "cor": "amarelo",
                                        },
                                    ],
                                    "destaque": True,
                                },
                                ["Outras pastas antigas", "—"],
                            ],
                            "legenda": "Pastas citadas na conversa",
                        },
                    },
                    "situacao": "Você reconhece na lista a pasta “Professora_Mari”, e a Cláudia mencionou, no começo da conversa, que a professora Mari usa o computador às sextas. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Não apagar nenhum perfil e encerrar o atendimento, para evitar responsabilidade por qualquer perda de arquivo, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Perfis realmente inativos devem ser apagados, pois é o que mais libera espaço. Basta confirmar com a escola."
                        },
                        {
                            "texto": "Apagar todos, mas fazer um backup antes de cada perfil, para o caso de alguém reclamar depois, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Não é o procedimento do guia, e com disco quase cheio não há espaço para backup. O ponto é confirmar antes de apagar."
                        },
                        {
                            "texto": "Apagar todos os perfis, exceto os da Cláudia e da diretora, porque a escola autorizou formalmente por mensagem, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A autorização foi baseada em uma lista incompleta, e você notou a divergência. Apagar sem confirmar pode perder documentos."
                        },
                        {
                            "texto": "Apontar a divergência antes de apagar: confirmar com a Cláudia se a professora Mari ainda usa a máquina, e só apagar o que ficar claro que não é usado.",
                            "correta": True,
                            "feedback": "Certo! Confirmar a informação antes de uma exclusão irreversível é a postura certa, mesmo com a autorização da escola.",
                            "reacao_cliente": "Verdade, a Mari usa às sextas! Obrigada por avisar, mantenha o perfil dela."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Fechando o atendimento",
                    "cena": {
                        "interlocutor_nome": "Fechamento do atendimento",
                        "interlocutor_cargo": "Registro do que foi feito",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FA",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento do atendimento",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quarta-feira • fim do atendimento",
                        "mensagem": "O disco chegou a 34% livres. O atendimento foi feito por acesso remoto, a pedido pelo WhatsApp, sem chamado no GLPI.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Resumo do atendimento",
                        "subtitulo": "EMEF Vale Verde",
                        "campos": [
                            {
                                "rotulo": "Disco C:",
                                "valor": "34% livres",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "Canal do pedido",
                                "valor": "WhatsApp",
                            },
                            {
                                "rotulo": "Forma de atendimento",
                                "valor": "Acesso remoto",
                            },
                            {
                                "rotulo": "Chamado no GLPI",
                                "valor": "Nenhum",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Disco com 34% livres e o atendimento foi feito por acesso remoto, a pedido pelo WhatsApp, sem chamado no GLPI. O que ainda precisa ser feito?",
                    "opcoes": [
                        {
                            "texto": "Registrar a ação no Formulário de Assessoramento (como atendimento sem chamado) e lançar na Agenda do Setor o que foi executado.",
                            "correta": True,
                            "feedback": "Correto! Sem chamado, o registro é no Formulário de Assessoramento, e a Agenda do Setor completa o diário do dia.",
                            "reacao_cliente": "Ficou perfeito, o computador está rápido. Obrigada, equipe!"
                        },
                        {
                            "texto": "Abrir um chamado no GLPI e fechar na hora com os 7 passos, em nome da Cláudia, para ficar tudo no sistema, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Sem chamado, o registro é no Formulário de Assessoramento."
                        },
                        {
                            "texto": "Nada: como o problema foi resolvido e a escola agradeceu, o atendimento está concluído, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Atendimento sem chamado exige registro no formulário, para o trabalho ser contabilizado."
                        },
                        {
                            "texto": "Enviar à escola um relatório por e-mail com as quatro etapas, e dispensar o registro interno, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O retorno à escola não substitui o registro interno no Formulário de Assessoramento e na Agenda."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "inserir-pc-dominio",
        "numero": 9,
        "titulo": "Identificação e Ingresso de PCs no Domínio",
        "subtitulo": "Prefixos 08-D, 08-N e 08-O, plaqueta de patrimônio e o plano B pelo endereço físico (MAC): como nomear a máquina antes de ela entrar na rede.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-pc-display-horizontal",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "15 min",
        "resumo": "Nomear corretamente cada equipamento antes de inseri-lo no domínio: patrimônio quando há plaqueta, seis primeiros caracteres do endereço físico quando não há. Inclui um aviso honesto: a etapa técnica de ingresso ainda não está no guia.",
        "tags": ["domínio", "patrimônio", "08-D", "08-N", "08-O", "endereço físico", "mac", "ipconfig", "plaqueta"],
        "guia": {
            "objetivo": "Identificar o tipo do equipamento, escolher o prefixo correto, usar o patrimônio como base do nome quando houver plaqueta e, quando não houver, obter o endereço físico pelo CMD para compor a identificação provisória.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Antes de inserir no domínio: o equipamento tem plaqueta?",
                    "descricao": "Verifique se o computador possui etiqueta de patrimônio. Se possuir, o número do patrimônio é utilizado como padrão para compor o nome do equipamento, conforme o procedimento adotado. O prefixo do nome depende do tipo do equipamento.",
                    "itens": ["08-D: CPU", "08-N: Notebook", "08-O: Outros"]
                },
                {
                    "numero": 2,
                    "titulo": "Computador sem patrimônio: identificação provisória pelo endereço físico",
                    "descricao": "Sem plaqueta, siga as etapas: abra o Prompt de Comando (CMD); digite ipconfig /all e pressione Enter; localize o adaptador de rede em uso e procure o campo Endereço Físico; use os 6 primeiros caracteres do endereço físico como identificação provisória, seguindo o padrão correspondente ao tipo de equipamento.",
                    "snippet": {
                        "titulo": "Comando para obter o endereço físico",
                        "linguagem": "CMD",
                        "codigo": "ipconfig /all"
                    },
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Exemplo do guia",
                        "texto": "Se o endereço físico for A0-D3-C1-6A-50-66, a identificação provisória usa A0-D3-C1."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "O que este guia ainda não cobre",
                    "descricao": "A parte do procedimento que descreve o ingresso propriamente dito no domínio ainda está marcada como “a completar” no Guia Prático. Enquanto isso, não improvise: peça o passo a passo a um técnico ou à assessora, e sugira que ele seja incluído no guia.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Não há atalho inventado aqui",
                        "texto": "Se o procedimento não está documentado, a resposta certa é perguntar a quem sabe, e não “lembrar de como foi na outra vez”."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Fábio Nunes",
            "cliente_cargo": "Coordenador Administrativo",
            "cliente_unidade": "EMEF Rio Branco",
            "cliente_avatar_iniciais": "FN",
            "canal": "Balcão da Oficina GTE",
            "canal_icone": "bi-pc-display-horizontal",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira • 10:00",
            "mensagem_inicial": "Bom dia! Estamos remanejando três equipamentos para a nossa escola nova: uma CPU com plaqueta, um notebook que está sem a etiqueta (soltou na viagem) e um computador “all-in-one” que veio com o patrimônio no próprio gabinete. Precisam entrar no domínio hoje, para os professores logarem amanhã.",
            "contexto_extra": "Quinta-feira, 10h. Os três equipamentos estão em cima da bancada, ligados. Você tem o Guia Prático aberto na seção de domínio.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Escolhendo o prefixo",
                    "cena": {
                        "interlocutor_nome": "Fábio Nunes",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "EMEF Rio Branco",
                        "interlocutor_iniciais": "FN",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Quinta-feira • 10:00",
                        "mensagem": "Bom dia! Estamos remanejando três equipamentos para a nossa escola nova: uma CPU com plaqueta, um notebook que está sem a etiqueta (soltou na viagem) e um computador “all-in-one” que veio com o patrimônio no próprio gabinete. Precisam entrar no domínio hoje, para os professores logarem amanhã.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Equipamentos na bancada",
                        "subtitulo": "Remanejados para a escola nova",
                        "tabela": {
                            "colunas": ["", "Equipamento", "Identificação física"],
                            "linhas": [
                                [
                                    "(A)",
                                    "CPU",
                                    {
                                        "texto": "Com plaqueta",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "(B)",
                                    "Notebook",
                                    {
                                        "texto": "Sem etiqueta (soltou na viagem)",
                                        "cor": "vermelho",
                                    },
                                ],
                                [
                                    "(C)",
                                    "Computador all-in-one",
                                    {
                                        "texto": "Patrimônio no próprio gabinete",
                                        "cor": "verde",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Para cada um dos três equipamentos, qual é o prefixo de identificação correto? (A) a CPU com plaqueta; (B) o notebook sem etiqueta; (C) o all-in-one com patrimônio.",
                    "opcoes": [
                        {
                            "texto": "(A) 08-D; (B) 08-N; (C) 08-O, porque não é nem CPU avulsa nem notebook.",
                            "correta": True,
                            "feedback": "Correto! CPU é 08-D, notebook é 08-N, e o que não for nenhum dos dois entra em 08-O (Outros).",
                            "reacao_cliente": "Ótimo. Pode ir me explicando enquanto vai identificando?"
                        },
                        {
                            "texto": "(A) 08-D; (B) 08-N; (C) 08-D, porque o prefixo depende de ele ter ou não patrimônio, e não do tipo do equipamento.",
                            "correta": False,
                            "feedback": "Incorreto. O prefixo depende do tipo do equipamento. O patrimônio entra como base do nome, mas não muda o prefixo."
                        },
                        {
                            "texto": "(A) 08-D; (B) 08-O; (C) 08-D, porque o all-in-one tem a CPU embutida no gabinete.",
                            "correta": False,
                            "feedback": "Incorreto. O notebook tem prefixo próprio (08-N). O all-in-one, por não ser CPU avulsa, entra em 08-O."
                        },
                        {
                            "texto": "(A) 08-N; (B) 08-N; (C) 08-O, porque ambos computadores portáteis usam o mesmo padrão.",
                            "correta": False,
                            "feedback": "Incorreto. A CPU é 08-D. O prefixo 08-N é apenas para notebooks."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Quando existe plaqueta",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Guia Prático · domínio",
                        "canal_icone": "bi-book",
                        "momento": "Quinta-feira • 10:10",
                        "mensagem": "A CPU e o all-in-one têm plaqueta de patrimônio.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para a CPU e o all-in-one, que têm plaqueta, como você define a base do nome do equipamento?",
                    "opcoes": [
                        {
                            "texto": "Usando o endereço físico, que é único para cada placa de rede, e portanto é mais confiável do que a plaqueta.",
                            "correta": False,
                            "feedback": "Incorreto. O endereço físico é o plano B, para equipamentos sem patrimônio."
                        },
                        {
                            "texto": "Usando o número do patrimônio como padrão para compor o nome, com o prefixo do tipo correspondente.",
                            "correta": True,
                            "feedback": "Certo! Com plaqueta, o patrimônio é a base do nome, e é ele que liga o computador ao inventário."
                        },
                        {
                            "texto": "Escolhendo um nome livre que a escola preferir, desde que comece com o prefixo certo, para facilitar a identificação local.",
                            "correta": False,
                            "feedback": "Incorreto. O nome é padronizado a partir do patrimônio. Nomes livres quebram a identificação da rede."
                        },
                        {
                            "texto": "Usando o nome do usuário principal do computador, com o prefixo, porque é assim que a escola reconhece a máquina.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do equipamento segue o patrimônio, e não o usuário, que pode mudar."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Notebook sem plaqueta: obtendo o endereço físico",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Guia Prático · domínio",
                        "canal_icone": "bi-book",
                        "momento": "Quinta-feira • 10:20",
                        "mensagem": "O notebook está sem etiqueta, e você precisa de uma informação do próprio equipamento para a identificação provisória.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "O notebook está sem etiqueta. Como você obtém a informação para a identificação provisória?",
                    "opcoes": [
                        {
                            "texto": "Procurar na caixa do notebook o número de série e usá-lo para compor a identificação, já que equivale a uma plaqueta.",
                            "correta": False,
                            "feedback": "Incorreto. O número de série não é o padrão. A identificação provisória vem do endereço físico."
                        },
                        {
                            "texto": "Abrir o CMD e digitar ipconfig, sem /all, que já mostra o endereço físico de todos os adaptadores.",
                            "correta": False,
                            "feedback": "Incorreto. O ipconfig simples mostra o endereço IP, mas não o Endereço Físico. É preciso o ipconfig /all."
                        },
                        {
                            "texto": "Abrir o CMD, digitar ipconfig /all, achar o adaptador de rede em uso e anotar o campo Endereço Físico.",
                            "correta": True,
                            "feedback": "Exato! É a sequência do guia."
                        },
                        {
                            "texto": "Abrir as Configurações do Windows, em Sistema > Sobre, e copiar o nome do dispositivo como identificação provisória.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do dispositivo não é o endereço físico. O guia pede o campo Endereço Físico do CMD."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Qual adaptador?",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Prompt de Comando",
                        "canal_icone": "bi-terminal",
                        "momento": "Quinta-feira • 10:30",
                        "mensagem": "O comando mostra três adaptadores: Ethernet (desconectado), Wi-Fi (conectado) e um adaptador virtual de VPN.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Prompt de Comando · notebook sem etiqueta",
                        "linhas": [
                            {
                                "texto": "C:\\Users\\suporte>ipconfig /all",
                                "tipo": "prompt",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador Ethernet Ethernet:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : mídia desconectada",
                                "tipo": "aviso",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : 3C-52-82-11-A0-4D",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador de Rede sem Fio Wi-Fi:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : conectado",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : B4-7C-9A-21-5E-F0",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador Ethernet VPN Virtual:",
                            },
                            {
                                "texto": "   Descrição . . . . . . . . . . . . . . . : Adaptador virtual de VPN",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : 00-FF-1B-6D-2A-90",
                            },
                        ],
                        "legenda": "Endereços de exemplo para o treinamento; o do Wi-Fi vem do enunciado.",
                    },
                    "situacao": "O ipconfig /all mostra três adaptadores: Ethernet (desconectado), Wi-Fi (conectado) e um adaptador virtual de VPN. Qual endereço físico usar?",
                    "opcoes": [
                        {
                            "texto": "Os três, juntos, para ter certeza de que a identificação cobre qualquer tipo de conexão.",
                            "correta": False,
                            "feedback": "Incorreto. A identificação provisória usa um único endereço físico, o do adaptador em uso."
                        },
                        {
                            "texto": "O do adaptador virtual de VPN, porque é sempre o primeiro que aparece na lista do ipconfig /all.",
                            "correta": False,
                            "feedback": "Incorreto. A ordem da lista não é critério, e o adaptador virtual não é o físico em uso."
                        },
                        {
                            "texto": "O do adaptador Ethernet, porque a conexão por cabo é a que o notebook usará em definitivo.",
                            "correta": False,
                            "feedback": "Incorreto. O guia pede o adaptador em uso. O Ethernet está desconectado."
                        },
                        {
                            "texto": "O do adaptador de rede em uso, o do Wi-Fi conectado.",
                            "correta": True,
                            "feedback": "Correto! O guia diz “o adaptador de rede em uso”. Os outros não representam o que o notebook está usando."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Compondo a identificação provisória",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Prompt de Comando",
                        "canal_icone": "bi-terminal",
                        "momento": "Quinta-feira • 10:35",
                        "mensagem": "O adaptador Wi-Fi mostra o Endereço Físico B4-7C-9A-21-5E-F0.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Prompt de Comando · adaptador Wi-Fi",
                        "linhas": [
                            {
                                "texto": "Adaptador de Rede sem Fio Wi-Fi:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : conectado",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : B4-7C-9A-21-5E-F0",
                                "tipo": "destaque",
                            },
                        ],
                    },
                    "situacao": "O adaptador Wi-Fi mostra o Endereço Físico B4-7C-9A-21-5E-F0. Qual é a parte que compõe a identificação provisória do notebook?",
                    "opcoes": [
                        {
                            "texto": "Os 6 primeiros caracteres: B4-7C-9A, combinados com o prefixo 08-N do notebook.",
                            "correta": True,
                            "feedback": "Perfeito! Seguindo o exemplo do guia (A0-D3-C1-6A-50-66 vira A0-D3-C1), você usa os primeiros 6 caracteres, e o prefixo 08-N pelo tipo."
                        },
                        {
                            "texto": "Os 6 primeiros caracteres: B4-7C-9A, mas com o prefixo 08-D, porque o notebook também é um computador.",
                            "correta": False,
                            "feedback": "Incorreto. Notebook é 08-N. O prefixo 08-D é para CPU."
                        },
                        {
                            "texto": "O endereço físico completo, B4-7C-9A-21-5E-F0, com o prefixo 08-N, porque identifica o equipamento sem ambiguidades.",
                            "correta": False,
                            "feedback": "Incorreto. A identificação provisória usa só os 6 primeiros caracteres."
                        },
                        {
                            "texto": "Os 6 últimos caracteres: 21-5E-F0, combinados com 08-N, porque é a parte que mais varia entre placas.",
                            "correta": False,
                            "feedback": "Incorreto. O guia usa os 6 primeiros caracteres, como no exemplo A0-D3-C1."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "O passo que o guia ainda não descreve",
                    "cena": {
                        "interlocutor_nome": "Fábio Nunes",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "EMEF Rio Branco",
                        "interlocutor_iniciais": "FN",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Quinta-feira • 10:50",
                        "mensagem": "E agora, o que se faz para entrar no domínio? Me explica rapidinho.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Guia Prático · seção de domínio",
                        "subtitulo": "Conforme está escrito hoje",
                        "itens": [
                            {
                                "codigo": "08-D",
                                "texto": "CPU",
                            },
                            {
                                "codigo": "08-N",
                                "texto": "Notebook",
                            },
                            {
                                "codigo": "08-O",
                                "texto": "Outros",
                            },
                            {
                                "texto": "Como entrar no domínio: parte do procedimento ainda marcada para ser completada",
                                "destaque": True,
                            },
                        ],
                    },
                    "situacao": "Com os três equipamentos identificados, Fábio quer saber o que se faz para entrar no domínio. Você abre o Guia Prático e vê que essa parte do procedimento está marcada para ser completada (seção abaixo). O que faz?",
                    "opcoes": [
                        {
                            "texto": "Seguir o que você lembra de ter visto em outra máquina e inserir os três computadores, para cumprir o prazo de amanhã, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Inserir máquinas no domínio por memória pode gerar nomes duplicados e problemas de permissões, difíceis de desfazer."
                        },
                        {
                            "texto": "Admitir que o passo a passo de ingresso ainda não está documentado, pedir a orientação de um técnico ou da assessora e sugerir que o guia seja completado, sem improvisar.",
                            "correta": True,
                            "feedback": "Correto! Quando o procedimento não está documentado, a resposta certa é consultar quem sabe, e não arriscar no domínio da Prefeitura.",
                            "reacao_cliente": "Tudo bem, prefiro esperar o técnico confirmar."
                        },
                        {
                            "texto": "Dizer ao Fábio que a escola pode inserir sozinha os computadores no domínio, com as credenciais da diretora, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. As credenciais e o ingresso no domínio são responsabilidade da GTE. Delegar para a escola cria risco de segurança."
                        },
                        {
                            "texto": "Procurar um tutorial na internet sobre como inserir um PC no domínio do Windows e seguir à risca, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O domínio da Prefeitura tem regras próprias. Tutoriais genéricos não valem para o ambiente da GTE."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "armazenamento-email-auxiliar",
        "numero": 10,
        "titulo": "Armazenamento de E-mail & E-mail Auxiliar (@prof)",
        "subtitulo": "E-mail institucional cheio: diagnosticar o que ocupa espaço, limpar com a escola, criar o e-mail auxiliar no Admin Console, transferir, esvaziar lixeiras e validar com um teste real.",
        "categoria": "Contas & E-mail",
        "icone": "bi-envelope-paper",
        "nivel": "Nível 3 • Crítico / Alta Complexidade",
        "tempo_estimado": "25 min",
        "resumo": "O atendimento mais delicado de contas: mexer em arquivos de uma escola sem apagar o que não pode, criar a conta @prof, transferir propriedade, esvaziar lixeiras (onde o espaço realmente volta) e orientar o uso correto das duas contas.",
        "tags": ["e-mail institucional", "armazenamento", "@prof", "admin console", "drive", "lixeira", "gmail", "e-mail auxiliar"],
        "guia": {
            "objetivo": "Restabelecer o envio e recebimento de uma escola com o e-mail cheio, limpando junto com o solicitante, recorrendo ao e-mail auxiliar @prof quando não for possível apagar e validando o resultado antes de encerrar.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Receber o pedido e investigar junto com o solicitante",
                    "descricao": "Quando o e-mail institucional da escola fica sem espaço, é impossível enviar e receber mensagens, o que prejudica atividades da escola. Quando uma escola pedir aumento de capacidade ou liberação de espaço: sempre que possível, solicite a formalização do pedido pelo e-mail institucional; peça ao solicitante que acesse o e-mail no computador; acesse o computador remotamente; e analise com ele a causa do armazenamento cheio.",
                    "itens": [
                        "Motivos comuns: fotos e vídeos no Drive, lixeira cheia (Drive e Gmail) e rascunhos de e-mail com anexos.",
                        "Limpe o que for possível junto com o solicitante, de preferência a pessoa que recebe e envia e-mails na escola."
                    ]
                },
                {
                    "numero": 2,
                    "titulo": "Quando não dá para apagar: o e-mail auxiliar",
                    "descricao": "Haverá cenários em que não é possível apagar documentos, fotos ou vídeos. Nesses casos, cria-se um e-mail auxiliar no admin.google.com (Admin Console) com o mesmo nome do e-mail institucional, porém com o endereço @prof.serra.es.gov.br. O e-mail auxiliar é apenas para uso interno da escola.",
                    "snippet": {
                        "titulo": "Exemplo oficial: conta principal x auxiliar",
                        "linguagem": "Padrão Google Workspace",
                        "codigo": """E-mail institucional (comunicação): emeffeurosa@serra.es.gov.br
E-mail auxiliar (repositório):      emeffeurosa@prof.serra.es.gov.br"""
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Transferência e liberação de espaço",
                    "descricao": "Compartilhe as pastas ou arquivos pesados do Drive da conta principal com o e-mail auxiliar e transfira a propriedade (ou baixe e envie novamente). Depois, exclua os originais da conta principal somente após confirmar que estão na conta auxiliar. Em seguida, esvazie a Lixeira do Drive e a Lixeira do Gmail da conta principal: o armazenamento só é liberado após a exclusão definitiva. Exclua também rascunhos antigos com anexos pesados.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Apagou e o espaço não voltou?",
                        "texto": "Quase sempre é a lixeira. O item excluído continua ocupando espaço até ser eliminado definitivamente do Drive e do Gmail."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Validação e orientação final",
                    "descricao": "Acesse a página de armazenamento da conta principal e confirme que o uso total caiu a um nível seguro. Faça um e-mail de teste para garantir que o fluxo de mensagens foi restabelecido. Oriente o responsável: toda comunicação externa da escola (comunidade, secretaria, fornecedores) continua sendo feita pelo e-mail oficial (@serra.es.gov.br); o e-mail auxiliar fica logado no navegador apenas como repositório interno de arquivos e mídias.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Duas contas, dois papéis",
                        "texto": "A conta principal comunica. A auxiliar guarda. Misturar os papéis cria problema de comunicação e de identidade da escola."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Teresa Campos",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Feu Rosa",
            "cliente_avatar_iniciais": "TC",
            "canal": "WhatsApp GTE (e-mail cheio)",
            "canal_icone": "bi-envelope-paper",
            "tipo_interlocutor": "externo",
            "momento": "Terça-feira • 09:30",
            "mensagem_inicial": "Socorro! O e-mail da escola parou. Apareceu que está sem espaço e já não recebo nem mando nada. Tenho um ofício para enviar hoje para a SEDU, e não estou conseguindo nem responder as famílias. Dá para vocês aumentarem o espaço? Não podemos perder nenhuma foto de evento, a diretora é muito apegada a isso.",
            "contexto_extra": "Terça-feira, 09h30. O e-mail institucional da EMEF Feu Rosa está cheio. A secretária é a pessoa que cuida da caixa de entrada da escola.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Formalizar o pedido?",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • 09:30",
                        "mensagem": "Socorro! O e-mail da escola parou. Apareceu que está sem espaço e já não recebo nem mando nada. Tenho um ofício para enviar hoje para a SEDU, e não estou conseguindo nem responder as famílias. Dá para vocês aumentarem o espaço? Não podemos perder nenhuma foto de evento, a diretora é muito apegada a isso.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Gmail",
                        "icone": "bi-envelope-paper",
                        "titulo": "Caixa institucional da EMEF Feu Rosa",
                        "badge": {
                            "texto": "Sem espaço: não envia nem recebe",
                            "cor": "vermelho",
                        },
                        "campos": [
                            {
                                "rotulo": "Conta",
                                "valor": "emeffeurosa@serra.es.gov.br",
                                "mono": True,
                            },
                        ],
                    },
                    "situacao": "O guia diz que, sempre que possível, o pedido deve ser formalizado pelo e-mail institucional. Mas o e-mail da escola está cheio e não envia nada. Como você procede?",
                    "opcoes": [
                        {
                            "texto": "Ignorar a formalização e não registrar o pedido em lugar nenhum, porque o problema é emergencial, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A urgência não dispensa registro. O atendimento será lançado como qualquer outro, mesmo sem a formalização por e-mail."
                        },
                        {
                            "texto": "Pedir à secretária que envie o pedido por um e-mail pessoal dela, para registrar a formalização antes do atendimento, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Usar e-mail pessoal para formalizar pedido institucional não é o procedimento. Basta registrar o pedido pelo canal em que ele chegou."
                        },
                        {
                            "texto": "Exigir que a escola envie o pedido pelo e-mail institucional antes de qualquer ação, porque a formalização é obrigatória, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. É um “sempre que possível”, e o e-mail cheio impede o envio. Exigir a formalização aqui é um beco sem saída."
                        },
                        {
                            "texto": "Perceber que, neste caso, não é possível formalizar pelo e-mail institucional e seguir o atendimento pelo WhatsApp, registrando o pedido normalmente.",
                            "correta": True,
                            "feedback": "Certo! “Sempre que possível” é a chave. Com o e-mail cheio, exigir o e-mail impediria o atendimento de um problema urgente.",
                            "reacao_cliente": "Obrigada por já começar. Estou na frente do computador."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Quem faz a limpeza",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Podem entrar no computador e apagar o que quiserem, eu confio em vocês.",
                    },
                    "situacao": "Teresa autoriza que vocês entrem no computador e apaguem o que quiserem. Qual é a melhor condução?",
                    "opcoes": [
                        {
                            "texto": "Pedir que ela acesse o e-mail no computador e acompanhe a limpeza por acesso remoto, apagando junto com você o que for possível.",
                            "correta": True,
                            "feedback": "Correto! O procedimento é analisar a causa e limpar junto com o solicitante, preferencialmente a pessoa que recebe e envia e-mails na escola."
                        },
                        {
                            "texto": "Recusar o acesso remoto, pedindo que a própria escola apague os itens e avise quando terminar, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O guia prevê acessar o computador remotamente e analisar a causa junto com o solicitante."
                        },
                        {
                            "texto": "Pedir que a diretora faça a limpeza completa, porque é ela quem decide sobre as fotos dos eventos, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O preferível é a pessoa que recebe e envia e-mails na escola, no caso a secretária. Decisões sobre o que guardar são conversadas durante a limpeza."
                        },
                        {
                            "texto": "Aceitar a autorização e apagar sozinho tudo o que parecer lixo, para agilizar, já que ela já autorizou, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Você não sabe o que a escola considera importante. A limpeza é feita junto com quem conhece a caixa."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Analisando o que ocupa espaço",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "Acesso remoto + WhatsApp",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Você analisa o armazenamento com a Teresa acompanhando.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · o que ocupa espaço",
                        "tabela": {
                            "colunas": ["Item", "Tamanho", "Onde está"],
                            "linhas": [
                                ["Fotos e vídeos de eventos", "11 GB", "Drive"],
                                ["Lixeira do Drive", "3 GB", "Drive"],
                                ["Lixeira do Gmail", "2 GB", "Gmail"],
                                ["Rascunhos antigos com anexos pesados", "1,5 GB", "Gmail"],
                            ],
                        },
                    },
                    "situacao": "Com a Teresa acompanhando, você analisa o armazenamento (quadro abaixo). Qual é a conduta mais adequada para o que dá para apagar?",
                    "opcoes": [
                        {
                            "texto": "Não apagar nada e criar logo o e-mail auxiliar, para evitar qualquer risco de perda, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail auxiliar é para quando não é possível apagar. Lixeira e rascunhos antigos podem ser limpos primeiro."
                        },
                        {
                            "texto": "Esvaziar as lixeiras e apagar os rascunhos antigos com anexos junto com a Teresa; as fotos e vídeos de eventos não são apagados, pois a escola quer mantê-los.",
                            "correta": True,
                            "feedback": "Exato! Lixeiras e rascunhos antigos são limpeza segura, e as fotos dependem da decisão da escola. Elas irão para o e-mail auxiliar, se necessário.",
                            "reacao_cliente": "Pode esvaziar as lixeiras e os rascunhos, mas as fotos precisam ficar."
                        },
                        {
                            "texto": "Esvaziar apenas as lixeiras e parar, porque rascunhos com anexos são sempre importantes para a secretaria, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Rascunhos antigos com anexos pesados fazem parte dos motivos comuns e podem ser apagados junto com a pessoa que recebe os e-mails."
                        },
                        {
                            "texto": "Apagar as fotos e vídeos, porque são a maior parte do espaço, e orientar a escola a baixar um backup depois, em outro lugar, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A escola pediu para manter as fotos. A limpeza não pode ser feita às custas de arquivos que ela quer guardar."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Criando o e-mail auxiliar",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Mesmo após esvaziar as lixeiras e os rascunhos, o espaço continua crítico por causa das fotos e vídeos de eventos.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Conta institucional",
                        "campos": [
                            {
                                "rotulo": "E-mail institucional",
                                "valor": "emeffeurosa@serra.es.gov.br",
                                "mono": True,
                            },
                            {
                                "rotulo": "Situação do espaço",
                                "valor": "Crítico (fotos e vídeos de eventos)",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Mesmo após esvaziar as lixeiras e os rascunhos, o espaço continua crítico, por causa das fotos e vídeos de eventos. Como criar o e-mail auxiliar da EMEF Feu Rosa, cujo e-mail institucional é emeffeurosa@serra.es.gov.br?",
                    "opcoes": [
                        {
                            "texto": "Criar emeffeurosa@prof.serra.es.gov.br no Admin Console e informar à escola que ele deve ser usado também para enviar e receber ofícios.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail auxiliar é apenas para uso interno da escola, como repositório."
                        },
                        {
                            "texto": "Pedir que a secretária crie uma conta gratuita de e-mail no Google, para ser usada como repositório, e depois informe à GTE.",
                            "correta": False,
                            "feedback": "Incorreto. A conta auxiliar é criada pela GTE no Admin Console e permanece sob a gestão da Prefeitura."
                        },
                        {
                            "texto": "No Admin Console (admin.google.com), criar emeffeurosa@prof.serra.es.gov.br: o mesmo nome do institucional, mudando apenas o domínio para @prof.",
                            "correta": True,
                            "feedback": "Correto! É o padrão oficial do guia: mesmo nome, domínio @prof.serra.es.gov.br."
                        },
                        {
                            "texto": "Criar emeffeurosa2@serra.es.gov.br, no mesmo domínio da conta principal, para manter a identidade da escola, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O auxiliar usa o domínio @prof.serra.es.gov.br e o mesmo nome do institucional."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Transferindo os arquivos",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "A conta auxiliar existe e é preciso mover o que está pesado da conta principal.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Qual é a ordem correta para mover o que está pesado na conta principal?",
                    "opcoes": [
                        {
                            "texto": "Baixar tudo para o computador da secretaria e apagar da conta principal, deixando a conta auxiliar só para o futuro, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O destino é a conta auxiliar. Guardar em um computador local expõe os arquivos a perdas."
                        },
                        {
                            "texto": "Excluir as fotos e vídeos da conta principal e depois enviá-los para a conta auxiliar a partir da lixeira, para ganhar tempo, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Excluir antes de confirmar a cópia é arriscado. Se algo falhar, arquivos da escola se perdem."
                        },
                        {
                            "texto": "Compartilhar as pastas com a conta auxiliar e excluir os originais em seguida, já que o compartilhamento garante o acesso, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Compartilhar não move os arquivos: a propriedade continua na conta principal. É preciso transferir (ou baixar e reenviar)."
                        },
                        {
                            "texto": "Compartilhar as pastas pesadas do Drive da conta principal com o e-mail auxiliar, transferir a propriedade (ou baixar e reenviar), confirmar que está tudo na conta auxiliar e só então excluir os originais.",
                            "correta": True,
                            "feedback": "Perfeito! A confirmação antes da exclusão é o ponto que protege a escola.",
                            "reacao_cliente": "Conferi na conta nova e estão todas as fotos."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "O espaço que não volta",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "Você apagou as fotos e o uso continua quase o mesmo. Estou preocupada.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · depois da exclusão",
                        "campos": [
                            {
                                "rotulo": "Excluído da conta principal",
                                "valor": "11 GB de fotos (cópia confirmada na auxiliar)",
                                "largo": True,
                            },
                            {
                                "rotulo": "Uso mostrado na página",
                                "valor": "Quase o mesmo de antes",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Você excluiu 11 GB de fotos da conta principal, depois de confirmar a cópia na auxiliar, mas a página de armazenamento continua mostrando quase o mesmo uso (tela abaixo). A Teresa se preocupa. Qual é a explicação e o procedimento?",
                    "opcoes": [
                        {
                            "texto": "O armazenamento só é liberado após a exclusão definitiva: esvaziar a Lixeira do Drive e a Lixeira do Gmail da conta principal e, se houver, apagar rascunhos antigos com anexos pesados.",
                            "correta": True,
                            "feedback": "Correto! O item enviado para a lixeira continua ocupando espaço até ser eliminado de vez."
                        },
                        {
                            "texto": "A exclusão falhou porque o arquivo é grande demais, e é preciso excluir novamente em partes menores, com acesso remoto, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A exclusão não falhou. Os arquivos estão na lixeira e continuam ocupando espaço."
                        },
                        {
                            "texto": "O Google leva até 30 dias para atualizar o contador de armazenamento, então basta esperar e conferir depois, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O contador não demora esse tempo. O espaço volta quando a lixeira é esvaziada."
                        },
                        {
                            "texto": "A conta auxiliar herdou o espaço da principal, o que explica o contador igual, e é preciso pedir ao Google que o separe, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. As contas têm armazenamento separado. O espaço da principal volta ao esvaziar as lixeiras."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Validando",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "A lixeira foi esvaziada e falta validar antes de encerrar.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A lixeira foi esvaziada. Como você valida antes de encerrar?",
                    "opcoes": [
                        {
                            "texto": "Pedir à secretária que acompanhe por três dias e abra novo chamado se o problema voltar, sem validar agora, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A validação é feita no mesmo atendimento, antes de encerrar."
                        },
                        {
                            "texto": "Abrir a página de armazenamento da conta principal para confirmar que o uso caiu a nível seguro e enviar um e-mail de teste para garantir que o fluxo de mensagens voltou.",
                            "correta": True,
                            "feedback": "Exato! A validação tem duas partes: o número do armazenamento e o teste real de envio e recebimento.",
                            "reacao_cliente": "Recebi o seu teste! Já consegui responder as famílias."
                        },
                        {
                            "texto": "Confirmar apenas que o contador de armazenamento caiu, porque se há espaço, o e-mail volta a funcionar sozinho, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Só o teste real de envio e recebimento comprova que o fluxo foi restabelecido."
                        },
                        {
                            "texto": "Enviar o e-mail de teste e encerrar, porque se a mensagem foi entregue o armazenamento está obviamente liberado, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Um e-mail pode ser enviado com pouco espaço sobrando. A página de armazenamento confirma se o nível é seguro."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "O uso da conta auxiliar",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "Que ótimo, essa conta nova tem muito espaço! Posso usar para mandar os ofícios e as circulares para as famílias?",
                    },
                    "situacao": "Teresa gostou da conta auxiliar e pergunta se pode usá-la para enviar ofícios e circulares às famílias. O que você orienta?",
                    "opcoes": [
                        {
                            "texto": "Que ela deve compartilhar a senha da conta auxiliar com todos os professores, para que guardem arquivos nela, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A conta auxiliar é um repositório interno controlado. Distribuir a senha cria um ponto de risco."
                        },
                        {
                            "texto": "Que sim, pode usar para as comunicações com as famílias, desde que continue enviando os ofícios à SEDU pela conta oficial, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O auxiliar é apenas de uso interno, e não deve ser usado para comunicação externa de nenhum tipo."
                        },
                        {
                            "texto": "Que não: toda comunicação externa (famílias, secretaria, fornecedores) continua pelo e-mail oficial @serra.es.gov.br, e o auxiliar fica logado no navegador apenas como repositório interno de arquivos e mídias.",
                            "correta": True,
                            "feedback": "Correto! Cada conta tem seu papel. Misturar causaria problemas de identidade e voltaria a encher a conta principal.",
                            "reacao_cliente": "Entendi, a conta nova é o armário. A oficial continua sendo a que fala pela escola."
                        },
                        {
                            "texto": "Que sim, e que a conta oficial pode ficar só para receber, já que o espaço da auxiliar é maior, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A comunicação externa continua toda pelo e-mail oficial, enviando e recebendo."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "A sequência completa",
                    "cena": {
                        "interlocutor_nome": "Fechamento do atendimento",
                        "interlocutor_cargo": "Registro do que foi feito",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FA",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento do atendimento",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Terça-feira • fim do atendimento",
                        "mensagem": "Você revisa o atendimento completo, do pedido à orientação final.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para fechar, qual é a ordem completa do atendimento, do pedido à orientação?",
                    "opcoes": [
                        {
                            "texto": "Analisar a causa → limpar o possível → esvaziar lixeiras → orientar sobre o uso das duas contas → validar → criar o auxiliar.",
                            "correta": False,
                            "feedback": "Incorreto. A validação e a orientação vêm depois da criação e da transferência, no fechamento."
                        },
                        {
                            "texto": "Criar o auxiliar → excluir os originais → transferir os arquivos → esvaziar lixeiras → validar → orientar sobre o uso das duas contas.",
                            "correta": False,
                            "feedback": "Incorreto. A exclusão dos originais só acontece depois da transferência confirmada."
                        },
                        {
                            "texto": "Acessar remotamente → criar o auxiliar → limpar o possível → transferir → validar → esvaziar lixeiras no fim.",
                            "correta": False,
                            "feedback": "Incorreto. A limpeza do que é possível vem antes da criação do auxiliar, e a lixeira é esvaziada antes da validação."
                        },
                        {
                            "texto": "Acessar remotamente com a secretária → analisar a causa → limpar o possível (lixeiras, rascunhos) → criar o auxiliar @prof e transferir o que não dá para apagar → excluir os originais e esvaziar lixeiras → validar (armazenamento e e-mail de teste) → orientar sobre o uso das duas contas.",
                            "correta": True,
                            "feedback": "Excelente! Você percorreu o atendimento mais delicado de contas, na ordem certa.",
                            "reacao_cliente": "Perfeito. Foi um atendimento muito completo, obrigada!"
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "tecsystem-school-plus",
        "numero": 11,
        "titulo": "Tecsystem (School+) & Protocolo Crítico de Servidor",
        "subtitulo": "O que não é nosso (software de matrículas e pautas) e a única exceção de altíssima prioridade: o computador físico que serve o School+ na secretaria.",
        "categoria": "Sistemas & Chamados",
        "icone": "bi-mortarboard",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "15 min",
        "resumo": "Saber dizer “não é com a gente” com o encaminhamento certo e, ao mesmo tempo, reconhecer em segundos o caso que exige atendimento imediato: hardware ou rede do computador servidor do School+.",
        "tags": ["tecsystem", "school+", "matrículas", "pautas", "servidor", "secretaria", "edserraon", "2018-2258"],
        "guia": {
            "objetivo": "Distinguir problema de software do Tecsystem (encaminhar ao suporte do sistema) de problema de hardware ou rede no computador que funciona como servidor do School+ (atendimento imediato, prioridade altíssima), sem confundir os dois e sem demorar na exceção.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "A regra: software do School+ não é com a GTE",
                    "descricao": "O Tecsystem (School+) é o sistema usado para matrículas e pautas. A GTE não presta suporte de software desse sistema. Quando ligarem sobre erros, lentidão ou dúvidas de uso, oriente o usuário a ligar para 2018-2258 ou abrir o chat online no site EdSerraON.",
                    "snippet": {
                        "titulo": "Canais oficiais de suporte Tecsystem / School+",
                        "linguagem": "Contatos",
                        "codigo": """Telefone: (27) 2018-2258
Chat online: site EdSerraON > Abrir “Chamado TECSYSTEM” > clicar em “SUPORTE ON-LINE”"""
                    }
                },
                {
                    "numero": 2,
                    "titulo": "A exceção: o computador que funciona como servidor",
                    "descricao": "Nas secretarias das escolas existem computadores físicos que funcionam como servidores do School+. Se houver problema de hardware ou de rede nessas máquinas específicas, o atendimento é de altíssima prioridade e deve ser imediato. O problema é do equipamento, e não do software: máquina desligando, sem rede, sem energia, travada fisicamente.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "O que muda a resposta é o sintoma",
                        "texto": "“O School+ deu erro na tela” é software: suporte do Tecsystem. “O computador servidor do School+ não liga / está sem rede” é hardware ou rede: GTE, imediatamente."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Como separar os dois em uma ligação",
                    "descricao": "Faça perguntas que levem o usuário a descrever o que ele vê: o computador está ligado? A tela do sistema abre e dá uma mensagem de erro, ou a máquina nem chega a ligar ou a se conectar? Qual é a máquina: a do usuário comum ou a que a secretaria identifica como servidor do School+? Só com essas respostas é possível decidir entre orientar o canal do Tecsystem ou atender de imediato.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Duas respostas erradas, ambas caras",
                        "texto": "Atender software sem necessidade tira tempo de outros chamados. Tratar a exceção como software deixa a escola sem sistema de matrículas."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Marta Lúcia",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Pedra Branca",
            "cliente_avatar_iniciais": "ML",
            "canal": "Telefone GTE",
            "canal_icone": "bi-telephone",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira • 10:15",
            "mensagem_inicial": "Pelo amor de Deus, preciso de ajuda! Hoje é o último dia da matrícula antecipada e o School+ não está funcionando. O computador da secretaria que fica com o sistema, aquele que a gente nunca desliga, está com a tela preta e nenhuma luz acende. Os pais estão na fila. Mas também, mais cedo, apareceu um erro estranho quando tentei fechar a pauta do 6º ano.",
            "contexto_extra": "Quinta-feira, 10h15. A secretária está ao telefone, aflita. Você tem o guia do Tecsystem à mão e o GLPI aberto.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "O primeiro sintoma",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:15",
                        "mensagem": "Pelo amor de Deus, preciso de ajuda! Hoje é o último dia da matrícula antecipada e o School+ não está funcionando. O computador da secretaria que fica com o sistema, aquele que a gente nunca desliga, está com a tela preta e nenhuma luz acende. Os pais estão na fila. Mas também, mais cedo, apareceu um erro estranho quando tentei fechar a pauta do 6º ano.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Dois problemas na mesma ligação",
                        "subtitulo": "EMEF Pedra Branca",
                        "tabela": {
                            "colunas": ["", "Onde", "O que acontece"],
                            "linhas": [
                                [
                                    "(1)",
                                    "Computador da secretaria que “fica com o sistema”",
                                    {
                                        "texto": "Tela preta, sem nenhuma luz",
                                        "cor": "vermelho",
                                    },
                                ],
                                [
                                    "(2)",
                                    "Fechamento da pauta do 6º ano",
                                    {
                                        "texto": "Erro estranho",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "A secretária descreve dois problemas na mesma ligação (quadro abaixo). Como você prioriza?",
                    "opcoes": [
                        {
                            "texto": "Abrir um chamado no GLPI para cada problema e informar que os técnicos darão o retorno em ordem de chegada, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Ordem de chegada não vale para a exceção: hardware do servidor do School+ tem atendimento imediato."
                        },
                        {
                            "texto": "Os dois são da GTE, porque o School+ é um sistema da Prefeitura, e a prioridade é atender primeiro o erro da pauta, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Erro em tela do sistema (pauta) é software, que não é da GTE. E a prioridade é a máquina que não liga."
                        },
                        {
                            "texto": "Os dois são do Tecsystem: orientar a ligar para 2018-2258 e abrir o chat online sobre os dois assuntos, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A tela preta no computador servidor é problema de hardware. É a exceção que a GTE atende imediatamente."
                        },
                        {
                            "texto": "O problema (1) é hardware no computador que serve o School+, exceção de altíssima prioridade, atendimento imediato; o (2) é software do Tecsystem, que deve ir ao suporte do sistema.",
                            "correta": True,
                            "feedback": "Correto! Os dois problemas têm tratamentos opostos: o primeiro é imediato e é seu; o segundo vai para o canal do Tecsystem.",
                            "reacao_cliente": "Entendi. Vou ligar para o suporte do School+ sobre a pauta enquanto vocês cuidam da máquina."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Confirmando que é a máquina servidor",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:20",
                        "mensagem": "Antes de acionar o atendimento imediato, você precisa confirmar que é mesmo o computador servidor do School+ e que o problema é físico.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Antes de acionar o atendimento imediato, qual pergunta confirma que é mesmo o computador servidor do School+ e que o problema é físico?",
                    "opcoes": [
                        {
                            "texto": "Perguntar se é o computador que a secretaria identifica como o do School+, aquele que fica ligado o tempo todo, e se ele chega a ligar ou mostra qualquer luz ou ruído.",
                            "correta": True,
                            "feedback": "Certo! Confirmar a identidade da máquina e o sintoma físico evita acionar a exceção sem necessidade."
                        },
                        {
                            "texto": "Perguntar quantos alunos ainda faltam ser matriculados, para medir a urgência do atendimento, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. A urgência já é altíssima por tratar-se do servidor. O que falta é confirmar a máquina e o sintoma."
                        },
                        {
                            "texto": "Perguntar se ela já tentou ligar para o 2018-2258, porque o suporte do Tecsystem costuma resolver esse tipo de problema, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O problema é de hardware, e o Tecsystem não resolve máquina que não liga."
                        },
                        {
                            "texto": "Pedir que ela envie um print do erro da tela do School+ para você avaliar se é software ou hardware, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A tela está preta, e não há print a enviar. A pergunta correta é sobre o sintoma físico da máquina."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Ação imediata",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:25",
                        "mensagem": "É a máquina do servidor, sem luz alguma.",
                    },
                    "situacao": "Confirmado: é a máquina do servidor, sem luz alguma. Qual é a conduta de acordo com o protocolo?",
                    "opcoes": [
                        {
                            "texto": "Registrar na planilha de visitas técnicas, como qualquer outra demanda, e aguardar um técnico escolher o atendimento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha de visitas é para demandas rotineiras, em que os técnicos escolhem. A exceção do servidor exige atendimento imediato."
                        },
                        {
                            "texto": "Tratar como prioridade altíssima: orientar verificações básicas de energia por telefone (cabo, tomada, nobreak) e acionar imediatamente a equipe técnica para atendimento no local.",
                            "correta": True,
                            "feedback": "Exato! A prioridade é o atendimento imediato. As checagens básicas podem ser feitas durante o acionamento da equipe.",
                            "reacao_cliente": "O cabo estava frouxo! Mas já tem técnico a caminho, vou aguardar para ter certeza."
                        },
                        {
                            "texto": "Orientar a secretária a continuar as matrículas em papel hoje e abrir um chamado normal para a próxima semana, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O protocolo é atendimento imediato. Deixar para a semana seguinte ignora a prioridade do servidor."
                        },
                        {
                            "texto": "Pedir à secretária que ligue para a empresa do Tecsystem e solicite a troca do computador, já que é do sistema, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O computador é equipamento da escola. O Tecsystem cuida do software, e não do hardware."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Rede no servidor",
                    "cena": {
                        "interlocutor_nome": "Secretária de outra escola",
                        "interlocutor_cargo": "Chamado por telefone",
                        "interlocutor_unidade": "Outra escola",
                        "interlocutor_iniciais": "SE",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Outro dia • Outra escola",
                        "mensagem": "O computador do School+ liga, mas o sistema não abre, e o ícone de rede mostra “sem conexão”.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Computador servidor do School+",
                        "icone": "bi-pc-display",
                        "titulo": "Outra escola",
                        "campos": [
                            {
                                "rotulo": "Computador servidor",
                                "valor": "Liga normalmente",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "School+",
                                "valor": "Não abre",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Ícone de rede",
                                "valor": "Sem conexão",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Em outra escola, o computador servidor do School+ liga normalmente, mas o sistema não abre, e o ícone de rede mostra “sem conexão” (tela abaixo). Como classificar?",
                    "opcoes": [
                        {
                            "texto": "Problema de software do Tecsystem, porque o sistema não abre. Orientar o 2018-2258 e encerrar o contato.",
                            "correta": False,
                            "feedback": "Incorreto. O sistema não abre por falta de rede, e não por erro do próprio School+."
                        },
                        {
                            "texto": "Pedir que reinicie o computador e aguardar uma hora, antes de acionar qualquer atendimento adicional.",
                            "correta": False,
                            "feedback": "Incorreto. Esperar uma hora contraria o atendimento imediato previsto para a máquina servidor."
                        },
                        {
                            "texto": "Problema de rede em máquina servidor do School+: exceção de altíssima prioridade, com atendimento imediato pela GTE.",
                            "correta": True,
                            "feedback": "Correto! A exceção abrange hardware e rede do computador servidor. O fato de o sistema não abrir é consequência do problema de rede."
                        },
                        {
                            "texto": "Problema de rede comum: seguir a rotina do Zabbix e, se estiver verde, duvidar do usuário e confirmar passo a passo antes de agir.",
                            "correta": False,
                            "feedback": "Incorreto. A prioridade aqui é diferente: sendo o servidor do School+, o atendimento é imediato, e a investigação acontece já com o técnico acionado."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Quando é só software",
                    "cena": {
                        "interlocutor_nome": "Secretária de outra escola",
                        "interlocutor_cargo": "Chamado por telefone",
                        "interlocutor_unidade": "Outra escola",
                        "interlocutor_iniciais": "SE",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Outro dia • Outra secretária",
                        "mensagem": "O School+ está muito lento hoje, e o sistema pediu uma atualização. Vocês podem acessar e resolver?",
                    },
                    "situacao": "O computador dela é comum, e a máquina servidor está funcionando bem. O que você diz?",
                    "opcoes": [
                        {
                            "texto": "Acessar remotamente, atualizar o sistema e testar, para ajudar a escola, que tem urgência de matrículas, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Atualização e funcionamento do School+ são software do Tecsystem, e a GTE não presta esse suporte."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI e atribuir ao Tecsystem, que responderá pelo portal, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O Tecsystem tem seus canais próprios (telefone e chat online). O GLPI da GTE não é o caminho."
                        },
                        {
                            "texto": "Pedir que ela reinicie o computador comum e, se não resolver, tratar como exceção de altíssima prioridade, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A exceção é para hardware e rede do computador servidor, e não para lentidão do software em uma máquina comum."
                        },
                        {
                            "texto": "Que a GTE não presta suporte de software do Tecsystem e que ela deve ligar para 2018-2258 ou abrir o chat online (Chamado TECSYSTEM > Suporte on-line) no site EdSerraON.",
                            "correta": True,
                            "feedback": "Certo! É o caminho correto para qualquer problema de uso ou funcionamento do software.",
                            "reacao_cliente": "Obrigada! Vou ligar para o suporte agora."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Registrando o atendimento",
                    "cena": {
                        "interlocutor_nome": "Fechamento do turno",
                        "interlocutor_cargo": "Registro dos atendimentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FT",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quinta-feira • fim do dia",
                        "mensagem": "Você revisa os atendimentos por telefone do dia para decidir o que registrar.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Atendimentos por telefone do dia",
                        "tabela": {
                            "colunas": ["Item", "Atendimento", "Encaminhamento", "Chamado no GLPI"],
                            "linhas": [
                                ["(a)", "Máquina servidor da EMEF Pedra Branca", "Acionamento da equipe", "—"],
                                [
                                    "(b)",
                                    "Duas ligações sobre erro de pauta",
                                    "Encaminhadas ao 2018-2258",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Ao fim do dia, você atendeu por telefone os casos do quadro abaixo. O que registrar?",
                    "opcoes": [
                        {
                            "texto": "As três situações são atendimentos sem chamado e vão para o Formulário de Assessoramento, mesmo os encaminhamentos, e para a Agenda do Setor, a menos que o caso (a) tenha virado chamado no GLPI, que então é o seu registro.",
                            "correta": True,
                            "feedback": "Certo! Todo atendimento sem chamado no GLPI é registrado no formulário, inclusive o que terminou em encaminhamento. E o que virou chamado já tem registro."
                        },
                        {
                            "texto": "Só a Agenda do Setor, porque são ligações e não atendimentos presenciais, que são os que o formulário contabiliza, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O formulário cobre atendimentos presenciais, por ligação e por mensagem."
                        },
                        {
                            "texto": "Só o caso (a), porque os encaminhamentos de software não são atendimento, já que a GTE não presta esse suporte, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Orientar o canal é uma ação do setor e conta como atendimento, e deve ser registrado."
                        },
                        {
                            "texto": "Nenhum: ligações de curta duração e sem diagnóstico técnico não precisam ser registradas, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Não existe tempo mínimo nem critério técnico para dispensar o registro."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "telefonia-fixa-rotinas-sedu",
        "numero": 12,
        "titulo": "Telefonia Fixa, Prédio SEDU, Sites & Transporte",
        "subtitulo": "O dia a dia dentro da SEDU: reservas da sala de reunião, apoio ao auditório, pedido de reparo de linha com o modelo certo, quem cuida de cada site e como pedir um carro.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-building",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "20 min",
        "resumo": "As rotinas que não cabem em nenhum outro módulo, mas que aparecem toda semana: agenda da sala, atendimentos físicos no prédio, e-mail de reparo de telefonia fixa, responsáveis pelos sites e formulário de transporte.",
        "tags": ["telefonia", "linha fixa", "gte.sedu@serra.es.gov.br", "auditório", "sala de reunião", "google agenda", "noeme", "meire", "flávio", "transporte"],
        "guia": {
            "objetivo": "Executar as rotinas internas da SEDU sem improviso: reservar a sala da GTE sem conflito, preparar equipamentos e auditório, encaminhar reparo de telefonia fixa com o e-mail no modelo, saber a quem falar sobre os sites e como pedir um veículo.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Atendimentos dentro do prédio da SEDU",
                    "descricao": "Nossa atuação no prédio envolve manutenções físicas e lógicas: mudar computadores de lugar, formatar, instalar telas, ativar pontos de rede, resolver problemas de software e desatolar papel de impressoras. Também somos responsáveis por desligar as telas do auditório após eventos e preparar os equipamentos das salas de reuniões para outros setores."
                },
                {
                    "numero": 2,
                    "titulo": "Agenda da sala de reunião da GTE",
                    "descricao": "A GTE tem uma sala de reunião própria, e gerenciamos a agenda de reservas pelo Google Agenda, sempre que um servidor de outro setor solicita.",
                    "itens": [
                        "Acesse o Google Agenda com a conta institucional.",
                        "Localize o dia da reserva e clique no dia e horário desejados.",
                        "Informe o título do evento (reunião ou setor solicitante).",
                        "Confira a data e defina os horários de início e término.",
                        "Verifique se não existe outro agendamento no mesmo horário.",
                        "Clique em Salvar."
                    ],
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Consulte antes de agendar",
                        "texto": "Todas as reservas são registradas na agenda da sala, e antes de cada novo agendamento é preciso consultar a disponibilidade para evitar conflito."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Telefonia fixa: pedido de reparo por e-mail",
                    "descricao": "Para solicitar reparo de telefonia fixa, o servidor envia um e-mail para gte.sedu@serra.es.gov.br no modelo padrão. O assunto traz o número da linha e a expressão [SOLICITAÇÃO DE REPARO]. O texto precisa de pelo menos dois contatos.",
                    "snippet": {
                        "titulo": "Modelo obrigatório: reparo de telefonia fixa",
                        "linguagem": "E-mail",
                        "codigo": """Para: gte.sedu@serra.es.gov.br
Assunto: Linha XXXX – XXXX [ SOLICITAÇÃO DE REPARO ]

Prezados,

Solicito reparo na Linha Número XXXX – XXXX.
Descrição do Defeito: XXXXXXXXXXXXXXXXXXXX
Secretaria: SEDU
Gerência / Unidade Escolar: XXXXXXXXXXXXXXXXXXXX
Endereço: XXXXXXXXXXXXXXXXXXXX
Contatos (no mínimo 02):
9.XXXX – XXXX
9.XXXX – XXXX

Atenciosamente,
XXXXXXXXXXXX"""
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Sites e transporte",
                    "descricao": "Atualizações de páginas: no site da Prefeitura, trate sempre com Noeme (GTE) e Meire (Gabinete); no site Educa Serra, trate sempre com Flávio (GTE). Quando a GTE precisar de um carro e o veículo do setor estiver em uso ou indisponível, solicite um carro ao setor de Transporte pelo formulário próprio.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Lembrete de visitas",
                        "texto": "Estagiários só participam de visitas técnicas acompanhando um técnico. O carro, quando necessário, é para a equipe técnica em deslocamento."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Helena Barros",
            "cliente_cargo": "Servidora da Gerência de Ensino",
            "cliente_unidade": "SEDU - Prédio sede",
            "cliente_avatar_iniciais": "HB",
            "canal": "Presencial + E-mail",
            "canal_icone": "bi-building",
            "tipo_interlocutor": "externo",
            "momento": "Sexta-feira • 11:00",
            "mensagem_inicial": "Oi, GTE! Preciso de bastante coisa hoje: queria reservar a sala de reunião de vocês amanhã das 14h às 16h para uma formação, o auditório vai ser usado hoje no fim da tarde e meu setor também precisa preparar a sala de reuniões do 2º andar. E tem uma linha fixa aqui do meu setor com ruído, quero abrir o reparo. Ah, e preciso atualizar uma página no site.",
            "contexto_extra": "Sexta-feira, 11h. Helena está no seu setor com um bloco de notas. Você tem o Google Agenda da GTE, o e-mail do setor e a lista de contatos abertos.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Antes de salvar a reserva",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:00",
                        "mensagem": "Oi, GTE! Preciso de bastante coisa hoje: queria reservar a sala de reunião de vocês amanhã das 14h às 16h para uma formação, o auditório vai ser usado hoje no fim da tarde e meu setor também precisa preparar a sala de reuniões do 2º andar. E tem uma linha fixa aqui do meu setor com ruído, quero abrir o reparo. Ah, e preciso atualizar uma página no site.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Agenda da GTE",
                        "icone": "bi-calendar-event",
                        "titulo": "Pedido de reserva",
                        "campos": [
                            {
                                "rotulo": "Espaço",
                                "valor": "Sala de reunião da GTE",
                            },
                            {
                                "rotulo": "Dia",
                                "valor": "Amanhã",
                            },
                            {
                                "rotulo": "Horário",
                                "valor": "14h às 16h",
                            },
                            {
                                "rotulo": "Motivo",
                                "valor": "Formação",
                            },
                        ],
                    },
                    "situacao": "Helena pede a sala da GTE amanhã das 14h às 16h para uma formação. Qual é o passo que você NÃO pode pular antes de salvar?",
                    "opcoes": [
                        {
                            "texto": "Pedir à Helena que mande o pedido por ofício assinado pela chefia, para garantir a formalização da reserva.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é registrar a reserva diretamente no Google Agenda, sem ofício."
                        },
                        {
                            "texto": "Confirmar com o técnico mais antigo se a GTE não vai precisar da sala amanhã à tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A consulta é feita na própria agenda da sala, que mostra todas as reservas."
                        },
                        {
                            "texto": "Criar o evento com o nome do seu setor e depois avisar os outros solicitantes caso haja conflito.",
                            "correta": False,
                            "feedback": "Incorreto. O conflito deve ser evitado antes de salvar, e não resolvido depois que a reserva já existe."
                        },
                        {
                            "texto": "Verificar se não há outro agendamento no mesmo horário na agenda da sala.",
                            "correta": True,
                            "feedback": "Correto! Consultar a disponibilidade é a regra para evitar conflito de uso."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Conflito de horários",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:10",
                        "mensagem": "A gente já combinou verbalmente com vocês, pode marcar mesmo assim.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Agenda da GTE",
                        "icone": "bi-calendar-event",
                        "titulo": "Sala de reunião · amanhã",
                        "tabela": {
                            "colunas": ["Horário", "Evento"],
                            "linhas": [
                                {
                                    "celulas": [
                                        {
                                            "texto": "15h às 17h",
                                            "cor": "amarelo",
                                        },
                                        "Reunião pedagógica",
                                    ],
                                    "destaque": True,
                                },
                            ],
                        },
                        "legenda": "Pedido da Helena: das 14h às 16h.",
                    },
                    "situacao": "Ao abrir a agenda você vê o evento da tela abaixo, amanhã, que se sobrepõe ao horário pedido. A Helena insiste que já combinaram verbalmente com vocês. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Não marcar sobreposto: explicar que há outra reserva no período e oferecer um horário livre ou o intervalo que não conflita.",
                            "correta": True,
                            "feedback": "Certo! A agenda é a fonte oficial, e acordos verbais não a substituem. Reservas duplas geram conflito de uso da sala.",
                            "reacao_cliente": "Entendi. Pode ser de manhã então, das 9h às 11h?"
                        },
                        {
                            "texto": "Não marcar nada e pedir que ela volte ao final do dia, quando talvez o evento tenha sido cancelado, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Em vez de esperar, ofereça uma alternativa de horário disponível."
                        },
                        {
                            "texto": "Marcar o evento da Helena e excluir a reunião pedagógica, porque a formação parece mais importante, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Você não tem autoridade para cancelar a reserva de outro solicitante."
                        },
                        {
                            "texto": "Marcar o evento da Helena por cima, pois ela é servidora da Gerência de Ensino, e depois comunicar a outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. A prioridade é do que já está na agenda, e conflitos devem ser evitados."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "O reparo da linha fixa",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:25",
                        "mensagem": "Tem uma linha fixa aqui do meu setor com ruído constante, o número é (27) 3000-4455. Anota aí.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Telefonia fixa",
                        "icone": "bi-telephone",
                        "titulo": "Linha do setor da Helena",
                        "campos": [
                            {
                                "rotulo": "Número",
                                "valor": "(27) 3000-4455",
                                "mono": True,
                            },
                            {
                                "rotulo": "Problema",
                                "valor": "Ruído constante",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Helena quer abrir o reparo da linha do setor dela, que tem ruído constante (dados abaixo). Ela pede que você “anote aí”. Qual é a orientação correta?",
                    "opcoes": [
                        {
                            "texto": "Enviar você mesmo o e-mail em nome da Helena, no modelo, para economizar o tempo dela, para a escola não precisar voltar a pedir a mesma coisa mais tarde, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é que o servidor envie o pedido. Escrever em nome do solicitante pode omitir contatos e detalhes do defeito."
                        },
                        {
                            "texto": "Orientar que o servidor envie um e-mail para gte.sedu@serra.es.gov.br no modelo padrão: assunto com o número da linha e [SOLICITAÇÃO DE REPARO], descrição do defeito, secretaria, gerência, endereço e pelo menos dois contatos.",
                            "correta": True,
                            "feedback": "Exato! O pedido é feito pelo servidor, por e-mail, no modelo do guia.",
                            "reacao_cliente": "Beleza, mando agora com os meus dois celulares."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI pelo número da linha, porque todo reparo precisa estar registrado no GLPI, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Para telefonia fixa, o procedimento é o e-mail no modelo padrão para o endereço da GTE."
                        },
                        {
                            "texto": "Anotar o número em um papel e repassar ao técnico responsável pela telefonia, para ele resolver diretamente, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O reparo exige o e-mail no modelo, enviado pelo servidor. Pedido anotado em papel se perde."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "O e-mail do reparo, campo a campo",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "E-mail (rascunho da Helena)",
                        "canal_icone": "bi-envelope",
                        "momento": "Sexta-feira • 11:40",
                        "mensagem": "Redigi o e-mail do reparo, dá uma olhada?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Rascunho do pedido de reparo",
                        "subtitulo": "Escrito pela Helena",
                        "cabecalho": [
                            {
                                "rotulo": "Assunto",
                                "valor": "Telefone com chiado",
                            },
                        ],
                        "corpo": "Meu telefone está com problema, por favor consertem.",
                        "campos": [
                            {
                                "rotulo": "Endereço",
                                "valor": "não informado",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Contatos",
                                "valor": "1 contato",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Helena redigiu o e-mail do reparo (rascunho abaixo). Quais correções são necessárias?",
                    "opcoes": [
                        {
                            "texto": "Apenas trocar o assunto para “Reparo telefone fixo”, porque o corpo curto é suficiente para a equipe entender, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O assunto segue o padrão com o número da linha e [ SOLICITAÇÃO DE REPARO ], e o corpo precisa dos campos do modelo."
                        },
                        {
                            "texto": "Adicionar mais um contato, porque os demais campos podem ser completados pela equipe quando ela ligar de volta, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Todos os campos do modelo são necessários. Faltar endereço, por exemplo, atrasa a visita."
                        },
                        {
                            "texto": "Assunto no padrão “Linha XXXX – XXXX [ SOLICITAÇÃO DE REPARO ]”, corpo com número da linha, descrição do defeito, secretaria, gerência/unidade, endereço e pelo menos dois contatos.",
                            "correta": True,
                            "feedback": "Perfeito! Cada campo do modelo existe para que o reparo seja feito sem precisar de retorno."
                        },
                        {
                            "texto": "Enviar o e-mail como está, para não atrasar, e complementar os dados depois por mensagem se alguém pedir, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Um e-mail incompleto gera ida e volta e atrasa o reparo."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "O auditório e a sala do 2º andar",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Rotinas do prédio",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • fim da tarde",
                        "mensagem": "O auditório será usado hoje no fim da tarde, e o setor da Helena pediu a preparação da sala de reuniões do 2º andar.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Espaços do prédio",
                        "tabela": {
                            "colunas": ["Espaço", "Situação"],
                            "linhas": [
                                ["Auditório", "Será usado hoje no fim da tarde"],
                                ["Sala de reuniões do 2º andar", "Setor da Helena pediu a preparação"],
                            ],
                        },
                    },
                    "situacao": "O auditório será usado hoje no fim da tarde, e o setor da Helena pediu a preparação da sala de reuniões do 2º andar. Quais são as responsabilidades da GTE nessas duas situações?",
                    "opcoes": [
                        {
                            "texto": "Preparar apenas o auditório, porque a sala do 2º andar é de outro setor e a manutenção é dele, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE prepara os equipamentos das salas de reuniões dos outros setores."
                        },
                        {
                            "texto": "Delegar o desligamento das telas ao organizador do evento, porque a GTE só atende solicitações por chamado, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O desligamento das telas do auditório após eventos é responsabilidade da GTE."
                        },
                        {
                            "texto": "Ficar durante todo o evento no auditório operando a tela, e desligar no dia seguinte para não incomodar, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A responsabilidade é desligar as telas do auditório após o evento, no mesmo dia."
                        },
                        {
                            "texto": "Preparar os equipamentos da sala de reuniões do 2º andar para o setor solicitante e desligar as telas do auditório após o evento.",
                            "correta": True,
                            "feedback": "Correto! São duas atribuições do prédio: preparar equipamentos para outros setores e desligar as telas do auditório após eventos.",
                            "reacao_cliente": "Ótimo, o evento terminou e as telas já foram desligadas."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Atualizar a página no site",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • tarde",
                        "mensagem": "Preciso atualizar uma página do site da Prefeitura e outra do Educa Serra. Com quem eu falo?",
                    },
                    "situacao": "Helena pergunta com quem falar para atualizar uma página do site da Prefeitura e outra do Educa Serra. Qual é a resposta?",
                    "opcoes": [
                        {
                            "texto": "Site da Prefeitura: Noeme (GTE) e Meire (Gabinete). Site Educa Serra: Flávio (GTE).",
                            "correta": True,
                            "feedback": "Exato! Cada site tem seus responsáveis, e a orientação é tratar sempre com eles.",
                            "reacao_cliente": "Anotado: Noeme e Meire para a Prefeitura, e o Flávio para o Educa Serra."
                        },
                        {
                            "texto": "Os dois sites são com a Noeme, que centraliza todas as atualizações de páginas da GTE.",
                            "correta": False,
                            "feedback": "Incorreto. O Educa Serra é tratado com o Flávio, e o site da Prefeitura também envolve a Meire do Gabinete."
                        },
                        {
                            "texto": "Site da Prefeitura: Flávio (GTE). Site Educa Serra: Noeme (GTE) e Meire (Gabinete).",
                            "correta": False,
                            "feedback": "Incorreto. Você inverteu os responsáveis. Prefeitura é com Noeme e Meire, e Educa Serra é com Flávio."
                        },
                        {
                            "texto": "Pedir que ela envie o conteúdo por e-mail à GTE, que atualiza os dois sites diretamente.",
                            "correta": False,
                            "feedback": "Incorreto. A atualização é tratada com as pessoas responsáveis por cada site, e não diretamente por você."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Preciso de um carro",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Rotinas da GTE",
                        "canal_icone": "bi-car-front",
                        "momento": "Sexta-feira • tarde",
                        "mensagem": "Um técnico precisa ir hoje à tarde à EMEF Pedra Branca, com você acompanhando, mas o carro da GTE já está em uso.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Um técnico precisa ir à EMEF Pedra Branca hoje à tarde, com você acompanhando, mas o carro da GTE já está em uso. Como proceder?",
                    "opcoes": [
                        {
                            "texto": "Cancelar a visita e remarcar para o dia em que o carro da GTE estiver disponível, para não depender de outro setor.",
                            "correta": False,
                            "feedback": "Incorreto. O formulário existe justamente para esses casos, e a visita pode acontecer."
                        },
                        {
                            "texto": "Solicitar um carro ao setor de Transporte pelo formulário próprio, já que o carro da GTE está indisponível.",
                            "correta": True,
                            "feedback": "Certo! Quando o veículo da GTE está em uso, o formulário do setor de Transporte é o caminho."
                        },
                        {
                            "texto": "Pedir emprestado o carro de outro setor diretamente com o motorista, para ganhar tempo, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido é feito formalmente ao setor de Transporte, pelo formulário."
                        },
                        {
                            "texto": "Pedir ao técnico que vá de transporte público ou carro próprio, e depois solicitar o reembolso.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é solicitar um carro ao setor de Transporte, e não improvisar deslocamentos pessoais."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Quatro pedidos em uma hora",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Prédio da SEDU",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • na mesma hora",
                        "mensagem": "Chegam quatro pedidos em uma hora, e nenhum tem chamado no GLPI.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Pedidos no prédio da SEDU",
                        "tabela": {
                            "colunas": ["", "Pedido", "Chamado no GLPI"],
                            "linhas": [
                                [
                                    "(a)",
                                    "Mover um computador para outra sala",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(b)",
                                    "Formatar uma máquina",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(c)",
                                    "Desatolar papel de uma impressora",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(d)",
                                    "Instalar a tela de uma sala de reuniões",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Na mesma hora, no prédio da SEDU, chegam os quatro pedidos do quadro abaixo. Qual é a conduta e o registro?",
                    "opcoes": [
                        {
                            "texto": "Atender os quatro, mas não registrar nada, porque atendimentos dentro do prédio são parte da rotina e não precisam de formulário, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Sem chamado, todo atendimento, mesmo no prédio, é lançado no Formulário de Assessoramento."
                        },
                        {
                            "texto": "Atender só (a) e (b), que são técnicos de fato; (c) e (d) são pequenos serviços que cabem ao próprio setor solicitante, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Desatolar papel e instalar telas também estão na lista de atribuições da GTE no prédio."
                        },
                        {
                            "texto": "Os quatro são atribuições da GTE no prédio; atender e lançar cada um no Formulário de Assessoramento (origem presencial), pois não há chamado, além da Agenda do Setor.",
                            "correta": True,
                            "feedback": "Excelente! Mudança de PC, formatação, papel de impressora e instalação de telas são da GTE, e atendimento sem chamado vai para o formulário.",
                            "reacao_cliente": "Valeu, equipe! Tudo resolvido no prédio."
                        },
                        {
                            "texto": "Pedir que cada solicitante abra um chamado no GLPI antes de qualquer atendimento, para organizar a fila de serviços, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Dentro do prédio a GTE atende de imediato, e o registro é feito no formulário quando não há chamado."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "criacao-nova-escola",
        "numero": 13,
        "titulo": "Implantação de Nova Escola (11 Etapas Oficiais)",
        "subtitulo": "Da pasta no AD à pasta física: o que pode começar no dia da publicação, o que precisa esperar 5 dias, quem recebe quais informações e onde cada coisa é registrada.",
        "categoria": "Gestão & Patrimônio",
        "icone": "bi-building-add",
        "nivel": "Nível 3 • Crítico / Alta Complexidade",
        "tempo_estimado": "30 min",
        "resumo": "O processo mais longo da GTE, com onze frentes interligadas: AD, telefonia, cabeamento, e-mail INEP, lista de contatos, Tecsystem, diretor e setores, GTE Bot, impressoras, logins e pasta física.",
        "tags": [
            "nova escola",
            "ad",
            "inep",
            "diário oficial",
            "tecsystem",
            "geaf",
            "gef",
            "gei",
            "gte bot",
            "impressoras",
            "logins"
        ],
        "guia": {
            "objetivo": "Conduzir a implantação de uma nova unidade com as 11 etapas oficiais, sabendo o que pode ser feito em paralelo, o que depende de prazo ou de terceiros e quem precisa ser informado de quê.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Etapas de infraestrutura (1 a 3)",
                    "descricao": "Comece pelo que não depende de outros: (1) criar a pasta correspondente à nova escola no Active Directory; (2) verificar se a escola já possui linha telefônica e, se necessário, encaminhar a solicitação para providenciá-la; (3) verificar os computadores que serão usados, organizar e configurar o cabeamento de rede e verificar a necessidade de instalação e configuração dos equipamentos.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Visitas continuam sendo com técnico",
                        "texto": "A verificação de cabeamento e equipamentos no local é uma visita técnica: o estagiário acompanha, e não vai sozinho."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "E-mail institucional pelo INEP (etapa 4)",
                    "descricao": "Aguarde 5 dias após a publicação da escola no Diário Oficial. Solicite ao setor de Matrícula o número do INEP da escola. Acesse o Gmail Suporte para realizar a criação da conta de e-mail institucional (credenciais com a equipe da GTE) e crie a conta com as informações oficiais da escola.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Sem INEP, sem e-mail",
                        "texto": "Não crie conta antes do prazo nem com número “provisório”. O INEP vem do setor de Matrícula, e as informações da escola vêm do que é oficial."
                    }
                },
                {
                    "numero": 5,
                    "titulo": "Contatos, Tecsystem e comunicados (etapas 5 a 7)",
                    "descricao": "(5) No site EdSerraON, abra a pasta GTE e a planilha “Lista de Contatos SEDU e UE 2025”: inclua a nova escola, o nome do diretor nomeado conforme o Diário Oficial e os demais dados oficiais (telefone, e-mail). (6) Crie ou configure a unidade organizacional da escola no TECSYSTEM. (7) Informe o diretor (dados institucionais da escola e dados de acesso/senhas, quando aplicável) e os setores GEAF, GEF e GEI (nome da escola, telefone, e-mail institucional e demais informações necessárias)."
                },
                {
                    "numero": 6,
                    "titulo": "GTE Bot, impressoras, logins e pasta física (etapas 8 a 11)",
                    "descricao": "(8) Inclua a escola na agenda telefônica do GTE BOT, na lista de transmissão correspondente (CMEI ou EMEF) e os responsáveis no grupo de WhatsApp correspondente. (9) Impressoras: a unidade de ensino solicita a aquisição à GTE e aguarda a devolutiva da Gerência; verifique as impressoras disponíveis, identifique os modelos, instale drivers e configure conforme os procedimentos da GTE. (10) Logins: oriente o diretor a preparar ofício com os dados dos servidores e abrir chamado no Sistema de Suporte; verifique se o ofício está completo e acompanhe conforme o fluxo da GTE. (11) Crie e organize a pasta física da escola e arquive documentos e informações.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Checklist é pra fechar",
                        "texto": "Você só pode dizer que a escola está pronta quando as 11 frentes tiverem sido concluídas e registradas."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Priscila Lemos",
            "cliente_cargo": "Diretora nomeada",
            "cliente_unidade": "CMEI Jardim Atlântico (nova unidade)",
            "cliente_avatar_iniciais": "PL",
            "canal": "WhatsApp GTE + Diário Oficial",
            "canal_icone": "bi-building-add",
            "tipo_interlocutor": "externo",
            "momento": "Segunda-feira • Dia 0",
            "mensagem_inicial": "Bom dia! Fui nomeada diretora do novo CMEI Jardim Atlântico e a publicação saiu hoje no Diário Oficial. A obra acabou semana passada. Ainda estou sem linha telefônica, sem e-mail institucional, sem acesso ao sistema, e já tenho 12 funcionários para começar na semana que vem. O que a GTE precisa de mim e em que ordem as coisas vão acontecer?",
            "contexto_extra": "Segunda-feira, dia da publicação no Diário Oficial. Você abriu o guia da implantação de nova escola e o EdSerraON. Hoje é o “dia 0” do processo.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "O que dá para começar hoje",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Bom dia! Fui nomeada diretora do novo CMEI Jardim Atlântico e a publicação saiu hoje no Diário Oficial. A obra acabou semana passada. Ainda estou sem linha telefônica, sem e-mail institucional, sem acesso ao sistema, e já tenho 12 funcionários para começar na semana que vem. O que a GTE precisa de mim e em que ordem as coisas vão acontecer?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Diário Oficial · nomeação",
                        "subtitulo": "Publicação de hoje (dia 0)",
                        "campos": [
                            {
                                "rotulo": "Unidade",
                                "valor": "CMEI Jardim Atlântico (nova unidade)",
                            },
                            {
                                "rotulo": "Nomeada",
                                "valor": "Priscila Lemos",
                            },
                            {
                                "rotulo": "Cargo",
                                "valor": "Diretora",
                            },
                        ],
                    },
                    "situacao": "No dia da publicação, quais frentes você pode iniciar imediatamente, sem depender de prazo ou de terceiros?",
                    "opcoes": [
                        {
                            "texto": "Incluir a escola na lista de transmissão e no grupo de WhatsApp, porque é o que a diretora mais vai usar no começo, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Dá para fazer em paralelo, mas a base do processo é a infraestrutura. E essa etapa depende de contatos oficiais."
                        },
                        {
                            "texto": "Criar o e-mail institucional da escola no Gmail Suporte, porque ele é a base de todos os outros acessos, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail só pode ser criado após 5 dias da publicação e depois de receber o INEP do setor de Matrícula."
                        },
                        {
                            "texto": "Criar os logins da equipe no AD, porque a diretora já disse que 12 funcionários começam na semana que vem, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Os logins dependem do ofício da diretora e do chamado no Sistema de Suporte. Não se criam logins por mensagem."
                        },
                        {
                            "texto": "Criar a pasta da escola no AD, verificar a linha telefônica (e encaminhar o pedido se necessário) e verificar computadores e cabeamento (em visita com técnico).",
                            "correta": True,
                            "feedback": "Correto! São as etapas de infraestrutura (1 a 3). Elas não dependem do e-mail nem do INEP, e andam em paralelo.",
                            "reacao_cliente": "Que bom ver que já podem ir começando. Eu fico aguardando o contato."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Sequência do e-mail institucional",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Você vai planejar a criação do e-mail institucional do CMEI Jardim Atlântico.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para criar o e-mail institucional do CMEI Jardim Atlântico, qual é a ordem correta?",
                    "opcoes": [
                        {
                            "texto": "Aguardar 5 dias após a publicação no Diário Oficial → pedir o INEP ao setor de Matrícula → acessar o Gmail Suporte → criar a conta com as informações oficiais da escola.",
                            "correta": True,
                            "feedback": "Exato! O prazo e o INEP são pré-requisitos, e a criação usa só informação oficial."
                        },
                        {
                            "texto": "Pedir o INEP à diretora → aguardar 5 dias → acessar o Gmail Suporte → criar a conta com o nome que a diretora preferir.",
                            "correta": False,
                            "feedback": "Incorreto. O INEP é solicitado ao setor de Matrícula, e a conta é criada com as informações oficiais da escola."
                        },
                        {
                            "texto": "Aguardar 5 dias → acessar o Gmail Suporte → criar a conta com um número provisório → atualizar o INEP quando chegar.",
                            "correta": False,
                            "feedback": "Incorreto. Não se cria conta com número provisório. O INEP deve ser obtido antes da criação."
                        },
                        {
                            "texto": "Acessar o Gmail Suporte hoje → criar a conta com o nome da escola → solicitar o INEP depois, para completar o cadastro.",
                            "correta": False,
                            "feedback": "Incorreto. O INEP e o prazo vêm antes de criar a conta."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Linha telefônica",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A escola ainda não tem linha telefônica.",
                    },
                    "situacao": "A diretora diz que a escola ainda não tem linha. Qual a conduta?",
                    "opcoes": [
                        {
                            "texto": "Esperar a escola começar a funcionar para ver se realmente vai precisar da linha, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A verificação deve ocorrer na implantação, antes de a escola iniciar o funcionamento."
                        },
                        {
                            "texto": "Verificar se a escola já possui linha; se não possuir, encaminhar a solicitação para providenciá-la e acompanhar.",
                            "correta": True,
                            "feedback": "Certo! É a etapa 2: verificar e, se necessário, encaminhar o pedido.",
                            "reacao_cliente": "Combinado. Vocês me avisam quando a linha estiver ativa?"
                        },
                        {
                            "texto": "Pedir à diretora que contrate uma operadora por conta própria e depois informe o número à GTE, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é a GTE verificar e encaminhar a solicitação."
                        },
                        {
                            "texto": "Pular a etapa por enquanto, porque a escola pode funcionar só com os celulares dos funcionários, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A verificação da linha faz parte das etapas obrigatórias."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Computadores e cabeamento",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Para a etapa 3, você precisa ver no local os computadores e o cabeamento.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para a etapa 3, você precisa ver no local os computadores e o cabeamento. Como organizar?",
                    "opcoes": [
                        {
                            "texto": "Esperar a escola solicitar o atendimento por chamado quando os computadores chegarem, pois assim o atendimento não fica parado e a escola é atendida mais rápido, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A implantação é conduzida de forma ativa pela GTE, e não depende de pedido da escola."
                        },
                        {
                            "texto": "Pedir que a empresa responsável pela obra envie fotos do cabeamento, e dar a etapa por concluída com base nelas, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. É a GTE quem verifica e configura o cabeamento e os equipamentos no local."
                        },
                        {
                            "texto": "Registrar a visita na planilha de visitas técnicas (técnico em branco) e acompanhar o técnico para verificar computadores, organizar/configurar o cabeamento e ver a necessidade de instalação.",
                            "correta": True,
                            "feedback": "Correto! A verificação é feita em visita técnica, e o estagiário acompanha o técnico.",
                            "reacao_cliente": "Que bom! Vou deixar a escola aberta para o técnico entrar."
                        },
                        {
                            "texto": "Ir sozinho à escola, já que é uma obra nova e sem usuários, e deixar tudo organizado antes da chegada do técnico, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Estagiário só participa de visitas técnicas acompanhando um técnico."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Diretor nomeado: de onde vem o nome?",
                    "cena": {
                        "interlocutor_nome": "Colega no corredor",
                        "interlocutor_cargo": "Conversa informal",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "CC",
                        "tipo_interlocutor": "interno",
                        "canal": "Corredor da GTE",
                        "canal_icone": "bi-people",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "O diretor vai ser o Cláudio, fiquei sabendo.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Diário Oficial · nomeação",
                        "subtitulo": "Publicação de hoje (dia 0)",
                        "campos": [
                            {
                                "rotulo": "Unidade",
                                "valor": "CMEI Jardim Atlântico (nova unidade)",
                            },
                            {
                                "rotulo": "Nomeada",
                                "valor": "Priscila Lemos",
                            },
                            {
                                "rotulo": "Cargo",
                                "valor": "Diretora",
                            },
                        ],
                        "legenda": "Fonte oficial para o nome do diretor na Lista de Contatos SEDU e UE 2025.",
                    },
                    "situacao": "Para incluir a nova escola na Lista de Contatos SEDU e UE 2025 (EdSerraON, pasta GTE), um colega diz no corredor o que está na fala acima. Mas o Diário Oficial publicou o nome da Priscila Lemos. O que você registra?",
                    "opcoes": [
                        {
                            "texto": "Deixar o campo do diretor em branco até a escola começar a funcionar, para evitar erros, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do diretor nomeado, conforme o Diário Oficial, faz parte da inclusão da escola."
                        },
                        {
                            "texto": "Os dois nomes, com uma observação, para não perder nenhuma informação enquanto a situação não for esclarecida, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A lista deve conter dados oficiais. Registrar um nome não oficial gera confusão para todos que usam a lista."
                        },
                        {
                            "texto": "O nome do Cláudio, porque pode ser que a nomeação mude, e é melhor já ter o nome mais provável, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A fonte é o Diário Oficial, e não suposições."
                        },
                        {
                            "texto": "O nome da diretora conforme o Diário Oficial (Priscila Lemos), com telefone, e-mail institucional e demais dados oficiais disponíveis.",
                            "correta": True,
                            "feedback": "Certo! O nome vem do Diário Oficial. Informação de corredor não é fonte oficial.",
                            "reacao_cliente": "Estou aqui para ajudar no que precisarem."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Tecsystem e quem recebe o quê",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Tecsystem + comunicados",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A unidade organizacional do CMEI no Tecsystem já foi criada, e agora você prepara os comunicados.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A unidade organizacional do CMEI no Tecsystem já foi criada. Agora você prepara os comunicados. Qual conjunto está correto?",
                    "opcoes": [
                        {
                            "texto": "Diretora: informações institucionais da escola e dados de acesso/senhas, quando aplicável. GEAF, GEF e GEI: nome da escola, telefone, e-mail institucional e demais informações necessárias.",
                            "correta": True,
                            "feedback": "Perfeito! Cada destinatário recebe o que precisa: os dados de acesso são da diretora, e os setores recebem as informações institucionais."
                        },
                        {
                            "texto": "Só os setores GEAF, GEF e GEI, porque a diretora já conhece a escola e não precisa de nada da GTE, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A diretora recebe os dados institucionais e de acesso, e é uma das partes principais."
                        },
                        {
                            "texto": "Diretora e setores GEAF, GEF e GEI: todos recebem os mesmos dados, inclusive senhas, para facilitar o trabalho conjunto, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Dados de acesso e senhas são para a diretora. Os setores recebem informações institucionais."
                        },
                        {
                            "texto": "Só a diretora, que repassará as informações aos setores GEAF, GEF e GEI quando for oportuno, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE encaminha diretamente aos setores as informações oficiais da nova escola."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "GTE Bot e grupos de WhatsApp",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "GTE Bot + WhatsApp",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "O CMEI Jardim Atlântico é um CMEI, e você chega à etapa 8 do checklist.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Como o CMEI Jardim Atlântico é um CMEI, o que fazer na etapa 8?",
                    "opcoes": [
                        {
                            "texto": "Incluir a escola na lista e no grupo de EMEF, porque são os maiores e recebem as informações mais completas, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A lista e o grupo seguem o tipo da unidade. Para um CMEI, são os de CMEI."
                        },
                        {
                            "texto": "Incluir a escola na agenda telefônica do GTE BOT, adicioná-la à lista de transmissão de CMEI e incluir os responsáveis no grupo de WhatsApp de CMEI.",
                            "correta": True,
                            "feedback": "Correto! A categoria da unidade define a lista e o grupo, e a agenda do bot também é atualizada."
                        },
                        {
                            "texto": "Esperar a diretora pedir para entrar nos grupos, para garantir que ela tem interesse em participar, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A inclusão faz parte do processo de implantação, sem depender de pedido."
                        },
                        {
                            "texto": "Incluir apenas no grupo de WhatsApp, deixando a agenda do GTE BOT para a diretora fazer depois do primeiro contato, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A agenda do GTE BOT faz parte da etapa e é responsabilidade da GTE."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Impressoras",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A escola veio sem nenhuma impressora. Vocês compram e instalam?",
                    },
                    "situacao": "A diretora pergunta sobre impressoras e diz que a escola veio sem nenhuma. Qual é o fluxo correto?",
                    "opcoes": [
                        {
                            "texto": "A escola usa as impressoras de outra unidade até a GTE decidir, sem precisar de solicitação, pois assim o atendimento não fica parado e a escola é atendida mais rápido, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O processo exige a solicitação da unidade e a devolutiva da Gerência."
                        },
                        {
                            "texto": "A diretora deve comprar a impressora que quiser e a GTE apenas instala o driver depois, sem conferir o modelo, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE verifica as impressoras e identifica os modelos antes de instalar e configurar."
                        },
                        {
                            "texto": "A unidade solicita à GTE a aquisição de impressora e aguarda a devolutiva da Gerência. Quando houver impressoras, a GTE verifica as disponíveis, identifica os modelos, instala drivers e configura conforme seus procedimentos.",
                            "correta": True,
                            "feedback": "Certo! A decisão da aquisição é da Gerência, e a GTE entra na verificação, drivers e configuração.",
                            "reacao_cliente": "Entendi, vou fazer o pedido e aguardar."
                        },
                        {
                            "texto": "A GTE compra as impressoras da nova escola e as instala, para que a unidade já abra com tudo pronto, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido é feito pela unidade, e a Gerência dá a devolutiva sobre a aquisição."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "Os 12 logins da equipe",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Cria aí os logins, que já começam segunda.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "WhatsApp GTE",
                        "icone": "bi-whatsapp",
                        "titulo": "Lista enviada pela diretora",
                        "indicadores": [
                            {
                                "rotulo": "Nomes na lista",
                                "valor": "12 funcionários",
                                "cor": "azul",
                            },
                        ],
                    },
                    "situacao": "A diretora manda no WhatsApp uma lista com os 12 nomes dos funcionários (mensagem acima). O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Esperar o primeiro dia de funcionamento para receber os pedidos de login dos próprios funcionários, caso a caso, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE conduz esse pedido de forma planejada, antes do início do funcionamento."
                        },
                        {
                            "texto": "Pedir que cada funcionário envie seus dados individualmente por WhatsApp e criar os logins à medida que forem chegando, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O caminho é o ofício com os dados dos servidores e o chamado no Sistema de Suporte."
                        },
                        {
                            "texto": "Criar os logins direto pela lista do WhatsApp, usando o script, para não atrasar o início do funcionamento da escola, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido precisa de ofício e chamado. A lista em mensagem não é fonte válida."
                        },
                        {
                            "texto": "Orientar a preparar um ofício com os dados dos servidores e abrir um chamado no Sistema de Suporte; conferir se o ofício tem as informações necessárias e acompanhar pelo fluxo da GTE.",
                            "correta": True,
                            "feedback": "Exato! O pedido de logins depende de ofício e chamado. Só assim há rastreio e dados completos.",
                            "reacao_cliente": "Combinado. Vou fazer o ofício e abrir o chamado hoje."
                        }
                    ]
                },
                {
                    "id": 10,
                    "titulo": "Pasta física",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A etapa 11 é a última do checklist.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A etapa 11 é a última do checklist. O que ela exige?",
                    "opcoes": [
                        {
                            "texto": "Criar e organizar a pasta física da nova escola e arquivar nela os documentos e informações pertinentes à unidade.",
                            "correta": True,
                            "feedback": "Correto! A pasta física fecha o processo e guarda a documentação."
                        },
                        {
                            "texto": "Nada: como todos os documentos estão digitalizados no EdSerraON, a pasta física deixou de ser necessária.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta física faz parte do checklist oficial e é obrigatória."
                        },
                        {
                            "texto": "Criar a pasta apenas quando a escola começar a gerar documentos próprios, depois do primeiro mês.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta é criada na implantação, para receber os documentos desde o início."
                        },
                        {
                            "texto": "Pedir que a escola crie e mantenha a própria pasta física, e a GTE só consulta quando precisar, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta física é criada e organizada pela GTE, com os documentos da unidade."
                        }
                    ]
                },
                {
                    "id": 11,
                    "titulo": "Auditoria final",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Então está tudo pronto?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Checklist de implantação",
                        "subtitulo": "O que você já fez",
                        "itens": [
                            {
                                "texto": "Pasta no AD",
                                "marcado": True,
                            },
                            {
                                "texto": "Linha telefônica",
                                "marcado": True,
                            },
                            {
                                "texto": "Cabeamento",
                                "marcado": True,
                            },
                            {
                                "texto": "E-mail INEP",
                                "marcado": True,
                            },
                            {
                                "texto": "Lista de contatos",
                                "marcado": True,
                            },
                            {
                                "texto": "Tecsystem",
                                "marcado": True,
                            },
                            {
                                "texto": "Comunicados",
                                "marcado": True,
                            },
                            {
                                "texto": "GTE Bot",
                                "marcado": True,
                            },
                        ],
                    },
                    "situacao": "Fim do processo. Você já concluiu os itens do checklist abaixo, e a diretora pergunta se está tudo pronto. Qual é a resposta?",
                    "opcoes": [
                        {
                            "texto": "Falta apenas a pasta física, porque impressoras e logins dependem da escola e não contam para a conclusão, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Impressoras e logins também fazem parte do processo e precisam ser acompanhados pela GTE."
                        },
                        {
                            "texto": "Ainda não: faltam as impressoras (solicitação e devolutiva, drivers e configuração), os logins da equipe (ofício e chamado) e a pasta física.",
                            "correta": True,
                            "feedback": "Excelente! Você identificou as etapas 9, 10 e 11. A escola só está pronta quando as 11 frentes estiverem fechadas.",
                            "reacao_cliente": "Obrigada pela clareza. Já sei o que preciso mandar e o que vocês ainda vão fazer."
                        },
                        {
                            "texto": "Falta apenas refazer a Lista de Contatos, com nome e telefone de todos os funcionários da escola, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A lista de contatos é do diretor e dados oficiais da escola, e já foi feita. Faltam outras etapas."
                        },
                        {
                            "texto": "Sim, porque as etapas técnicas principais foram concluídas. Impressoras, logins e pasta física são acompanhamento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. As etapas 9, 10 e 11 fazem parte do checklist oficial."
                        }
                    ]
                }
            ]
        }
    }
]


def get_todos_tutoriais():
    """Retorna todos os módulos de tutorial ordenados."""
    return TUTORIAIS


def get_tutorial_por_slug(slug: str):
    """Busca um tutorial específico pelo seu slug ou retorna None."""
    for item in TUTORIAIS:
        if item["slug"] == slug:
            return item
    return None


def get_navegacao_tutorial(slug: str):
    """Retorna uma tupla (tutorial_anterior, tutorial_proximo) para navegação sequencial."""
    for idx, item in enumerate(TUTORIAIS):
        if item["slug"] == slug:
            anterior = TUTORIAIS[idx - 1] if idx > 0 else None
            proximo = TUTORIAIS[idx + 1] if idx + 1 < len(TUTORIAIS) else None
            return anterior, proximo
    return None, None

# ====================================================================
    # PARTE 2: módulos 8 a 13 (continuação da lista TUTORIAIS)
    # ====================================================================
    {
        "slug": "limpeza-computador",
        "numero": 8,
        "titulo": "Limpeza Profunda de Computador (HD Cheio)",
        "subtitulo": "Temporários, prefetch, logs do Windows, Limpeza de Disco e o passo que realmente libera espaço: perfis de usuário antigos, que exigem conversar com a escola.",
        "categoria": "Hardware & Oficina",
        "icone": "bi-pc-display",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "20 min",
        "resumo": "Rotina padrão de limpeza em quatro etapas, com a ordem, os detalhes de execução e o ponto em que não se decide sozinho: apagar usuários antigos.",
        "tags": ["limpeza", "hd cheio", "temp", "prefetch", "logs", "limpeza de disco", "perfis", "lentidão"],
        "guia": {
            "objetivo": "Executar a rotina padrão de limpeza em um computador com HD cheio ou lento, na ordem correta, tratando arquivos em uso e envolvendo a escola antes de apagar perfis de usuário.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Temporários: temp, %temp% e prefetch",
                    "descricao": "Pressione Windows + R para abrir a janela Executar. Você acessará três pastas diferentes, abrindo uma de cada vez: temp, %temp% e prefetch. Dentro de cada uma, selecione tudo com Ctrl + A e apague. Se o Windows avisar que algum arquivo está em uso e não pode ser apagado, ignore e pule esses arquivos.",
                    "snippet": {
                        "titulo": "Pastas temporárias do sistema (Executar: Win + R)",
                        "linguagem": "Comandos Windows",
                        "codigo": """temp
%temp%
prefetch"""
                    }
                },
                {
                    "numero": 2,
                    "titulo": "Logs do Visualizador de Eventos",
                    "descricao": "Os logs acumulam bastante espaço com o tempo. Pesquise por Visualizador de Eventos no menu Iniciar, expanda Logs do Windows e, nas quatro categorias (Aplicativo, Segurança, Instalação e Sistema), clique com o botão direito, escolha Limpar Log e confirme apenas em Limpar (não é necessário salvar)."
                },
                {
                    "numero": 3,
                    "titulo": "Limpeza de Disco",
                    "descricao": "Pesquise por Limpeza de Disco no menu Iniciar, selecione a unidade principal (geralmente C:), marque as caixas dos arquivos que podem ser excluídos (Lixeira, Arquivos Temporários de Internet etc.) e confirme a exclusão."
                },
                {
                    "numero": 4,
                    "titulo": "Perfis antigos: a etapa que mais libera espaço",
                    "descricao": "No Explorador de Arquivos, vá até C:\\Usuários. Se o computador tiver muitos usuários criados, entre em contato com a escola. Verifique com a equipe a possibilidade de apagar usuários antigos que não usam mais aquela máquina ou de funcionários que já não trabalham lá. Deletar perfis inativos é o que mais desocupa o HD.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Quem decide é a escola, não você",
                        "texto": "Um perfil pode conter documentos de alguém que ainda usa o computador. Apagar sem confirmar é o erro mais caro desta rotina, porque não tem volta."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Cláudia Ramos",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Vale Verde",
            "cliente_avatar_iniciais": "CR",
            "canal": "WhatsApp GTE + Acesso remoto",
            "canal_icone": "bi-pc-display",
            "tipo_interlocutor": "externo",
            "momento": "Quarta-feira • 14:00",
            "mensagem_inicial": "Boa tarde, GTE! O computador da secretaria está super lento e o Windows avisa que o disco está quase cheio. Ele é usado por várias pessoas aqui, ao longo dos anos. Dá para vocês limparem? Pode acessar remotamente, só avisa antes de mexer nas pastas das pessoas.",
            "contexto_extra": "Quarta-feira, 14h. Você já está conectado por acesso remoto ao computador. O disco C: está com 3% livres.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Ordem da rotina",
                    "cena": {
                        "interlocutor_nome": "Cláudia Ramos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Vale Verde",
                        "interlocutor_iniciais": "CR",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quarta-feira • 14:00",
                        "mensagem": "Boa tarde, GTE! O computador da secretaria está super lento e o Windows avisa que o disco está quase cheio. Ele é usado por várias pessoas aqui, ao longo dos anos. Dá para vocês limparem? Pode acessar remotamente, só avisa antes de mexer nas pastas das pessoas.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · Disco local (C:)",
                        "barras": [
                            {
                                "rotulo": "Disco C:",
                                "percentual": 97,
                                "texto": "3% livres",
                            },
                        ],
                        "legenda": "Aviso do Windows: o disco está quase cheio.",
                    },
                    "situacao": "Qual é a sequência correta das quatro etapas da rotina padrão de limpeza?",
                    "opcoes": [
                        {
                            "texto": "Limpeza de Disco → temporários → perfis antigos → logs, porque a ferramenta nativa do Windows cobre tudo o que for seguro.",
                            "correta": False,
                            "feedback": "Incorreto. A ordem do guia é temporários, logs, Limpeza de Disco e perfis. A Limpeza de Disco não substitui as demais."
                        },
                        {
                            "texto": "Temporários (temp, %temp%, prefetch) → logs do Visualizador de Eventos → Limpeza de Disco → perfis antigos de usuário.",
                            "correta": True,
                            "feedback": "Correto! A ordem vai das ações simples e seguras até a que exige consultar a escola e mais libera espaço."
                        },
                        {
                            "texto": "Logs → perfis antigos → Limpeza de Disco → temporários, para liberar espaço nos logs antes de abrir as pastas de usuários.",
                            "correta": False,
                            "feedback": "Incorreto. A rotina começa pelos temporários (Win + R) e termina nos perfis antigos."
                        },
                        {
                            "texto": "Perfis antigos → temporários → logs → Limpeza de Disco, porque o que mais libera espaço deve vir primeiro.",
                            "correta": False,
                            "feedback": "Incorreto. Apesar de liberar mais espaço, apagar perfis exige contato com a escola e deve ficar por último."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Os três comandos do Executar",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você já está conectado ao computador da secretaria e vai abrir o Executar com Windows + R.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Você abre o Executar com Windows + R. Qual é o procedimento correto?",
                    "opcoes": [
                        {
                            "texto": "Digitar temp, %temp% e prefetch de uma só vez no campo do Executar, separados por vírgula, para abrir as três juntas.",
                            "correta": False,
                            "feedback": "Incorreto. O Executar abre um caminho de cada vez."
                        },
                        {
                            "texto": "Abrir temp, %temp% e prefetch, mas apagar somente os arquivos mais antigos de cada pasta, para não afetar o funcionamento atual.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é selecionar tudo (Ctrl + A) e apagar, pulando apenas o que estiver em uso."
                        },
                        {
                            "texto": "Abrir temp, depois %temp%, depois prefetch, sempre uma pasta de cada vez; em cada uma, Ctrl + A e apagar.",
                            "correta": True,
                            "feedback": "Exato! São três pastas diferentes, abertas uma de cada vez, e cada uma é esvaziada por completo."
                        },
                        {
                            "texto": "Abrir só a pasta %temp%, que é a dos arquivos temporários do usuário, porque as outras duas são do sistema e não podem ser mexidas.",
                            "correta": False,
                            "feedback": "Incorreto. As três pastas fazem parte da rotina: temp, %temp% e prefetch."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Arquivo em uso",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Ao apagar a pasta %temp%, o Windows exibe um aviso de arquivo em uso.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Windows · Excluir pasta %temp%",
                        "linhas": [
                            {
                                "texto": "O arquivo está em uso e não pode ser excluído.",
                                "tipo": "erro",
                            },
                        ],
                    },
                    "situacao": "Ao apagar a pasta %temp%, o Windows exibe o aviso mostrado abaixo. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Encerrar à força os processos do Gerenciador de Tarefas até o arquivo ser liberado, para apagar tudo sem deixar sobras.",
                            "correta": False,
                            "feedback": "Incorreto. Forçar o encerramento de processos pode travar programas da secretaria. O procedimento é pular o arquivo."
                        },
                        {
                            "texto": "Parar a limpeza dessa pasta e reiniciar o computador, para só então tentar de novo com tudo desbloqueado.",
                            "correta": False,
                            "feedback": "Incorreto. Não é preciso interromper. O Windows avisa, você pula e segue com o restante."
                        },
                        {
                            "texto": "Mover o arquivo em uso para outra pasta, para esvaziar a pasta original e concluir a limpeza.",
                            "correta": False,
                            "feedback": "Incorreto. Mover um arquivo em uso também não é possível, e não resolve o problema do espaço."
                        },
                        {
                            "texto": "Ignorar e pular esse arquivo, continuando a exclusão do restante.",
                            "correta": True,
                            "feedback": "Correto! O guia manda pular os arquivos em uso. Eles pertencem a programas abertos e serão apagados depois, em outra limpeza."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Limpando os logs",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você abre o Visualizador de Eventos para limpar os logs.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Visualizador de Eventos",
                        "icone": "bi-journal-text",
                        "titulo": "Logs do Windows",
                        "itens": ["Aplicativo", "Segurança", "Instalação", "Sistema", "Eventos Encaminhados"],
                    },
                    "situacao": "No Visualizador de Eventos, em Logs do Windows, quais logs você limpa e como?",
                    "opcoes": [
                        {
                            "texto": "Aplicativo, Segurança, Instalação e Sistema: em cada um, botão direito > Limpar Log > confirmar apenas em Limpar, sem salvar.",
                            "correta": True,
                            "feedback": "Certo! São as quatro categorias, cada uma limpa sem a necessidade de salvar."
                        },
                        {
                            "texto": "Somente Aplicativo e Sistema, que são os que mais crescem, deixando Segurança e Instalação intactos por cautela.",
                            "correta": False,
                            "feedback": "Incorreto. O guia manda limpar as quatro categorias."
                        },
                        {
                            "texto": "Apagar a pasta Logs do Windows direto no Explorador de Arquivos, que é mais rápido do que limpar um por um.",
                            "correta": False,
                            "feedback": "Incorreto. A limpeza é feita pelo Visualizador de Eventos. Apagar a pasta no Explorador pode corromper o sistema."
                        },
                        {
                            "texto": "As quatro categorias, mas escolhendo “Salvar e Limpar” em cada uma, para ter cópia caso a GTE precise consultar depois.",
                            "correta": False,
                            "feedback": "Incorreto. Não é necessário salvar, e salvar ocuparia justamente o espaço que você quer liberar."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Limpeza de Disco",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Você abre a ferramenta Limpeza de Disco.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Qual é o procedimento correto na ferramenta Limpeza de Disco?",
                    "opcoes": [
                        {
                            "texto": "Pular essa ferramenta, porque ela só repete o que já foi feito nos temporários e nos logs, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A Limpeza de Disco é a terceira etapa da rotina e limpa itens que as anteriores não cobrem."
                        },
                        {
                            "texto": "Pesquisar Limpeza de Disco, selecionar a unidade principal (C:), marcar os arquivos que podem ser excluídos (como Lixeira e Arquivos Temporários de Internet) e confirmar.",
                            "correta": True,
                            "feedback": "Correto! É uma ferramenta nativa, e a seleção dos itens é consciente, e não “marcar tudo”."
                        },
                        {
                            "texto": "Marcar absolutamente todas as caixas, inclusive as que o Windows alerta como necessárias, para garantir uma limpeza completa, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Marque os itens que podem ser excluídos, e não tudo cegamente."
                        },
                        {
                            "texto": "Selecionar todas as unidades do computador, incluindo pendrives e unidades de rede, para liberar o máximo de espaço possível, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A unidade correta é a principal, geralmente C:."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Descobrindo os perfis antigos",
                    "cena": {
                        "interlocutor_nome": "Acesso remoto",
                        "interlocutor_cargo": "Limpeza do computador da secretaria",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "AR",
                        "tipo_interlocutor": "interno",
                        "canal": "Acesso remoto",
                        "canal_icone": "bi-display",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Depois das três primeiras etapas, o disco subiu apenas de 3% para 9% livres.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-folder2-open",
                        "titulo": "C:\\Usuários",
                        "barras": [
                            {
                                "rotulo": "Disco C:",
                                "percentual": 91,
                                "texto": "9% livres",
                            },
                        ],
                        "tabela": {
                            "colunas": ["Pasta de usuário", "Última modificação"],
                            "linhas": [
                                ["Pasta com nome que você não reconhece", "—"],
                                ["Pasta com nome que você não reconhece", "—"],
                                [
                                    "Pasta antiga",
                                    {
                                        "texto": "2019",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "Pasta antiga",
                                    {
                                        "texto": "2019",
                                        "cor": "amarelo",
                                    },
                                ],
                                ["... mais 27 pastas", ""],
                            ],
                            "legenda": "Amostra das pastas de usuários",
                        },
                        "legenda": "Há 31 pastas de usuários no total; a tabela mostra uma amostra.",
                    },
                    "situacao": "Depois das três primeiras etapas, o disco só subiu de 3% para 9% livres. Em C:\\Usuários há 31 pastas de usuários (amostra abaixo), algumas com nomes que você não reconhece e outras com datas de 2019. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Deixar os perfis como estão e informar à escola que a limpeza foi concluída, porque o espaço liberado foi suficiente, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. 9% livres ainda é pouco, e o que mais desocupa o HD é justamente a limpeza dos perfis antigos."
                        },
                        {
                            "texto": "Apagar apenas os perfis com datas de 2019 ou anteriores, já que são os mais antigos e dificilmente alguém ainda precisa deles.",
                            "correta": False,
                            "feedback": "Incorreto. A data da pasta não prova que ninguém usa o perfil. Quem confirma é a equipe da escola."
                        },
                        {
                            "texto": "Entrar em contato com a escola, mostrar a lista de usuários e confirmar quais não usam mais a máquina ou são de funcionários que já saíram.",
                            "correta": True,
                            "feedback": "Exato! O guia manda contatar a escola. Os perfis antigos são a maior fonte de espaço, mas a decisão de apagar é deles.",
                            "reacao_cliente": "Posso ver essa lista? Tem gente que nem trabalha mais aqui."
                        },
                        {
                            "texto": "Apagar todos os usuários que você não reconhece, porque são certamente de funcionários antigos e o espaço é prioridade.",
                            "correta": False,
                            "feedback": "Incorreto. Nomes desconhecidos para você podem ser de pessoas que ainda usam a máquina. A confirmação é da escola."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "“Apaga todos, menos o meu”",
                    "cena": {
                        "interlocutor_nome": "Cláudia Ramos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Vale Verde",
                        "interlocutor_iniciais": "CR",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Acesso remoto",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Quarta-feira • tarde",
                        "mensagem": "Dessa lista, só o meu e o da diretora ainda usam. Apaga todo o resto.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Windows",
                        "icone": "bi-folder2-open",
                        "titulo": "C:\\Usuários",
                        "tabela": {
                            "colunas": ["Pasta de usuário", "Situação"],
                            "linhas": [
                                [
                                    "Pasta da Cláudia",
                                    {
                                        "texto": "Em uso",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "Pasta da diretora",
                                    {
                                        "texto": "Em uso",
                                        "cor": "verde",
                                    },
                                ],
                                {
                                    "celulas": [
                                        "Professora_Mari",
                                        {
                                            "texto": "Cláudia disse que a professora Mari usa o computador às sextas",
                                            "cor": "amarelo",
                                        },
                                    ],
                                    "destaque": True,
                                },
                                ["Outras pastas antigas", "—"],
                            ],
                            "legenda": "Pastas citadas na conversa",
                        },
                    },
                    "situacao": "Você reconhece na lista a pasta “Professora_Mari”, e a Cláudia mencionou, no começo da conversa, que a professora Mari usa o computador às sextas. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Não apagar nenhum perfil e encerrar o atendimento, para evitar responsabilidade por qualquer perda de arquivo, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Perfis realmente inativos devem ser apagados, pois é o que mais libera espaço. Basta confirmar com a escola."
                        },
                        {
                            "texto": "Apagar todos, mas fazer um backup antes de cada perfil, para o caso de alguém reclamar depois, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Não é o procedimento do guia, e com disco quase cheio não há espaço para backup. O ponto é confirmar antes de apagar."
                        },
                        {
                            "texto": "Apagar todos os perfis, exceto os da Cláudia e da diretora, porque a escola autorizou formalmente por mensagem, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A autorização foi baseada em uma lista incompleta, e você notou a divergência. Apagar sem confirmar pode perder documentos."
                        },
                        {
                            "texto": "Apontar a divergência antes de apagar: confirmar com a Cláudia se a professora Mari ainda usa a máquina, e só apagar o que ficar claro que não é usado.",
                            "correta": True,
                            "feedback": "Certo! Confirmar a informação antes de uma exclusão irreversível é a postura certa, mesmo com a autorização da escola.",
                            "reacao_cliente": "Verdade, a Mari usa às sextas! Obrigada por avisar, mantenha o perfil dela."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Fechando o atendimento",
                    "cena": {
                        "interlocutor_nome": "Fechamento do atendimento",
                        "interlocutor_cargo": "Registro do que foi feito",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FA",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento do atendimento",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quarta-feira • fim do atendimento",
                        "mensagem": "O disco chegou a 34% livres. O atendimento foi feito por acesso remoto, a pedido pelo WhatsApp, sem chamado no GLPI.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Resumo do atendimento",
                        "subtitulo": "EMEF Vale Verde",
                        "campos": [
                            {
                                "rotulo": "Disco C:",
                                "valor": "34% livres",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "Canal do pedido",
                                "valor": "WhatsApp",
                            },
                            {
                                "rotulo": "Forma de atendimento",
                                "valor": "Acesso remoto",
                            },
                            {
                                "rotulo": "Chamado no GLPI",
                                "valor": "Nenhum",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Disco com 34% livres e o atendimento foi feito por acesso remoto, a pedido pelo WhatsApp, sem chamado no GLPI. O que ainda precisa ser feito?",
                    "opcoes": [
                        {
                            "texto": "Registrar a ação no Formulário de Assessoramento (como atendimento sem chamado) e lançar na Agenda do Setor o que foi executado.",
                            "correta": True,
                            "feedback": "Correto! Sem chamado, o registro é no Formulário de Assessoramento, e a Agenda do Setor completa o diário do dia.",
                            "reacao_cliente": "Ficou perfeito, o computador está rápido. Obrigada, equipe!"
                        },
                        {
                            "texto": "Abrir um chamado no GLPI e fechar na hora com os 7 passos, em nome da Cláudia, para ficar tudo no sistema, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Sem chamado, o registro é no Formulário de Assessoramento."
                        },
                        {
                            "texto": "Nada: como o problema foi resolvido e a escola agradeceu, o atendimento está concluído, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Atendimento sem chamado exige registro no formulário, para o trabalho ser contabilizado."
                        },
                        {
                            "texto": "Enviar à escola um relatório por e-mail com as quatro etapas, e dispensar o registro interno, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O retorno à escola não substitui o registro interno no Formulário de Assessoramento e na Agenda."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "inserir-pc-dominio",
        "numero": 9,
        "titulo": "Identificação e Ingresso de PCs no Domínio",
        "subtitulo": "Prefixos 08-D, 08-N e 08-O, plaqueta de patrimônio e o plano B pelo endereço físico (MAC): como nomear a máquina antes de ela entrar na rede.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-pc-display-horizontal",
        "nivel": "Nível 2 • Suporte Técnico",
        "tempo_estimado": "15 min",
        "resumo": "Nomear corretamente cada equipamento antes de inseri-lo no domínio: patrimônio quando há plaqueta, seis primeiros caracteres do endereço físico quando não há. Inclui um aviso honesto: a etapa técnica de ingresso ainda não está no guia.",
        "tags": ["domínio", "patrimônio", "08-D", "08-N", "08-O", "endereço físico", "mac", "ipconfig", "plaqueta"],
        "guia": {
            "objetivo": "Identificar o tipo do equipamento, escolher o prefixo correto, usar o patrimônio como base do nome quando houver plaqueta e, quando não houver, obter o endereço físico pelo CMD para compor a identificação provisória.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Antes de inserir no domínio: o equipamento tem plaqueta?",
                    "descricao": "Verifique se o computador possui etiqueta de patrimônio. Se possuir, o número do patrimônio é utilizado como padrão para compor o nome do equipamento, conforme o procedimento adotado. O prefixo do nome depende do tipo do equipamento.",
                    "itens": ["08-D: CPU", "08-N: Notebook", "08-O: Outros"]
                },
                {
                    "numero": 2,
                    "titulo": "Computador sem patrimônio: identificação provisória pelo endereço físico",
                    "descricao": "Sem plaqueta, siga as etapas: abra o Prompt de Comando (CMD); digite ipconfig /all e pressione Enter; localize o adaptador de rede em uso e procure o campo Endereço Físico; use os 6 primeiros caracteres do endereço físico como identificação provisória, seguindo o padrão correspondente ao tipo de equipamento.",
                    "snippet": {
                        "titulo": "Comando para obter o endereço físico",
                        "linguagem": "CMD",
                        "codigo": "ipconfig /all"
                    },
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Exemplo do guia",
                        "texto": "Se o endereço físico for A0-D3-C1-6A-50-66, a identificação provisória usa A0-D3-C1."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "O que este guia ainda não cobre",
                    "descricao": "A parte do procedimento que descreve o ingresso propriamente dito no domínio ainda está marcada como “a completar” no Guia Prático. Enquanto isso, não improvise: peça o passo a passo a um técnico ou à assessora, e sugira que ele seja incluído no guia.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Não há atalho inventado aqui",
                        "texto": "Se o procedimento não está documentado, a resposta certa é perguntar a quem sabe, e não “lembrar de como foi na outra vez”."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Fábio Nunes",
            "cliente_cargo": "Coordenador Administrativo",
            "cliente_unidade": "EMEF Rio Branco",
            "cliente_avatar_iniciais": "FN",
            "canal": "Balcão da Oficina GTE",
            "canal_icone": "bi-pc-display-horizontal",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira • 10:00",
            "mensagem_inicial": "Bom dia! Estamos remanejando três equipamentos para a nossa escola nova: uma CPU com plaqueta, um notebook que está sem a etiqueta (soltou na viagem) e um computador “all-in-one” que veio com o patrimônio no próprio gabinete. Precisam entrar no domínio hoje, para os professores logarem amanhã.",
            "contexto_extra": "Quinta-feira, 10h. Os três equipamentos estão em cima da bancada, ligados. Você tem o Guia Prático aberto na seção de domínio.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Escolhendo o prefixo",
                    "cena": {
                        "interlocutor_nome": "Fábio Nunes",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "EMEF Rio Branco",
                        "interlocutor_iniciais": "FN",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Quinta-feira • 10:00",
                        "mensagem": "Bom dia! Estamos remanejando três equipamentos para a nossa escola nova: uma CPU com plaqueta, um notebook que está sem a etiqueta (soltou na viagem) e um computador “all-in-one” que veio com o patrimônio no próprio gabinete. Precisam entrar no domínio hoje, para os professores logarem amanhã.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Equipamentos na bancada",
                        "subtitulo": "Remanejados para a escola nova",
                        "tabela": {
                            "colunas": ["", "Equipamento", "Identificação física"],
                            "linhas": [
                                [
                                    "(A)",
                                    "CPU",
                                    {
                                        "texto": "Com plaqueta",
                                        "cor": "verde",
                                    },
                                ],
                                [
                                    "(B)",
                                    "Notebook",
                                    {
                                        "texto": "Sem etiqueta (soltou na viagem)",
                                        "cor": "vermelho",
                                    },
                                ],
                                [
                                    "(C)",
                                    "Computador all-in-one",
                                    {
                                        "texto": "Patrimônio no próprio gabinete",
                                        "cor": "verde",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Para cada um dos três equipamentos, qual é o prefixo de identificação correto? (A) a CPU com plaqueta; (B) o notebook sem etiqueta; (C) o all-in-one com patrimônio.",
                    "opcoes": [
                        {
                            "texto": "(A) 08-D; (B) 08-N; (C) 08-O, porque não é nem CPU avulsa nem notebook.",
                            "correta": True,
                            "feedback": "Correto! CPU é 08-D, notebook é 08-N, e o que não for nenhum dos dois entra em 08-O (Outros).",
                            "reacao_cliente": "Ótimo. Pode ir me explicando enquanto vai identificando?"
                        },
                        {
                            "texto": "(A) 08-D; (B) 08-N; (C) 08-D, porque o prefixo depende de ele ter ou não patrimônio, e não do tipo do equipamento.",
                            "correta": False,
                            "feedback": "Incorreto. O prefixo depende do tipo do equipamento. O patrimônio entra como base do nome, mas não muda o prefixo."
                        },
                        {
                            "texto": "(A) 08-D; (B) 08-O; (C) 08-D, porque o all-in-one tem a CPU embutida no gabinete.",
                            "correta": False,
                            "feedback": "Incorreto. O notebook tem prefixo próprio (08-N). O all-in-one, por não ser CPU avulsa, entra em 08-O."
                        },
                        {
                            "texto": "(A) 08-N; (B) 08-N; (C) 08-O, porque ambos computadores portáteis usam o mesmo padrão.",
                            "correta": False,
                            "feedback": "Incorreto. A CPU é 08-D. O prefixo 08-N é apenas para notebooks."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Quando existe plaqueta",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Guia Prático · domínio",
                        "canal_icone": "bi-book",
                        "momento": "Quinta-feira • 10:10",
                        "mensagem": "A CPU e o all-in-one têm plaqueta de patrimônio.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para a CPU e o all-in-one, que têm plaqueta, como você define a base do nome do equipamento?",
                    "opcoes": [
                        {
                            "texto": "Usando o endereço físico, que é único para cada placa de rede, e portanto é mais confiável do que a plaqueta.",
                            "correta": False,
                            "feedback": "Incorreto. O endereço físico é o plano B, para equipamentos sem patrimônio."
                        },
                        {
                            "texto": "Usando o número do patrimônio como padrão para compor o nome, com o prefixo do tipo correspondente.",
                            "correta": True,
                            "feedback": "Certo! Com plaqueta, o patrimônio é a base do nome, e é ele que liga o computador ao inventário."
                        },
                        {
                            "texto": "Escolhendo um nome livre que a escola preferir, desde que comece com o prefixo certo, para facilitar a identificação local.",
                            "correta": False,
                            "feedback": "Incorreto. O nome é padronizado a partir do patrimônio. Nomes livres quebram a identificação da rede."
                        },
                        {
                            "texto": "Usando o nome do usuário principal do computador, com o prefixo, porque é assim que a escola reconhece a máquina.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do equipamento segue o patrimônio, e não o usuário, que pode mudar."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Notebook sem plaqueta: obtendo o endereço físico",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Guia Prático · domínio",
                        "canal_icone": "bi-book",
                        "momento": "Quinta-feira • 10:20",
                        "mensagem": "O notebook está sem etiqueta, e você precisa de uma informação do próprio equipamento para a identificação provisória.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "O notebook está sem etiqueta. Como você obtém a informação para a identificação provisória?",
                    "opcoes": [
                        {
                            "texto": "Procurar na caixa do notebook o número de série e usá-lo para compor a identificação, já que equivale a uma plaqueta.",
                            "correta": False,
                            "feedback": "Incorreto. O número de série não é o padrão. A identificação provisória vem do endereço físico."
                        },
                        {
                            "texto": "Abrir o CMD e digitar ipconfig, sem /all, que já mostra o endereço físico de todos os adaptadores.",
                            "correta": False,
                            "feedback": "Incorreto. O ipconfig simples mostra o endereço IP, mas não o Endereço Físico. É preciso o ipconfig /all."
                        },
                        {
                            "texto": "Abrir o CMD, digitar ipconfig /all, achar o adaptador de rede em uso e anotar o campo Endereço Físico.",
                            "correta": True,
                            "feedback": "Exato! É a sequência do guia."
                        },
                        {
                            "texto": "Abrir as Configurações do Windows, em Sistema > Sobre, e copiar o nome do dispositivo como identificação provisória.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do dispositivo não é o endereço físico. O guia pede o campo Endereço Físico do CMD."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Qual adaptador?",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Prompt de Comando",
                        "canal_icone": "bi-terminal",
                        "momento": "Quinta-feira • 10:30",
                        "mensagem": "O comando mostra três adaptadores: Ethernet (desconectado), Wi-Fi (conectado) e um adaptador virtual de VPN.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Prompt de Comando · notebook sem etiqueta",
                        "linhas": [
                            {
                                "texto": "C:\\Users\\suporte>ipconfig /all",
                                "tipo": "prompt",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador Ethernet Ethernet:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : mídia desconectada",
                                "tipo": "aviso",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : 3C-52-82-11-A0-4D",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador de Rede sem Fio Wi-Fi:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : conectado",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : B4-7C-9A-21-5E-F0",
                            },
                            {
                                "texto": "",
                            },
                            {
                                "texto": "Adaptador Ethernet VPN Virtual:",
                            },
                            {
                                "texto": "   Descrição . . . . . . . . . . . . . . . : Adaptador virtual de VPN",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : 00-FF-1B-6D-2A-90",
                            },
                        ],
                        "legenda": "Endereços de exemplo para o treinamento; o do Wi-Fi vem do enunciado.",
                    },
                    "situacao": "O ipconfig /all mostra três adaptadores: Ethernet (desconectado), Wi-Fi (conectado) e um adaptador virtual de VPN. Qual endereço físico usar?",
                    "opcoes": [
                        {
                            "texto": "Os três, juntos, para ter certeza de que a identificação cobre qualquer tipo de conexão.",
                            "correta": False,
                            "feedback": "Incorreto. A identificação provisória usa um único endereço físico, o do adaptador em uso."
                        },
                        {
                            "texto": "O do adaptador virtual de VPN, porque é sempre o primeiro que aparece na lista do ipconfig /all.",
                            "correta": False,
                            "feedback": "Incorreto. A ordem da lista não é critério, e o adaptador virtual não é o físico em uso."
                        },
                        {
                            "texto": "O do adaptador Ethernet, porque a conexão por cabo é a que o notebook usará em definitivo.",
                            "correta": False,
                            "feedback": "Incorreto. O guia pede o adaptador em uso. O Ethernet está desconectado."
                        },
                        {
                            "texto": "O do adaptador de rede em uso, o do Wi-Fi conectado.",
                            "correta": True,
                            "feedback": "Correto! O guia diz “o adaptador de rede em uso”. Os outros não representam o que o notebook está usando."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Compondo a identificação provisória",
                    "cena": {
                        "interlocutor_nome": "Rotina de domínio",
                        "interlocutor_cargo": "Identificação de equipamentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "RD",
                        "tipo_interlocutor": "interno",
                        "canal": "Prompt de Comando",
                        "canal_icone": "bi-terminal",
                        "momento": "Quinta-feira • 10:35",
                        "mensagem": "O adaptador Wi-Fi mostra o Endereço Físico B4-7C-9A-21-5E-F0.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "terminal_cmd",
                        "titulo": "Prompt de Comando · adaptador Wi-Fi",
                        "linhas": [
                            {
                                "texto": "Adaptador de Rede sem Fio Wi-Fi:",
                            },
                            {
                                "texto": "   Estado da mídia. . . . . . . . . . . . . : conectado",
                            },
                            {
                                "texto": "   Endereço Físico . . . . . . . . . . . . : B4-7C-9A-21-5E-F0",
                                "tipo": "destaque",
                            },
                        ],
                    },
                    "situacao": "O adaptador Wi-Fi mostra o Endereço Físico B4-7C-9A-21-5E-F0. Qual é a parte que compõe a identificação provisória do notebook?",
                    "opcoes": [
                        {
                            "texto": "Os 6 primeiros caracteres: B4-7C-9A, combinados com o prefixo 08-N do notebook.",
                            "correta": True,
                            "feedback": "Perfeito! Seguindo o exemplo do guia (A0-D3-C1-6A-50-66 vira A0-D3-C1), você usa os primeiros 6 caracteres, e o prefixo 08-N pelo tipo."
                        },
                        {
                            "texto": "Os 6 primeiros caracteres: B4-7C-9A, mas com o prefixo 08-D, porque o notebook também é um computador.",
                            "correta": False,
                            "feedback": "Incorreto. Notebook é 08-N. O prefixo 08-D é para CPU."
                        },
                        {
                            "texto": "O endereço físico completo, B4-7C-9A-21-5E-F0, com o prefixo 08-N, porque identifica o equipamento sem ambiguidades.",
                            "correta": False,
                            "feedback": "Incorreto. A identificação provisória usa só os 6 primeiros caracteres."
                        },
                        {
                            "texto": "Os 6 últimos caracteres: 21-5E-F0, combinados com 08-N, porque é a parte que mais varia entre placas.",
                            "correta": False,
                            "feedback": "Incorreto. O guia usa os 6 primeiros caracteres, como no exemplo A0-D3-C1."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "O passo que o guia ainda não descreve",
                    "cena": {
                        "interlocutor_nome": "Fábio Nunes",
                        "interlocutor_cargo": "Coordenador Administrativo",
                        "interlocutor_unidade": "EMEF Rio Branco",
                        "interlocutor_iniciais": "FN",
                        "tipo_interlocutor": "externo",
                        "canal": "Balcão da Oficina GTE",
                        "canal_icone": "bi-tools",
                        "momento": "Quinta-feira • 10:50",
                        "mensagem": "E agora, o que se faz para entrar no domínio? Me explica rapidinho.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Guia Prático · seção de domínio",
                        "subtitulo": "Conforme está escrito hoje",
                        "itens": [
                            {
                                "codigo": "08-D",
                                "texto": "CPU",
                            },
                            {
                                "codigo": "08-N",
                                "texto": "Notebook",
                            },
                            {
                                "codigo": "08-O",
                                "texto": "Outros",
                            },
                            {
                                "texto": "Como entrar no domínio: parte do procedimento ainda marcada para ser completada",
                                "destaque": True,
                            },
                        ],
                    },
                    "situacao": "Com os três equipamentos identificados, Fábio quer saber o que se faz para entrar no domínio. Você abre o Guia Prático e vê que essa parte do procedimento está marcada para ser completada (seção abaixo). O que faz?",
                    "opcoes": [
                        {
                            "texto": "Seguir o que você lembra de ter visto em outra máquina e inserir os três computadores, para cumprir o prazo de amanhã, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Inserir máquinas no domínio por memória pode gerar nomes duplicados e problemas de permissões, difíceis de desfazer."
                        },
                        {
                            "texto": "Admitir que o passo a passo de ingresso ainda não está documentado, pedir a orientação de um técnico ou da assessora e sugerir que o guia seja completado, sem improvisar.",
                            "correta": True,
                            "feedback": "Correto! Quando o procedimento não está documentado, a resposta certa é consultar quem sabe, e não arriscar no domínio da Prefeitura.",
                            "reacao_cliente": "Tudo bem, prefiro esperar o técnico confirmar."
                        },
                        {
                            "texto": "Dizer ao Fábio que a escola pode inserir sozinha os computadores no domínio, com as credenciais da diretora, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. As credenciais e o ingresso no domínio são responsabilidade da GTE. Delegar para a escola cria risco de segurança."
                        },
                        {
                            "texto": "Procurar um tutorial na internet sobre como inserir um PC no domínio do Windows e seguir à risca, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O domínio da Prefeitura tem regras próprias. Tutoriais genéricos não valem para o ambiente da GTE."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "armazenamento-email-auxiliar",
        "numero": 10,
        "titulo": "Armazenamento de E-mail & E-mail Auxiliar (@prof)",
        "subtitulo": "E-mail institucional cheio: diagnosticar o que ocupa espaço, limpar com a escola, criar o e-mail auxiliar no Admin Console, transferir, esvaziar lixeiras e validar com um teste real.",
        "categoria": "Contas & E-mail",
        "icone": "bi-envelope-paper",
        "nivel": "Nível 3 • Crítico / Alta Complexidade",
        "tempo_estimado": "25 min",
        "resumo": "O atendimento mais delicado de contas: mexer em arquivos de uma escola sem apagar o que não pode, criar a conta @prof, transferir propriedade, esvaziar lixeiras (onde o espaço realmente volta) e orientar o uso correto das duas contas.",
        "tags": ["e-mail institucional", "armazenamento", "@prof", "admin console", "drive", "lixeira", "gmail", "e-mail auxiliar"],
        "guia": {
            "objetivo": "Restabelecer o envio e recebimento de uma escola com o e-mail cheio, limpando junto com o solicitante, recorrendo ao e-mail auxiliar @prof quando não for possível apagar e validando o resultado antes de encerrar.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Receber o pedido e investigar junto com o solicitante",
                    "descricao": "Quando o e-mail institucional da escola fica sem espaço, é impossível enviar e receber mensagens, o que prejudica atividades da escola. Quando uma escola pedir aumento de capacidade ou liberação de espaço: sempre que possível, solicite a formalização do pedido pelo e-mail institucional; peça ao solicitante que acesse o e-mail no computador; acesse o computador remotamente; e analise com ele a causa do armazenamento cheio.",
                    "itens": [
                        "Motivos comuns: fotos e vídeos no Drive, lixeira cheia (Drive e Gmail) e rascunhos de e-mail com anexos.",
                        "Limpe o que for possível junto com o solicitante, de preferência a pessoa que recebe e envia e-mails na escola."
                    ]
                },
                {
                    "numero": 2,
                    "titulo": "Quando não dá para apagar: o e-mail auxiliar",
                    "descricao": "Haverá cenários em que não é possível apagar documentos, fotos ou vídeos. Nesses casos, cria-se um e-mail auxiliar no admin.google.com (Admin Console) com o mesmo nome do e-mail institucional, porém com o endereço @prof.serra.es.gov.br. O e-mail auxiliar é apenas para uso interno da escola.",
                    "snippet": {
                        "titulo": "Exemplo oficial: conta principal x auxiliar",
                        "linguagem": "Padrão Google Workspace",
                        "codigo": """E-mail institucional (comunicação): emeffeurosa@serra.es.gov.br
E-mail auxiliar (repositório):      emeffeurosa@prof.serra.es.gov.br"""
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Transferência e liberação de espaço",
                    "descricao": "Compartilhe as pastas ou arquivos pesados do Drive da conta principal com o e-mail auxiliar e transfira a propriedade (ou baixe e envie novamente). Depois, exclua os originais da conta principal somente após confirmar que estão na conta auxiliar. Em seguida, esvazie a Lixeira do Drive e a Lixeira do Gmail da conta principal: o armazenamento só é liberado após a exclusão definitiva. Exclua também rascunhos antigos com anexos pesados.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Apagou e o espaço não voltou?",
                        "texto": "Quase sempre é a lixeira. O item excluído continua ocupando espaço até ser eliminado definitivamente do Drive e do Gmail."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Validação e orientação final",
                    "descricao": "Acesse a página de armazenamento da conta principal e confirme que o uso total caiu a um nível seguro. Faça um e-mail de teste para garantir que o fluxo de mensagens foi restabelecido. Oriente o responsável: toda comunicação externa da escola (comunidade, secretaria, fornecedores) continua sendo feita pelo e-mail oficial (@serra.es.gov.br); o e-mail auxiliar fica logado no navegador apenas como repositório interno de arquivos e mídias.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Duas contas, dois papéis",
                        "texto": "A conta principal comunica. A auxiliar guarda. Misturar os papéis cria problema de comunicação e de identidade da escola."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Teresa Campos",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Feu Rosa",
            "cliente_avatar_iniciais": "TC",
            "canal": "WhatsApp GTE (e-mail cheio)",
            "canal_icone": "bi-envelope-paper",
            "tipo_interlocutor": "externo",
            "momento": "Terça-feira • 09:30",
            "mensagem_inicial": "Socorro! O e-mail da escola parou. Apareceu que está sem espaço e já não recebo nem mando nada. Tenho um ofício para enviar hoje para a SEDU, e não estou conseguindo nem responder as famílias. Dá para vocês aumentarem o espaço? Não podemos perder nenhuma foto de evento, a diretora é muito apegada a isso.",
            "contexto_extra": "Terça-feira, 09h30. O e-mail institucional da EMEF Feu Rosa está cheio. A secretária é a pessoa que cuida da caixa de entrada da escola.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Formalizar o pedido?",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • 09:30",
                        "mensagem": "Socorro! O e-mail da escola parou. Apareceu que está sem espaço e já não recebo nem mando nada. Tenho um ofício para enviar hoje para a SEDU, e não estou conseguindo nem responder as famílias. Dá para vocês aumentarem o espaço? Não podemos perder nenhuma foto de evento, a diretora é muito apegada a isso.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Gmail",
                        "icone": "bi-envelope-paper",
                        "titulo": "Caixa institucional da EMEF Feu Rosa",
                        "badge": {
                            "texto": "Sem espaço: não envia nem recebe",
                            "cor": "vermelho",
                        },
                        "campos": [
                            {
                                "rotulo": "Conta",
                                "valor": "emeffeurosa@serra.es.gov.br",
                                "mono": True,
                            },
                        ],
                    },
                    "situacao": "O guia diz que, sempre que possível, o pedido deve ser formalizado pelo e-mail institucional. Mas o e-mail da escola está cheio e não envia nada. Como você procede?",
                    "opcoes": [
                        {
                            "texto": "Ignorar a formalização e não registrar o pedido em lugar nenhum, porque o problema é emergencial, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A urgência não dispensa registro. O atendimento será lançado como qualquer outro, mesmo sem a formalização por e-mail."
                        },
                        {
                            "texto": "Pedir à secretária que envie o pedido por um e-mail pessoal dela, para registrar a formalização antes do atendimento, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Usar e-mail pessoal para formalizar pedido institucional não é o procedimento. Basta registrar o pedido pelo canal em que ele chegou."
                        },
                        {
                            "texto": "Exigir que a escola envie o pedido pelo e-mail institucional antes de qualquer ação, porque a formalização é obrigatória, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. É um “sempre que possível”, e o e-mail cheio impede o envio. Exigir a formalização aqui é um beco sem saída."
                        },
                        {
                            "texto": "Perceber que, neste caso, não é possível formalizar pelo e-mail institucional e seguir o atendimento pelo WhatsApp, registrando o pedido normalmente.",
                            "correta": True,
                            "feedback": "Certo! “Sempre que possível” é a chave. Com o e-mail cheio, exigir o e-mail impediria o atendimento de um problema urgente.",
                            "reacao_cliente": "Obrigada por já começar. Estou na frente do computador."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Quem faz a limpeza",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Podem entrar no computador e apagar o que quiserem, eu confio em vocês.",
                    },
                    "situacao": "Teresa autoriza que vocês entrem no computador e apaguem o que quiserem. Qual é a melhor condução?",
                    "opcoes": [
                        {
                            "texto": "Pedir que ela acesse o e-mail no computador e acompanhe a limpeza por acesso remoto, apagando junto com você o que for possível.",
                            "correta": True,
                            "feedback": "Correto! O procedimento é analisar a causa e limpar junto com o solicitante, preferencialmente a pessoa que recebe e envia e-mails na escola."
                        },
                        {
                            "texto": "Recusar o acesso remoto, pedindo que a própria escola apague os itens e avise quando terminar, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O guia prevê acessar o computador remotamente e analisar a causa junto com o solicitante."
                        },
                        {
                            "texto": "Pedir que a diretora faça a limpeza completa, porque é ela quem decide sobre as fotos dos eventos, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O preferível é a pessoa que recebe e envia e-mails na escola, no caso a secretária. Decisões sobre o que guardar são conversadas durante a limpeza."
                        },
                        {
                            "texto": "Aceitar a autorização e apagar sozinho tudo o que parecer lixo, para agilizar, já que ela já autorizou, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Você não sabe o que a escola considera importante. A limpeza é feita junto com quem conhece a caixa."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Analisando o que ocupa espaço",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "Acesso remoto + WhatsApp",
                        "canal_icone": "bi-display",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Você analisa o armazenamento com a Teresa acompanhando.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · o que ocupa espaço",
                        "tabela": {
                            "colunas": ["Item", "Tamanho", "Onde está"],
                            "linhas": [
                                ["Fotos e vídeos de eventos", "11 GB", "Drive"],
                                ["Lixeira do Drive", "3 GB", "Drive"],
                                ["Lixeira do Gmail", "2 GB", "Gmail"],
                                ["Rascunhos antigos com anexos pesados", "1,5 GB", "Gmail"],
                            ],
                        },
                    },
                    "situacao": "Com a Teresa acompanhando, você analisa o armazenamento (quadro abaixo). Qual é a conduta mais adequada para o que dá para apagar?",
                    "opcoes": [
                        {
                            "texto": "Não apagar nada e criar logo o e-mail auxiliar, para evitar qualquer risco de perda, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail auxiliar é para quando não é possível apagar. Lixeira e rascunhos antigos podem ser limpos primeiro."
                        },
                        {
                            "texto": "Esvaziar as lixeiras e apagar os rascunhos antigos com anexos junto com a Teresa; as fotos e vídeos de eventos não são apagados, pois a escola quer mantê-los.",
                            "correta": True,
                            "feedback": "Exato! Lixeiras e rascunhos antigos são limpeza segura, e as fotos dependem da decisão da escola. Elas irão para o e-mail auxiliar, se necessário.",
                            "reacao_cliente": "Pode esvaziar as lixeiras e os rascunhos, mas as fotos precisam ficar."
                        },
                        {
                            "texto": "Esvaziar apenas as lixeiras e parar, porque rascunhos com anexos são sempre importantes para a secretaria, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Rascunhos antigos com anexos pesados fazem parte dos motivos comuns e podem ser apagados junto com a pessoa que recebe os e-mails."
                        },
                        {
                            "texto": "Apagar as fotos e vídeos, porque são a maior parte do espaço, e orientar a escola a baixar um backup depois, em outro lugar, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A escola pediu para manter as fotos. A limpeza não pode ser feita às custas de arquivos que ela quer guardar."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Criando o e-mail auxiliar",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "Mesmo após esvaziar as lixeiras e os rascunhos, o espaço continua crítico por causa das fotos e vídeos de eventos.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Conta institucional",
                        "campos": [
                            {
                                "rotulo": "E-mail institucional",
                                "valor": "emeffeurosa@serra.es.gov.br",
                                "mono": True,
                            },
                            {
                                "rotulo": "Situação do espaço",
                                "valor": "Crítico (fotos e vídeos de eventos)",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Mesmo após esvaziar as lixeiras e os rascunhos, o espaço continua crítico, por causa das fotos e vídeos de eventos. Como criar o e-mail auxiliar da EMEF Feu Rosa, cujo e-mail institucional é emeffeurosa@serra.es.gov.br?",
                    "opcoes": [
                        {
                            "texto": "Criar emeffeurosa@prof.serra.es.gov.br no Admin Console e informar à escola que ele deve ser usado também para enviar e receber ofícios.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail auxiliar é apenas para uso interno da escola, como repositório."
                        },
                        {
                            "texto": "Pedir que a secretária crie uma conta gratuita de e-mail no Google, para ser usada como repositório, e depois informe à GTE.",
                            "correta": False,
                            "feedback": "Incorreto. A conta auxiliar é criada pela GTE no Admin Console e permanece sob a gestão da Prefeitura."
                        },
                        {
                            "texto": "No Admin Console (admin.google.com), criar emeffeurosa@prof.serra.es.gov.br: o mesmo nome do institucional, mudando apenas o domínio para @prof.",
                            "correta": True,
                            "feedback": "Correto! É o padrão oficial do guia: mesmo nome, domínio @prof.serra.es.gov.br."
                        },
                        {
                            "texto": "Criar emeffeurosa2@serra.es.gov.br, no mesmo domínio da conta principal, para manter a identidade da escola, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O auxiliar usa o domínio @prof.serra.es.gov.br e o mesmo nome do institucional."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Transferindo os arquivos",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • manhã",
                        "mensagem": "A conta auxiliar existe e é preciso mover o que está pesado da conta principal.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Qual é a ordem correta para mover o que está pesado na conta principal?",
                    "opcoes": [
                        {
                            "texto": "Baixar tudo para o computador da secretaria e apagar da conta principal, deixando a conta auxiliar só para o futuro, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O destino é a conta auxiliar. Guardar em um computador local expõe os arquivos a perdas."
                        },
                        {
                            "texto": "Excluir as fotos e vídeos da conta principal e depois enviá-los para a conta auxiliar a partir da lixeira, para ganhar tempo, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Excluir antes de confirmar a cópia é arriscado. Se algo falhar, arquivos da escola se perdem."
                        },
                        {
                            "texto": "Compartilhar as pastas com a conta auxiliar e excluir os originais em seguida, já que o compartilhamento garante o acesso, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Compartilhar não move os arquivos: a propriedade continua na conta principal. É preciso transferir (ou baixar e reenviar)."
                        },
                        {
                            "texto": "Compartilhar as pastas pesadas do Drive da conta principal com o e-mail auxiliar, transferir a propriedade (ou baixar e reenviar), confirmar que está tudo na conta auxiliar e só então excluir os originais.",
                            "correta": True,
                            "feedback": "Perfeito! A confirmação antes da exclusão é o ponto que protege a escola.",
                            "reacao_cliente": "Conferi na conta nova e estão todas as fotos."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "O espaço que não volta",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "Você apagou as fotos e o uso continua quase o mesmo. Estou preocupada.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Workspace",
                        "icone": "bi-hdd",
                        "titulo": "Armazenamento · depois da exclusão",
                        "campos": [
                            {
                                "rotulo": "Excluído da conta principal",
                                "valor": "11 GB de fotos (cópia confirmada na auxiliar)",
                                "largo": True,
                            },
                            {
                                "rotulo": "Uso mostrado na página",
                                "valor": "Quase o mesmo de antes",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Você excluiu 11 GB de fotos da conta principal, depois de confirmar a cópia na auxiliar, mas a página de armazenamento continua mostrando quase o mesmo uso (tela abaixo). A Teresa se preocupa. Qual é a explicação e o procedimento?",
                    "opcoes": [
                        {
                            "texto": "O armazenamento só é liberado após a exclusão definitiva: esvaziar a Lixeira do Drive e a Lixeira do Gmail da conta principal e, se houver, apagar rascunhos antigos com anexos pesados.",
                            "correta": True,
                            "feedback": "Correto! O item enviado para a lixeira continua ocupando espaço até ser eliminado de vez."
                        },
                        {
                            "texto": "A exclusão falhou porque o arquivo é grande demais, e é preciso excluir novamente em partes menores, com acesso remoto, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A exclusão não falhou. Os arquivos estão na lixeira e continuam ocupando espaço."
                        },
                        {
                            "texto": "O Google leva até 30 dias para atualizar o contador de armazenamento, então basta esperar e conferir depois, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O contador não demora esse tempo. O espaço volta quando a lixeira é esvaziada."
                        },
                        {
                            "texto": "A conta auxiliar herdou o espaço da principal, o que explica o contador igual, e é preciso pedir ao Google que o separe, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. As contas têm armazenamento separado. O espaço da principal volta ao esvaziar as lixeiras."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Validando",
                    "cena": {
                        "interlocutor_nome": "Google Workspace",
                        "interlocutor_cargo": "Armazenamento do e-mail",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "GW",
                        "tipo_interlocutor": "interno",
                        "canal": "Google Workspace",
                        "canal_icone": "bi-google",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "A lixeira foi esvaziada e falta validar antes de encerrar.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A lixeira foi esvaziada. Como você valida antes de encerrar?",
                    "opcoes": [
                        {
                            "texto": "Pedir à secretária que acompanhe por três dias e abra novo chamado se o problema voltar, sem validar agora, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A validação é feita no mesmo atendimento, antes de encerrar."
                        },
                        {
                            "texto": "Abrir a página de armazenamento da conta principal para confirmar que o uso caiu a nível seguro e enviar um e-mail de teste para garantir que o fluxo de mensagens voltou.",
                            "correta": True,
                            "feedback": "Exato! A validação tem duas partes: o número do armazenamento e o teste real de envio e recebimento.",
                            "reacao_cliente": "Recebi o seu teste! Já consegui responder as famílias."
                        },
                        {
                            "texto": "Confirmar apenas que o contador de armazenamento caiu, porque se há espaço, o e-mail volta a funcionar sozinho, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Só o teste real de envio e recebimento comprova que o fluxo foi restabelecido."
                        },
                        {
                            "texto": "Enviar o e-mail de teste e encerrar, porque se a mensagem foi entregue o armazenamento está obviamente liberado, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Um e-mail pode ser enviado com pouco espaço sobrando. A página de armazenamento confirma se o nível é seguro."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "O uso da conta auxiliar",
                    "cena": {
                        "interlocutor_nome": "Teresa Campos",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Feu Rosa",
                        "interlocutor_iniciais": "TC",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE (e-mail cheio)",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Terça-feira • fim da manhã",
                        "mensagem": "Que ótimo, essa conta nova tem muito espaço! Posso usar para mandar os ofícios e as circulares para as famílias?",
                    },
                    "situacao": "Teresa gostou da conta auxiliar e pergunta se pode usá-la para enviar ofícios e circulares às famílias. O que você orienta?",
                    "opcoes": [
                        {
                            "texto": "Que ela deve compartilhar a senha da conta auxiliar com todos os professores, para que guardem arquivos nela, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A conta auxiliar é um repositório interno controlado. Distribuir a senha cria um ponto de risco."
                        },
                        {
                            "texto": "Que sim, pode usar para as comunicações com as famílias, desde que continue enviando os ofícios à SEDU pela conta oficial, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O auxiliar é apenas de uso interno, e não deve ser usado para comunicação externa de nenhum tipo."
                        },
                        {
                            "texto": "Que não: toda comunicação externa (famílias, secretaria, fornecedores) continua pelo e-mail oficial @serra.es.gov.br, e o auxiliar fica logado no navegador apenas como repositório interno de arquivos e mídias.",
                            "correta": True,
                            "feedback": "Correto! Cada conta tem seu papel. Misturar causaria problemas de identidade e voltaria a encher a conta principal.",
                            "reacao_cliente": "Entendi, a conta nova é o armário. A oficial continua sendo a que fala pela escola."
                        },
                        {
                            "texto": "Que sim, e que a conta oficial pode ficar só para receber, já que o espaço da auxiliar é maior, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A comunicação externa continua toda pelo e-mail oficial, enviando e recebendo."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "A sequência completa",
                    "cena": {
                        "interlocutor_nome": "Fechamento do atendimento",
                        "interlocutor_cargo": "Registro do que foi feito",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FA",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento do atendimento",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Terça-feira • fim do atendimento",
                        "mensagem": "Você revisa o atendimento completo, do pedido à orientação final.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para fechar, qual é a ordem completa do atendimento, do pedido à orientação?",
                    "opcoes": [
                        {
                            "texto": "Analisar a causa → limpar o possível → esvaziar lixeiras → orientar sobre o uso das duas contas → validar → criar o auxiliar.",
                            "correta": False,
                            "feedback": "Incorreto. A validação e a orientação vêm depois da criação e da transferência, no fechamento."
                        },
                        {
                            "texto": "Criar o auxiliar → excluir os originais → transferir os arquivos → esvaziar lixeiras → validar → orientar sobre o uso das duas contas.",
                            "correta": False,
                            "feedback": "Incorreto. A exclusão dos originais só acontece depois da transferência confirmada."
                        },
                        {
                            "texto": "Acessar remotamente → criar o auxiliar → limpar o possível → transferir → validar → esvaziar lixeiras no fim.",
                            "correta": False,
                            "feedback": "Incorreto. A limpeza do que é possível vem antes da criação do auxiliar, e a lixeira é esvaziada antes da validação."
                        },
                        {
                            "texto": "Acessar remotamente com a secretária → analisar a causa → limpar o possível (lixeiras, rascunhos) → criar o auxiliar @prof e transferir o que não dá para apagar → excluir os originais e esvaziar lixeiras → validar (armazenamento e e-mail de teste) → orientar sobre o uso das duas contas.",
                            "correta": True,
                            "feedback": "Excelente! Você percorreu o atendimento mais delicado de contas, na ordem certa.",
                            "reacao_cliente": "Perfeito. Foi um atendimento muito completo, obrigada!"
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "tecsystem-school-plus",
        "numero": 11,
        "titulo": "Tecsystem (School+) & Protocolo Crítico de Servidor",
        "subtitulo": "O que não é nosso (software de matrículas e pautas) e a única exceção de altíssima prioridade: o computador físico que serve o School+ na secretaria.",
        "categoria": "Sistemas & Chamados",
        "icone": "bi-mortarboard",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "15 min",
        "resumo": "Saber dizer “não é com a gente” com o encaminhamento certo e, ao mesmo tempo, reconhecer em segundos o caso que exige atendimento imediato: hardware ou rede do computador servidor do School+.",
        "tags": ["tecsystem", "school+", "matrículas", "pautas", "servidor", "secretaria", "edserraon", "2018-2258"],
        "guia": {
            "objetivo": "Distinguir problema de software do Tecsystem (encaminhar ao suporte do sistema) de problema de hardware ou rede no computador que funciona como servidor do School+ (atendimento imediato, prioridade altíssima), sem confundir os dois e sem demorar na exceção.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "A regra: software do School+ não é com a GTE",
                    "descricao": "O Tecsystem (School+) é o sistema usado para matrículas e pautas. A GTE não presta suporte de software desse sistema. Quando ligarem sobre erros, lentidão ou dúvidas de uso, oriente o usuário a ligar para 2018-2258 ou abrir o chat online no site EdSerraON.",
                    "snippet": {
                        "titulo": "Canais oficiais de suporte Tecsystem / School+",
                        "linguagem": "Contatos",
                        "codigo": """Telefone: (27) 2018-2258
Chat online: site EdSerraON > Abrir “Chamado TECSYSTEM” > clicar em “SUPORTE ON-LINE”"""
                    }
                },
                {
                    "numero": 2,
                    "titulo": "A exceção: o computador que funciona como servidor",
                    "descricao": "Nas secretarias das escolas existem computadores físicos que funcionam como servidores do School+. Se houver problema de hardware ou de rede nessas máquinas específicas, o atendimento é de altíssima prioridade e deve ser imediato. O problema é do equipamento, e não do software: máquina desligando, sem rede, sem energia, travada fisicamente.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "O que muda a resposta é o sintoma",
                        "texto": "“O School+ deu erro na tela” é software: suporte do Tecsystem. “O computador servidor do School+ não liga / está sem rede” é hardware ou rede: GTE, imediatamente."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Como separar os dois em uma ligação",
                    "descricao": "Faça perguntas que levem o usuário a descrever o que ele vê: o computador está ligado? A tela do sistema abre e dá uma mensagem de erro, ou a máquina nem chega a ligar ou a se conectar? Qual é a máquina: a do usuário comum ou a que a secretaria identifica como servidor do School+? Só com essas respostas é possível decidir entre orientar o canal do Tecsystem ou atender de imediato.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Duas respostas erradas, ambas caras",
                        "texto": "Atender software sem necessidade tira tempo de outros chamados. Tratar a exceção como software deixa a escola sem sistema de matrículas."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Marta Lúcia",
            "cliente_cargo": "Secretária Escolar",
            "cliente_unidade": "EMEF Pedra Branca",
            "cliente_avatar_iniciais": "ML",
            "canal": "Telefone GTE",
            "canal_icone": "bi-telephone",
            "tipo_interlocutor": "externo",
            "momento": "Quinta-feira • 10:15",
            "mensagem_inicial": "Pelo amor de Deus, preciso de ajuda! Hoje é o último dia da matrícula antecipada e o School+ não está funcionando. O computador da secretaria que fica com o sistema, aquele que a gente nunca desliga, está com a tela preta e nenhuma luz acende. Os pais estão na fila. Mas também, mais cedo, apareceu um erro estranho quando tentei fechar a pauta do 6º ano.",
            "contexto_extra": "Quinta-feira, 10h15. A secretária está ao telefone, aflita. Você tem o guia do Tecsystem à mão e o GLPI aberto.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "O primeiro sintoma",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:15",
                        "mensagem": "Pelo amor de Deus, preciso de ajuda! Hoje é o último dia da matrícula antecipada e o School+ não está funcionando. O computador da secretaria que fica com o sistema, aquele que a gente nunca desliga, está com a tela preta e nenhuma luz acende. Os pais estão na fila. Mas também, mais cedo, apareceu um erro estranho quando tentei fechar a pauta do 6º ano.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Dois problemas na mesma ligação",
                        "subtitulo": "EMEF Pedra Branca",
                        "tabela": {
                            "colunas": ["", "Onde", "O que acontece"],
                            "linhas": [
                                [
                                    "(1)",
                                    "Computador da secretaria que “fica com o sistema”",
                                    {
                                        "texto": "Tela preta, sem nenhuma luz",
                                        "cor": "vermelho",
                                    },
                                ],
                                [
                                    "(2)",
                                    "Fechamento da pauta do 6º ano",
                                    {
                                        "texto": "Erro estranho",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "A secretária descreve dois problemas na mesma ligação (quadro abaixo). Como você prioriza?",
                    "opcoes": [
                        {
                            "texto": "Abrir um chamado no GLPI para cada problema e informar que os técnicos darão o retorno em ordem de chegada, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Ordem de chegada não vale para a exceção: hardware do servidor do School+ tem atendimento imediato."
                        },
                        {
                            "texto": "Os dois são da GTE, porque o School+ é um sistema da Prefeitura, e a prioridade é atender primeiro o erro da pauta, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Erro em tela do sistema (pauta) é software, que não é da GTE. E a prioridade é a máquina que não liga."
                        },
                        {
                            "texto": "Os dois são do Tecsystem: orientar a ligar para 2018-2258 e abrir o chat online sobre os dois assuntos, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A tela preta no computador servidor é problema de hardware. É a exceção que a GTE atende imediatamente."
                        },
                        {
                            "texto": "O problema (1) é hardware no computador que serve o School+, exceção de altíssima prioridade, atendimento imediato; o (2) é software do Tecsystem, que deve ir ao suporte do sistema.",
                            "correta": True,
                            "feedback": "Correto! Os dois problemas têm tratamentos opostos: o primeiro é imediato e é seu; o segundo vai para o canal do Tecsystem.",
                            "reacao_cliente": "Entendi. Vou ligar para o suporte do School+ sobre a pauta enquanto vocês cuidam da máquina."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Confirmando que é a máquina servidor",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:20",
                        "mensagem": "Antes de acionar o atendimento imediato, você precisa confirmar que é mesmo o computador servidor do School+ e que o problema é físico.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Antes de acionar o atendimento imediato, qual pergunta confirma que é mesmo o computador servidor do School+ e que o problema é físico?",
                    "opcoes": [
                        {
                            "texto": "Perguntar se é o computador que a secretaria identifica como o do School+, aquele que fica ligado o tempo todo, e se ele chega a ligar ou mostra qualquer luz ou ruído.",
                            "correta": True,
                            "feedback": "Certo! Confirmar a identidade da máquina e o sintoma físico evita acionar a exceção sem necessidade."
                        },
                        {
                            "texto": "Perguntar quantos alunos ainda faltam ser matriculados, para medir a urgência do atendimento, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. A urgência já é altíssima por tratar-se do servidor. O que falta é confirmar a máquina e o sintoma."
                        },
                        {
                            "texto": "Perguntar se ela já tentou ligar para o 2018-2258, porque o suporte do Tecsystem costuma resolver esse tipo de problema, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O problema é de hardware, e o Tecsystem não resolve máquina que não liga."
                        },
                        {
                            "texto": "Pedir que ela envie um print do erro da tela do School+ para você avaliar se é software ou hardware, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A tela está preta, e não há print a enviar. A pergunta correta é sobre o sintoma físico da máquina."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Ação imediata",
                    "cena": {
                        "interlocutor_nome": "Marta Lúcia",
                        "interlocutor_cargo": "Secretária Escolar",
                        "interlocutor_unidade": "EMEF Pedra Branca",
                        "interlocutor_iniciais": "ML",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Quinta-feira • 10:25",
                        "mensagem": "É a máquina do servidor, sem luz alguma.",
                    },
                    "situacao": "Confirmado: é a máquina do servidor, sem luz alguma. Qual é a conduta de acordo com o protocolo?",
                    "opcoes": [
                        {
                            "texto": "Registrar na planilha de visitas técnicas, como qualquer outra demanda, e aguardar um técnico escolher o atendimento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A planilha de visitas é para demandas rotineiras, em que os técnicos escolhem. A exceção do servidor exige atendimento imediato."
                        },
                        {
                            "texto": "Tratar como prioridade altíssima: orientar verificações básicas de energia por telefone (cabo, tomada, nobreak) e acionar imediatamente a equipe técnica para atendimento no local.",
                            "correta": True,
                            "feedback": "Exato! A prioridade é o atendimento imediato. As checagens básicas podem ser feitas durante o acionamento da equipe.",
                            "reacao_cliente": "O cabo estava frouxo! Mas já tem técnico a caminho, vou aguardar para ter certeza."
                        },
                        {
                            "texto": "Orientar a secretária a continuar as matrículas em papel hoje e abrir um chamado normal para a próxima semana, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O protocolo é atendimento imediato. Deixar para a semana seguinte ignora a prioridade do servidor."
                        },
                        {
                            "texto": "Pedir à secretária que ligue para a empresa do Tecsystem e solicite a troca do computador, já que é do sistema, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O computador é equipamento da escola. O Tecsystem cuida do software, e não do hardware."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Rede no servidor",
                    "cena": {
                        "interlocutor_nome": "Secretária de outra escola",
                        "interlocutor_cargo": "Chamado por telefone",
                        "interlocutor_unidade": "Outra escola",
                        "interlocutor_iniciais": "SE",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Outro dia • Outra escola",
                        "mensagem": "O computador do School+ liga, mas o sistema não abre, e o ícone de rede mostra “sem conexão”.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Computador servidor do School+",
                        "icone": "bi-pc-display",
                        "titulo": "Outra escola",
                        "campos": [
                            {
                                "rotulo": "Computador servidor",
                                "valor": "Liga normalmente",
                                "cor": "verde",
                            },
                            {
                                "rotulo": "School+",
                                "valor": "Não abre",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Ícone de rede",
                                "valor": "Sem conexão",
                                "cor": "vermelho",
                            },
                        ],
                    },
                    "situacao": "Em outra escola, o computador servidor do School+ liga normalmente, mas o sistema não abre, e o ícone de rede mostra “sem conexão” (tela abaixo). Como classificar?",
                    "opcoes": [
                        {
                            "texto": "Problema de software do Tecsystem, porque o sistema não abre. Orientar o 2018-2258 e encerrar o contato.",
                            "correta": False,
                            "feedback": "Incorreto. O sistema não abre por falta de rede, e não por erro do próprio School+."
                        },
                        {
                            "texto": "Pedir que reinicie o computador e aguardar uma hora, antes de acionar qualquer atendimento adicional.",
                            "correta": False,
                            "feedback": "Incorreto. Esperar uma hora contraria o atendimento imediato previsto para a máquina servidor."
                        },
                        {
                            "texto": "Problema de rede em máquina servidor do School+: exceção de altíssima prioridade, com atendimento imediato pela GTE.",
                            "correta": True,
                            "feedback": "Correto! A exceção abrange hardware e rede do computador servidor. O fato de o sistema não abrir é consequência do problema de rede."
                        },
                        {
                            "texto": "Problema de rede comum: seguir a rotina do Zabbix e, se estiver verde, duvidar do usuário e confirmar passo a passo antes de agir.",
                            "correta": False,
                            "feedback": "Incorreto. A prioridade aqui é diferente: sendo o servidor do School+, o atendimento é imediato, e a investigação acontece já com o técnico acionado."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Quando é só software",
                    "cena": {
                        "interlocutor_nome": "Secretária de outra escola",
                        "interlocutor_cargo": "Chamado por telefone",
                        "interlocutor_unidade": "Outra escola",
                        "interlocutor_iniciais": "SE",
                        "tipo_interlocutor": "externo",
                        "canal": "Telefone GTE",
                        "canal_icone": "bi-telephone",
                        "momento": "Outro dia • Outra secretária",
                        "mensagem": "O School+ está muito lento hoje, e o sistema pediu uma atualização. Vocês podem acessar e resolver?",
                    },
                    "situacao": "O computador dela é comum, e a máquina servidor está funcionando bem. O que você diz?",
                    "opcoes": [
                        {
                            "texto": "Acessar remotamente, atualizar o sistema e testar, para ajudar a escola, que tem urgência de matrículas, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. Atualização e funcionamento do School+ são software do Tecsystem, e a GTE não presta esse suporte."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI e atribuir ao Tecsystem, que responderá pelo portal, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O Tecsystem tem seus canais próprios (telefone e chat online). O GLPI da GTE não é o caminho."
                        },
                        {
                            "texto": "Pedir que ela reinicie o computador comum e, se não resolver, tratar como exceção de altíssima prioridade, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A exceção é para hardware e rede do computador servidor, e não para lentidão do software em uma máquina comum."
                        },
                        {
                            "texto": "Que a GTE não presta suporte de software do Tecsystem e que ela deve ligar para 2018-2258 ou abrir o chat online (Chamado TECSYSTEM > Suporte on-line) no site EdSerraON.",
                            "correta": True,
                            "feedback": "Certo! É o caminho correto para qualquer problema de uso ou funcionamento do software.",
                            "reacao_cliente": "Obrigada! Vou ligar para o suporte agora."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Registrando o atendimento",
                    "cena": {
                        "interlocutor_nome": "Fechamento do turno",
                        "interlocutor_cargo": "Registro dos atendimentos",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "FT",
                        "tipo_interlocutor": "interno",
                        "canal": "Fechamento de Turno",
                        "canal_icone": "bi-clipboard-check",
                        "momento": "Quinta-feira • fim do dia",
                        "mensagem": "Você revisa os atendimentos por telefone do dia para decidir o que registrar.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Atendimentos por telefone do dia",
                        "tabela": {
                            "colunas": ["Item", "Atendimento", "Encaminhamento", "Chamado no GLPI"],
                            "linhas": [
                                ["(a)", "Máquina servidor da EMEF Pedra Branca", "Acionamento da equipe", "—"],
                                [
                                    "(b)",
                                    "Duas ligações sobre erro de pauta",
                                    "Encaminhadas ao 2018-2258",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Ao fim do dia, você atendeu por telefone os casos do quadro abaixo. O que registrar?",
                    "opcoes": [
                        {
                            "texto": "As três situações são atendimentos sem chamado e vão para o Formulário de Assessoramento, mesmo os encaminhamentos, e para a Agenda do Setor, a menos que o caso (a) tenha virado chamado no GLPI, que então é o seu registro.",
                            "correta": True,
                            "feedback": "Certo! Todo atendimento sem chamado no GLPI é registrado no formulário, inclusive o que terminou em encaminhamento. E o que virou chamado já tem registro."
                        },
                        {
                            "texto": "Só a Agenda do Setor, porque são ligações e não atendimentos presenciais, que são os que o formulário contabiliza, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. O formulário cobre atendimentos presenciais, por ligação e por mensagem."
                        },
                        {
                            "texto": "Só o caso (a), porque os encaminhamentos de software não são atendimento, já que a GTE não presta esse suporte, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Orientar o canal é uma ação do setor e conta como atendimento, e deve ser registrado."
                        },
                        {
                            "texto": "Nenhum: ligações de curta duração e sem diagnóstico técnico não precisam ser registradas, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Não existe tempo mínimo nem critério técnico para dispensar o registro."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "telefonia-fixa-rotinas-sedu",
        "numero": 12,
        "titulo": "Telefonia Fixa, Prédio SEDU, Sites & Transporte",
        "subtitulo": "O dia a dia dentro da SEDU: reservas da sala de reunião, apoio ao auditório, pedido de reparo de linha com o modelo certo, quem cuida de cada site e como pedir um carro.",
        "categoria": "Infraestrutura & Rede",
        "icone": "bi-building",
        "nivel": "Nível 1 • Triagem e Rotina",
        "tempo_estimado": "20 min",
        "resumo": "As rotinas que não cabem em nenhum outro módulo, mas que aparecem toda semana: agenda da sala, atendimentos físicos no prédio, e-mail de reparo de telefonia fixa, responsáveis pelos sites e formulário de transporte.",
        "tags": ["telefonia", "linha fixa", "gte.sedu@serra.es.gov.br", "auditório", "sala de reunião", "google agenda", "noeme", "meire", "flávio", "transporte"],
        "guia": {
            "objetivo": "Executar as rotinas internas da SEDU sem improviso: reservar a sala da GTE sem conflito, preparar equipamentos e auditório, encaminhar reparo de telefonia fixa com o e-mail no modelo, saber a quem falar sobre os sites e como pedir um veículo.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Atendimentos dentro do prédio da SEDU",
                    "descricao": "Nossa atuação no prédio envolve manutenções físicas e lógicas: mudar computadores de lugar, formatar, instalar telas, ativar pontos de rede, resolver problemas de software e desatolar papel de impressoras. Também somos responsáveis por desligar as telas do auditório após eventos e preparar os equipamentos das salas de reuniões para outros setores."
                },
                {
                    "numero": 2,
                    "titulo": "Agenda da sala de reunião da GTE",
                    "descricao": "A GTE tem uma sala de reunião própria, e gerenciamos a agenda de reservas pelo Google Agenda, sempre que um servidor de outro setor solicita.",
                    "itens": [
                        "Acesse o Google Agenda com a conta institucional.",
                        "Localize o dia da reserva e clique no dia e horário desejados.",
                        "Informe o título do evento (reunião ou setor solicitante).",
                        "Confira a data e defina os horários de início e término.",
                        "Verifique se não existe outro agendamento no mesmo horário.",
                        "Clique em Salvar."
                    ],
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Consulte antes de agendar",
                        "texto": "Todas as reservas são registradas na agenda da sala, e antes de cada novo agendamento é preciso consultar a disponibilidade para evitar conflito."
                    }
                },
                {
                    "numero": 3,
                    "titulo": "Telefonia fixa: pedido de reparo por e-mail",
                    "descricao": "Para solicitar reparo de telefonia fixa, o servidor envia um e-mail para gte.sedu@serra.es.gov.br no modelo padrão. O assunto traz o número da linha e a expressão [SOLICITAÇÃO DE REPARO]. O texto precisa de pelo menos dois contatos.",
                    "snippet": {
                        "titulo": "Modelo obrigatório: reparo de telefonia fixa",
                        "linguagem": "E-mail",
                        "codigo": """Para: gte.sedu@serra.es.gov.br
Assunto: Linha XXXX – XXXX [ SOLICITAÇÃO DE REPARO ]

Prezados,

Solicito reparo na Linha Número XXXX – XXXX.
Descrição do Defeito: XXXXXXXXXXXXXXXXXXXX
Secretaria: SEDU
Gerência / Unidade Escolar: XXXXXXXXXXXXXXXXXXXX
Endereço: XXXXXXXXXXXXXXXXXXXX
Contatos (no mínimo 02):
9.XXXX – XXXX
9.XXXX – XXXX

Atenciosamente,
XXXXXXXXXXXX"""
                    }
                },
                {
                    "numero": 4,
                    "titulo": "Sites e transporte",
                    "descricao": "Atualizações de páginas: no site da Prefeitura, trate sempre com Noeme (GTE) e Meire (Gabinete); no site Educa Serra, trate sempre com Flávio (GTE). Quando a GTE precisar de um carro e o veículo do setor estiver em uso ou indisponível, solicite um carro ao setor de Transporte pelo formulário próprio.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Lembrete de visitas",
                        "texto": "Estagiários só participam de visitas técnicas acompanhando um técnico. O carro, quando necessário, é para a equipe técnica em deslocamento."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Helena Barros",
            "cliente_cargo": "Servidora da Gerência de Ensino",
            "cliente_unidade": "SEDU - Prédio sede",
            "cliente_avatar_iniciais": "HB",
            "canal": "Presencial + E-mail",
            "canal_icone": "bi-building",
            "tipo_interlocutor": "externo",
            "momento": "Sexta-feira • 11:00",
            "mensagem_inicial": "Oi, GTE! Preciso de bastante coisa hoje: queria reservar a sala de reunião de vocês amanhã das 14h às 16h para uma formação, o auditório vai ser usado hoje no fim da tarde e meu setor também precisa preparar a sala de reuniões do 2º andar. E tem uma linha fixa aqui do meu setor com ruído, quero abrir o reparo. Ah, e preciso atualizar uma página no site.",
            "contexto_extra": "Sexta-feira, 11h. Helena está no seu setor com um bloco de notas. Você tem o Google Agenda da GTE, o e-mail do setor e a lista de contatos abertos.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "Antes de salvar a reserva",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:00",
                        "mensagem": "Oi, GTE! Preciso de bastante coisa hoje: queria reservar a sala de reunião de vocês amanhã das 14h às 16h para uma formação, o auditório vai ser usado hoje no fim da tarde e meu setor também precisa preparar a sala de reuniões do 2º andar. E tem uma linha fixa aqui do meu setor com ruído, quero abrir o reparo. Ah, e preciso atualizar uma página no site.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Agenda da GTE",
                        "icone": "bi-calendar-event",
                        "titulo": "Pedido de reserva",
                        "campos": [
                            {
                                "rotulo": "Espaço",
                                "valor": "Sala de reunião da GTE",
                            },
                            {
                                "rotulo": "Dia",
                                "valor": "Amanhã",
                            },
                            {
                                "rotulo": "Horário",
                                "valor": "14h às 16h",
                            },
                            {
                                "rotulo": "Motivo",
                                "valor": "Formação",
                            },
                        ],
                    },
                    "situacao": "Helena pede a sala da GTE amanhã das 14h às 16h para uma formação. Qual é o passo que você NÃO pode pular antes de salvar?",
                    "opcoes": [
                        {
                            "texto": "Pedir à Helena que mande o pedido por ofício assinado pela chefia, para garantir a formalização da reserva.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é registrar a reserva diretamente no Google Agenda, sem ofício."
                        },
                        {
                            "texto": "Confirmar com o técnico mais antigo se a GTE não vai precisar da sala amanhã à tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A consulta é feita na própria agenda da sala, que mostra todas as reservas."
                        },
                        {
                            "texto": "Criar o evento com o nome do seu setor e depois avisar os outros solicitantes caso haja conflito.",
                            "correta": False,
                            "feedback": "Incorreto. O conflito deve ser evitado antes de salvar, e não resolvido depois que a reserva já existe."
                        },
                        {
                            "texto": "Verificar se não há outro agendamento no mesmo horário na agenda da sala.",
                            "correta": True,
                            "feedback": "Correto! Consultar a disponibilidade é a regra para evitar conflito de uso."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Conflito de horários",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:10",
                        "mensagem": "A gente já combinou verbalmente com vocês, pode marcar mesmo assim.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Google Agenda da GTE",
                        "icone": "bi-calendar-event",
                        "titulo": "Sala de reunião · amanhã",
                        "tabela": {
                            "colunas": ["Horário", "Evento"],
                            "linhas": [
                                {
                                    "celulas": [
                                        {
                                            "texto": "15h às 17h",
                                            "cor": "amarelo",
                                        },
                                        "Reunião pedagógica",
                                    ],
                                    "destaque": True,
                                },
                            ],
                        },
                        "legenda": "Pedido da Helena: das 14h às 16h.",
                    },
                    "situacao": "Ao abrir a agenda você vê o evento da tela abaixo, amanhã, que se sobrepõe ao horário pedido. A Helena insiste que já combinaram verbalmente com vocês. O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Não marcar sobreposto: explicar que há outra reserva no período e oferecer um horário livre ou o intervalo que não conflita.",
                            "correta": True,
                            "feedback": "Certo! A agenda é a fonte oficial, e acordos verbais não a substituem. Reservas duplas geram conflito de uso da sala.",
                            "reacao_cliente": "Entendi. Pode ser de manhã então, das 9h às 11h?"
                        },
                        {
                            "texto": "Não marcar nada e pedir que ela volte ao final do dia, quando talvez o evento tenha sido cancelado, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Em vez de esperar, ofereça uma alternativa de horário disponível."
                        },
                        {
                            "texto": "Marcar o evento da Helena e excluir a reunião pedagógica, porque a formação parece mais importante, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Você não tem autoridade para cancelar a reserva de outro solicitante."
                        },
                        {
                            "texto": "Marcar o evento da Helena por cima, pois ela é servidora da Gerência de Ensino, e depois comunicar a outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. A prioridade é do que já está na agenda, e conflitos devem ser evitados."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "O reparo da linha fixa",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • 11:25",
                        "mensagem": "Tem uma linha fixa aqui do meu setor com ruído constante, o número é (27) 3000-4455. Anota aí.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "Telefonia fixa",
                        "icone": "bi-telephone",
                        "titulo": "Linha do setor da Helena",
                        "campos": [
                            {
                                "rotulo": "Número",
                                "valor": "(27) 3000-4455",
                                "mono": True,
                            },
                            {
                                "rotulo": "Problema",
                                "valor": "Ruído constante",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Helena quer abrir o reparo da linha do setor dela, que tem ruído constante (dados abaixo). Ela pede que você “anote aí”. Qual é a orientação correta?",
                    "opcoes": [
                        {
                            "texto": "Enviar você mesmo o e-mail em nome da Helena, no modelo, para economizar o tempo dela, para a escola não precisar voltar a pedir a mesma coisa mais tarde, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é que o servidor envie o pedido. Escrever em nome do solicitante pode omitir contatos e detalhes do defeito."
                        },
                        {
                            "texto": "Orientar que o servidor envie um e-mail para gte.sedu@serra.es.gov.br no modelo padrão: assunto com o número da linha e [SOLICITAÇÃO DE REPARO], descrição do defeito, secretaria, gerência, endereço e pelo menos dois contatos.",
                            "correta": True,
                            "feedback": "Exato! O pedido é feito pelo servidor, por e-mail, no modelo do guia.",
                            "reacao_cliente": "Beleza, mando agora com os meus dois celulares."
                        },
                        {
                            "texto": "Abrir um chamado no GLPI pelo número da linha, porque todo reparo precisa estar registrado no GLPI, porque parece a opção mais segura para não gerar reclamação depois, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Para telefonia fixa, o procedimento é o e-mail no modelo padrão para o endereço da GTE."
                        },
                        {
                            "texto": "Anotar o número em um papel e repassar ao técnico responsável pela telefonia, para ele resolver diretamente, já que isso costuma poupar tempo e evitar retrabalho para a equipe, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O reparo exige o e-mail no modelo, enviado pelo servidor. Pedido anotado em papel se perde."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "O e-mail do reparo, campo a campo",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "E-mail (rascunho da Helena)",
                        "canal_icone": "bi-envelope",
                        "momento": "Sexta-feira • 11:40",
                        "mensagem": "Redigi o e-mail do reparo, dá uma olhada?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Rascunho do pedido de reparo",
                        "subtitulo": "Escrito pela Helena",
                        "cabecalho": [
                            {
                                "rotulo": "Assunto",
                                "valor": "Telefone com chiado",
                            },
                        ],
                        "corpo": "Meu telefone está com problema, por favor consertem.",
                        "campos": [
                            {
                                "rotulo": "Endereço",
                                "valor": "não informado",
                                "cor": "vermelho",
                            },
                            {
                                "rotulo": "Contatos",
                                "valor": "1 contato",
                                "cor": "amarelo",
                            },
                        ],
                    },
                    "situacao": "Helena redigiu o e-mail do reparo (rascunho abaixo). Quais correções são necessárias?",
                    "opcoes": [
                        {
                            "texto": "Apenas trocar o assunto para “Reparo telefone fixo”, porque o corpo curto é suficiente para a equipe entender, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. O assunto segue o padrão com o número da linha e [ SOLICITAÇÃO DE REPARO ], e o corpo precisa dos campos do modelo."
                        },
                        {
                            "texto": "Adicionar mais um contato, porque os demais campos podem ser completados pela equipe quando ela ligar de volta, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Todos os campos do modelo são necessários. Faltar endereço, por exemplo, atrasa a visita."
                        },
                        {
                            "texto": "Assunto no padrão “Linha XXXX – XXXX [ SOLICITAÇÃO DE REPARO ]”, corpo com número da linha, descrição do defeito, secretaria, gerência/unidade, endereço e pelo menos dois contatos.",
                            "correta": True,
                            "feedback": "Perfeito! Cada campo do modelo existe para que o reparo seja feito sem precisar de retorno."
                        },
                        {
                            "texto": "Enviar o e-mail como está, para não atrasar, e complementar os dados depois por mensagem se alguém pedir, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Um e-mail incompleto gera ida e volta e atrasa o reparo."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "O auditório e a sala do 2º andar",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Rotinas do prédio",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • fim da tarde",
                        "mensagem": "O auditório será usado hoje no fim da tarde, e o setor da Helena pediu a preparação da sala de reuniões do 2º andar.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Espaços do prédio",
                        "tabela": {
                            "colunas": ["Espaço", "Situação"],
                            "linhas": [
                                ["Auditório", "Será usado hoje no fim da tarde"],
                                ["Sala de reuniões do 2º andar", "Setor da Helena pediu a preparação"],
                            ],
                        },
                    },
                    "situacao": "O auditório será usado hoje no fim da tarde, e o setor da Helena pediu a preparação da sala de reuniões do 2º andar. Quais são as responsabilidades da GTE nessas duas situações?",
                    "opcoes": [
                        {
                            "texto": "Preparar apenas o auditório, porque a sala do 2º andar é de outro setor e a manutenção é dele, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE prepara os equipamentos das salas de reuniões dos outros setores."
                        },
                        {
                            "texto": "Delegar o desligamento das telas ao organizador do evento, porque a GTE só atende solicitações por chamado, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O desligamento das telas do auditório após eventos é responsabilidade da GTE."
                        },
                        {
                            "texto": "Ficar durante todo o evento no auditório operando a tela, e desligar no dia seguinte para não incomodar, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A responsabilidade é desligar as telas do auditório após o evento, no mesmo dia."
                        },
                        {
                            "texto": "Preparar os equipamentos da sala de reuniões do 2º andar para o setor solicitante e desligar as telas do auditório após o evento.",
                            "correta": True,
                            "feedback": "Correto! São duas atribuições do prédio: preparar equipamentos para outros setores e desligar as telas do auditório após eventos.",
                            "reacao_cliente": "Ótimo, o evento terminou e as telas já foram desligadas."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Atualizar a página no site",
                    "cena": {
                        "interlocutor_nome": "Helena Barros",
                        "interlocutor_cargo": "Servidora da Gerência de Ensino",
                        "interlocutor_unidade": "SEDU · Prédio sede",
                        "interlocutor_iniciais": "HB",
                        "tipo_interlocutor": "externo",
                        "canal": "Presencial + E-mail",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • tarde",
                        "mensagem": "Preciso atualizar uma página do site da Prefeitura e outra do Educa Serra. Com quem eu falo?",
                    },
                    "situacao": "Helena pergunta com quem falar para atualizar uma página do site da Prefeitura e outra do Educa Serra. Qual é a resposta?",
                    "opcoes": [
                        {
                            "texto": "Site da Prefeitura: Noeme (GTE) e Meire (Gabinete). Site Educa Serra: Flávio (GTE).",
                            "correta": True,
                            "feedback": "Exato! Cada site tem seus responsáveis, e a orientação é tratar sempre com eles.",
                            "reacao_cliente": "Anotado: Noeme e Meire para a Prefeitura, e o Flávio para o Educa Serra."
                        },
                        {
                            "texto": "Os dois sites são com a Noeme, que centraliza todas as atualizações de páginas da GTE.",
                            "correta": False,
                            "feedback": "Incorreto. O Educa Serra é tratado com o Flávio, e o site da Prefeitura também envolve a Meire do Gabinete."
                        },
                        {
                            "texto": "Site da Prefeitura: Flávio (GTE). Site Educa Serra: Noeme (GTE) e Meire (Gabinete).",
                            "correta": False,
                            "feedback": "Incorreto. Você inverteu os responsáveis. Prefeitura é com Noeme e Meire, e Educa Serra é com Flávio."
                        },
                        {
                            "texto": "Pedir que ela envie o conteúdo por e-mail à GTE, que atualiza os dois sites diretamente.",
                            "correta": False,
                            "feedback": "Incorreto. A atualização é tratada com as pessoas responsáveis por cada site, e não diretamente por você."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "Preciso de um carro",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Rotinas da GTE",
                        "canal_icone": "bi-car-front",
                        "momento": "Sexta-feira • tarde",
                        "mensagem": "Um técnico precisa ir hoje à tarde à EMEF Pedra Branca, com você acompanhando, mas o carro da GTE já está em uso.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Um técnico precisa ir à EMEF Pedra Branca hoje à tarde, com você acompanhando, mas o carro da GTE já está em uso. Como proceder?",
                    "opcoes": [
                        {
                            "texto": "Cancelar a visita e remarcar para o dia em que o carro da GTE estiver disponível, para não depender de outro setor.",
                            "correta": False,
                            "feedback": "Incorreto. O formulário existe justamente para esses casos, e a visita pode acontecer."
                        },
                        {
                            "texto": "Solicitar um carro ao setor de Transporte pelo formulário próprio, já que o carro da GTE está indisponível.",
                            "correta": True,
                            "feedback": "Certo! Quando o veículo da GTE está em uso, o formulário do setor de Transporte é o caminho."
                        },
                        {
                            "texto": "Pedir emprestado o carro de outro setor diretamente com o motorista, para ganhar tempo, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido é feito formalmente ao setor de Transporte, pelo formulário."
                        },
                        {
                            "texto": "Pedir ao técnico que vá de transporte público ou carro próprio, e depois solicitar o reembolso.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é solicitar um carro ao setor de Transporte, e não improvisar deslocamentos pessoais."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Quatro pedidos em uma hora",
                    "cena": {
                        "interlocutor_nome": "Equipe GTE",
                        "interlocutor_cargo": "Rotinas do prédio da SEDU",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "EG",
                        "tipo_interlocutor": "interno",
                        "canal": "Prédio da SEDU",
                        "canal_icone": "bi-building",
                        "momento": "Sexta-feira • na mesma hora",
                        "mensagem": "Chegam quatro pedidos em uma hora, e nenhum tem chamado no GLPI.",
                        "mensagem_tipo": "resumo",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Pedidos no prédio da SEDU",
                        "tabela": {
                            "colunas": ["", "Pedido", "Chamado no GLPI"],
                            "linhas": [
                                [
                                    "(a)",
                                    "Mover um computador para outra sala",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(b)",
                                    "Formatar uma máquina",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(c)",
                                    "Desatolar papel de uma impressora",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                                [
                                    "(d)",
                                    "Instalar a tela de uma sala de reuniões",
                                    {
                                        "texto": "Não",
                                        "cor": "amarelo",
                                    },
                                ],
                            ],
                        },
                    },
                    "situacao": "Na mesma hora, no prédio da SEDU, chegam os quatro pedidos do quadro abaixo. Qual é a conduta e o registro?",
                    "opcoes": [
                        {
                            "texto": "Atender os quatro, mas não registrar nada, porque atendimentos dentro do prédio são parte da rotina e não precisam de formulário, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. Sem chamado, todo atendimento, mesmo no prédio, é lançado no Formulário de Assessoramento."
                        },
                        {
                            "texto": "Atender só (a) e (b), que são técnicos de fato; (c) e (d) são pequenos serviços que cabem ao próprio setor solicitante, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Desatolar papel e instalar telas também estão na lista de atribuições da GTE no prédio."
                        },
                        {
                            "texto": "Os quatro são atribuições da GTE no prédio; atender e lançar cada um no Formulário de Assessoramento (origem presencial), pois não há chamado, além da Agenda do Setor.",
                            "correta": True,
                            "feedback": "Excelente! Mudança de PC, formatação, papel de impressora e instalação de telas são da GTE, e atendimento sem chamado vai para o formulário.",
                            "reacao_cliente": "Valeu, equipe! Tudo resolvido no prédio."
                        },
                        {
                            "texto": "Pedir que cada solicitante abra um chamado no GLPI antes de qualquer atendimento, para organizar a fila de serviços, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. Dentro do prédio a GTE atende de imediato, e o registro é feito no formulário quando não há chamado."
                        }
                    ]
                }
            ]
        }
    },
    {
        "slug": "criacao-nova-escola",
        "numero": 13,
        "titulo": "Implantação de Nova Escola (11 Etapas Oficiais)",
        "subtitulo": "Da pasta no AD à pasta física: o que pode começar no dia da publicação, o que precisa esperar 5 dias, quem recebe quais informações e onde cada coisa é registrada.",
        "categoria": "Gestão & Patrimônio",
        "icone": "bi-building-add",
        "nivel": "Nível 3 • Crítico / Alta Complexidade",
        "tempo_estimado": "30 min",
        "resumo": "O processo mais longo da GTE, com onze frentes interligadas: AD, telefonia, cabeamento, e-mail INEP, lista de contatos, Tecsystem, diretor e setores, GTE Bot, impressoras, logins e pasta física.",
        "tags": [
            "nova escola",
            "ad",
            "inep",
            "diário oficial",
            "tecsystem",
            "geaf",
            "gef",
            "gei",
            "gte bot",
            "impressoras",
            "logins"
        ],
        "guia": {
            "objetivo": "Conduzir a implantação de uma nova unidade com as 11 etapas oficiais, sabendo o que pode ser feito em paralelo, o que depende de prazo ou de terceiros e quem precisa ser informado de quê.",
            "passos": [
                {
                    "numero": 1,
                    "titulo": "Etapas de infraestrutura (1 a 3)",
                    "descricao": "Comece pelo que não depende de outros: (1) criar a pasta correspondente à nova escola no Active Directory; (2) verificar se a escola já possui linha telefônica e, se necessário, encaminhar a solicitação para providenciá-la; (3) verificar os computadores que serão usados, organizar e configurar o cabeamento de rede e verificar a necessidade de instalação e configuração dos equipamentos.",
                    "callout": {
                        "tipo": "dica",
                        "titulo": "Visitas continuam sendo com técnico",
                        "texto": "A verificação de cabeamento e equipamentos no local é uma visita técnica: o estagiário acompanha, e não vai sozinho."
                    }
                },
                {
                    "numero": 4,
                    "titulo": "E-mail institucional pelo INEP (etapa 4)",
                    "descricao": "Aguarde 5 dias após a publicação da escola no Diário Oficial. Solicite ao setor de Matrícula o número do INEP da escola. Acesse o Gmail Suporte para realizar a criação da conta de e-mail institucional (credenciais com a equipe da GTE) e crie a conta com as informações oficiais da escola.",
                    "callout": {
                        "tipo": "excecao",
                        "titulo": "Sem INEP, sem e-mail",
                        "texto": "Não crie conta antes do prazo nem com número “provisório”. O INEP vem do setor de Matrícula, e as informações da escola vêm do que é oficial."
                    }
                },
                {
                    "numero": 5,
                    "titulo": "Contatos, Tecsystem e comunicados (etapas 5 a 7)",
                    "descricao": "(5) No site EdSerraON, abra a pasta GTE e a planilha “Lista de Contatos SEDU e UE 2025”: inclua a nova escola, o nome do diretor nomeado conforme o Diário Oficial e os demais dados oficiais (telefone, e-mail). (6) Crie ou configure a unidade organizacional da escola no TECSYSTEM. (7) Informe o diretor (dados institucionais da escola e dados de acesso/senhas, quando aplicável) e os setores GEAF, GEF e GEI (nome da escola, telefone, e-mail institucional e demais informações necessárias)."
                },
                {
                    "numero": 6,
                    "titulo": "GTE Bot, impressoras, logins e pasta física (etapas 8 a 11)",
                    "descricao": "(8) Inclua a escola na agenda telefônica do GTE BOT, na lista de transmissão correspondente (CMEI ou EMEF) e os responsáveis no grupo de WhatsApp correspondente. (9) Impressoras: a unidade de ensino solicita a aquisição à GTE e aguarda a devolutiva da Gerência; verifique as impressoras disponíveis, identifique os modelos, instale drivers e configure conforme os procedimentos da GTE. (10) Logins: oriente o diretor a preparar ofício com os dados dos servidores e abrir chamado no Sistema de Suporte; verifique se o ofício está completo e acompanhe conforme o fluxo da GTE. (11) Crie e organize a pasta física da escola e arquive documentos e informações.",
                    "callout": {
                        "tipo": "ouro",
                        "titulo": "Checklist é pra fechar",
                        "texto": "Você só pode dizer que a escola está pronta quando as 11 frentes tiverem sido concluídas e registradas."
                    }
                }
            ]
        },
        "simulador": {
            "cliente_nome": "Priscila Lemos",
            "cliente_cargo": "Diretora nomeada",
            "cliente_unidade": "CMEI Jardim Atlântico (nova unidade)",
            "cliente_avatar_iniciais": "PL",
            "canal": "WhatsApp GTE + Diário Oficial",
            "canal_icone": "bi-building-add",
            "tipo_interlocutor": "externo",
            "momento": "Segunda-feira • Dia 0",
            "mensagem_inicial": "Bom dia! Fui nomeada diretora do novo CMEI Jardim Atlântico e a publicação saiu hoje no Diário Oficial. A obra acabou semana passada. Ainda estou sem linha telefônica, sem e-mail institucional, sem acesso ao sistema, e já tenho 12 funcionários para começar na semana que vem. O que a GTE precisa de mim e em que ordem as coisas vão acontecer?",
            "contexto_extra": "Segunda-feira, dia da publicação no Diário Oficial. Você abriu o guia da implantação de nova escola e o EdSerraON. Hoje é o “dia 0” do processo.",
            "etapas": [
                {
                    "id": 1,
                    "titulo": "O que dá para começar hoje",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Bom dia! Fui nomeada diretora do novo CMEI Jardim Atlântico e a publicação saiu hoje no Diário Oficial. A obra acabou semana passada. Ainda estou sem linha telefônica, sem e-mail institucional, sem acesso ao sistema, e já tenho 12 funcionários para começar na semana que vem. O que a GTE precisa de mim e em que ordem as coisas vão acontecer?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Diário Oficial · nomeação",
                        "subtitulo": "Publicação de hoje (dia 0)",
                        "campos": [
                            {
                                "rotulo": "Unidade",
                                "valor": "CMEI Jardim Atlântico (nova unidade)",
                            },
                            {
                                "rotulo": "Nomeada",
                                "valor": "Priscila Lemos",
                            },
                            {
                                "rotulo": "Cargo",
                                "valor": "Diretora",
                            },
                        ],
                    },
                    "situacao": "No dia da publicação, quais frentes você pode iniciar imediatamente, sem depender de prazo ou de terceiros?",
                    "opcoes": [
                        {
                            "texto": "Incluir a escola na lista de transmissão e no grupo de WhatsApp, porque é o que a diretora mais vai usar no começo, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. Dá para fazer em paralelo, mas a base do processo é a infraestrutura. E essa etapa depende de contatos oficiais."
                        },
                        {
                            "texto": "Criar o e-mail institucional da escola no Gmail Suporte, porque ele é a base de todos os outros acessos, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O e-mail só pode ser criado após 5 dias da publicação e depois de receber o INEP do setor de Matrícula."
                        },
                        {
                            "texto": "Criar os logins da equipe no AD, porque a diretora já disse que 12 funcionários começam na semana que vem, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Os logins dependem do ofício da diretora e do chamado no Sistema de Suporte. Não se criam logins por mensagem."
                        },
                        {
                            "texto": "Criar a pasta da escola no AD, verificar a linha telefônica (e encaminhar o pedido se necessário) e verificar computadores e cabeamento (em visita com técnico).",
                            "correta": True,
                            "feedback": "Correto! São as etapas de infraestrutura (1 a 3). Elas não dependem do e-mail nem do INEP, e andam em paralelo.",
                            "reacao_cliente": "Que bom ver que já podem ir começando. Eu fico aguardando o contato."
                        }
                    ]
                },
                {
                    "id": 2,
                    "titulo": "Sequência do e-mail institucional",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Você vai planejar a criação do e-mail institucional do CMEI Jardim Atlântico.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para criar o e-mail institucional do CMEI Jardim Atlântico, qual é a ordem correta?",
                    "opcoes": [
                        {
                            "texto": "Aguardar 5 dias após a publicação no Diário Oficial → pedir o INEP ao setor de Matrícula → acessar o Gmail Suporte → criar a conta com as informações oficiais da escola.",
                            "correta": True,
                            "feedback": "Exato! O prazo e o INEP são pré-requisitos, e a criação usa só informação oficial."
                        },
                        {
                            "texto": "Pedir o INEP à diretora → aguardar 5 dias → acessar o Gmail Suporte → criar a conta com o nome que a diretora preferir.",
                            "correta": False,
                            "feedback": "Incorreto. O INEP é solicitado ao setor de Matrícula, e a conta é criada com as informações oficiais da escola."
                        },
                        {
                            "texto": "Aguardar 5 dias → acessar o Gmail Suporte → criar a conta com um número provisório → atualizar o INEP quando chegar.",
                            "correta": False,
                            "feedback": "Incorreto. Não se cria conta com número provisório. O INEP deve ser obtido antes da criação."
                        },
                        {
                            "texto": "Acessar o Gmail Suporte hoje → criar a conta com o nome da escola → solicitar o INEP depois, para completar o cadastro.",
                            "correta": False,
                            "feedback": "Incorreto. O INEP e o prazo vêm antes de criar a conta."
                        }
                    ]
                },
                {
                    "id": 3,
                    "titulo": "Linha telefônica",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A escola ainda não tem linha telefônica.",
                    },
                    "situacao": "A diretora diz que a escola ainda não tem linha. Qual a conduta?",
                    "opcoes": [
                        {
                            "texto": "Esperar a escola começar a funcionar para ver se realmente vai precisar da linha, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A verificação deve ocorrer na implantação, antes de a escola iniciar o funcionamento."
                        },
                        {
                            "texto": "Verificar se a escola já possui linha; se não possuir, encaminhar a solicitação para providenciá-la e acompanhar.",
                            "correta": True,
                            "feedback": "Certo! É a etapa 2: verificar e, se necessário, encaminhar o pedido.",
                            "reacao_cliente": "Combinado. Vocês me avisam quando a linha estiver ativa?"
                        },
                        {
                            "texto": "Pedir à diretora que contrate uma operadora por conta própria e depois informe o número à GTE, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O procedimento é a GTE verificar e encaminhar a solicitação."
                        },
                        {
                            "texto": "Pular a etapa por enquanto, porque a escola pode funcionar só com os celulares dos funcionários, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A verificação da linha faz parte das etapas obrigatórias."
                        }
                    ]
                },
                {
                    "id": 4,
                    "titulo": "Computadores e cabeamento",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Para a etapa 3, você precisa ver no local os computadores e o cabeamento.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Para a etapa 3, você precisa ver no local os computadores e o cabeamento. Como organizar?",
                    "opcoes": [
                        {
                            "texto": "Esperar a escola solicitar o atendimento por chamado quando os computadores chegarem, pois assim o atendimento não fica parado e a escola é atendida mais rápido, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A implantação é conduzida de forma ativa pela GTE, e não depende de pedido da escola."
                        },
                        {
                            "texto": "Pedir que a empresa responsável pela obra envie fotos do cabeamento, e dar a etapa por concluída com base nelas, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. É a GTE quem verifica e configura o cabeamento e os equipamentos no local."
                        },
                        {
                            "texto": "Registrar a visita na planilha de visitas técnicas (técnico em branco) e acompanhar o técnico para verificar computadores, organizar/configurar o cabeamento e ver a necessidade de instalação.",
                            "correta": True,
                            "feedback": "Correto! A verificação é feita em visita técnica, e o estagiário acompanha o técnico.",
                            "reacao_cliente": "Que bom! Vou deixar a escola aberta para o técnico entrar."
                        },
                        {
                            "texto": "Ir sozinho à escola, já que é uma obra nova e sem usuários, e deixar tudo organizado antes da chegada do técnico, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Estagiário só participa de visitas técnicas acompanhando um técnico."
                        }
                    ]
                },
                {
                    "id": 5,
                    "titulo": "Diretor nomeado: de onde vem o nome?",
                    "cena": {
                        "interlocutor_nome": "Colega no corredor",
                        "interlocutor_cargo": "Conversa informal",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "CC",
                        "tipo_interlocutor": "interno",
                        "canal": "Corredor da GTE",
                        "canal_icone": "bi-people",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "O diretor vai ser o Cláudio, fiquei sabendo.",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Diário Oficial · nomeação",
                        "subtitulo": "Publicação de hoje (dia 0)",
                        "campos": [
                            {
                                "rotulo": "Unidade",
                                "valor": "CMEI Jardim Atlântico (nova unidade)",
                            },
                            {
                                "rotulo": "Nomeada",
                                "valor": "Priscila Lemos",
                            },
                            {
                                "rotulo": "Cargo",
                                "valor": "Diretora",
                            },
                        ],
                        "legenda": "Fonte oficial para o nome do diretor na Lista de Contatos SEDU e UE 2025.",
                    },
                    "situacao": "Para incluir a nova escola na Lista de Contatos SEDU e UE 2025 (EdSerraON, pasta GTE), um colega diz no corredor o que está na fala acima. Mas o Diário Oficial publicou o nome da Priscila Lemos. O que você registra?",
                    "opcoes": [
                        {
                            "texto": "Deixar o campo do diretor em branco até a escola começar a funcionar, para evitar erros, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. O nome do diretor nomeado, conforme o Diário Oficial, faz parte da inclusão da escola."
                        },
                        {
                            "texto": "Os dois nomes, com uma observação, para não perder nenhuma informação enquanto a situação não for esclarecida, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A lista deve conter dados oficiais. Registrar um nome não oficial gera confusão para todos que usam a lista."
                        },
                        {
                            "texto": "O nome do Cláudio, porque pode ser que a nomeação mude, e é melhor já ter o nome mais provável, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A fonte é o Diário Oficial, e não suposições."
                        },
                        {
                            "texto": "O nome da diretora conforme o Diário Oficial (Priscila Lemos), com telefone, e-mail institucional e demais dados oficiais disponíveis.",
                            "correta": True,
                            "feedback": "Certo! O nome vem do Diário Oficial. Informação de corredor não é fonte oficial.",
                            "reacao_cliente": "Estou aqui para ajudar no que precisarem."
                        }
                    ]
                },
                {
                    "id": 6,
                    "titulo": "Tecsystem e quem recebe o quê",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Tecsystem + comunicados",
                        "canal_icone": "bi-envelope-paper",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A unidade organizacional do CMEI no Tecsystem já foi criada, e agora você prepara os comunicados.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A unidade organizacional do CMEI no Tecsystem já foi criada. Agora você prepara os comunicados. Qual conjunto está correto?",
                    "opcoes": [
                        {
                            "texto": "Diretora: informações institucionais da escola e dados de acesso/senhas, quando aplicável. GEAF, GEF e GEI: nome da escola, telefone, e-mail institucional e demais informações necessárias.",
                            "correta": True,
                            "feedback": "Perfeito! Cada destinatário recebe o que precisa: os dados de acesso são da diretora, e os setores recebem as informações institucionais."
                        },
                        {
                            "texto": "Só os setores GEAF, GEF e GEI, porque a diretora já conhece a escola e não precisa de nada da GTE, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A diretora recebe os dados institucionais e de acesso, e é uma das partes principais."
                        },
                        {
                            "texto": "Diretora e setores GEAF, GEF e GEI: todos recebem os mesmos dados, inclusive senhas, para facilitar o trabalho conjunto, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa.",
                            "correta": False,
                            "feedback": "Incorreto. Dados de acesso e senhas são para a diretora. Os setores recebem informações institucionais."
                        },
                        {
                            "texto": "Só a diretora, que repassará as informações aos setores GEAF, GEF e GEI quando for oportuno, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE encaminha diretamente aos setores as informações oficiais da nova escola."
                        }
                    ]
                },
                {
                    "id": 7,
                    "titulo": "GTE Bot e grupos de WhatsApp",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "GTE Bot + WhatsApp",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "O CMEI Jardim Atlântico é um CMEI, e você chega à etapa 8 do checklist.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "Como o CMEI Jardim Atlântico é um CMEI, o que fazer na etapa 8?",
                    "opcoes": [
                        {
                            "texto": "Incluir a escola na lista e no grupo de EMEF, porque são os maiores e recebem as informações mais completas, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. A lista e o grupo seguem o tipo da unidade. Para um CMEI, são os de CMEI."
                        },
                        {
                            "texto": "Incluir a escola na agenda telefônica do GTE BOT, adicioná-la à lista de transmissão de CMEI e incluir os responsáveis no grupo de WhatsApp de CMEI.",
                            "correta": True,
                            "feedback": "Correto! A categoria da unidade define a lista e o grupo, e a agenda do bot também é atualizada."
                        },
                        {
                            "texto": "Esperar a diretora pedir para entrar nos grupos, para garantir que ela tem interesse em participar, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A inclusão faz parte do processo de implantação, sem depender de pedido."
                        },
                        {
                            "texto": "Incluir apenas no grupo de WhatsApp, deixando a agenda do GTE BOT para a diretora fazer depois do primeiro contato, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. A agenda do GTE BOT faz parte da etapa e é responsabilidade da GTE."
                        }
                    ]
                },
                {
                    "id": 8,
                    "titulo": "Impressoras",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A escola veio sem nenhuma impressora. Vocês compram e instalam?",
                    },
                    "situacao": "A diretora pergunta sobre impressoras e diz que a escola veio sem nenhuma. Qual é o fluxo correto?",
                    "opcoes": [
                        {
                            "texto": "A escola usa as impressoras de outra unidade até a GTE decidir, sem precisar de solicitação, pois assim o atendimento não fica parado e a escola é atendida mais rápido, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O processo exige a solicitação da unidade e a devolutiva da Gerência."
                        },
                        {
                            "texto": "A diretora deve comprar a impressora que quiser e a GTE apenas instala o driver depois, sem conferir o modelo, já que o pedido é urgente e a rotina do setor precisa continuar andando, pois assim o atendimento não fica parado e a escola é atendida mais rápido.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE verifica as impressoras e identifica os modelos antes de instalar e configurar."
                        },
                        {
                            "texto": "A unidade solicita à GTE a aquisição de impressora e aguarda a devolutiva da Gerência. Quando houver impressoras, a GTE verifica as disponíveis, identifica os modelos, instala drivers e configura conforme seus procedimentos.",
                            "correta": True,
                            "feedback": "Certo! A decisão da aquisição é da Gerência, e a GTE entra na verificação, drivers e configuração.",
                            "reacao_cliente": "Entendi, vou fazer o pedido e aguardar."
                        },
                        {
                            "texto": "A GTE compra as impressoras da nova escola e as instala, para que a unidade já abra com tudo pronto, e assim o responsável consegue acompanhar tudo sem depender de outra pessoa, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido é feito pela unidade, e a Gerência dá a devolutiva sobre a aquisição."
                        }
                    ]
                },
                {
                    "id": 9,
                    "titulo": "Os 12 logins da equipe",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Cria aí os logins, que já começam segunda.",
                    },
                    "artefato": {
                        "tipo": "sistema",
                        "sistema": "WhatsApp GTE",
                        "icone": "bi-whatsapp",
                        "titulo": "Lista enviada pela diretora",
                        "indicadores": [
                            {
                                "rotulo": "Nomes na lista",
                                "valor": "12 funcionários",
                                "cor": "azul",
                            },
                        ],
                    },
                    "situacao": "A diretora manda no WhatsApp uma lista com os 12 nomes dos funcionários (mensagem acima). O que fazer?",
                    "opcoes": [
                        {
                            "texto": "Esperar o primeiro dia de funcionamento para receber os pedidos de login dos próprios funcionários, caso a caso, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A GTE conduz esse pedido de forma planejada, antes do início do funcionamento."
                        },
                        {
                            "texto": "Pedir que cada funcionário envie seus dados individualmente por WhatsApp e criar os logins à medida que forem chegando, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. O caminho é o ofício com os dados dos servidores e o chamado no Sistema de Suporte."
                        },
                        {
                            "texto": "Criar os logins direto pela lista do WhatsApp, usando o script, para não atrasar o início do funcionamento da escola, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. O pedido precisa de ofício e chamado. A lista em mensagem não é fonte válida."
                        },
                        {
                            "texto": "Orientar a preparar um ofício com os dados dos servidores e abrir um chamado no Sistema de Suporte; conferir se o ofício tem as informações necessárias e acompanhar pelo fluxo da GTE.",
                            "correta": True,
                            "feedback": "Exato! O pedido de logins depende de ofício e chamado. Só assim há rastreio e dados completos.",
                            "reacao_cliente": "Combinado. Vou fazer o ofício e abrir o chamado hoje."
                        }
                    ]
                },
                {
                    "id": 10,
                    "titulo": "Pasta física",
                    "cena": {
                        "interlocutor_nome": "Implantação da escola",
                        "interlocutor_cargo": "Checklist da GTE",
                        "interlocutor_unidade": "GTE · SEDU Serra",
                        "interlocutor_iniciais": "IE",
                        "tipo_interlocutor": "interno",
                        "canal": "Checklist de implantação",
                        "canal_icone": "bi-list-check",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "A etapa 11 é a última do checklist.",
                        "mensagem_tipo": "resumo",
                    },
                    "situacao": "A etapa 11 é a última do checklist. O que ela exige?",
                    "opcoes": [
                        {
                            "texto": "Criar e organizar a pasta física da nova escola e arquivar nela os documentos e informações pertinentes à unidade.",
                            "correta": True,
                            "feedback": "Correto! A pasta física fecha o processo e guarda a documentação."
                        },
                        {
                            "texto": "Nada: como todos os documentos estão digitalizados no EdSerraON, a pasta física deixou de ser necessária.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta física faz parte do checklist oficial e é obrigatória."
                        },
                        {
                            "texto": "Criar a pasta apenas quando a escola começar a gerar documentos próprios, depois do primeiro mês.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta é criada na implantação, para receber os documentos desde o início."
                        },
                        {
                            "texto": "Pedir que a escola crie e mantenha a própria pasta física, e a GTE só consulta quando precisar, já que o pedido é urgente e a rotina do setor precisa continuar andando.",
                            "correta": False,
                            "feedback": "Incorreto. A pasta física é criada e organizada pela GTE, com os documentos da unidade."
                        }
                    ]
                },
                {
                    "id": 11,
                    "titulo": "Auditoria final",
                    "cena": {
                        "interlocutor_nome": "Priscila Lemos",
                        "interlocutor_cargo": "Diretora nomeada",
                        "interlocutor_unidade": "CMEI Jardim Atlântico (nova unidade)",
                        "interlocutor_iniciais": "PL",
                        "tipo_interlocutor": "externo",
                        "canal": "WhatsApp GTE + Diário Oficial",
                        "canal_icone": "bi-whatsapp",
                        "momento": "Segunda-feira • Dia 0",
                        "mensagem": "Então está tudo pronto?",
                    },
                    "artefato": {
                        "tipo": "documento",
                        "titulo": "Checklist de implantação",
                        "subtitulo": "O que você já fez",
                        "itens": [
                            {
                                "texto": "Pasta no AD",
                                "marcado": True,
                            },
                            {
                                "texto": "Linha telefônica",
                                "marcado": True,
                            },
                            {
                                "texto": "Cabeamento",
                                "marcado": True,
                            },
                            {
                                "texto": "E-mail INEP",
                                "marcado": True,
                            },
                            {
                                "texto": "Lista de contatos",
                                "marcado": True,
                            },
                            {
                                "texto": "Tecsystem",
                                "marcado": True,
                            },
                            {
                                "texto": "Comunicados",
                                "marcado": True,
                            },
                            {
                                "texto": "GTE Bot",
                                "marcado": True,
                            },
                        ],
                    },
                    "situacao": "Fim do processo. Você já concluiu os itens do checklist abaixo, e a diretora pergunta se está tudo pronto. Qual é a resposta?",
                    "opcoes": [
                        {
                            "texto": "Falta apenas a pasta física, porque impressoras e logins dependem da escola e não contam para a conclusão, porque parece a opção mais segura para não gerar reclamação depois.",
                            "correta": False,
                            "feedback": "Incorreto. Impressoras e logins também fazem parte do processo e precisam ser acompanhados pela GTE."
                        },
                        {
                            "texto": "Ainda não: faltam as impressoras (solicitação e devolutiva, drivers e configuração), os logins da equipe (ofício e chamado) e a pasta física.",
                            "correta": True,
                            "feedback": "Excelente! Você identificou as etapas 9, 10 e 11. A escola só está pronta quando as 11 frentes estiverem fechadas.",
                            "reacao_cliente": "Obrigada pela clareza. Já sei o que preciso mandar e o que vocês ainda vão fazer."
                        },
                        {
                            "texto": "Falta apenas refazer a Lista de Contatos, com nome e telefone de todos os funcionários da escola, para a escola não precisar voltar a pedir a mesma coisa mais tarde.",
                            "correta": False,
                            "feedback": "Incorreto. A lista de contatos é do diretor e dados oficiais da escola, e já foi feita. Faltam outras etapas."
                        },
                        {
                            "texto": "Sim, porque as etapas técnicas principais foram concluídas. Impressoras, logins e pasta física são acompanhamento, já que isso costuma poupar tempo e evitar retrabalho para a equipe.",
                            "correta": False,
                            "feedback": "Incorreto. As etapas 9, 10 e 11 fazem parte do checklist oficial."
                        }
                    ]
                }
            ]
        }
    }
]


def get_todos_tutoriais():
    """Retorna todos os módulos de tutorial ordenados."""
    return TUTORIAIS


def get_tutorial_por_slug(slug: str):
    """Busca um tutorial específico pelo seu slug ou retorna None."""
    for item in TUTORIAIS:
        if item["slug"] == slug:
            return item
    return None


def get_navegacao_tutorial(slug: str):
    """Retorna uma tupla (tutorial_anterior, tutorial_proximo) para navegação sequencial."""
    for idx, item in enumerate(TUTORIAIS):
        if item["slug"] == slug:
            anterior = TUTORIAIS[idx - 1] if idx > 0 else None
            proximo = TUTORIAIS[idx + 1] if idx + 1 < len(TUTORIAIS) else None
            return anterior, proximo
    return None, None