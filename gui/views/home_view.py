import os
import sys

import customtkinter as ctk

from gui.theme import (
    COLORS,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_HERO,
    FONT_SECTION,
    FONT_SMALL,
    FONT_TITLE,
)


class HomeView(ctk.CTkFrame):
    """
    Painel Principal (Overview/Dashboard).
    Design sóbrio e profissional com foco em usabilidade e produtividade.
    """

    def __init__(self, master, navigate_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.navigate_callback = navigate_callback

        self.default_download_folder = os.path.abspath(
            os.path.join(os.path.expanduser("~"), "Downloads", "InstagramDownloads")
        )

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_tool_grid()
        self._build_system_status()

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=32, pady=(28, 16), sticky="ew")

        title = ctk.CTkLabel(
            header_frame,
            text="Visão Geral",
            font=FONT_HERO,
            text_color=COLORS["text_primary"],
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Selecione um utilitário para iniciar ou configure suas preferências no menu lateral.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        subtitle.pack(anchor="w", pady=(3, 0))

    def _build_tool_grid(self):
        grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        grid_frame.grid(row=1, column=0, padx=32, pady=10, sticky="ew")
        grid_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="tool_card")

        # Card 1: Instagram Downloader
        insta_card = ctk.CTkFrame(
            grid_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
        )
        insta_card.grid(row=0, column=0, padx=(0, 8), pady=0, sticky="nsew")

        badge_frame = ctk.CTkFrame(
            insta_card, fg_color=COLORS["btn_secondary_bg"], corner_radius=4, height=22
        )
        badge_frame.pack(anchor="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            badge_frame, text="MÍDIA & SOCIAL", font=FONT_SMALL, text_color=COLORS["text_secondary"]
        ).pack(padx=8, pady=2)

        ctk.CTkLabel(
            insta_card,
            text="Instagram Downloader",
            font=FONT_TITLE,
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=16, pady=(0, 6))

        ctk.CTkLabel(
            insta_card,
            text="Extração de publicações, reels, fotos em alta resolução e postagens de perfis públicos.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
            wraplength=220,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        ctk.CTkButton(
            insta_card,
            text="Abrir Ferramenta",
            font=FONT_BODY_BOLD,
            height=32,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            corner_radius=8,
            command=lambda: self._navigate("insta"),
        ).pack(anchor="w", padx=16, pady=(0, 16))

        # Card 2: Utilitários de PDF
        pdf_card = ctk.CTkFrame(
            grid_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
        )
        pdf_card.grid(row=0, column=1, padx=4, pady=0, sticky="nsew")

        badge_pdf = ctk.CTkFrame(
            pdf_card, fg_color=COLORS["btn_secondary_bg"], corner_radius=4, height=22
        )
        badge_pdf.pack(anchor="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            badge_pdf, text="DOCUMENTOS", font=FONT_SMALL, text_color=COLORS["text_secondary"]
        ).pack(padx=8, pady=2)

        ctk.CTkLabel(
            pdf_card, text="Utilitários de PDF", font=FONT_TITLE, text_color=COLORS["text_primary"]
        ).pack(anchor="w", padx=16, pady=(0, 6))

        ctk.CTkLabel(
            pdf_card,
            text="União de múltiplos PDFs, divisão de páginas, proteção por senha e extração de texto.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
            wraplength=220,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        ctk.CTkButton(
            pdf_card,
            text="Abrir Ferramenta",
            font=FONT_BODY_BOLD,
            height=32,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            corner_radius=8,
            command=lambda: self._navigate("pdf"),
        ).pack(anchor="w", padx=16, pady=(0, 16))

        # Card 3: Image Studio
        img_card = ctk.CTkFrame(
            grid_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
        )
        img_card.grid(row=0, column=2, padx=(8, 0), pady=0, sticky="nsew")

        badge_img = ctk.CTkFrame(
            img_card, fg_color=COLORS["btn_secondary_bg"], corner_radius=4, height=22
        )
        badge_img.pack(anchor="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            badge_img, text="IMAGEM & FOTOS", font=FONT_SMALL, text_color=COLORS["text_secondary"]
        ).pack(padx=8, pady=2)

        ctk.CTkLabel(
            img_card, text="Image Studio", font=FONT_TITLE, text_color=COLORS["text_primary"]
        ).pack(anchor="w", padx=16, pady=(0, 6))

        ctk.CTkLabel(
            img_card,
            text="Conversão em lote (WebP, PNG, JPG), compressão, redimensionamento e Imagens ➔ PDF.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
            wraplength=220,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 16))

        ctk.CTkButton(
            img_card,
            text="Abrir Ferramenta",
            font=FONT_BODY_BOLD,
            height=32,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            corner_radius=8,
            command=lambda: self._navigate("image"),
        ).pack(anchor="w", padx=16, pady=(0, 16))

    def _build_system_status(self):
        status_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
        )
        status_card.grid(row=2, column=0, padx=32, pady=(16, 28), sticky="nsew")
        status_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            status_card,
            text="Ambiente de Execução",
            font=FONT_SECTION,
            text_color=COLORS["text_primary"],
        ).pack(anchor="w", padx=20, pady=(18, 12))

        # Grid de Status
        info_container = ctk.CTkFrame(status_card, fg_color="transparent")
        info_container.pack(fill="x", padx=20, pady=(0, 18))
        info_container.grid_columnconfigure((0, 1, 2), weight=1)

        # 1. Versão do Python
        self._add_status_item(
            info_container,
            col=0,
            label="Interpretador Python",
            value=f"v{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        )

        # 2. Sistema Operacional
        self._add_status_item(
            info_container,
            col=1,
            label="Plataforma OS",
            value=f"{sys.platform.capitalize()} (64-bit)",
        )

        # 3. Pasta Padrão
        self._add_status_item(
            info_container,
            col=2,
            label="Diretório de Downloads",
            value="InstagramDownloads",
        )

        # Botão para abrir o diretório no Explorer
        ctk.CTkButton(
            status_card,
            text="Abrir Pasta de Downloads",
            font=FONT_BODY,
            height=30,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            corner_radius=6,
            command=self._open_downloads_folder,
        ).pack(anchor="w", padx=20, pady=(0, 18))

    def _add_status_item(self, parent, col, label, value):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=col, sticky="w", padx=5)

        ctk.CTkLabel(frame, text=label, font=FONT_SMALL, text_color=COLORS["text_muted"]).pack(
            anchor="w"
        )
        ctk.CTkLabel(
            frame, text=value, font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).pack(anchor="w", pady=(2, 0))

    def _navigate(self, view_name: str):
        if self.navigate_callback:
            self.navigate_callback(view_name)

    def _open_downloads_folder(self):
        if not os.path.exists(self.default_download_folder):
            os.makedirs(self.default_download_folder, exist_ok=True)

        if sys.platform == "win32":
            os.startfile(self.default_download_folder)
        else:
            import subprocess

            subprocess.run(
                ["open" if sys.platform == "darwin" else "xdg-open", self.default_download_folder]
            )
