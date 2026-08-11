import os
import sys
import threading
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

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
    Interface para estúdio e otimização de imagens:
    - Conversão e Compressão em lote (PNG, JPEG, WEBP, ICO, BMP, TIFF)
    - Junção de imagens em um documento PDF
    - Redimensionamento e controle de qualidade
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.service = ImageService(log_callback=self._append_log)
        self.is_processing = False

        # Lista de arquivos selecionados
        self.selected_files: list[str] = []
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
        header_frame.grid(row=0, column=0, padx=32, pady=(28, 14), sticky="ew")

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
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.main_card.grid(row=1, column=0, padx=32, pady=(0, 14), sticky="ew")
        self.main_card.grid_columnconfigure(0, weight=1)

        # Seletor de Modo
        self.mode_segmented = ctk.CTkSegmentedButton(
            self.main_card,
            values=["Converter & Otimizar", "Imagens ➔ PDF", "Redimensionar em Massa"],
            command=self._on_mode_change,
            font=FONT_BODY,
            height=32,
        )
        self.mode_segmented.set("Converter & Otimizar")
        self.mode_segmented.pack(fill="x", padx=20, pady=(18, 14))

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
    # MODO 1: CONVERTER E OTIMIZAR
    # ==========================================
    def _render_convert_mode(self):
        # 1. Seleção de Imagens
        ctk.CTkLabel(
            self.form_container,
            text="Imagens Selecionadas:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        top_file_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_file_bar.grid(row=0, column=1, pady=6, sticky="ew")

        self.file_count_label = ctk.CTkLabel(
            top_file_bar,
            text=f"{len(self.selected_files)} arquivo(s) selecionado(s)",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        self.file_count_label.pack(side="left")

        ctk.CTkButton(
            top_file_bar,
            text="+ Adicionar Imagens",
            font=FONT_BODY_BOLD,
            height=30,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._select_images,
        ).pack(side="right")

        ctk.CTkButton(
            top_file_bar,
            text="Limpar",
            font=FONT_BODY,
            height=30,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_images,
        ).pack(side="right", padx=(0, 8))

        # 2. Formato de Destino
        ctk.CTkLabel(
            self.form_container,
            text="Formato de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=1, column=0, padx=(0, 14), pady=6, sticky="w")

        fmt_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        fmt_frame.grid(row=1, column=1, pady=6, sticky="ew")

        self.format_dropdown = ctk.CTkOptionMenu(
            fmt_frame,
            values=["WEBP", "JPEG", "PNG", "ICO", "BMP", "TIFF"],
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["btn_secondary_bg"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            text_color=COLORS["btn_secondary_text"],
        )
        self.format_dropdown.set("WEBP")
        self.format_dropdown.pack(side="left")

        # 3. Slider de Qualidade
        ctk.CTkLabel(
            self.form_container,
            text="Qualidade da Compressão:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=2, column=0, padx=(0, 14), pady=6, sticky="w")

        qual_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        qual_frame.grid(row=2, column=1, pady=6, sticky="ew")

        self.quality_slider = ctk.CTkSlider(
            qual_frame,
            from_=10,
            to=100,
            number_of_steps=90,
            height=16,
            progress_color=COLORS["accent"],
            button_color=COLORS["accent"],
            command=self._update_quality_label,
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

        # 4. Pasta de Destino
        ctk.CTkLabel(
            self.form_container,
            text="Salvar em:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=3, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_frame.grid(row=3, column=1, pady=6, sticky="ew")

        self.dest_folder_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
        )
        self.dest_folder_entry.insert(0, self.default_output_folder)
        self.dest_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Procurar...",
            font=FONT_BODY,
            height=32,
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
            height=38,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._start_convert_batch,
        )
        self.run_btn.grid(row=4, column=0, columnspan=2, pady=(16, 0), sticky="ew")

    # ==========================================
    # MODO 2: IMAGENS PARA PDF
    # ==========================================
    def _render_pdf_mode(self):
        # 1. Seleção
        ctk.CTkLabel(
            self.form_container,
            text="Fotos para o Documento:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        top_file_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_file_bar.grid(row=0, column=1, pady=6, sticky="ew")

        self.file_count_label = ctk.CTkLabel(
            top_file_bar,
            text=f"{len(self.selected_files)} arquivo(s) selecionado(s)",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        self.file_count_label.pack(side="left")

        ctk.CTkButton(
            top_file_bar,
            text="+ Adicionar Fotos",
            font=FONT_BODY_BOLD,
            height=30,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._select_images,
        ).pack(side="right")

        ctk.CTkButton(
            top_file_bar,
            text="Limpar",
            font=FONT_BODY,
            height=30,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_images,
        ).pack(side="right", padx=(0, 8))

        # 2. Arquivo PDF de Destino
        ctk.CTkLabel(
            self.form_container,
            text="Arquivo PDF de Saída:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=1, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_frame.grid(row=1, column=1, pady=6, sticky="ew")

        default_pdf = os.path.join(self.default_output_folder, "Album_Fotos.pdf")
        self.pdf_out_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
        )
        self.pdf_out_entry.insert(0, default_pdf)
        self.pdf_out_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Salvar Como...",
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_save_pdf,
        ).pack(side="right")

        # Botão de Execução
        self.run_btn = ctk.CTkButton(
            self.form_container,
            text="Gerar Arquivo PDF",
            font=FONT_BODY_BOLD,
            height=38,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._start_images_to_pdf,
        )
        self.run_btn.grid(row=2, column=0, columnspan=2, pady=(16, 0), sticky="ew")

    # ==========================================
    # MODO 3: REDIMENSIONAMENTO EM MASSA
    # ==========================================
    def _render_resize_mode(self):
        # 1. Seleção
        ctk.CTkLabel(
            self.form_container,
            text="Imagens Selecionadas:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=6, sticky="w")

        top_file_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        top_file_bar.grid(row=0, column=1, pady=6, sticky="ew")

        self.file_count_label = ctk.CTkLabel(
            top_file_bar,
            text=f"{len(self.selected_files)} arquivo(s) selecionado(s)",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        self.file_count_label.pack(side="left")

        ctk.CTkButton(
            top_file_bar,
            text="+ Adicionar Imagens",
            font=FONT_BODY_BOLD,
            height=30,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._select_images,
        ).pack(side="right")

        # 2. Escala
        ctk.CTkLabel(
            self.form_container,
            text="Escala de Redução:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=1, column=0, padx=(0, 14), pady=6, sticky="w")

        scale_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        scale_frame.grid(row=1, column=1, pady=6, sticky="ew")

        self.scale_segmented = ctk.CTkSegmentedButton(
            scale_frame,
            values=["25%", "50%", "75%", "100% (Original)"],
            font=FONT_BODY,
            height=30,
        )
        self.scale_segmented.set("50%")
        self.scale_segmented.pack(side="left", fill="x", expand=True)

        # 3. Pasta de Destino
        ctk.CTkLabel(
            self.form_container,
            text="Salvar em:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=2, column=0, padx=(0, 14), pady=6, sticky="w")

        dest_frame = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_frame.grid(row=2, column=1, pady=6, sticky="ew")

        self.dest_folder_entry = ctk.CTkEntry(
            dest_frame,
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["bg_input"],
            border_color=COLORS["border"],
        )
        self.dest_folder_entry.insert(0, self.default_output_folder)
        self.dest_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            dest_frame,
            text="Procurar...",
            font=FONT_BODY,
            height=32,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_dest_folder,
        ).pack(side="right")

        # Botão de Execução
        self.run_btn = ctk.CTkButton(
            self.form_container,
            text="Redimensionar Imagens",
            font=FONT_BODY_BOLD,
            height=38,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._start_resize_batch,
        )
        self.run_btn.grid(row=3, column=0, columnspan=2, pady=(16, 0), sticky="ew")

    # ==========================================
    # LOGS E ATIVIDADE
    # ==========================================
    def _build_activity_card(self):
        activity_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
        )
        activity_card.grid(row=2, column=0, padx=32, pady=(0, 24), sticky="nsew")
        activity_card.grid_columnconfigure(0, weight=1)
        activity_card.grid_rowconfigure(1, weight=1)

        # Header do Log
        header = ctk.CTkFrame(activity_card, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(16, 8), sticky="ew")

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
            height=26,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._open_output_folder,
        ).pack(side="right")

        ctk.CTkButton(
            header,
            text="Limpar Log",
            font=FONT_SMALL,
            height=26,
            fg_color="transparent",
            hover_color=COLORS["btn_secondary_bg"],
            text_color=COLORS["text_muted"],
            command=self._clear_logs,
        ).pack(side="right", padx=(0, 6))

        # Textbox de Log
        self.log_textbox = ctk.CTkTextbox(
            activity_card,
            font=FONT_MONO,
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            border_width=1,
            border_color=COLORS["border"],
            corner_radius=6,
            activate_scrollbars=True,
        )
        self.log_textbox.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="nsew")
        self._append_log("[PRONTO] Módulo Image Studio inicializado.")

    def _append_log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.after(0, self._insert_log_text, f"[{timestamp}] {message}\n")

    def _insert_log_text(self, text: str):
        self.log_textbox.insert("end", text)
        self.log_textbox.see("end")

    def _clear_logs(self):
        self.log_textbox.delete("1.0", "end")

    # ==========================================
    # AÇÕES E DIÁLOGOS
    # ==========================================
    def _update_quality_label(self, value):
        self.quality_label.configure(text=f"{int(value)}%")

    def _select_images(self):
        files = filedialog.askopenfilenames(
            title="Selecione as Imagens",
            filetypes=[
                ("Todas as Imagens Suportadas", "*.png *.jpg *.jpeg *.webp *.bmp *.tiff *.ico"),
                ("PNG (*.png)", "*.png"),
                ("JPEG (*.jpg, *.jpeg)", "*.jpg *.jpeg"),
                ("WebP (*.webp)", "*.webp"),
                ("Todos os Arquivos", "*.*"),
            ],
        )
        if files:
            self.selected_files.extend([f for f in files if f not in self.selected_files])
            self.file_count_label.configure(
                text=f"{len(self.selected_files)} arquivo(s) selecionado(s)"
            )
            self._append_log(f"[ARQUIVOS] {len(files)} imagem(ns) adicionada(s).")

    def _clear_images(self):
        self.selected_files.clear()
        if hasattr(self, "file_count_label"):
            self.file_count_label.configure(text="0 arquivo(s) selecionado(s)")
        self._append_log("[ARQUIVOS] Lista de imagens limpa.")

    def _browse_dest_folder(self):
        folder = filedialog.askdirectory(title="Selecione a Pasta de Destino")
        if folder:
            self.dest_folder_entry.delete(0, "end")
            self.dest_folder_entry.insert(0, folder)

    def _browse_save_pdf(self):
        file_path = filedialog.asksaveasfilename(
            title="Salvar PDF como",
            defaultextension=".pdf",
            filetypes=[("Documento PDF (*.pdf)", "*.pdf")],
        )
        if file_path:
            self.pdf_out_entry.delete(0, "end")
            self.pdf_out_entry.insert(0, file_path)

    def _open_output_folder(self):
        folder = (
            self.dest_folder_entry.get().strip()
            if hasattr(self, "dest_folder_entry")
            else self.default_output_folder
        )
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(folder)
        else:
            import subprocess

            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", folder])

    # ==========================================
    # PROCESSAMENTO EM THREAD
    # ==========================================
    def _start_convert_batch(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Aviso", "Selecione ao menos 1 imagem antes de iniciar a conversão."
            )
            return

        out_folder = self.dest_folder_entry.get().strip()
        fmt = self.format_dropdown.get().strip()
        quality = int(self.quality_slider.get())

        self._set_processing(True)

        def _task():
            try:
                self.service.convert_batch(
                    image_paths=self.selected_files,
                    output_format=fmt,
                    output_folder=out_folder,
                    quality=quality,
                )
            finally:
                self.after(0, lambda: self._set_processing(False))

        threading.Thread(target=_task, daemon=True).start()

    def _start_images_to_pdf(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Aviso", "Selecione ao menos 1 imagem para gerar o documento PDF."
            )
            return

        pdf_out = self.pdf_out_entry.get().strip()
        self._set_processing(True)

        def _task():
            try:
                self.service.images_to_pdf(self.selected_files, pdf_out)
            finally:
                self.after(0, lambda: self._set_processing(False))

        threading.Thread(target=_task, daemon=True).start()

    def _start_resize_batch(self):
        if not self.selected_files:
            messagebox.showwarning(
                "Aviso", "Selecione ao menos 1 imagem para efetuar o redimensionamento."
            )
            return

        scale_text = self.scale_segmented.get()
        scale_map = {"25%": 0.25, "50%": 0.5, "75%": 0.75, "100% (Original)": 1.0}
        scale_val = scale_map.get(scale_text, 0.5)
        out_folder = self.dest_folder_entry.get().strip()

        self._set_processing(True)

        def _task():
            try:
                self.service.convert_batch(
                    image_paths=self.selected_files,
                    output_format="PNG",
                    output_folder=out_folder,
                    resize_scale=scale_val,
                )
            finally:
                self.after(0, lambda: self._set_processing(False))

        threading.Thread(target=_task, daemon=True).start()

    def _set_processing(self, is_processing: bool):
        self.is_processing = is_processing
        if hasattr(self, "run_btn"):
            self.run_btn.configure(
                state="disabled" if is_processing else "normal",
                text="Processando..." if is_processing else "Iniciar Operação",
            )
