import contextlib
import os
import time
from collections.abc import Callable, Generator
from pathlib import Path
from typing import Any

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError


class PdfService:
    """
    Serviço desacoplado para operações em arquivos PDF:
    - Mesclagem (Merge)
    - Divisão e Extração de Páginas (Split/Extract)
    - Criptografia e Proteção por Senha
    - Desbloqueio e Descriptografia com senha conhecida
    - Remoção Automática de Restrições (Sem Senha / Owner Password)
    - Recuperador de Senhas de Abertura (Brute-force / Dicionário / Datas / PINs)
    - Extração de Conteúdo Textual
    """

    def __init__(self, log_callback: Callable[[str], None] | None = None) -> None:
        self.log_callback = log_callback

    def _log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[PdfService] {message}")

    @staticmethod
    def _resolve_safe_output(path_str: str) -> str:
        """Resolve e cria os diretórios pais necessários para o arquivo de saída de forma segura."""
        out = Path(path_str).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        return str(out)

    @staticmethod
    def get_pdf_info(pdf_path: str) -> dict[str, Any]:
        """
        Retorna metadados básicos do PDF como quantidade de páginas e se está criptografado.

        Args:
            pdf_path: Caminho para o arquivo PDF.

        Returns:
            Dicionário com 'num_pages', 'is_encrypted' e 'error'.
        """
        if not os.path.exists(pdf_path):
            return {
                "num_pages": 0,
                "is_encrypted": False,
                "error": f"Arquivo não encontrado: {pdf_path}",
            }
        try:
            reader = PdfReader(pdf_path)
            is_encrypted = bool(reader.is_encrypted)
            num_pages = 0 if is_encrypted else len(reader.pages)
            return {
                "num_pages": num_pages,
                "is_encrypted": is_encrypted,
                "error": None,
            }
        except Exception as e:
            return {
                "num_pages": 0,
                "is_encrypted": False,
                "error": str(e),
            }

    @staticmethod
    def _parse_page_ranges(range_str: str, total_pages: int) -> list[int]:
        """
        Interpreta string com intervalos de páginas (ex: '1-3, 5, 8-10')
        e retorna uma lista ordenada de índices base-0 válidos.
        """
        if total_pages <= 0 or not range_str:
            return []

        selected_pages: set[int] = set()
        parts = [p.strip() for p in range_str.split(",") if p.strip()]

        for part in parts:
            if "-" in part:
                bounds = [b.strip() for b in part.split("-") if b.strip()]
                if len(bounds) == 2 and bounds[0].isdigit() and bounds[1].isdigit():
                    start_page = int(bounds[0])
                    end_page = int(bounds[1])

                    # Suporta intervalos invertidos (ex: 5-3)
                    if start_page > end_page:
                        start_page, end_page = end_page, start_page

                    # Se todo o intervalo estiver fora dos limites, ignora
                    if start_page > total_pages or end_page < 1:
                        continue

                    # Garante limites válidos [1, total_pages]
                    start_page = max(1, min(start_page, total_pages))
                    end_page = max(1, min(end_page, total_pages))

                    for page_num in range(start_page, end_page + 1):
                        selected_pages.add(page_num - 1)
            elif part.isdigit():
                page_num = int(part)
                if 1 <= page_num <= total_pages:
                    selected_pages.add(page_num - 1)

        return sorted(selected_pages)

    def merge_pdfs(self, pdf_paths: list[str], output_path: str) -> bool:
        """Une múltiplos arquivos PDF em um único arquivo na ordem especificada."""
        if not pdf_paths or len(pdf_paths) < 2:
            self._log("[ERRO] São necessários pelo menos 2 arquivos PDF para mesclar.")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        self._log(f"[INFO] Iniciando união de {len(pdf_paths)} arquivos...")
        writer = PdfWriter()

        try:
            total_pages = 0
            for path in pdf_paths:
                if not os.path.exists(path):
                    self._log(f"[ERRO] Arquivo não encontrado: {path}")
                    return False

                reader = PdfReader(path)
                if reader.is_encrypted:
                    self._log(
                        f"[AVISO] O arquivo '{os.path.basename(path)}' está criptografado. Desbloqueie-o antes de unir."
                    )
                    return False

                for page in reader.pages:
                    writer.add_page(page)
                    total_pages += 1

            safe_out = self._resolve_safe_output(output_path)
            with open(safe_out, "wb") as f_out:
                writer.write(f_out)

            self._log(
                f"[CONCLUÍDO] {len(pdf_paths)} PDFs unidos com sucesso ({total_pages} páginas):\n  -> {safe_out}"
            )
            return True

        except (PdfReadError, OSError) as e:
            self._log(f"[ERRO] Falha ao mesclar PDFs: {e}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada ao mesclar PDFs: {e}")
            return False
        finally:
            writer.close()

    def extract_pages(self, pdf_path: str, page_ranges: str, output_path: str) -> bool:
        """Extrai páginas específicas de um PDF para um novo documento."""
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo de origem não encontrado: {pdf_path}")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        writer = PdfWriter()
        try:
            reader = PdfReader(pdf_path)
            if reader.is_encrypted:
                self._log("[AVISO] O PDF de origem está protegido por senha.")
                return False

            total_pages = len(reader.pages)
            pages_to_extract = self._parse_page_ranges(page_ranges, total_pages)

            if not pages_to_extract:
                self._log(
                    f"[ERRO] Nenhuma página válida no intervalo '{page_ranges}' (Total: {total_pages} páginas)."
                )
                return False

            self._log(
                f"[INFO] Documento com {total_pages} páginas. Extraindo páginas: {[p + 1 for p in pages_to_extract]}..."
            )

            for page_num in pages_to_extract:
                writer.add_page(reader.pages[page_num])

            safe_out = self._resolve_safe_output(output_path)
            with open(safe_out, "wb") as f_out:
                writer.write(f_out)

            self._log(
                f"[CONCLUÍDO] {len(pages_to_extract)} página(s) extraída(s) com sucesso em:\n  -> {safe_out}"
            )
            return True

        except (PdfReadError, OSError) as e:
            self._log(f"[ERRO] Falha na extração de páginas: {e}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada: {e}")
            return False
        finally:
            writer.close()

    def protect_pdf(self, pdf_path: str, password: str, output_path: str) -> bool:
        """Aplica criptografia AES e senha a um PDF."""
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not password:
            self._log("[ERRO] Informe uma senha válida.")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        writer = PdfWriter()
        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                writer.add_page(page)

            self._log("[INFO] Aplicando criptografia ao documento...")
            writer.encrypt(user_password=password, owner_password=password, use_128bit=True)

            safe_out = self._resolve_safe_output(output_path)
            with open(safe_out, "wb") as f_out:
                writer.write(f_out)

            self._log(f"[CONCLUÍDO] PDF criptografado e salvo com sucesso em:\n  -> {safe_out}")
            return True

        except (PdfReadError, OSError) as e:
            self._log(f"[ERRO] Falha ao proteger PDF: {e}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada ao proteger PDF: {e}")
            return False
        finally:
            writer.close()

    def unlock_pdf(self, pdf_path: str, password: str, output_path: str) -> bool:
        """Desbloqueia e remove a proteção por senha de um PDF criptografado."""
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        writer = PdfWriter()
        try:
            reader = PdfReader(pdf_path)
            if reader.is_encrypted:
                decrypt_success = reader.decrypt(password)
                if decrypt_success == 0:
                    self._log("[ERRO] Senha incorreta para desbloquear o PDF.")
                    return False

            for page in reader.pages:
                writer.add_page(page)

            safe_out = self._resolve_safe_output(output_path)
            with open(safe_out, "wb") as f_out:
                writer.write(f_out)

            self._log(f"[CONCLUÍDO] PDF desbloqueado e salvo em:\n  -> {safe_out}")
            return True
        except (PdfReadError, OSError) as e:
            self._log(f"[ERRO] Falha ao desbloquear PDF: {e}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada ao desbloquear PDF: {e}")
            return False
        finally:
            writer.close()

    def remove_restrictions(self, pdf_path: str, output_path: str) -> bool:
        """
        Remove travas de permissão, edição, cópia de texto e impressão de um PDF (Owner Password)
        sem a necessidade de saber a senha.

        Args:
            pdf_path: Arquivo PDF com restrições.
            output_path: Arquivo PDF limpo e irrestrito de destino.

        Returns:
            True se as restrições foram removidas com sucesso, False se exigir senha de abertura.
        """
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        writer = PdfWriter()
        try:
            reader = PdfReader(pdf_path)
            if reader.is_encrypted:
                # Tenta abrir com senha de leitura vazia (padrão de proteção por permissões)
                res = reader.decrypt("")
                if res == 0:
                    self._log(
                        "[AVISO] Este PDF possui uma Senha de Abertura completa (User Password). "
                        "Para este caso, utilize a aba 'Recuperar Senha' ou 'Desbloquear PDF'."
                    )
                    return False

            for page in reader.pages:
                writer.add_page(page)

            safe_out = self._resolve_safe_output(output_path)
            with open(safe_out, "wb") as f_out:
                writer.write(f_out)

            self._log(
                f"[SUCESSO] Todas as restrições de cópia, impressão e edição foram removidas!\n  -> {safe_out}"
            )
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha ao remover restrições do PDF: {e}")
            return False
        finally:
            writer.close()

    def recover_pdf_password(
        self,
        pdf_path: str,
        output_path: str | None = None,
        mode: str = "common",
        custom_wordlist: list[str] | None = None,
        cancel_check: Callable[[], bool] | None = None,
        progress_callback: Callable[[int, int, str], None] | None = None,
    ) -> tuple[bool, str | None]:
        """
        Tenta descobrir a senha de abertura de um PDF por análise de dicionário,
        dígitos (PINs), datas ou lista personalizada.

        Args:
            pdf_path: Arquivo PDF criptografado.
            output_path: Caminho opcional para salvar o PDF já descriptografado se encontrar a senha.
            mode: Modo de busca ('common', 'numeric_4', 'numeric_6', 'dates', 'wordlist').
            custom_wordlist: Lista de senhas personalizadas (para modo 'wordlist').
            cancel_check: Função de verificação se o usuário solicitou cancelamento.
            progress_callback: Callback (tentativa_atual, total_estimado, status_msg).

        Returns:
            Tupla (sucesso: bool, senha_encontrada: str | None).
        """
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False, None

        try:
            reader = PdfReader(pdf_path)
            if not reader.is_encrypted:
                self._log("[INFO] Este PDF não está criptografado!")
                return True, ""
        except Exception as e:
            self._log(f"[ERRO] Não foi possível ler o PDF: {e}")
            return False, None

        candidates_generator, total_count = self._get_password_candidates(mode, custom_wordlist)
        self._log(f"[INÍCIO] Iniciando busca no modo '{mode}' (~{total_count} combinações)...")

        start_time = time.time()
        last_ui_update = 0.0
        tested = 0
        found_password = None

        try:
            for pwd in candidates_generator:
                if cancel_check and cancel_check():
                    self._log("[CANCELADO] Busca de senha interrompida pelo usuário.")
                    return False, None

                tested += 1

                # Libera o GIL periodicamente para que a interface gráfica (Tkinter) não congele
                if tested % 40 == 0:
                    time.sleep(0.001)

                # Testa a senha atual
                try:
                    res = reader.decrypt(pwd)
                    if res > 0:
                        found_password = pwd
                        break
                except Exception:
                    # Em caso de stream quebrado em teste específico, recria o reader
                    with contextlib.suppress(Exception):
                        reader = PdfReader(pdf_path)

                now = time.time()
                if now - last_ui_update >= 0.25 or tested == 1:
                    last_ui_update = now
                    elapsed = max(0.1, now - start_time)
                    speed = tested / elapsed
                    if progress_callback:
                        progress_callback(
                            tested, total_count, f"{tested}/{total_count} ({speed:.0f} senhas/s)"
                        )

            elapsed = max(0.1, time.time() - start_time)
            if found_password is not None:
                self._log(
                    f"🎉 [SENHA ENCONTRADA!] A senha correta é: '{found_password}' "
                    f"({tested} tentativas em {elapsed:.1f}s)"
                )

                # Se foi especificado caminho de saída, gera o PDF descriptografado
                if output_path:
                    self.unlock_pdf(pdf_path, found_password, output_path)

                return True, found_password
            else:
                self._log(
                    f"[FIM] Nenhuma senha válida encontrada após testar {tested} combinações em {elapsed:.1f}s."
                )
                return False, None

        except Exception as e:
            self._log(f"[ERRO] Falha durante recuperação de senha: {e}")
            return False, None

    @staticmethod
    def _get_password_candidates(
        mode: str, custom_wordlist: list[str] | None = None
    ) -> tuple[Generator[str, None, None], int]:
        """Gera geradores de candidatos de senha e total estimado para cada modo."""
        if mode == "numeric_4":
            total = 10_000

            def _gen():
                for i in range(10_000):
                    yield f"{i:04d}"

            return _gen(), total

        elif mode == "numeric_6":
            total = 1_000_000

            def _gen():
                for i in range(1_000_000):
                    yield f"{i:06d}"

            return _gen(), total

        elif mode == "dates":
            # Datas de 1950 a 2030 nos formatos DDMMAAAA, DDMMAA e AAAAMMDD
            days = [f"{d:02d}" for d in range(1, 32)]
            months = [f"{m:02d}" for m in range(1, 13)]
            years = [str(y) for y in range(1950, 2031)]
            short_years = [f"{y:02d}" for y in range(100)]

            # Combinações estimadas
            total = (
                (len(days) * len(months) * len(years))
                + (len(days) * len(months) * len(short_years))
                + (len(years) * len(months) * len(days))
            )

            def _gen():
                for y in years:
                    for m in months:
                        for d in days:
                            yield f"{d}{m}{y}"
                            yield f"{d}/{m}/{y}"
                            yield f"{y}{m}{d}"
                for sy in short_years:
                    for m in months:
                        for d in days:
                            yield f"{d}{m}{sy}"

            return _gen(), total

        elif mode == "wordlist" and custom_wordlist:
            total = len(custom_wordlist)

            def _gen():
                for w in custom_wordlist:
                    yield w.strip()

            return _gen(), total

        else:  # Modo 'common'
            common_passwords = [
                "",
                "1234",
                "12345",
                "123456",
                "1234567",
                "12345678",
                "123456789",
                "0000",
                "1111",
                "2222",
                "3333",
                "4444",
                "5555",
                "6666",
                "7777",
                "8888",
                "9999",
                "000000",
                "111111",
                "222222",
                "333333",
                "444444",
                "555555",
                "666666",
                "777777",
                "888888",
                "999999",
                "password",
                "Password",
                "PASSWORD",
                "senha",
                "Senha",
                "SENHA",
                "admin",
                "Admin",
                "ADMIN",
                "root",
                "master",
                "secret",
                "default",
                "user",
                "guest",
                "123",
                "1234567890",
                "0123456",
                "qwerty",
                "abc123",
                "teste",
                "documento",
                "arquivo",
                "holerite",
                "fatura",
                "extrato",
                "declaracao",
                "contrato",
                "relatorio",
            ]
            # Adiciona os 1.000 PINs mais comuns
            pins = [f"{i:04d}" for i in range(1000)]
            all_common = list(dict.fromkeys(common_passwords + pins))
            total = len(all_common)

            def _gen():
                yield from all_common

            return _gen(), total

    def extract_text(self, pdf_path: str, output_txt_path: str) -> bool:
        """Extrai todo o conteúdo textual do PDF e salva em arquivo .txt."""
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not output_txt_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        try:
            reader = PdfReader(pdf_path)
            total = len(reader.pages)
            self._log(f"[INFO] Lendo texto de {total} páginas...")

            extracted_lines = []
            for idx, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                extracted_lines.append(f"--- PÁGINA {idx} ---\n\n{page_text.strip()}\n\n")

            full_text = "".join(extracted_lines)
            safe_out = self._resolve_safe_output(output_txt_path)
            with open(safe_out, "w", encoding="utf-8") as f_out:
                f_out.write(full_text)

            self._log(
                f"[CONCLUÍDO] Texto extraído com sucesso ({len(full_text)} caracteres):\n  -> {safe_out}"
            )
            return True

        except (PdfReadError, OSError) as e:
            self._log(f"[ERRO] Falha ao extrair texto: {e}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada ao extrair texto: {e}")
            return False

    @staticmethod
    def render_pdf_page_thumbnail(
        pdf_path: str, page_index: int = 0, target_height: int = 130
    ) -> Any:
        """
        Renderiza uma miniatura rápida de uma página de PDF.
        Retorna uma instância de PIL.Image ou None.
        """
        if not os.path.exists(pdf_path):
            return None

        try:
            import pypdfium2 as pdfium

            doc = pdfium.PdfDocument(pdf_path)
            if page_index < 0 or page_index >= len(doc):
                doc.close()
                return None

            page = doc[page_index]
            scale = target_height / max(1, page.get_height())
            bitmap = page.render(scale=scale)
            pil_img = bitmap.to_pil()
            doc.close()
            return pil_img
        except Exception:
            return None

    def render_merged_preview(
        self, pdf_paths: list[str], max_pages_per_doc: int = 4, target_height: int = 120
    ) -> list[dict[str, Any]]:
        """
        Gera uma sequência ordenada de miniaturas das páginas que compõem o PDF unificado.
        """
        preview_items: list[dict[str, Any]] = []

        try:
            import pypdfium2 as pdfium
        except ImportError:
            return preview_items

        for doc_idx, path in enumerate(pdf_paths, start=1):
            if not os.path.exists(path):
                continue
            try:
                doc = pdfium.PdfDocument(path)
                total = len(doc)
                pages_to_render = min(total, max_pages_per_doc)

                for p_idx in range(pages_to_render):
                    page = doc[p_idx]
                    scale = target_height / max(1, page.get_height())
                    pil_img = page.render(scale=scale).to_pil()

                    preview_items.append(
                        {
                            "doc_name": os.path.basename(path),
                            "doc_idx": doc_idx,
                            "page_num": p_idx + 1,
                            "total_doc_pages": total,
                            "image": pil_img,
                        }
                    )
                doc.close()
            except Exception:
                continue

        return preview_items

    def render_extracted_preview(
        self, pdf_path: str, page_ranges: str, target_height: int = 120
    ) -> list[dict[str, Any]]:
        """
        Gera miniaturas das páginas selecionadas para extração.
        """
        preview_items: list[dict[str, Any]] = []
        if not os.path.exists(pdf_path):
            return preview_items

        try:
            import pypdfium2 as pdfium
        except ImportError:
            return preview_items

        try:
            info = self.get_pdf_info(pdf_path)
            total = info["num_pages"]
            selected_indices = self._parse_page_ranges(page_ranges, total)
            if not selected_indices:
                return preview_items

            doc = pdfium.PdfDocument(pdf_path)
            for p_idx in selected_indices:
                if p_idx < len(doc):
                    page = doc[p_idx]
                    scale = target_height / max(1, page.get_height())
                    pil_img = page.render(scale=scale).to_pil()
                    preview_items.append(
                        {
                            "doc_name": os.path.basename(pdf_path),
                            "page_num": p_idx + 1,
                            "image": pil_img,
                        }
                    )
            doc.close()
        except Exception:
            pass

        return preview_items
