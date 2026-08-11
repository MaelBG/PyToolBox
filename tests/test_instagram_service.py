import os

import pytest

from core.instagram_service import InstagramDownloaderService


class TestInstagramDownloaderService:
    @pytest.mark.parametrize(
        "url_input,expected_code",
        [
            ("https://www.instagram.com/p/DBcd12345/", "DBcd12345"),
            ("https://www.instagram.com/reel/C89abcXYZ/?utm_source=ig_web_copy_link", "C89abcXYZ"),
            ("https://www.instagram.com/reels/C89abcXYZ/", "C89abcXYZ"),
            ("https://www.instagram.com/tv/B789xyz/", "B789xyz"),
            ("http://instagram.com/p/ABC123xyz/", "ABC123xyz"),
            ("C12345ABC", "C12345ABC"),
            ("", None),
            ("https://google.com/search?q=test", None),
            ("123", None),  # Less than 5 chars
        ],
    )
    def test_extract_shortcode(self, url_input, expected_code):
        assert InstagramDownloaderService.extract_shortcode(url_input) == expected_code

    def test_session_handling_with_sessionid(self, temp_dir, log_collector, monkeypatch):
        # Redireciona o session_file para pasta temporária
        test_session_file = os.path.join(temp_dir, ".test_insta_session")

        service = InstagramDownloaderService(log_callback=log_collector)
        service.session_file = test_session_file

        # Login com sessionid
        success = service.login_with_sessionid("12345%3Atest_cookie_value", username="testuser")
        assert success is True
        assert service.current_user == "testuser"
        assert os.path.exists(test_session_file)

        # Testa recarregamento da sessão
        new_service = InstagramDownloaderService(log_callback=log_collector)
        new_service.session_file = test_session_file
        loaded = new_service.load_saved_session()
        assert loaded is True
        assert new_service.current_user == "testuser"

        # Logout remove arquivo
        new_service.logout()
        assert not os.path.exists(test_session_file)
        assert new_service.current_user is None

    def test_login_with_sessionid_empty(self, log_collector):
        service = InstagramDownloaderService(log_callback=log_collector)
        success = service.login_with_sessionid("")
        assert success is False
        assert any("não fornecido" in msg for msg in log_collector.logs)

    def test_login_with_credentials_empty(self, log_collector):
        service = InstagramDownloaderService(log_callback=log_collector)
        success = service.login_with_credentials("", "")
        assert success is False
        assert any("obrigatórios" in msg for msg in log_collector.logs)
