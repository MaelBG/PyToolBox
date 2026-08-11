# PyToolbox — Desktop Utility Suite

Aplicativo desktop profissional desenvolvido em **Python** e **CustomTkinter**, focado em automação de tarefas diárias, manipulação avançada de documentos PDF (**pypdf**), extração de mídias (**Instaloader**) e geração de executáveis portáteis para Windows (**PyInstaller**).

---

## 📐 Arquitetura do Software

O projeto segue princípios de arquitetura limpa com separação estrita de responsabilidades:

```text
ProjetoPython/
│
├── .agents/                          # Customizações e Skills do Antigravity
│   └── skills/                       # 29 skills de engenharia de software e boas práticas
│
├── .github/workflows/                # Integração Contínua (CI)
│   └── ci.yml                        # Pipeline de testes e linting multiplataforma
│
├── core/                             # Serviços e regras de negócio (desacoplados de GUI)
│   ├── __init__.py
│   ├── instagram_service.py          # Integração resiliente com o Instaloader
│   └── pdf_service.py                # Merge, extração, criptografia e desbloqueio de PDFs
│
├── gui/                              # Camada de Apresentação (Interface do Usuário)
│   ├── __init__.py
│   ├── theme.py                      # Tokens visuais, paleta de cores e tipografia
│   ├── app.py                        # Janela principal, sidebar e roteamento de views
│   └── views/                        # Telas e módulos do sistema
│       ├── __init__.py
│       ├── home_view.py              # Painel geral com atalhos e status do ambiente
│       ├── insta_view.py             # Módulo de download do Instagram
│       └── pdf_view.py               # Módulo de utilitários de PDF
│
├── tests/                            # Suíte de Testes Automatizados (pytest)
│   ├── __init__.py
│   ├── conftest.py                   # Fixtures compartilhadas e mocks
│   ├── test_instagram_service.py     # Testes de extração, login e sessão
│   └── test_pdf_service.py           # Testes de operações de PDF
│
├── build_exe.py                      # Script de compilação automatizada via PyInstaller
├── CHANGELOG.md                      # Histórico de alterações e versões
├── main.py                           # Ponto de entrada da aplicação
├── pyproject.toml                    # Configuração de build, metadados e ferramentas
├── requirements.txt                  # Dependências do projeto
└── README.md
```

---

## ⚡ Como Executar em Modo de Desenvolvimento

1. **Ative o ambiente virtual:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   # Ou para instalar com dependências de desenvolvimento:
   pip install -e .[dev]
   ```

3. **Inicie o aplicativo:**
   ```bash
   python main.py
   ```

---

## 🧪 Testes Automatizados e Qualidade de Código

O projeto conta com suíte de testes com `pytest` e checagem de estilo e tipos:

```bash
# Executar todos os testes
pytest

# Checagem de linting e boas práticas
ruff check .

# Formatação de código
ruff format .

# Verificação estática de tipos
mypy core
```

---

## 📦 Compilação para Executável Autônomo (.exe)

Para gerar um binário `.exe` único que roda em qualquer computador com Windows sem necessidade do interpretador Python instalado:

```bash
python build_exe.py
```

O arquivo compilado estará disponível em:
`dist/PyToolbox.exe`

---

## 🎯 Padrões de Design e Engenharia Adotados

1. **Design System Centralizado (`gui/theme.py`):**
   * Paleta de cores neutra e moderna (Slate/Zinc) com contraste calibrado para modo **Claro** e **Escuro**.
   * Tipografia nativa baseada na família *Segoe UI*, com hierarquia clara de pesos e tamanhos.

2. **Concorrência e Responsividade (`threading.Thread`):**
   * Todas as operações de download, leitura de rede e processamento de arquivos ocorrem em background threads.
   * A interface nunca bloqueia ou entra em estado de *"Não respondendo"*.
   * Atualização de logs em tempo real através do dispatcher `after()` da thread principal.

3. **Ergonomia do Usuário:**
   * Botão integrado para colar diretamente da área de transferência (`Clipboard`).
   * Integração com o Explorer do Windows para abertura direta de diretórios.
   * Alternância instantânea de temas e ajuste de DPI/Zoom em tempo real.

4. **Skills do Antigravity Integradas (`.agents/skills/`):**
   * Padrões prontos para qualidade de código, auditoria de segurança, gerenciamento de releases, automação de CI e testes.
