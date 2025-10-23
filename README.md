## ERGOPRO_NI — Módulo Administrativo: Gerador de Perguntas (Doutor)

Este módulo fornece uma interface administrativa para criar, editar, listar e excluir perguntas e suas opções, classificadas por perigos/categorias, persistindo tudo em SQLite via Flask + SQLAlchemy.

### Rodar localmente

1) Criar e ativar um virtualenv (opcional, mas recomendado):

```bash
python3 -m venv .venv
. .venv/bin/activate
```

2) Instalar dependências:

```bash
pip install -r requirements.txt
```

3) Executar o servidor:

```bash
python app.py
```

4) Acessar no navegador:

`http://localhost:5000/`

### Estrutura do Banco de Dados

- `perigos (id, titulo)`
- `perguntas (id, texto, perigo_id)`
- `opcoes (id, texto, ordem, pergunta_id)`

Foreign keys com `ON DELETE CASCADE` estão habilitadas para limpar opções ao excluir perguntas.

### Funcionalidades

- Cadastro em duas etapas: dados da pergunta e definição de opções
- Edição de pergunta, categoria e opções (com reordenação por arrastar e soltar)
- Lista com filtro por categoria
- Exclusão de pergunta e opções associadas

### Variáveis de ambiente (opcional)

- `SECRET_KEY` — chave de sessão do Flask
- `DATABASE_URL` — URI do banco (padrão: `sqlite:///ergopro_ni.db`)