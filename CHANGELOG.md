# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-08-11

### Adicionado
- **Suíte de Testes Automatizados**: Implementados 26 testes unitários e de integração com `pytest` e `pytest-mock` cobrindo `PdfService` e `InstagramDownloaderService`.
- **Desbloqueio de PDF**: Método `unlock_pdf` para descriptografar e remover senhas de arquivos PDF.
- **Configuração de Qualidade de Código**: `pyproject.toml` moderno com regras para `ruff`, `mypy` e `pytest`.
- **Pipeline de Integração Contínua (CI)**: Workflow do GitHub Actions para validação multiplataforma (Windows e Ubuntu) com Python 3.10 a 3.12.
- **Antigravity Skills**: 29 skills instaladas no workspace `.agents/skills/` cobrindo engenharia de software, testes, segurança, arquitetura e qualidade de código em Python.

### Modificado
- **Resiliência no Download do Instagram**: Melhorada a extração de shortcodes com suporte a `p/`, `reel/`, `reels/`, `tv/` e parâmetros de consulta.
- **Detecção Segura de Criptografia em PDF**: `get_pdf_info` aprimorado para verificar `is_encrypted` antes de tentar carregar páginas protegidas.
- **Parser de Páginas PDF**: `_parse_page_ranges` robusto com suporte a intervalos invertidos e tratamento silencioso de tokens inválidos.
- **Sanitização de Caminhos**: Criação e verificação de diretórios seguros durante operações de arquivo.
