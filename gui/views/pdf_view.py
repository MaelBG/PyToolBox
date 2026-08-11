import os
import sys
import threading
from datetime import datetime
from tkinter import filedialog, messagebox
import customtkinter as ctk

from core.pdf_service import PdfService
from gui.theme import COLORS, FONT_HERO, FONT_TITLE, FONT_SECTION, FONT_BODY, FONT_SMALL, FONT_BODY_BOLD, FONT_MONO


class PdfView(ctk.CTkFrame):
    """
    Interface para manipulação completa de arquivos PDF:
    - Unir múltiplos documentos (Merge)
    - Extração de páginas específicas (Split/Extract)
    - Proteção e criptografia por senha
    - Extração de conteúdo textual
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.service = PdfService(log_callback=self._append_log)
        self.is_processing = False

        # Lista de arquivos para o modo de união
        self.merge_files = []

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
            text="Utilitários de PDF",
            font=FONT_HERO,
            text_color=COLORS["text_primary"]
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Mescle documentos, extraia intervalos de páginas, proteja com senha ou extraia texto puro.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"]
        )
        subtitle.pack(anchor="w", pady=(3, 0))

    def _build_main_card(self):
        self.main_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"]
        )
        self.main_card.grid(row=1, column=0, padx=32, pady=(0, 14), sticky="ew")
        self.main_card.grid_columnconfigure(0, weight=1)

        # Seletor de Modo
        self.mode_segmented = ctk.CTkSegmentedButton(
            self.main_card,
            values=["Unir PDFs", "Extrair Páginas", "Proteger com Senha", "Extrair Texto"],
            command=self._on_mode_change,
            font=FONT_BODY,
            height=32
        )
        self.mode_segmented.set("Unir PDFs")
        self.mode_segmented.pack(fill="x", padx=20, pady=(18, 14))

        # Container dinâmico para os modos
        self.form_container = ctk.CTkFrame(self.main_card, fg_color="transparent")
        self.form_container.pack(fill="x", padx=20, pady=(0, 16))
        self.form_container.grid_columnconfigure(1, weight=1)

        # Renderiza a aba inicial
        self._render_merge_mode()

    def _clear_form_container(self):
        for widget in self.form_container.winfo_children():
            widget.destroy()

    def _on_mode_change(self, mode: str):
        self._clear_form_container()
        if mode == "Unir PDFs":
            self._render_merge_mode()
        elif mode == "Extrair Páginas":
            self._render_extract_mode()
        elif mode == "Proteger com Senha":
            self._render_protect_mode()
        elif mode == "Extrair Texto":
            self._render_text_mode()

    # --- MODO 1: UNIR PDFS ---
    def _render_merge_mode(self):
        # Ações da lista
        actions_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        actions_bar.pack(fill="x", pady=(0, 10))
        actions_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            actions_bar,
            text="Documentos para Unir (na ordem de leitura):",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, sticky="w")

        add_btn = ctk.CTkButton(
            actions_bar,
            text="+ Adicionar PDFs",
            font=FONT_BODY,
            width=125,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._add_merge_files
        )
        add_btn.grid(row=0, column=1, padx=(0, 8))

        clear_btn = ctk.CTkButton(
            actions_bar,
            text="Limpar Lista",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_merge_list
        )
        clear_btn.grid(row=0, column=2)

        # Lista com scroll dos arquivos adicionados
        self.merge_scroll_frame = ctk.CTkScrollableFrame(
            self.form_container,
            height=140,
            corner_radius=6,
            fg_color=COLORS["bg_card_secondary"],
            border_width=1,
            border_color=COLORS["border"]
        )
        self.merge_scroll_frame.pack(fill="x", pady=(0, 12))
        self._refresh_merge_list_ui()

        # Destino
        dest_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_bar.pack(fill="x", pady=(0, 16))
        dest_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            dest_bar,
            text="Salvar como:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), sticky="w")

        self.merge_dest_entry = ctk.CTkEntry(
            dest_bar,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Escolha onde salvar o arquivo mesclado (.pdf)",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.merge_dest_entry.grid(row=0, column=1, padx=(0, 8), sticky="ew")

        dest_btn = ctk.CTkButton(
            dest_bar,
            text="Procurar...",
            font=FONT_BODY,
            width=90,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_merge_destination
        )
        dest_btn.grid(row=0, column=2)

        # Botão Principal de Ação
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Unir Documentos PDF",
            font=FONT_BODY_BOLD,
            height=38,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_merge
        )
        self.action_btn.pack(fill="x")

    def _add_merge_files(self):
        files = filedialog.askopenfilenames(
            title="Selecione arquivos PDF para unir",
            filetypes=[("Arquivos PDF", "*.pdf")]
        )
        if files:
            for f in files:
                norm_f = os.path.abspath(f)
                if norm_f not in self.merge_files:
                    self.merge_files.append(norm_f)
            self._refresh_merge_list_ui()

    def _clear_merge_list(self):
        self.merge_files.clear()
        self._refresh_merge_list_ui()

    def _refresh_merge_list_ui(self):
        for widget in self.merge_scroll_frame.winfo_children():
            widget.destroy()

        if not self.merge_files:
            ctk.CTkLabel(
                self.merge_scroll_frame,
                text="Nenhum arquivo adicionado. Clique em '+ Adicionar PDFs'.",
                font=FONT_BODY,
                text_color=COLORS["text_muted"]
            ).pack(pady=20)
            return

        for idx, file_path in enumerate(self.merge_files):
            row_frame = ctk.CTkFrame(self.merge_scroll_frame, fg_color="transparent", height=30)
            row_frame.pack(fill="x", pady=2)
            row_frame.grid_columnconfigure(1, weight=1)

            # Índice
            ctk.CTkLabel(
                row_frame,
                text=f"{idx + 1}.",
                font=FONT_BODY_BOLD,
                width=24,
                text_color=COLORS["text_secondary"]
            ).grid(row=0, column=0, padx=(4, 6))

            # Nome do arquivo
            ctk.CTkLabel(
                row_frame,
                text=os.path.basename(file_path),
                font=FONT_BODY,
                anchor="w",
                text_color=COLORS["text_primary"]
            ).grid(row=0, column=1, sticky="w")

            # Botão Subir
            if idx > 0:
                up_btn = ctk.CTkButton(
                    row_frame,
                    text="▲",
                    width=28,
                    height=24,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, -1)
                )
                up_btn.grid(row=0, column=2, padx=2)

            # Botão Descer
            if idx < len(self.merge_files) - 1:
                down_btn = ctk.CTkButton(
                    row_frame,
                    text="▼",
                    width=28,
                    height=24,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, 1)
                )
                down_btn.grid(row=0, column=3, padx=2)

            # Botão Remover
            del_btn = ctk.CTkButton(
                row_frame,
                text="✕",
                width=28,
                height=24,
                font=FONT_SMALL,
                corner_radius=4,
                fg_color=COLORS["btn_secondary_bg"],
                hover_color=COLORS["error"][0],
                text_color=COLORS["btn_secondary_text"],
                command=lambda i=idx: self._remove_file(i)
            )
            del_btn.grid(row=0, column=4, padx=(2, 6))

    def _move_file(self, index: int, offset: int):
        target = index + offset
        if 0 <= target < len(self.merge_files):
            self.merge_files[index], self.merge_files[target] = self.merge_files[target], self.merge_files[index]
            self._refresh_merge_list_ui()

    def _remove_file(self, index: int):
        if 0 <= index < len(self.merge_files):
            self.merge_files.pop(index)
            self._refresh_merge_list_ui()

    def _browse_merge_destination(self):
        output = filedialog.asksaveasfilename(
            title="Salvar PDF Unificado Como",
            defaultextension=".pdf",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if output:
            self.merge_dest_entry.delete(0, "end")
            self.merge_dest_entry.insert(0, os.path.abspath(output))

    def _execute_merge(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning("Seleção Insuficiente", "Selecione ao menos 2 arquivos PDF para unir.")
            return

        dest = self.merge_dest_entry.get().strip()
        if not dest:
            messagebox.showwarning("Destino Obrigatório", "Por favor, defina o arquivo de destino.")
            return

        self._run_async_task("União de PDFs", lambda: self.service.merge_pdfs(self.merge_files, dest))

    # --- MODO 2: EXTRAIR PÁGINAS ---
    def _render_extract_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 16))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Arquivo de Origem
        ctk.CTkLabel(
            grid,
            text="Arquivo de Origem:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 10), sticky="w")

        self.extract_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.extract_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 10), sticky="ew")

        src_btn = ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_extract_source
        )
        src_btn.grid(row=0, column=2, pady=(0, 10))

        # Status do documento de origem
        self.extract_info_label = ctk.CTkLabel(
            grid,
            text="Selecione um arquivo PDF para analisar o número de páginas.",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"]
        )
        self.extract_info_label.grid(row=1, column=1, columnspan=2, pady=(0, 12), sticky="w")

        # 2. Intervalo de Páginas
        ctk.CTkLabel(
            grid,
            text="Páginas a Extrair:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=2, column=0, padx=(0, 14), pady=(0, 10), sticky="w")

        self.extract_range_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Ex: 1-3, 5, 8-10",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.extract_range_entry.grid(row=2, column=1, columnspan=2, pady=(0, 10), sticky="ew")

        # 3. Arquivo de Destino
        ctk.CTkLabel(
            grid,
            text="Salvar Como:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=3, column=0, padx=(0, 14), sticky="w")

        self.extract_dest_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Defina o nome do arquivo final (.pdf)",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.extract_dest_entry.grid(row=3, column=1, padx=(0, 8), sticky="ew")

        dest_btn = ctk.CTkButton(
            grid,
            text="Procurar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_extract_destination
        )
        dest_btn.grid(row=3, column=2)

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Extrair Páginas Selecionadas",
            font=FONT_BODY_BOLD,
            height=38,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_extract
        )
        self.action_btn.pack(fill="x")

    def _browse_extract_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o arquivo PDF de origem",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.extract_src_entry.delete(0, "end")
            self.extract_src_entry.insert(0, os.path.abspath(file_path))

            # Analisa metadados do PDF
            info = self.service.get_pdf_info(file_path)
            if info["error"]:
                self.extract_info_label.configure(text=f"Erro ao ler PDF: {info['error']}", text_color=COLORS["error"][0])
            else:
                self.extract_info_label.configure(
                    text=f"Documento carregado: {info['num_pages']} página(s) identificadas.",
                    text_color=COLORS["text_secondary"]
                )

    def _browse_extract_destination(self):
        output = filedialog.asksaveasfilename(
            title="Salvar Páginas Extraídas Como",
            defaultextension=".pdf",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if output:
            self.extract_dest_entry.delete(0, "end")
            self.extract_dest_entry.insert(0, os.path.abspath(output))

    def _execute_extract(self):
        src = self.extract_src_entry.get().strip()
        ranges = self.extract_range_entry.get().strip()
        dest = self.extract_dest_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not ranges:
            messagebox.showwarning("Intervalo Obrigatório", "Digite o intervalo de páginas desejado (ex: 1-5).")
            return

        if not dest:
            messagebox.showwarning("Destino Obrigatório", "Defina o caminho do arquivo de destino.")
            return

        self._run_async_task("Extração de Páginas", lambda: self.service.extract_pages(src, ranges, dest))

    # --- MODO 3: PROTEGER COM SENHA ---
    def _render_protect_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 16))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="Arquivo de Origem:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 10), sticky="w")

        self.protect_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.protect_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 10), sticky="ew")

        src_btn = ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_protect_source
        )
        src_btn.grid(row=0, column=2, pady=(0, 10))

        # 2. Senha
        ctk.CTkLabel(
            grid,
            text="Senha de Proteção:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 10), sticky="w")

        self.protect_pass_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            show="•",
            placeholder_text="Digite a senha para criptografar o documento",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.protect_pass_entry.grid(row=1, column=1, columnspan=2, pady=(0, 10), sticky="ew")

        # 3. Destino
        ctk.CTkLabel(
            grid,
            text="Salvar Como:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=2, column=0, padx=(0, 14), sticky="w")

        self.protect_dest_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Nome do arquivo criptografado (.pdf)",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.protect_dest_entry.grid(row=2, column=1, padx=(0, 8), sticky="ew")

        dest_btn = ctk.CTkButton(
            grid,
            text="Procurar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_protect_destination
        )
        dest_btn.grid(row=2, column=2)

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Criptografar e Salvar PDF",
            font=FONT_BODY_BOLD,
            height=38,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_protect
        )
        self.action_btn.pack(fill="x")

    def _browse_protect_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF para proteger",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.protect_src_entry.delete(0, "end")
            self.protect_src_entry.insert(0, os.path.abspath(file_path))

    def _browse_protect_destination(self):
        output = filedialog.asksaveasfilename(
            title="Salvar PDF Protegido Como",
            defaultextension=".pdf",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if output:
            self.protect_dest_entry.delete(0, "end")
            self.protect_dest_entry.insert(0, os.path.abspath(output))

    def _execute_protect(self):
        src = self.protect_src_entry.get().strip()
        pwd = self.protect_pass_entry.get().strip()
        dest = self.protect_dest_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not pwd:
            messagebox.showwarning("Senha Obrigatória", "Digite uma senha para proteger o documento.")
            return

        if not dest:
            messagebox.showwarning("Destino Obrigatório", "Defina o caminho do arquivo de destino.")
            return

        self._run_async_task("Criptografia de PDF", lambda: self.service.protect_pdf(src, pwd, dest))

    # --- MODO 4: EXTRAIR TEXTO ---
    def _render_text_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 16))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="Arquivo de Origem:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 10), sticky="w")

        self.text_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.text_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 10), sticky="ew")

        src_btn = ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_text_source
        )
        src_btn.grid(row=0, column=2, pady=(0, 10))

        # 2. Destino (.txt)
        ctk.CTkLabel(
            grid,
            text="Salvar Texto Como:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), sticky="w")

        self.text_dest_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=34,
            corner_radius=6,
            placeholder_text="Arquivo de texto final (.txt)",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"]
        )
        self.text_dest_entry.grid(row=1, column=1, padx=(0, 8), sticky="ew")

        dest_btn = ctk.CTkButton(
            grid,
            text="Procurar...",
            font=FONT_BODY,
            width=95,
            height=34,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_text_destination
        )
        dest_btn.grid(row=1, column=2)

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Extrair Conteúdo Textual",
            font=FONT_BODY_BOLD,
            height=38,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_text
        )
        self.action_btn.pack(fill="x")

    def _browse_text_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF para extrair texto",
            filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.text_src_entry.delete(0, "end")
            self.text_src_entry.insert(0, os.path.abspath(file_path))

    def _browse_text_destination(self):
        output = filedialog.asksaveasfilename(
            title="Salvar Texto Extraído Como",
            defaultextension=".txt",
            filetypes=[("Arquivo de Texto", "*.txt")]
        )
        if output:
            self.text_dest_entry.delete(0, "end")
            self.text_dest_entry.insert(0, os.path.abspath(output))

    def _execute_text(self):
        src = self.text_src_entry.get().strip()
        dest = self.text_dest_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not dest:
            messagebox.showwarning("Destino Obrigatório", "Defina o caminho do arquivo .txt de destino.")
            return

        self._run_async_task("Extração de Texto", lambda: self.service.extract_text(src, dest))

    # --- ACTIVITY CARD & CONCORRÊNCIA ---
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
            text="Log de Operações",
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
        self._append_log("[SISTEMA] Módulo de PDF carregado. Selecione a operação acima.")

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
        self.action_btn.configure(state="disabled", text="Processando...")
        self._append_log(f"[INÍCIO] Executando tarefa: {task_name}")

        def _thread_target():
            success = False
            try:
                success = worker_func()
            except Exception as e:
                self._append_log(f"[ERRO CRÍTICO] {e}")
                success = False
            finally:
                self.after(0, lambda: self._on_task_finished(success))

        thread = threading.Thread(target=_thread_target, daemon=True)
        thread.start()

    def _on_task_finished(self, success: bool):
        self.is_processing = False
        mode = self.mode_segmented.get()
        action_names = {
            "Unir PDFs": "Unir Documentos PDF",
            "Extrair Páginas": "Extrair Páginas Selecionadas",
            "Proteger com Senha": "Criptografar e Salvar PDF",
            "Extrair Texto": "Extrair Conteúdo Textual"
        }
        self.action_btn.configure(state="normal", text=action_names.get(mode, "Executar"))

        if success:
            self._append_log("[STATUS] Operação concluída com sucesso.")
        else:
            self._append_log("[STATUS] Operação concluída com erros.")
