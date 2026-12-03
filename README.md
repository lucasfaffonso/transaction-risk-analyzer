# Transaction Risk Analyzer

Protótipo acadêmico de classificação de risco de transações financeiras baseado em regras determinísticas. Não é uma solução antifraude certificada e uma pontuação elevada não comprova fraude.

## Tecnologias e arquitetura

Python, Flask, Flask-SocketIO, SQLite, HTML, CSS e JavaScript. Arquitetura **Model–View–Presenter**: `model.py` expõe a camada de dados (implementada em `dados/`), `presenter.py` coordena regras, autenticação e autorização e registra fluxos em `fluxos/`, `view.py` fornece as respostas HTTP e Socket.IO. `server.py` monta a aplicação; `cliente.py` é o cliente externo da API.

## Instalação (PowerShell)

É necessário possuir o Python instalado. O projeto foi testado com Python 3.14.3. Execute os comandos na pasta principal do projeto.

Escolha uma das duas formas de instalação abaixo. O ambiente virtual é opcional, mas recomendado para isolar as dependências.

### Instalação simples (sem ambiente virtual)

```powershell
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

### Instalação com ambiente virtual (opcional)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Os comandos seguintes utilizam `python` e funcionam nas duas modalidades, desde que o ambiente virtual esteja ativo quando escolhido. Caso o PowerShell impeça a ativação, não é necessário alterar sua política de execução: substitua `python` por `.\.venv\Scripts\python.exe` nos comandos de instalação de dependências e nas etapas seguintes.

### Gerar as credenciais iniciais

Gere uma chave de segurança exclusiva:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Gere uma senha administrativa exclusiva:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(18))"
```

Também é possível definir uma senha própria de pelo menos 12 caracteres.
Preencha o `.env` com os valores gerados:

```dotenv
SECRET_KEY=CHAVE_GERADA
ADMIN_INITIAL_PASSWORD=SENHA_GERADA
PORT=5000
SOCKET_ALLOWED_ORIGINS=
```

Substitua os valores ilustrativos pelas credenciais efetivamente geradas.
Não sobrescreva o `.env` de uma instalação existente e nunca o publique.
A conta inicial utiliza o e-mail `admin@risk.com` e a senha definida em
`ADMIN_INITIAL_PASSWORD`. A senha inicial só é usada para criar ou migrar
a conta administrativa; alterar a variável não troca a senha já cadastrada.

### Executar o servidor

```powershell
python server.py
```

Acesse <http://localhost:5000>. A conta administrativa inicial utiliza o e-mail `admin@risk.com` e a senha configurada em `ADMIN_INITIAL_PASSWORD`. A porta pode ser configurada em `PORT`.

## Dados de demonstração

Após iniciar o servidor pela primeira vez, encerre-o com `Ctrl + C` e execute:

```powershell
python seed.py
```

Em uma instalação nova, o script cria automaticamente:

- 10 lojistas fictícios ativos, do tipo pessoa jurídica.
- 1.000 transações financeiras fictícias, com 100 por lojista quando os dez estão ativos.
- 30 registros fictícios na lista de risco.

### Lojistas de demonstração

| Lojista | E-mail |
|---|---|
| DEMO - Mercado Horizonte | `lojista-demo-01@example.invalid` |
| DEMO - Moda Aurora | `lojista-demo-02@example.invalid` |
| DEMO - Tech Vitrine | `lojista-demo-03@example.invalid` |
| DEMO - Casa Jardim | `lojista-demo-04@example.invalid` |
| DEMO - Esporte Avenida | `lojista-demo-05@example.invalid` |
| DEMO - Livraria Central | `lojista-demo-06@example.invalid` |
| DEMO - Pet Estrela | `lojista-demo-07@example.invalid` |
| DEMO - Mundo Digital | `lojista-demo-08@example.invalid` |
| DEMO - Beleza Essencial | `lojista-demo-09@example.invalid` |
| DEMO - Auto Peças Horizonte | `lojista-demo-10@example.invalid` |

As senhas das contas novas são geradas aleatoriamente, armazenadas em hash e exibidas no terminal somente na criação. Guarde as credenciais de forma privada. Não compartilhe a saída do terminal.

O script realiza um backup antes de modificar o banco, preserva os registros existentes, não modifica senhas já cadastradas e não reativa contas desativadas. Não é necessário cadastrar lojistas manualmente.

Ao identificar transações ou registros da lista de risco de uma execução anterior desta versão do seed, o script não gera novamente esses dados. Ele pode criar contas de demonstração faltantes, mas não redistribui transações existentes. Uma geração interrompida parcialmente não é completada automaticamente. Registros de versões anteriores do seed, sem os identificadores atuais, não impedem a geração de novos dados.

Os dados são exclusivamente fictícios. Não utilize informações pessoais ou financeiras reais na demonstração. O seed insere documentos de compradores propositalmente inválidos para simulação; isso não altera as validações normais da aplicação.

Após gerar os dados, inicie novamente o servidor:

```powershell
python server.py
```

## Funcionalidades

- Lojista: cadastro, autenticação, análise, histórico, filtros, ordenação, CSV e estatísticas das próprias transações.
- Administrador: usuários, lista de risco, todas as transações, fila de revisão, justificativas obrigatórias, auditoria e estatísticas.
- Paginação padrão de 10 registros; privacidade visual não equivale à anonimização ou autorização.
- Sessões web persistidas com hash de token e validade de oito horas, com revalidação na conexão e encerramento de outras sessões web. Tokens REST têm validade de duas horas e permanecem em memória.

## Regras de risco

| Critério | Pontos |
|---|---:|
| Documento na lista de risco | 50 |
| Horário entre 00:00 e 05:59 | 20 |
| Valor a partir de R$ 3.000 | 30 |
| Três transações do mesmo documento, incluindo a atual, em dez minutos | 40 |

Baixo (0–29): aprovada; médio (30–59): aprovada com alerta; alto (60–89): em análise; crítico (90+): bloqueada. O administrador revisa apenas transações em análise.

## API REST

| Método | Rota | Autenticação |
|---|---|---|
| GET | `/api/v1/health` | Pública |
| POST | `/api/v1/login` | JSON com `email` e `senha` de lojista |
| POST | `/api/v1/logout` | Bearer token |
| POST | `/api/v1/transacoes/analisar` | Bearer token de lojista |
| GET | `/api/v1/transacoes` | Bearer token de lojista |

Envie `Authorization: Bearer <token>` nas rotas protegidas. Consulte `cliente.py` e a função `validar_payload_transacao` para o contrato de envio e validação. A API devolve somente as transações do usuário autenticado.

## Testes e backup

```powershell
python -m pytest -q
python backup_seguro.py
```

Os testes devem utilizar bancos temporários. O backup usa a API de backup do SQLite, incluindo dados já confirmados no WAL, e verifica integridade. Para restaurar: encerre todos os processos que acessam o banco, preserve o banco atual e seus arquivos auxiliares, e restaure a cópia validada em um diretório limpo antes de iniciar o servidor. Nunca misture WAL de outra versão do banco.

## Segurança e publicação

Não publique `.env`, banco, WAL/SHM, backups nem dados pessoais. Use credenciais únicas, HTTPS, e restrinja origens do Socket.IO. O servidor usa mesma origem por padrão; se necessário, configure `SOCKET_ALLOWED_ORIGINS` com origens HTTPS exatas separadas por vírgulas, sem curinga. Para demonstração, use `ngrok http 5000` ou `cloudflared tunnel --url http://localhost:5000`. Não use o servidor de desenvolvimento como serviço de produção. A interface depende do CDN Socket.IO e de conexão com a internet. O modo de privacidade apenas mascara visualmente informações já autorizadas.

Limitações: SQLite local, algoritmo baseado em regras, sem validação de eficácia antifraude em dados reais, sem garantia de disponibilidade, sem MFA. Recomenda-se ampliar testes de integração, revisar dependências e implementar hospedagem permanente antes de uso real.

## Organização interna (refatoração do backend)

- `dados/`: conexão, esquema e migrações, usuários, lista de risco, transações, paginação, auditoria, estatísticas e exportação.
- `fluxos/`: configurações e validações, rotas HTTP e registro dos eventos Socket.IO por domínio.
- `model.py` e `presenter.py` permanecem como interfaces de entrada; o estado compartilhado permanece no Presenter; a implementação de autenticação, tokens, serialização, motor de risco, resumos, processamento e atualização em tempo real fica em módulos de `fluxos/`.
- A refatoração preservou os contratos HTTP/Socket.IO e a separação de responsabilidades.

## Organização interna (refatoração do frontend)

- `static/js/components/`: controles compartilhados de filtros, paginação, exportação CSV e renderização de transações, com configurações específicas para cada perfil.
- `static/js/admin/`: elementos, paginação e filtros, usuários, lista de risco, tabela de transações, revisão, auditoria, estatísticas e eventos Socket.IO.
- `static/js/lojista/`: elementos, conta, análise de pedidos, paginação e filtros, tabela de transações, estatísticas e eventos Socket.IO.
- `static/js/auth/`: elementos, telas, login, cadastro e tokens de sessão.
- `admin.js`, `lojista.js` e `auth.js` são os pontos de entrada; `main.js` coordena a aplicação. Os módulos ES nativos mantêm os imports e exports explícitos.
- `static/css/`: estilos divididos por responsabilidade. `templates/base.html` carrega as folhas na ordem original da cascata; `sessoes.css` contém o modal de sessões centralizado.
- A refatoração preservou os contratos Socket.IO e HTTP e as permissões. Não é necessário Node.js para executar o frontend.

## Desempenho e validação

Benchmark local com 1.000, 10.000, 50.000 e 100.000 transações fictícias,
20 medições por operação após aquecimento. No cenário de 100 mil transações:

| Operação | Mediana antes | Mediana depois | Redução |
|---|---:|---:|---:|
| Busca por pedido | 5.576,03 ms | 298,69 ms | 94,6% |
| Última página administrativa | 773,58 ms | 12,06 ms | 98,4% |

As dez operações atenderam às metas sugeridas pela mediana e nove pelo P95.
A última execução local informada após a otimização registrou **111 testes
aprovados** (14,82 s), antes das alterações posteriores na tabela de usuários e no seed. Não se trata de cobertura de código nem de garantia de desempenho pela internet. A busca por pedido apresentou P95 de 333,215 ms, acima da meta sugerida de 300 ms. Os benchmarks não incluem latência de rede, navegador ou usuários simultâneos.

Consulte a [metodologia e os resultados completos](docs/benchmark/README.md).
Para repetir o benchmark isolado, execute
`python benchmark_desempenho.py`.

## Distribuição do código

A distribuição pública inclui o código-fonte, dependências, modelo de configuração (`.env.example`), testes automatizados, scripts de geração de dados fictícios, backup e benchmark, além da documentação e dos resultados de desempenho.

Por segurança e privacidade, não são distribuídos o `.env` local, credenciais pessoais, banco de dados local, sessões de autenticação, backups, ambientes virtuais e caches.

Na primeira execução, o servidor cria o banco e a conta administrativa usando a senha configurada no `.env`. Para popular a demonstração, encerre o servidor e execute `python seed.py`. Em um banco novo, o script cria os dez lojistas, mil transações e trinta registros na lista de risco sem exigir cadastro manual.

O projeto é um protótipo acadêmico e não deve ser utilizado como solução antifraude em produção.

## Versionamento

Versão: 1.0.0.

## Licença

Não há licença de distribuição definida neste pacote. O autor deverá escolher uma licença caso deseje autorizar a reutilização ou modificação do código por terceiros.

## Autor

Lucas Fernandes Affonso — graduando em Ciência da Computação.

GitHub: <https://github.com/lucasfaffonso>

## Contexto acadêmico

Projeto desenvolvido para a disciplina de Modelos, Métodos e Técnicas da Engenharia de Software.
