# Ajuda Aqui — Sistema de Gestão de Chamados

Sistema web de gestão de chamados de suporte, desenvolvido em Django como projeto final da disciplina de Programação para Internet.

**Integrantes:** ANDRE FELIPE e MANOEL VICTOR
**Board (GitHub Projects):** (https://github.com/users/AndreAiresGameleira/projects/3)

## Funcionalidades

- **Solicitante:** abre, edita e exclui chamados (enquanto abertos), acompanha o andamento e comenta.
- **Técnico:** vê chamados disponíveis, assume chamados, comenta, marca como resolvido e fecha.
- **Administrador:** vê todos os chamados, comenta, exclui chamados e gerencia usuários (cadastrar, editar e desativar).
- Autenticação com login/logout e controle de acesso por perfil (páginas protegidas retornam 403).

## Tecnologias

- Python 3 e Django
- SQLite
- HTML e CSS (templates Django)

## Como executar

1. Clone o repositório e entre na pasta:
   ```bash
   git clone [URL DO REPOSITÓRIO]
   cd PROJETO_FINAL_PI
   ```
2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Crie o banco de dados:
   ```bash
   python manage.py migrate
   ```
5. Crie o primeiro administrador:
   ```bash
   python manage.py createsuperuser
   ```
   Depois acesse `http://127.0.0.1:8000/admin/`, entre em **Perfis → Adicionar**, escolha esse usuário e defina o tipo como **Administrador**.
6. Inicie o servidor:
   ```bash
   python manage.py runserver
   ```
7. Acesse `http://127.0.0.1:8000/`. Com o administrador logado, cadastre técnicos e solicitantes em **Usuários**.

## Como rodar os testes

```bash
python manage.py test
```

## Estrutura do projeto

- `principal/` — configurações do projeto
- `core/` — página inicial e arquivos estáticos
- `perfil/` — usuários, perfis, login/logout e permissões
- `chamados/` — chamados e comentários
- `templates/` — templates base

## Decisões de projeto

- Usuários não são apagados, apenas desativados, porque os chamados mantêm referência ao solicitante.
- Um técnico só consegue assumir um chamado se ele ainda estiver livre.