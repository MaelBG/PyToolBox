import contextlib
import os
import re
from collections.abc import Callable
from pathlib import Path

import instaloader


class InstagramDownloaderService:
    """
    Serviço de download do Instagram utilizando Instaloader.
    Inclui suporte a sessões autenticadas, prevenção de bloqueios 429 e
    comunicação assíncrona com callbacks em tempo real.
    """

    def __init__(self, log_callback: Callable[[str], None] | None = None) -> None:
        self.log_callback = log_callback
        self.session_file = os.path.join(os.path.expanduser("~"), ".pytoolbox_insta_session")
        self.current_user: str | None = None

        self._init_loader()
        self.load_saved_session()

    def _init_loader(self) -> None:
        """Inicializa o Instaloader com configurações que evitam travamentos em loops de 666s."""
        self.loader = instaloader.Instaloader(
            download_videos=True,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
            post_metadata_txt_pattern="",
            fatal_status_codes=[429, 401, 403, 404],
            max_connection_attempts=1,
        )

    def _log(self, message: str) -> None:
        """Envia mensagem ao callback de log ou saída padrão."""
        if self.log_callback:
            self.log_callback(message)
        else:
            print(f"[InstagramService] {message}")

    @staticmethod
    def sanitize_username(username: str) -> str:
        """
        Sanitiza o nome de usuário garantindo que não contenha caracteres de path traversal.
        Nomes no Instagram contêm apenas caracteres alfanuméricos, pontos e sublinhados.
        """
        if not username:
            return ""
        username = username.strip().lstrip("@")
        cleaned = re.sub(r"[^A-Za-z0-9_.]", "", username)
        cleaned = re.sub(r"\.+", ".", cleaned)
        return cleaned.strip(".")

    @staticmethod
    def _resolve_safe_dir(folder: str) -> str:
        """Resolve caminho absoluto seguro para gravação de arquivos."""
        resolved = Path(folder).resolve()
        resolved.mkdir(parents=True, exist_ok=True)
        return str(resolved)

    def _write_secure_session_file(self, content: str) -> None:
        """Grava o arquivo de sessão com permissões restritas (600)."""
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        mode = 0o600
        try:
            fd = os.open(self.session_file, flags, mode)
            with open(fd, "w", encoding="utf-8") as f:
                f.write(content)
        except OSError:
            # Fallback para gravação padrão se os.open falhar
            with open(self.session_file, "w", encoding="utf-8") as f:
                f.write(content)

    def is_logged_in(self) -> bool:
        """Verifica se há uma sessão autenticada ativa."""
        return bool(self.loader.context.is_logged_in)

    def get_logged_user(self) -> str | None:
        """Retorna o nome do usuário autenticado atual."""
        if self.is_logged_in():
            return self.loader.context.username or self.current_user or "Autenticado"
        return None

    def login_with_credentials(self, username: str, password: str) -> bool:
        """Efetua login com usuário e senha e salva a sessão localmente."""
        username = self.sanitize_username(username)
        if not username or not password:
            self._log("[ERRO] Usuário e senha são obrigatórios.")
            return False

        self._log(f"[CONTA] Autenticando conta @{username} no Instagram...")
        try:
            self.loader.login(username, password)
            self.loader.save_session_to_file(self.session_file)
            self.current_user = username
            self._log(f"[CONTA] Autenticado com sucesso como @{username}. Sessão salva.")
            return True
        except Exception as e:
            self._log(f"[ERRO LOGIN] Falha na autenticação: {e}")
            return False

    def login_with_sessionid(self, sessionid: str, username: str = "") -> bool:
        """Efetua login utilizando o cookie sessionid do navegador."""
        sessionid = sessionid.strip()
        sanitized_user = self.sanitize_username(username)
        if not sessionid:
            self._log("[ERRO] Cookie sessionid não fornecido.")
            return False

        try:
            self._log("[CONTA] Validando cookie de sessão...")
            self.loader.context._session.cookies.set(
                "sessionid", sessionid, domain=".instagram.com"
            )
            if "%" in sessionid:
                user_id = sessionid.split("%", 1)[0]
                self.loader.context._session.cookies.set(
                    "ds_user_id", user_id, domain=".instagram.com"
                )

            # Salva o sessionid em arquivo local com permissões restritas
            self._write_secure_session_file(f"cookie:{sessionid}:{sanitized_user}")

            self.current_user = sanitized_user or "Sessão Ativa"
            self._log("[CONTA] Sessão autenticada via cookie com sucesso.")
            return True
        except Exception as e:
            self._log(f"[ERRO SESSÃO] Falha ao aplicar cookie: {e}")
            return False

    def load_saved_session(self) -> bool:
        """Carrega a sessão salva anteriormente caso exista."""
        if not os.path.exists(self.session_file):
            return False

        try:
            with open(self.session_file, encoding="utf-8", errors="ignore") as f:
                content = f.read().strip()

            if content.startswith("cookie:"):
                parts = content.split(":", 2)
                if len(parts) >= 2:
                    sessionid = parts[1]
                    user = parts[2] if len(parts) > 2 else ""
                    self.loader.context._session.cookies.set(
                        "sessionid", sessionid, domain=".instagram.com"
                    )
                    if "%" in sessionid:
                        self.loader.context._session.cookies.set(
                            "ds_user_id", sessionid.split("%", 1)[0], domain=".instagram.com"
                        )
                    self.current_user = user or "Sessão Ativa"
                    return True
            else:
                self.loader.load_session_from_file(None, filename=self.session_file)
                self.current_user = self.loader.context.username
                return True
        except Exception:
            return False
        return False

    def logout(self) -> None:
        """Remove a sessão salva e reinicializa o contexto."""
        self._init_loader()
        self.current_user = None
        if os.path.exists(self.session_file):
            with contextlib.suppress(OSError):
                os.remove(self.session_file)
        self._log("[CONTA] Sessão desconectada. Operando em modo anônimo.")

    @staticmethod
    def extract_shortcode(url_or_code: str) -> str | None:
        """
        Extrai o código identificador da publicação a partir de uma URL ou texto.

        Exemplos suportados:
        - https://www.instagram.com/p/C12345/
        - https://www.instagram.com/reel/C12345/?utm_source=...
        - https://www.instagram.com/reels/C12345/
        - https://www.instagram.com/tv/C12345/
        - C12345
        """
        if not url_or_code:
            return None

        url_or_code = url_or_code.strip()
        match = re.search(r"(?:p|reel|reels|tv)/([^/?#&]+)", url_or_code)
        if match:
            return match.group(1)

        # Trata string alfanumérica direta como código
        if re.match(r"^[A-Za-z0-9_-]+$", url_or_code) and len(url_or_code) >= 5:
            return url_or_code

        return None

    def download_post_by_url(self, url_or_code: str, output_folder: str) -> bool:
        """Baixa publicação ou Reel por URL."""
        shortcode = self.extract_shortcode(url_or_code)
        if not shortcode:
            self._log("[ERRO] URL ou identificador de post inválido.")
            return False

        safe_output = self._resolve_safe_dir(output_folder)
        self._log(f"[INFO] Identificador localizado: {shortcode}")
        self._log(f"[INFO] Diretório de destino: {safe_output}")

        self.loader.dirname_pattern = os.path.join(safe_output, "{target}")

        try:
            self._log("[INFO] Conectando ao Instagram...")
            post = instaloader.Post.from_shortcode(self.loader.context, shortcode)

            content_type = "Vídeo / Reel" if post.is_video else "Imagem / Carrossel"
            self._log(f"[INFO] Autor: @{post.owner_username} | Tipo: {content_type}")
            self._log(f"[INFO] Data: {post.date_local.strftime('%d/%m/%Y %H:%M')}")

            self._log("[TRANSFER] Baixando arquivos de mídia...")
            target_name = f"post_{shortcode}"
            self.loader.download_post(post, target=target_name)

            self._log(f"[CONCLUÍDO] Publicação [{shortcode}] baixada com sucesso.")
            return True

        except instaloader.exceptions.InstaloaderException as e:
            err_msg = str(e)
            if "429" in err_msg or "Too Many Requests" in err_msg:
                self._log(
                    "[AVISO 429] O Instagram bloqueou a consulta anônima. "
                    "Conecte sua conta no botão 'Conta Instagram' para contornar essa restrição."
                )
            else:
                self._log(f"[ERRO INSTALOADER] {err_msg}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada: {e}")
            return False

    def download_profile_pic(self, username: str, output_folder: str) -> bool:
        """Baixa a foto de perfil em alta resolução."""
        username = self.sanitize_username(username)
        if not username:
            self._log("[ERRO] Nome de usuário não fornecido ou inválido.")
            return False

        safe_output = self._resolve_safe_dir(output_folder)
        self.loader.dirname_pattern = os.path.join(safe_output, "{target}")

        try:
            self._log(f"[INFO] Consultando perfil: @{username}...")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            self._log(
                f"[INFO] Nome: {profile.full_name or 'N/D'} | Seguidores: {profile.followers:,}"
            )

            self._log("[TRANSFER] Baixando foto de perfil em alta resolução...")
            self.loader.download_profilepic(profile)
            self._log(f"[CONCLUÍDO] Foto de perfil de @{username} salva com sucesso.")
            return True
        except instaloader.exceptions.InstaloaderException as e:
            err_msg = str(e)
            if "429" in err_msg or "Too Many Requests" in err_msg:
                self._log(
                    "[AVISO 429] O Instagram bloqueou a consulta anônima para fotos de perfil. "
                    "Conecte sua conta no botão 'Conta Instagram' para baixar sem bloqueios."
                )
            else:
                self._log(f"[ERRO INSTALOADER] {err_msg}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada: {e}")
            return False

    def download_profile_posts(self, username: str, output_folder: str, max_posts: int = 5) -> bool:
        """Baixa as publicações mais recentes de um perfil público."""
        username = self.sanitize_username(username)
        if not username:
            self._log("[ERRO] Nome de usuário não fornecido ou inválido.")
            return False

        safe_output = self._resolve_safe_dir(output_folder)
        self.loader.dirname_pattern = os.path.join(safe_output, "{target}")

        try:
            self._log(f"[INFO] Consultando perfil: @{username}...")
            profile = instaloader.Profile.from_username(self.loader.context, username)

            if profile.is_private and not profile.followed_by_viewer:
                self._log("[AVISO] Este perfil é privado. Conteúdo restrito a seguidores.")
                return False

            self._log(f"[INFO] Solicitando até {max_posts} postagens recentes...")
            count = 0
            for post in profile.get_posts():
                if count >= max_posts:
                    break
                count += 1
                self._log(f"[TRANSFER] Baixando post {count}/{max_posts} (ID: {post.shortcode})...")
                self.loader.download_post(post, target=f"{username}_posts")

            self._log(f"[CONCLUÍDO] Total de {count} postagens baixadas com sucesso.")
            return True
        except instaloader.exceptions.InstaloaderException as e:
            err_msg = str(e)
            if "429" in err_msg or "Too Many Requests" in err_msg:
                self._log(
                    "[AVISO 429] O Instagram bloqueou a consulta anônima. "
                    "Conecte sua conta no botão 'Conta Instagram' para contornar essa restrição."
                )
            else:
                self._log(f"[ERRO INSTALOADER] {err_msg}")
            return False
        except Exception as e:
            self._log(f"[ERRO] Falha inesperada: {e}")
            return False
