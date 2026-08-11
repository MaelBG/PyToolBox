import os
from pathlib import Path

from core.instagram_service import InstagramDownloaderService
from core.pdf_service import PdfService


class TestSecurityAudit:
    """Testes de segurança baseados no checklist da skill auditing-python-security."""

    def test_instagram_username_sanitization(self):
        # Impede path traversal e injeção de caracteres especiais
        assert InstagramDownloaderService.sanitize_username("@username_123") == "username_123"
        assert InstagramDownloaderService.sanitize_username("../../etc/passwd") == "etcpasswd"
        assert InstagramDownloaderService.sanitize_username("user;rm -rf /") == "userrmrf"
        assert InstagramDownloaderService.sanitize_username("valid.user_name") == "valid.user_name"
        assert InstagramDownloaderService.sanitize_username("") == ""

    def test_instagram_safe_dir_resolution(self, temp_dir):
        # Resolve caminhos e garante diretório válido
        unsafe_sub = os.path.join(temp_dir, "downloads", "..", "clean_dir")
        safe_path = InstagramDownloaderService._resolve_safe_dir(unsafe_sub)
        assert Path(safe_path).is_absolute()
        assert ".." not in safe_path
        assert os.path.exists(safe_path)

    def test_pdf_safe_output_resolution(self, temp_dir):
        # Resolve diretórios pai de saída
        target = os.path.join(temp_dir, "nested", "folder", "doc.pdf")
        safe_out = PdfService._resolve_safe_output(target)
        assert Path(safe_out).is_absolute()
        assert os.path.exists(os.path.dirname(safe_out))

    def test_password_not_exposed_in_pdf_logs(self, sample_pdf, temp_dir, log_collector):
        # Garante que senhas nunca sejam expostas nas mensagens emitidas para o log
        service = PdfService(log_callback=log_collector)
        secret = "super_secret_password_xyz987"
        out_path = os.path.join(temp_dir, "locked.pdf")

        service.protect_pdf(sample_pdf, secret, out_path)
        service.unlock_pdf(out_path, "wrong_attempt_123", os.path.join(temp_dir, "out.pdf"))

        for log_msg in log_collector.logs:
            assert secret not in log_msg
            assert "wrong_attempt_123" not in log_msg
