# PyToolbox — Desktop Utility Suite

Aplicativo desktop desenvolvido em **Python** e **CustomTkinter**, focado em automação de tarefas diárias, extração de mídias (**Instaloader**) e geração de executáveis portáteis para Windows (**PyInstaller**).

---

## 📐 Arquitetura do Software

O projeto segue princípios de arquitetura limpa com separação estrita de responsabilidades:

```text
ProjetoPython/
│
├── core/                         # Serviços e regras de negócio (desacoplados de GUI)
│   ├── __init__.py
│   └── instagram_service.py       # Integração com a API do Instaloader
│
├── gui/                          # Camada de Apresentação (Interface do Usuário)
│   ├── __init__.py
│   ├── theme.py                  # Tokens visuais, paleta de cores e tipografia
│   ├── app.py                    # Janela principal, sidebar e roteamento de views
│   └── views/                    # Telas individuais do sistema
│       ├── __init__.py
│       ├── home_view.py          # Painel geral com atalhos e status do ambiente
│       └── insta_view.py         # Módulo de download com feedback assíncrono
│
├── build_exe.py                  # Script de compilação automatizada via PyInstaller
├── main.py                       # Ponto de entrada da aplicação
├── requirements.txt              # Dependências do projeto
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
   ```

3. **Inicie o aplicativo:**
   ```bash
   python main.py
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
   * Todas as operações de download e requisições externas ocorrem em background threads.
   * A interface nunca bloqueia ou entra em estado de *"Não respondendo"*.
   * Atualização de logs em tempo real através do dispatcher `after()` da thread principal.

3. **Ergonomia do Usuário:**
   * Botão integrado para colar diretamente da área de transferência (`Clipboard`).
   * Integração com o Explorer do Windows para abertura direta de diretórios.
   * Alternância instantânea de temas e ajuste de DPI/Zoom em tempo real.
