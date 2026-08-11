import os
import sys
import threading
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

from core.image_service import ImageService
from gui.theme import (
    COLORS,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_HERO,
    FONT_MONO,
    FONT_SECTION,
    FONT_SMALL,
)


class ImageView(ctk.CTkFrame):
    """
    Interface moderna para estúdio e otimização de imagens (Estilo PyCharm / JetBrains):
    - Conversão e Compressão em lote (PNG, JPEG, WEBP, ICO, BMP, TIFF)
    - Junção de imagens em um documento PDF com Prévia Visual
    - Redimensionamento e controle de qualidade
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.service = ImageService(log_callback=self._append_log)
        self.is_processing = False

        self.selected_files: list[str] = []
        self.preview_image_refs: list[ctk.CTkImage] = []
        self.default_output_folder = os.path.abspath(
            os.path.join(os.path.expanduser("~"), "Pictures", "PyToolbox_Images")
        )

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_main_card()
        self._build_activity_card()

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=32, pady=(24, 12), sticky="ew")

        title = ctk.CTkLabel(
            header_frame,
            text="Image Studio & Otimizador",
            font=FONT_HERO,
            text_color=COLORS["text_primary"],
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Converta formatos em lote, otimize qualidade/peso, redimensione e gere PDFs a partir de imagens.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        subtitle.pack(anchor="w", pady=(3, 0))

    def _build_main_card(self):
        self.main_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.main_card.grid(row=1, column=0, padx=32, pady=(0, 12), sticky="ew")
        self.main_card.grid_columnconfigure(0, weight=1)

        # Seletor de Modo
        self.mode_segmented = ctk.CTkSegmentedButton(
            self.main_card,
            values=["Converter & Otimizar", "Imagens ➔ PDF", "Redimensionar em Massa"],
            command=self._on_mode_change,
            font=FONT_BODY_BOLD,
            height=36,
            corner_radius=8,
        )
        self.mode_segmented.set("Converter & Otimizar")
        self.mode_segmented.pack(fill="x", padx=20, pady=(16, 12))

        # Container dinâmico para os modos
        self.form_container = ctk.CTkFrame(self.main_card, fg_color="transparent")
        self.form_container.pack(fill="x", padx=20, pady=(0, 16))
        self.form_container.grid_columnconfigure(1, weight=1)

        self._render_convert_mode()

    def _clear_form_container(self):
        for widget in self.form_container.winfo_children():
            widget.destroy()

    def _on_mode_change(self, mode: str):
        self._clear_form_container()
        if mode == "Converter & Otimizar":
            self._render_convert_mode()
        elif mode == "Imagens ➔ PDF":
            self._render_pdf_mode()
        elif mode == "Redimensionar em Massa":
            self._render_resize_mode()

    # ==========================================
    # PRÉVIA VISUAL DE IMAGENS CARREGADAS
    # ==========================================
    def _create_image_preview_strip(self, parent):
        preview_box = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_card_secondary"],
            corner_radius=10,
            border_width=1,
            border_color=COLORS["border"],
        )
        preview_box.pack(fill="x", pady=(0, 12))

        header = ctk.CTkFrame(preview_box, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(8, 4))

        ctk.CTkLabel(
            header,
            text="👁️ Galeria de Imagens Selecionadas",
            font=FONT_SECTION,
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        summary_label = ctk.CTkLabel(
            header,
            text=f"{len(self.selected_files)} imagem(ns)",
            font=FONT_SMALL,
            text_color=COLORS["text_muted"],
        )
        summary_label.pack(side="right")

        scroll_strip = ctk.CTkScrollableFrame(
            preview_box,
            orientation="horizontal",
            height=140,
            fg_color="transparent",
        )
        scroll_strip.pack(fill="x", padx=10, pady=(0, 8))

        return preview_box, scroll_strip, summary_label

    def _refresh_image_thumbnails(self, scroll_strip, summary_label):
        for w in scroll_strip.winfo_children():
            w.destroy()

        self.preview_image_refs.clear()
        summary_label.configure(text=f"{len(self.selected_files)} imagem(ns)")

        if not self.selected_files:
            ctk.CTkLabel(
                scroll_strip,
                text="Nenhuma imagem selecionada. Clique em '+ Adicionar Imagens'.",
                font=FONT_SMALL,
                text_color=COLORS["text_muted"],
            ).pack(pady=35, padx=20)
            return

        for file_path in self.selected_files[:12]:
            try:
                pil_img = Image.open(file_path)
                pil_img.thumbnail((120, 95))
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
                self.preview_image_refs.append(ctk_img)

                card = ctk.CTkFrame(
                    scroll_strip,
                    fg_color=COLORS["bg_card"],
                    corner_radius=8,
                    border_width=1,
                    border_color=COLORS["border"],
                )
                card.pack(side="left", padx=4, pady=4)

                lbl = ctk.CTkLabel(card, image=ctk_img, text="")
                lbl.pack(padx=4, pady=(4, 2))

                name = os.path.basename(file_path)
                short = (name[:10] + "..") if len(name) > 12 else name
                ctk.CTkLabel(
                    card, text=short, font=FONT_SMALL, text_color=COLORS["text_secondary"]
                ).pack(padx=4, pady=(0, 4))
            except Exception:
                continue

    # ==========================================
    # MODO 1: CONVERTER E OTIMIZAR
    # ==========================================
    def _render_convert_mode(self):
        # 1. Barra de Ações Topo
        top_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 8))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_bar,
            text="Arquivos para Conversão:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_bar,
            text="+ Adicionar Imagens",
            font=FONT_BODY_BOLD,
            height=34,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=lambda: self._select_images(on_update=self._update_convert_preview),
        ).grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            top_bar,
            text="Limpar",
            font=FONT_BODY,
            width=80,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=lambda: self._clear_images(on_update=self._update_convert_preview),
        ).grid(row=0, column=2)

        # Galeria
        _, self.conv_strip, self.conv_summary = self._create_image_preview_strip(
            self.form_container
        )
        self._refresh_image_thumbnails(self.conv_strip, self.conv_summary)

        # Grid de Configurações
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            grid,
            text="Formato de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        self.format_segmented = ctk.CTkSegmentedButton(
            grid,
            values=["WEBP", "PNG", "JPEG", "ICO", "BMP", "TIFF"],
            font=FONT_BODY_BOLD,
            height=34,
            corner_radius=8,
        )
        self.format_segmented.set("WEBP")
        self.format_segmented.grid(row=0, column=1, columnspan=2, pady=6, sticky="ew")

        ctk.CTkLabel(
            grid,
            text="Qualidade da Imagem:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=1, column=0, padx=(0, 14), pady=6, sticky="w")

        qual_frame = ctk.CTkFrame(grid, fg_color="transparent")
        qual_frame.grid(row=1, column=1, columnspan=2, pady=6, sticky="ew")

        self.quality_slider = ctk.CTkSlider(
            qual_frame,
            from_=10,
            to=100,
            number_of_steps=18,
            command=self._on_quality_change,
            height=18,
        )
        self.quality_slider.set(85)
        self.quality_slider.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.quality_label = ctk.CTkLabel(
            qual_frame,
            text="85%",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
            width=45,
        )
        self.quality_label.pack(side="right")

        # Pasta de Destino
        ctk.CTkLabel(
            grid,
            text="Pasta de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=2, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(grid, fg_color="transparent")
        dest_frame.grid(row=2, column=1, columnspan=2, pady=6, sticky="ew")

        self.dest_folder_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=34,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        self.dest_folder_entry.insert(0, self.default_output_folder)
        self.dest_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Procurar...",
            font=FONT_BODY,
            width=90,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_dest_folder,
        ).pack(side="right")

        # Botão de Execução
        self.run_btn = ctk.CTkButton(
            self.form_container,
            text="Iniciar Conversão em Lote",
            font=FONT_BODY_BOLD,
            height=42,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._start_convert_batch,
        )
        self.run_btn.pack(fill="x", pady=(10, 0))

    def _update_convert_preview(self):
        if hasattr(self, "conv_strip") and hasattr(self, "conv_summary"):
            self._refresh_image_thumbnails(self.conv_strip, self.conv_summary)

    # ==========================================
    # MODO 2: IMAGENS PARA PDF
    # ==========================================
    def _render_pdf_mode(self):
        top_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 8))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_bar,
            text="Fotos para o Documento PDF:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_bar,
            text="+ Adicionar Fotos",
            font=FONT_BODY_BOLD,
            height=34,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=lambda: self._select_images(on_update=self._update_pdf_preview),
        ).grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            top_bar,
            text="Limpar",
            font=FONT_BODY,
            width=80,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=lambda: self._clear_images(on_update=self._update_pdf_preview),
        ).grid(row=0, column=2)

        # Galeria
        _, self.pdf_strip, self.pdf_summary = self._create_image_preview_strip(self.form_container)
        self._refresh_image_thumbnails(self.pdf_strip, self.pdf_summary)

        # Grid de Configuração
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            grid,
            text="Arquivo PDF de Saída:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(grid, fg_color="transparent")
        dest_frame.grid(row=0, column=1, columnspan=2, pady=6, sticky="ew")

        default_pdf = os.path.join(self.default_output_folder, "Album_Fotos.pdf")
        self.pdf_out_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=34,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        self.pdf_out_entry.insert(0, default_pdf)
        self.pdf_out_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Salvar Como...",
            font=FONT_BODY,
            width=110,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_pdf_output,
        ).pack(side="right")

        self.run_btn = ctk.CTkButton(
            self.form_container,
            text="Gerar Documento PDF a Partir das Imagens",
            font=FONT_BODY_BOLD,
            height=42,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._start_images_to_pdf,
        )
        self.run_btn.pack(fill="x", pady=(10, 0))

    def _update_pdf_preview(self):
        if hasattr(self, "pdf_strip") and hasattr(self, "pdf_summary"):
            self._refresh_image_thumbnails(self.pdf_strip, self.pdf_summary)

    # ==========================================
    # MODO 3: REDIMENSIONAR EM MASSA
    # ==========================================
    def _render_resize_mode(self):
        top_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_bar.pack(fill="x", pady=(0, 8))
        top_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_bar,
            text="Imagens para Redimensionar:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_bar,
            text="+ Adicionar Imagens",
            font=FONT_BODY_BOLD,
            height=34,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=lambda: self._select_images(on_update=self._update_resize_preview),
        ).grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            top_bar,
            text="Limpar",
            font=FONT_BODY,
            width=80,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=lambda: self._clear_images(on_update=self._update_resize_preview),
        ).grid(row=0, column=2)

        # Galeria
        _, self.resize_strip, self.resize_summary = self._create_image_preview_strip(
            self.form_container
        )
        self._refresh_image_thumbnails(self.resize_strip, self.resize_summary)

        # Grid
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            grid,
            text="Método de Redimensionamento:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        self.resize_type_segmented = ctk.CTkSegmentedButton(
            grid,
            values=["Porcentagem (%)", "Dimensões Exatas (Largura x Altura)"],
            font=FONT_BODY_BOLD,
            height=34,
            corner_radius=8,
            command=self._on_resize_type_change,
        )
        self.resize_type_segmented.set("Porcentagem (%)")
        self.resize_type_segmented.grid(row=0, column=1, columnspan=2, pady=6, sticky="ew")

        # Container dinâmico dos parâmetros de tamanho
        self.size_params_frame = ctk.CTkFrame(grid, fg_color="transparent")
        self.size_params_frame.grid(row=1, column=0, columnspan=3, pady=6, sticky="ew")
        self._render_percentage_inputs()

        # Pasta de Destino
        ctk.CTkLabel(
            grid,
            text="Pasta de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=2, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(grid, fg_color="transparent")
        dest_frame.grid(row=2, column=1, columnspan=2, pady=6, sticky="ew")

        self.dest_folder_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=34,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        self.dest_folder_entry.insert(0, self.default_output_folder)
        self.dest_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Procurar...",
            font=FONT_BODY,
            width=90,
            height=34,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_dest_folder,
        ).pack(side="right")

        self.run_btn = ctk.CTkButton(
            self.form_container,
            text="Redimensionar Imagens em Massa",
            font=FONT_BODY_BOLD,
            height=42,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._start_resize_batch,
        )
        self.run_btn.pack(fill="x", pady=(10, 0))

    def _update_resize_preview(self):
        if hasattr(self, "resize_strip") and hasattr(self, "resize_summary"):
            self._refresh_image_thumbnails(self.resize_strip, self.resize_summary)

    def _on_resize_type_change(self, choice: str):
        for w in self.size_params_frame.winfo_children():
            w.destroy()

        if "Porcentagem" in choice:
            self._render_percentage_inputs()
        else:
            self._render_exact_inputs()

    def _render_percentage_inputs(self):
        self.size_params_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self.size_params_frame,
            text="Escala Percentual:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=4, sticky="w")

        scale_frame = ctk.CTkFrame(self.size_params_frame, fg_color="transparent")
        scale_frame.grid(row=0, column=1, pady=4, sticky="ew")

        self.scale_slider = ctk.CTkSlider(
            scale_frame,
            from_=10,
            to=200,
            number_of_steps=19,
            command=self._on_scale_change,
            height=18,
        )
        self.scale_slider.set(50)
        self.scale_slider.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.scale_label = ctk.CTkLabel(
            scale_frame,
            text="50%",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
            width=45,
        )
        self.scale_label.pack(side="right")

    def _render_exact_inputs(self):
        self.size_params_frame.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(
            self.size_params_frame,
            text="Largura (px):",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 8), pady=4, sticky="w")

        self.width_entry = ctk.CTkEntry(
            self.size_params_frame,
            font=FONT_BODY,
            height=34,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        self.width_entry.insert(0, "1920")
        self.width_entry.grid(row=0, column=1, padx=(0, 14), pady=4, sticky="ew")

        ctk.CTkLabel(
            self.size_params_frame,
            text="Altura (px):",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=2, padx=(0, 8), pady=4, sticky="w")

        self.height_entry = ctk.CTkEntry(
            self.size_params_frame,
            font=FONT_BODY,
            height=34,
            corner_radius=8,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
            text_color=COLORS["text_primary"],
        )
        self.height_entry.insert(0, "1080")
        self.height_entry.grid(row=0, column=3, pady=4, sticky="ew")

    # ==========================================
    # SELEÇÃO DE ARQUIVOS E EVENTOS
    # ==========================================
    def _select_images(self, on_update=None):
        files = filedialog.askopenfilenames(
            title="Selecione imagens",
            filetypes=[
                ("Arquivos de Imagem", "*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.tiff;*.ico"),
                ("Todos os Arquivos", "*.*"),
            ],
        )
        if files:
            for f in files:
                norm = os.path.abspath(f)
                if norm not in self.selected_files:
                    self.selected_files.append(norm)
            if on_update:
                on_update()

    def _clear_images(self, on_update=None):
        self.selected_files.clear()
        if on_update:
            on_update()

    def _browse_dest_folder(self):
        folder = filedialog.askdirectory(title="Selecione a Pasta de Destino")
        if folder:
            self.dest_folder_entry.delete(0, "end")
            self.dest_folder_entry.insert(0, os.path.abspath(folder))

    def _browse_pdf_output(self):
        file_path = filedialog.asksaveasfilename(
            title="Salvar PDF como...",
            defaultextension=".pdf",
            filetypes=[("Arquivo PDF", "*.pdf")],
        )
        if file_path:
            self.pdf_out_entry.delete(0, "end")
            self.pdf_out_entry.insert(0, os.path.abspath(file_path))

    def _on_quality_change(self, value):
        self.quality_label.configure(text=f"{int(value)}%")

    def _on_scale_change(self, value):
        self.scale_label.configure(text=f"{int(value)}%")

    # ==========================================
    # EXECUÇÃO DE TAREFAS
    # ==========================================
    def _start_convert_batch(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Nenhuma Imagem", "Selecione ao menos uma imagem para converter."
            )
            return

        fmt = self.format_segmented.get().strip().lower()
        quality = int(self.quality_slider.get())
        folder = self.dest_folder_entry.get().strip() or self.default_output_folder

        self._run_async_task(
            "Conversão em Lote",
            lambda: self.service.convert_batch(
                self.selected_files, folder, target_format=fmt, quality=quality
            ),
        )

    def _start_images_to_pdf(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Nenhuma Imagem", "Selecione ao menos uma imagem para gerar o PDF."
            )
            return

        pdf_out = self.pdf_out_entry.get().strip() or os.path.join(
            self.default_output_folder, "Album_Fotos.pdf"
        )

        self._run_async_task(
            "Geração de PDF a partir de Imagens",
            lambda: self.service.images_to_pdf(self.selected_files, pdf_out),
        )

    def _start_resize_batch(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Nenhuma Imagem", "Selecione ao menos uma imagem para redimensionar."
            )
            return

        folder = self.dest_folder_entry.get().strip() or self.default_output_folder
        choice = self.resize_type_segmented.get()

        if "Porcentagem" in choice:
            scale = self.scale_slider.get() / 100.0
            self._run_async_task(
                "Redimensionamento Percentual",
                lambda: self.service.convert_batch(self.selected_files, folder, resize_scale=scale),
            )
        else:
            try:
                w = int(self.width_entry.get().strip())
                h = int(self.height_entry.get().strip())
            except ValueError:
                messagebox.showerror(
                    "Dimensões Inválidas", "Largura e Altura devem ser números inteiros."
                )
                return

            self._run_async_task(
                "Redimensionamento Exato",
                lambda: self.service.convert_batch(self.selected_files, folder, target_size=(w, h)),
            )

    # ==========================================
    # LOGS E ATIVIDADE
    # ==========================================
    def _build_activity_card(self):
        activity_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"],
        )
        activity_card.grid(row=2, column=0, padx=32, pady=(0, 16), sticky="nsew")
        activity_card.grid_columnconfigure(0, weight=1)
        activity_card.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(activity_card, fg_color="transparent")
        header.grid(row=0, column=0, padx=16, pady=(10, 4), sticky="ew")

        ctk.CTkLabel(
            header,
            text="Registro de Atividades (Logs)",
            font=FONT_SECTION,
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Abrir Pasta de Saída",
            font=FONT_SMALL,
            height=28,
            corner_radius=8,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._open_output_folder,
        ).pack(side="right")

        ctk.CTkButton(
            header,
            text="Limpar Log",
            font=FONT_SMALL,
            height=28,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_bg"],
            text_color=COLORS["text_muted"],
            command=self._clear_logs,
        ).pack(side="right", padx=(0, 6))

        self.log_textbox = ctk.CTkTextbox(
            activity_card,
            font=FONT_MONO,
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            wrap="word",
        )
        self.log_textbox.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="nsew")
        self._append_log("[PRONTO] Módulo Image Studio inicializado.")

    def _open_output_folder(self):
        folder = getattr(self, "dest_folder_entry", None)
        target = (
            folder.get().strip() if folder and folder.winfo_exists() else self.default_output_folder
        )
        os.makedirs(target, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(target)
        else:
            import subprocess

            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", target])

    def _append_log(self, text: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {text}\n"

        def _update():
            self.log_textbox.insert("end", formatted)
            self.log_textbox.see("end")

        self.after(0, _update)

    def _clear_logs(self):
        self.log_textbox.delete("1.0", "end")

    def _run_async_task(self, task_name: str, worker_func):
        if self.is_processing:
            return

        self.is_processing = True
        self.run_btn.configure(state="disabled", text="Processando...")
        self._append_log(f"[INÍCIO] Executando: {task_name}")

        def _thread_target():
            success = False
            try:
                success = worker_func()
            except Exception as e:
                self._append_log(f"[ERRO CRÍTICO] {e}")
                success = False
            finally:
                self.after(0, lambda: self._on_task_finished(success))

        threading.Thread(target=_thread_target, daemon=True).start()

    def _on_task_finished(self, success: bool):
        self.is_processing = False
        mode = self.mode_segmented.get()
        btn_labels = {
            "Converter & Otimizar": "Iniciar Conversão em Lote",
            "Imagens ➔ PDF": "Gerar Documento PDF a Partir das Imagens",
            "Redimensionar em Massa": "Redimensionar Imagens em Massa",
        }
        self.run_btn.configure(state="normal", text=btn_labels.get(mode, "Executar Tarefa"))
        if success:
            self._append_log("[STATUS] Tarefa concluída com sucesso.")
        else:
            self._append_log("[STATUS] Tarefa finalizada.")
