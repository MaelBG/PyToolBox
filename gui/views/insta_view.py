import os
import sys
import threading
from datetime import datetime
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core.instagram_service import InstagramDownloaderService
from gui.theme import COLORS, FONT_HERO, FONT_TITLE, FONT_SECTION, FONT_BODY, FONT_SMALL, FONT_BODY_BOLD, FONT_MONO


class InstagramView(ctk.CTkFrame):
    """
    Interface de Download do Instagram.
    Design moderno, suporte a autenticação para evitar erros 429 e execução assíncrona.
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        # Pasta padrão
        user_downloads = os.path.join(os.path.expanduser("~"), "Downloads", "InstagramDownloads")
        self.default_folder = os.path.abspath(user_downloads)

        # Serviço backend
        self.service = InstagramDownloaderService(log_callback=self._append_log)
        self.is_downloading = False

        # Configuração do Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_form_card()
        self._build_activity_card()
        self._update_auth_status_ui()

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=32, pady=(28, 14), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        # Título e Subtítulo
        title_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_box.grid(row=0, column=0, sticky="w")

        title = ctk.CTkLabel(
            title_box,
            text="Instagram Downloader",
            font=FONT_HERO,
            text_color=COLORS["text_primary"]
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            title_box,
            text="Baixe publicações, reels, fotos em alta resolução ou lotes de perfis públicos.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"]
        )
        subtitle.pack(anchor="w", pady=(3, 0))

        # Botão de Gerenciamento de Conta
        self.auth_btn = ctk.CTkButton(
            header_frame,
            text="Conectar Conta",
            font=FONT_SMALL,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._open_auth_modal
        )
        self.auth_btn.grid(row=0, column=1, sticky="e")

    def _update_auth_status_ui(self):
        logged_user = self.service.get_logged_user()
        if logged_user:
            self.auth_btn.configure(
                text=f"Conta: @{logged_user}",
                fg_color=COLORS["accent"],
                text_color=COLORS["accent_text"]
            )
        else:
            self.auth_btn.configure(
                text="Conectar Conta (Opcional)",
                fg_color=COLORS["btn_secondary_bg"],
                text_color=COLORS["btn_secondary_text"]
            )

    def _build_form_card(self):
        card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"]
        )
        card.grid(row=1, column=0, padx=32, pady=(0, 14), sticky="ew")
        card.grid_columnconfigure(1, weight=1)

        # 1. Seletor de Modo
        ctk.CTkLabel(
            card,
            text="Modo de Operação",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=20, pady=(18, 12), sticky="w")

        self.mode_segmented = ctk.CTkSegmentedButton(
            card,
            values=["Publicação / Reel", "Foto de Perfil", "Múltiplos Posts"],
            command=self._on_mode_change,
            font=FONT_BODY,
            height=32
        )
        self.mode_segmented.set("Publicação / Reel")
        self.mode_segmented.grid(row=0, column=1, columnspan=2, padx=(0, 20), pady=(18, 12), sticky="ew")

        # 2. Campo de Entrada (URL ou Usuário)
        self.input_label = ctk.CTkLabel(
            card,
            text="Link do Post / Reel",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        )
        self.input_label.grid(row=1, column=0, padx=20, pady=10, sticky="w")

        input_container = ctk.CTkFrame(card, fg_color="transparent")
        input_container.grid(row=1, column=1, columnspan=2, padx=(0, 20), pady=10, sticky="ew")
        input_container.grid_columnconfigure(0, weight=1)

        self.input_entry = ctk.CTkEntry(
            input_container,
            placeholder_text="https://www.instagram.com/p/...",
            font=FONT_BODY,
            height=36,
            corner_radius=6,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.input_entry.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        paste_btn = ctk.CTkButton(
            input_container,
            text="Colar",
            font=FONT_BODY,
            width=65,
            height=36,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._paste_clipboard
        )
        paste_btn.grid(row=0, column=1)

        # 3. Slider de quantidade (Apenas no modo "Múltiplos Posts")
        self.limit_label = ctk.CTkLabel(
            card,
            text="Quantidade de Posts",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        )
        self.limit_slider = ctk.CTkSlider(
            card,
            from_=1,
            to=20,
            number_of_steps=19,
            command=self._on_slider_change,
            height=16
        )
        self.limit_slider.set(5)
        self.limit_val_label = ctk.CTkLabel(
            card,
            text="5 posts",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
            width=60
        )

        # 4. Diretório de Destino
        ctk.CTkLabel(
            card,
            text="Salvar em",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=3, column=0, padx=20, pady=10, sticky="w")

        folder_frame = ctk.CTkFrame(card, fg_color="transparent")
        folder_frame.grid(row=3, column=1, columnspan=2, padx=(0, 20), pady=10, sticky="ew")
        folder_frame.grid_columnconfigure(0, weight=1)

        self.folder_entry = ctk.CTkEntry(
            folder_frame,
            font=FONT_BODY,
            height=36,
            corner_radius=6,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.folder_entry.insert(0, self.default_folder)
        self.folder_entry.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        browse_btn = ctk.CTkButton(
            folder_frame,
            text="Procurar...",
            font=FONT_BODY,
            width=90,
            height=36,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_folder
        )
        browse_btn.grid(row=0, column=1, padx=(0, 8))

        open_folder_btn = ctk.CTkButton(
            folder_frame,
            text="Abrir",
            font=FONT_BODY,
            width=65,
            height=36,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._open_target_folder
        )
        open_folder_btn.grid(row=0, column=2)

        # 5. Barra de Ação
        action_divider = ctk.CTkFrame(card, height=1, fg_color=COLORS["border"])
        action_divider.grid(row=4, column=0, columnspan=3, padx=20, pady=(14, 14), sticky="ew")

        action_bar = ctk.CTkFrame(card, fg_color="transparent")
        action_bar.grid(row=5, column=0, columnspan=3, padx=20, pady=(0, 18), sticky="ew")
        action_bar.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(
            action_bar,
            mode="indeterminate",
            height=6,
            corner_radius=3,
            fg_color=COLORS["btn_secondary_bg"],
            progress_color=COLORS["accent"]
        )
        self.progress_bar.grid(row=0, column=0, padx=(0, 20), sticky="ew")
        self.progress_bar.set(0)

        self.download_btn = ctk.CTkButton(
            action_bar,
            text="Iniciar Download",
            font=FONT_BODY_BOLD,
            height=38,
            width=160,
            corner_radius=6,
            fg_color=COLORS["insta_primary"],
            hover_color=COLORS["insta_hover"],
            text_color="#FFFFFF",
            command=self._start_download_thread
        )
        self.download_btn.grid(row=0, column=1)

    def _build_activity_card(self):
        activity_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"]
        )
        activity_card.grid(row=2, column=0, padx=32, pady=(0, 28), sticky="nsew")
        activity_card.grid_columnconfigure(0, weight=1)
        activity_card.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(activity_card, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(14, 8), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Log de Atividades",
            font=FONT_SECTION,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w")

        clear_btn = ctk.CTkButton(
            header,
            text="Limpar",
            font=FONT_SMALL,
            width=70,
            height=26,
            corner_radius=4,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_logs
        )
        clear_btn.grid(row=0, column=1)

        self.log_textbox = ctk.CTkTextbox(
            activity_card,
            font=FONT_MONO,
            corner_radius=6,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_card_secondary"],
            text_color=COLORS["text_primary"],
            wrap="word"
        )
        self.log_textbox.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="nsew")
        
        logged_user = self.service.get_logged_user()
        if logged_user:
            self._append_log(f"[SISTEMA] Sessão carregada: Autenticado como @{logged_user}.")
        else:
            self._append_log("[SISTEMA] Módulo carregado em modo anônimo. Dica: Para evitar bloqueios do Instagram (429), utilize o botão 'Conectar Conta'.")

    def _open_auth_modal(self):
        """Abre modal para configurar login ou cookie de sessão do Instagram."""
        modal = ctk.CTkToplevel(self)
        modal.title("Autenticação Instagram")
        modal.geometry("480x380")
        modal.resizable(False, False)
        modal.grab_set()

        container = ctk.CTkFrame(modal, corner_radius=0, fg_color=COLORS["bg_card"])
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            container,
            text="Conexão com o Instagram",
            font=FONT_TITLE,
            text_color=COLORS["text_primary"]
        ).pack(anchor="w", pady=(0, 4))

        ctk.CTkLabel(
            container,
            text="Conectar uma conta evita bloqueios de limite (Erro 429) e permite baixar fotos de perfil em alta resolução.",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"],
            wraplength=420,
            justify="left"
        ).pack(anchor="w", pady=(0, 14))

        # Campo Usuário
        ctk.CTkLabel(container, text="Usuário:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]).pack(anchor="w")
        user_entry = ctk.CTkEntry(container, height=32, font=FONT_BODY, placeholder_text="Seu @usuario")
        user_entry.pack(fill="x", pady=(2, 10))

        # Campo Senha
        ctk.CTkLabel(container, text="Senha:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]).pack(anchor="w")
        pass_entry = ctk.CTkEntry(container, height=32, font=FONT_BODY, show="•", placeholder_text="Sua senha do Instagram")
        pass_entry.pack(fill="x", pady=(2, 10))

        # Divisor
        ctk.CTkFrame(container, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=10)

        # Botões de Ação
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 0))

        def _do_login():
            u = user_entry.get().strip()
            p = pass_entry.get().strip()
            if not u or not p:
                messagebox.showwarning("Atenção", "Preencha usuário e senha.", parent=modal)
                return

            modal.destroy()
            self._append_log(f"[CONTA] Tentando autenticar @{u}...")
            
            def _task():
                res = self.service.login_with_credentials(u, p)
                self.after(0, self._update_auth_status_ui)

            threading.Thread(target=_task, daemon=True).start()

        def _do_logout():
            self.service.logout()
            self._update_auth_status_ui()
            modal.destroy()

        login_btn = ctk.CTkButton(
            btn_frame,
            text="Entrar e Salvar Sessão",
            font=FONT_BODY_BOLD,
            height=34,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=_do_login
        )
        login_btn.pack(side="left", expand=True, fill="x", padx=(0, 6))

        if self.service.is_logged_in():
            logout_btn = ctk.CTkButton(
                btn_frame,
                text="Desconectar",
                font=FONT_BODY,
                height=34,
                fg_color=COLORS["error"][0],
                hover_color=COLORS["error"][1],
                command=_do_logout
            )
            logout_btn.pack(side="right", padx=(6, 0))

    def _paste_clipboard(self):
        try:
            clipboard_content = self.clipboard_get().strip()
            if clipboard_content:
                self.input_entry.delete(0, "end")
                self.input_entry.insert(0, clipboard_content)
        except Exception:
            pass

    def _on_mode_change(self, mode: str):
        if mode == "Publicação / Reel":
            self.input_label.configure(text="Link do Post / Reel")
            self.input_entry.configure(placeholder_text="https://www.instagram.com/p/...")
            self._hide_limit_controls()
        elif mode == "Foto de Perfil":
            self.input_label.configure(text="Nome de Usuário")
            self.input_entry.configure(placeholder_text="@usuario ou nome do perfil")
            self._hide_limit_controls()
        elif mode == "Múltiplos Posts":
            self.input_label.configure(text="Nome de Usuário")
            self.input_entry.configure(placeholder_text="@usuario ou nome do perfil")
            self._show_limit_controls()

    def _show_limit_controls(self):
        self.limit_label.grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.limit_slider.grid(row=2, column=1, padx=(0, 10), pady=10, sticky="ew")
        self.limit_val_label.grid(row=2, column=2, padx=(0, 20), pady=10, sticky="w")

    def _hide_limit_controls(self):
        self.limit_label.grid_forget()
        self.limit_slider.grid_forget()
        self.limit_val_label.grid_forget()

    def _on_slider_change(self, value):
        self.limit_val_label.configure(text=f"{int(value)} posts")

    def _browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_entry.get() or self.default_folder)
        if folder:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, os.path.abspath(folder))

    def _open_target_folder(self):
        folder = self.folder_entry.get().strip()
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(folder)
        else:
            import subprocess
            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", folder])

    def _append_log(self, text: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {text}\n"

        def _update():
            self.log_textbox.insert("end", formatted)
            self.log_textbox.see("end")

        self.after(0, _update)

    def _clear_logs(self):
        self.log_textbox.delete("1.0", "end")

    def _set_ui_state(self, is_running: bool):
        self.is_downloading = is_running
        state = "disabled" if is_running else "normal"
        self.download_btn.configure(
            state=state,
            text="Processando..." if is_running else "Iniciar Download"
        )
        self.input_entry.configure(state=state)
        self.mode_segmented.configure(state=state)

        if is_running:
            self.progress_bar.start()
        else:
            self.progress_bar.stop()
            self.progress_bar.set(0)

    def _start_download_thread(self):
        if self.is_downloading:
            return

        target_input = self.input_entry.get().strip()
        output_folder = self.folder_entry.get().strip()

        if not target_input:
            messagebox.showwarning("Campo Obrigatório", "Por favor, preencha o link ou nome de usuário.")
            return

        if not output_folder:
            messagebox.showwarning("Campo Obrigatório", "Selecione uma pasta de destino válida.")
            return

        mode = self.mode_segmented.get()
        max_posts = int(self.limit_slider.get())

        self._set_ui_state(True)
        self._append_log(f"[INÍCIO] Operação selecionada: {mode}")

        thread = threading.Thread(
            target=self._run_download_task,
            args=(mode, target_input, output_folder, max_posts),
            daemon=True
        )
        thread.start()

    def _run_download_task(self, mode: str, target_input: str, output_folder: str, max_posts: int):
        success = False
        try:
            if mode == "Publicação / Reel":
                success = self.service.download_post_by_url(target_input, output_folder)
            elif mode == "Foto de Perfil":
                success = self.service.download_profile_pic(target_input, output_folder)
            elif mode == "Múltiplos Posts":
                success = self.service.download_profile_posts(target_input, output_folder, max_posts)
        except Exception as e:
            self._append_log(f"[ERRO CRÍTICO] {e}")
            success = False
        finally:
            self.after(0, lambda: self._on_download_complete(success))

    def _on_download_complete(self, success: bool):
        self._set_ui_state(False)
        if success:
            self._append_log("[STATUS] Tarefa finalizada com sucesso.")
        else:
            self._append_log("[STATUS] Tarefa finalizada com alertas ou erros.")
