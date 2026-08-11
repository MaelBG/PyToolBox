import contextlib
import os

import customtkinter as ctk
from PIL import Image

from gui.theme import COLORS, FONT_BODY, FONT_BODY_BOLD, FONT_SMALL
from gui.views import HomeView, ImageView, InstagramView, PdfView


class App(ctk.CTk):
    """
    Janela Principal da aplicação PyToolbox.
    Design moderno, minimalista e navegação fluida entre módulos.
    """

    def __init__(self):
        super().__init__()

        self.title("PyToolbox — Desktop Utility Suite")
        # Janela ampla e confortável para visualização de documentos e mídia
        self.geometry("1420x920")
        self.minsize(1180, 720)

        # Fundo da janela principal
        self.configure(fg_color=COLORS["bg_root"])

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.current_view = None
        self.nav_buttons = {}

        self._setup_window_icon()
        self._build_sidebar()
        self._init_views()

        # Inicia na aba principal
        self.select_view("home")

    def _setup_window_icon(self):
        """Aplica o ícone personalizado na janela principal e barra de tarefas."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.ico_path = os.path.join(base_dir, "assets", "icon.ico")
        self.png_path = os.path.join(base_dir, "assets", "icon.png")

        if os.path.exists(self.ico_path):
            with contextlib.suppress(Exception):
                self.iconbitmap(self.ico_path)

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=COLORS["bg_sidebar"],
            border_width=1,
            border_color=COLORS["border"],
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)

        # Cabeçalho da Sidebar com Logotipo e Título
        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=16, pady=(22, 18), sticky="ew")

        # Exibe o ícone se o arquivo existir
        if hasattr(self, "png_path") and os.path.exists(self.png_path):
            try:
                logo_pil = Image.open(self.png_path)
                self.logo_ctk_image = ctk.CTkImage(
                    light_image=logo_pil,
                    dark_image=logo_pil,
                    size=(36, 36),
                )
                logo_label = ctk.CTkLabel(brand_frame, image=self.logo_ctk_image, text="")
                logo_label.pack(side="left", padx=(0, 10))
            except Exception:
                pass

        text_container = ctk.CTkFrame(brand_frame, fg_color="transparent")
        text_container.pack(side="left", fill="both", expand=True)

        brand_title = ctk.CTkLabel(
            text_container,
            text="PyToolbox",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=COLORS["text_primary"],
        )
        brand_title.pack(anchor="w")

        brand_version = ctk.CTkLabel(
            text_container,
            text="v1.3.0 • Desktop Suite",
            font=FONT_SMALL,
            text_color=COLORS["text_muted"],
        )
        brand_version.pack(anchor="w", pady=(1, 0))

        # Divisor
        ctk.CTkFrame(self.sidebar, height=1, fg_color=COLORS["border"]).grid(
            row=1, column=0, padx=16, pady=(0, 14), sticky="ew"
        )

        # Botões de Navegação
        # 1. Visão Geral
        self.home_btn = ctk.CTkButton(
            self.sidebar,
            text="Visão Geral",
            font=FONT_BODY_BOLD,
            height=36,
            anchor="w",
            corner_radius=6,
            fg_color="transparent",
            text_color=COLORS["nav_inactive_text"],
            hover_color=COLORS["nav_hover_bg"],
            command=lambda: self.select_view("home"),
        )
        self.home_btn.grid(row=2, column=0, padx=14, pady=3, sticky="ew")
        self.nav_buttons["home"] = self.home_btn

        # 2. Instagram Downloader
        self.insta_btn = ctk.CTkButton(
            self.sidebar,
            text="Instagram Downloader",
            font=FONT_BODY_BOLD,
            height=36,
            anchor="w",
            corner_radius=6,
            fg_color="transparent",
            text_color=COLORS["nav_inactive_text"],
            hover_color=COLORS["nav_hover_bg"],
            command=lambda: self.select_view("insta"),
        )
        self.insta_btn.grid(row=3, column=0, padx=14, pady=3, sticky="ew")
        self.nav_buttons["insta"] = self.insta_btn

        # 3. Utilitários de PDF
        self.pdf_btn = ctk.CTkButton(
            self.sidebar,
            text="Utilitários de PDF",
            font=FONT_BODY_BOLD,
            height=36,
            anchor="w",
            corner_radius=6,
            fg_color="transparent",
            text_color=COLORS["nav_inactive_text"],
            hover_color=COLORS["nav_hover_bg"],
            command=lambda: self.select_view("pdf"),
        )
        self.pdf_btn.grid(row=4, column=0, padx=14, pady=3, sticky="ew")
        self.nav_buttons["pdf"] = self.pdf_btn

        # 4. Image Studio
        self.img_btn = ctk.CTkButton(
            self.sidebar,
            text="Image Studio",
            font=FONT_BODY_BOLD,
            height=36,
            anchor="w",
            corner_radius=6,
            fg_color="transparent",
            text_color=COLORS["nav_inactive_text"],
            hover_color=COLORS["nav_hover_bg"],
            command=lambda: self.select_view("image"),
        )
        self.img_btn.grid(row=5, column=0, padx=14, pady=3, sticky="ew")
        self.nav_buttons["image"] = self.img_btn

        # Rodapé da Sidebar (Configurações)
        settings_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        settings_frame.grid(row=7, column=0, padx=16, pady=20, sticky="ew")

        # Divisor
        ctk.CTkFrame(settings_frame, height=1, fg_color=COLORS["border"]).pack(
            fill="x", pady=(0, 14)
        )

        # 1. Tema
        ctk.CTkLabel(
            settings_frame, text="Aparência", font=FONT_SMALL, text_color=COLORS["text_secondary"]
        ).pack(anchor="w", padx=2, pady=(0, 4))

        self.appearance_menu = ctk.CTkOptionMenu(
            settings_frame,
            values=["Dark", "Light", "System"],
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            button_color=COLORS["btn_secondary_hover"],
            button_hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._change_appearance_mode,
        )
        self.appearance_menu.set("Dark")
        self.appearance_menu.pack(fill="x", pady=(0, 10))

        # 2. Escala
        ctk.CTkLabel(
            settings_frame,
            text="Zoom da Interface",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"],
        ).pack(anchor="w", padx=2, pady=(0, 4))

        self.scaling_menu = ctk.CTkOptionMenu(
            settings_frame,
            values=["80%", "90%", "100%", "110%", "120%"],
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            button_color=COLORS["btn_secondary_hover"],
            button_hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._change_scaling,
        )
        self.scaling_menu.set("100%")
        self.scaling_menu.pack(fill="x")

    def _init_views(self):
        self.views = {
            "home": HomeView(self, navigate_callback=self.select_view),
            "insta": InstagramView(self),
            "pdf": PdfView(self),
            "image": ImageView(self),
        }

    def select_view(self, name: str):
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(
                    fg_color=COLORS["nav_active_bg"], text_color=COLORS["nav_active_text"]
                )
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["nav_inactive_text"])

        if self.current_view:
            self.current_view.grid_forget()

        selected = self.views.get(name)
        if selected:
            selected.grid(row=0, column=1, sticky="nsew")
            self.current_view = selected

    def _change_appearance_mode(self, mode: str):
        ctk.set_appearance_mode(mode)

    def _change_scaling(self, scaling: str):
        factor = int(scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(factor)
