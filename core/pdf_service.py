import os
from collections.abc import Callable

from pypdf import PdfReader, PdfWriter


class PdfService:
    """
    Serviço desacoplado para operações em arquivos PDF:
    - Mesclagem (Merge)
    - Divisão e Extração de Páginas (Split/Extract)
    - Criptografia e Proteção por Senha
    - Desbloqueio e Descriptografia de PDF
    - Extração de Texto
    """

    def __init__(self, log_callback: Callable[[str], None] | None = None) -> None:
        self.log_callback = log_callback

    def _log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[PdfService] {message}")

    @staticmethod
    def get_pdf_info(pdf_path: str) -> dict:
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

    def merge_pdfs(self, pdf_paths: list[str], output_path: str) -> bool:
        """
        Mescla uma lista ordenada de PDFs em um único arquivo.

        Args:
            pdf_paths: Lista de caminhos de arquivos PDF para unir.
            output_path: Caminho do arquivo final gerado.

        Returns:
            True se a operação for concluída com sucesso, False caso contrário.
        """
        if not pdf_paths or len(pdf_paths) < 2:
            self._log("[ERRO] Selecione ao menos 2 arquivos PDF para mesclar.")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        self._log(f"[INFO] Iniciando união de {len(pdf_paths)} documentos...")
        writer = PdfWriter()

        try:
            for idx, path in enumerate(pdf_paths, start=1):
                if not os.path.exists(path):
                    self._log(f"[ERRO] Arquivo não encontrado: {path}")
                    return False
                self._log(
                    f"[PROCESSANDO] ({idx}/{len(pdf_paths)}) Anexando: {os.path.basename(path)}"
                )
                writer.append(path)

            out_dir = os.path.dirname(os.path.abspath(output_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            with open(output_path, "wb") as f_out:
                writer.write(f_out)
            writer.close()

            self._log(f"[CONCLUÍDO] PDF mesclado com sucesso salvo em:\n  -> {output_path}")
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha ao mesclar PDFs: {e}")
            return False

    @staticmethod
    def _parse_page_ranges(range_str: str, total_pages: int) -> list[int]:
        """
        Converte strings de intervalos como '1-3, 5, 8-10' em lista de índices 0-indexed.

        Args:
            range_str: String contendo páginas e/ou intervalos separados por vírgula.
            total_pages: Total de páginas do documento.

        Returns:
            Lista ordenada e sem duplicatas de índices (0-based).
        """
        if not range_str or total_pages <= 0:
            return []

        selected_pages = set()
        parts = [p.strip() for p in range_str.split(",") if p.strip()]

        for part in parts:
            try:
                if "-" in part:
                    start_str, end_str = part.split("-", 1)
                    start = int(start_str.strip())
                    end = int(end_str.strip())
                    if start > end:
                        start, end = end, start
                    for p in range(start, end + 1):
                        if 1 <= p <= total_pages:
                            selected_pages.add(p - 1)
                else:
                    p = int(part.strip())
                    if 1 <= p <= total_pages:
                        selected_pages.add(p - 1)
            except ValueError:
                # Ignora tokens inválidos não numéricos
                continue

        return sorted(selected_pages)

    def extract_pages(self, pdf_path: str, page_ranges: str, output_path: str) -> bool:
        """
        Extrai páginas específicas de um PDF para um novo documento.

        Args:
            pdf_path: Arquivo PDF de origem.
            page_ranges: Intervalo de páginas (ex: '1-3, 5').
            output_path: Arquivo PDF de destino.

        Returns:
            True se extraído com sucesso, False caso contrário.
        """
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo de origem não encontrado: {pdf_path}")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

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
            writer = PdfWriter()

            for page_num in pages_to_extract:
                writer.add_page(reader.pages[page_num])

            out_dir = os.path.dirname(os.path.abspath(output_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            with open(output_path, "wb") as f_out:
                writer.write(f_out)
            writer.close()

            self._log(
                f"[CONCLUÍDO] {len(pages_to_extract)} página(s) extraída(s) com sucesso em:\n  -> {output_path}"
            )
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha na extração de páginas: {e}")
            return False

    def protect_pdf(self, pdf_path: str, password: str, output_path: str) -> bool:
        """
        Aplica criptografia AES e senha a um PDF.

        Args:
            pdf_path: Arquivo PDF de origem.
            password: Senha para proteção.
            output_path: Arquivo PDF de destino.

        Returns:
            True se protegido com sucesso, False caso contrário.
        """
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not password:
            self._log("[ERRO] Informe uma senha válida.")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        try:
            reader = PdfReader(pdf_path)
            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            self._log("[INFO] Aplicando criptografia ao documento...")
            writer.encrypt(user_password=password, owner_password=password, use_128bit=True)

            out_dir = os.path.dirname(os.path.abspath(output_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            with open(output_path, "wb") as f_out:
                writer.write(f_out)
            writer.close()

            self._log(f"[CONCLUÍDO] PDF criptografado e salvo com sucesso em:\n  -> {output_path}")
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha ao proteger PDF: {e}")
            return False

    def unlock_pdf(self, pdf_path: str, password: str, output_path: str) -> bool:
        """
        Desbloqueia e remove a proteção por senha de um PDF criptografado.

        Args:
            pdf_path: Arquivo PDF protegido.
            password: Senha para desbloqueio.
            output_path: Arquivo PDF resultante descriptografado.

        Returns:
            True se desbloqueado com sucesso, False caso contrário.
        """
        if not os.path.exists(pdf_path):
            self._log(f"[ERRO] Arquivo não encontrado: {pdf_path}")
            return False

        if not output_path:
            self._log("[ERRO] Caminho de saída não informado.")
            return False

        try:
            reader = PdfReader(pdf_path)
            if reader.is_encrypted:
                decrypt_success = reader.decrypt(password)
                if decrypt_success == 0:
                    self._log("[ERRO] Senha incorreta para desbloquear o PDF.")
                    return False

            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)

            out_dir = os.path.dirname(os.path.abspath(output_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            with open(output_path, "wb") as f_out:
                writer.write(f_out)
            writer.close()

            self._log(f"[CONCLUÍDO] PDF desbloqueado e salvo em:\n  -> {output_path}")
            return True
        except Exception as e:
            self._log(f"[ERRO] Falha ao desbloquear PDF: {e}")
            return False

    def extract_text(self, pdf_path: str, output_txt_path: str) -> bool:
        """
        Extrai todo o conteúdo textual do PDF e salva em arquivo .txt.

        Args:
            pdf_path: Arquivo PDF de origem.
            output_txt_path: Caminho do arquivo texto gerado.

        Returns:
            True se extraído com sucesso, False caso contrário.
        """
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
            out_dir = os.path.dirname(os.path.abspath(output_txt_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            with open(output_txt_path, "w", encoding="utf-8") as f_out:
                f_out.write(full_text)

            self._log(
                f"[CONCLUÍDO] Texto extraído com sucesso ({len(full_text)} caracteres):\n  -> {output_txt_path}"
            )
            return True

        except Exception as e:
            self._log(f"[ERRO] Falha ao extrair texto: {e}")
            return False
