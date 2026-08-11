# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [1.2.0] - 2026-08-11

### Adicionado
- **Desbloqueio sem Senha (Remoção de Restrições)**:
  - Método `remove_restrictions()` em `PdfService` para limpar travas de impressão, cópia de texto e anotações instantaneamente sem exigir senha.
- **Recuperador de Senha por Força Bruta & Dicionário**:
  - Método `recover_pdf_password()` com modos: Senhas Comuns/PINs, PINs de 4 dígitos (`0000-9999`), PINs de 6 dígitos (`000000-999999`), Datas de Nascimento (`DDMMAAAA`/`DDMMAA`) e Wordlist personalizada via arquivo `.txt`.
  - Controle de cancelamento, velocidade de teste (senhas/s) e descriptografia automática do arquivo após descoberta da senha.
- **Padronização de Pastas e Nomes Padrão em Utilitários de PDF**:
  - Diretório padrão configurável (`~/Documents/PyToolbox_PDFs`), nomes de arquivos padrão preenchidos e botão "Abrir Pasta de Saída" no log.
- **Testes Unitários**:
  - Adicionados testes para `remove_restrictions` e `recover_pdf_password` (totalizando 42 testes com 100% de sucesso).

## [1.1.0] - 2026-08-11

### Adicionado
- **Módulo Image Studio & Otimizador**:
  - `ImageService`: Conversão em lote (PNG, JPEG, WebP, ICO, BMP, TIFF), controle de qualidade e compressão.
  - Redimensionamento inteligente proporcional e em escala percentual.
  - Criação de documentos PDF a partir de múltiplas imagens (`images_to_pdf`).
  - Interface moderna `ImageView` no CustomTkinter integrada à navegação principal e dashboard.
  - Suíte de 9 testes unitários para `ImageService` em `tests/test_image_service.py`.
- **Auditoria e Blindagem de Segurança**:
  - Sanitização rigorosa contra Path Traversal em nomes de usuário e caminhos de arquivo.
  - Permissões restritas (`0o600`) para o arquivo local de sessão do Instagram.
  - Fechamento confiável de descritores de PDF com blocos `finally: writer.close()`.
  - Adição de testes de regressão de segurança em `tests/test_security.py` e verificação com Bandit SAST no CI.

## [1.0.0] - 2026-08-11

### Adicionado
- **Suíte de Testes Automatizados**: Implementados testes unitários e de integração com `pytest` e `pytest-mock` cobrindo `PdfService` e `InstagramDownloaderService`.
- **Desbloqueio de PDF**: Método `unlock_pdf` para descriptografar e remover senhas de arquivos PDF.
- **Configuração de Qualidade de Código**: `pyproject.toml` moderno com regras para `ruff`, `mypy` e `pytest`.
- **Pipeline de Integração Contínua (CI)**: Workflow do GitHub Actions para validação multiplataforma (Windows e Ubuntu) com Python 3.10 a 3.12.
- **Antigravity Skills**: 29 skills instaladas no workspace `.agents/skills/` cobrindo engenharia de software, testes, segurança, arquitetura e qualidade de código em Python.
