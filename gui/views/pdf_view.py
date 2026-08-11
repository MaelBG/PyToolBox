import os
import sys
import threading
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.pdf_service import PdfService
from gui.theme import (
    COLORS,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_HERO,
    FONT_MONO,
    FONT_SECTION,
    FONT_SMALL,
)


class PdfView(ctk.CTkFrame):
    """
    Interface para manipulação completa de arquivos PDF:
    - Unir múltiplos documentos (Merge)
    - Extração de páginas específicas (Split/Extract)
    - Proteção e criptografia por senha
    - Desbloqueio e remoção de senha de PDFs
    - Extração de conteúdo textual para TXT
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.service = PdfService(log_callback=self._append_log)
        self.is_processing = False

        # Pasta padrão para salvar saídas de PDF
        self.default_output_folder = os.path.abspath(
            os.path.join(os.path.expanduser("~"), "Documents", "PyToolbox_PDFs")
        )

        # Lista de arquivos para o modo de união
        self.merge_files: list[str] = []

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
            text_color=COLORS["text_primary"],
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Mescle documentos, extraia páginas, adicione ou remova senhas e extraia texto puro.",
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
            values=[
                "Unir PDFs",
                "Extrair Páginas",
                "Proteger com Senha",
                "Desbloquear PDF",
                "Extrair Texto",
            ],
            command=self._on_mode_change,
            font=FONT_BODY,
            height=32,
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
        elif mode == "Desbloquear PDF":
            self._render_unlock_mode()
        elif mode == "Extrair Texto":
            self._render_text_mode()

    # ==========================================
    # UTILITÁRIOS DE DESTINO E NOMENCLATURA
    # ==========================================
    def _add_destination_controls(
        self, parent, default_filename: str, label_prefix: str = "Arquivo"
    ):
        """
        Adiciona os campos padrão de 'Pasta de Destino' e 'Nome do Arquivo'
        em um layout consistente e personalizável.
        """
        # 1. Pasta de Destino
        ctk.CTkLabel(
            parent,
            text="Pasta de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=parent.grid_size()[1], column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        folder_row = parent.grid_size()[1] - 1
        folder_frame = ctk.CTkFrame(parent, fg_color="transparent")
        folder_frame.grid(row=folder_row, column=1, columnspan=2, pady=(0, 8), sticky="ew")

        dest_folder_entry = ctk.CTkEntry(
            folder_frame,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        dest_folder_entry.insert(0, self.default_output_folder)
        dest_folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        def _browse_folder():
            chosen = filedialog.askdirectory(title="Selecione a Pasta de Destino")
            if chosen:
                dest_folder_entry.delete(0, "end")
                dest_folder_entry.insert(0, os.path.abspath(chosen))

        ctk.CTkButton(
            folder_frame,
            text="Procurar...",
            font=FONT_BODY,
            width=90,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=_browse_folder,
        ).pack(side="right")

        # 2. Nome do Arquivo
        name_row = parent.grid_size()[1]
        ctk.CTkLabel(
            parent,
            text=f"Nome do {label_prefix}:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=name_row, column=0, padx=(0, 14), pady=(0, 12), sticky="w")

        filename_entry = ctk.CTkEntry(
            parent,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        filename_entry.insert(0, default_filename)
        filename_entry.grid(row=name_row, column=1, columnspan=2, pady=(0, 12), sticky="ew")

        return dest_folder_entry, filename_entry

    def _resolve_output_filepath(
        self, folder_entry: ctk.CTkEntry, filename_entry: ctk.CTkEntry, default_ext: str = ".pdf"
    ) -> str:
        """Gera e valida o caminho absoluto final combinando a pasta e o nome do arquivo."""
        folder = folder_entry.get().strip() or self.default_output_folder
        filename = filename_entry.get().strip() or f"saida{default_ext}"

        if not filename.lower().endswith(default_ext.lower()):
            filename += default_ext

        os.makedirs(folder, exist_ok=True)
        return os.path.abspath(os.path.join(folder, filename))

    # ==========================================
    # MODO 1: UNIR PDFS
    # ==========================================
    def _render_merge_mode(self):
        actions_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        actions_bar.pack(fill="x", pady=(0, 10))
        actions_bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            actions_bar,
            text="Documentos para Unir (na ordem de leitura):",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            actions_bar,
            text="+ Adicionar PDFs",
            font=FONT_BODY,
            width=125,
            height=30,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._add_merge_files,
        ).grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            actions_bar,
            text="Limpar Lista",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_merge_list,
        ).grid(row=0, column=2)

        # Lista com scroll dos arquivos
        self.merge_scroll_frame = ctk.CTkScrollableFrame(
            self.form_container,
            height=130,
            corner_radius=6,
            fg_color=COLORS["bg_card_secondary"],
            border_width=1,
            border_color=COLORS["border"],
        )
        self.merge_scroll_frame.pack(fill="x", pady=(0, 12))
        self._refresh_merge_list_ui()

        # Configurações de Destino
        dest_grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_grid.pack(fill="x", pady=(0, 14))
        dest_grid.grid_columnconfigure(1, weight=1)

        self.merge_folder_entry, self.merge_filename_entry = self._add_destination_controls(
            dest_grid, default_filename="documento_unificado.pdf"
        )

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
            command=self._execute_merge,
        )
        self.action_btn.pack(fill="x")

    def _add_merge_files(self):
        files = filedialog.askopenfilenames(
            title="Selecione arquivos PDF para unir", filetypes=[("Arquivos PDF", "*.pdf")]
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
                text_color=COLORS["text_muted"],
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
                text_color=COLORS["text_secondary"],
            ).grid(row=0, column=0, padx=(4, 6))

            # Nome do arquivo
            ctk.CTkLabel(
                row_frame,
                text=os.path.basename(file_path),
                font=FONT_BODY,
                anchor="w",
                text_color=COLORS["text_primary"],
            ).grid(row=0, column=1, sticky="w")

            # Botão Subir
            if idx > 0:
                ctk.CTkButton(
                    row_frame,
                    text="▲",
                    width=28,
                    height=24,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, -1),
                ).grid(row=0, column=2, padx=2)

            # Botão Descer
            if idx < len(self.merge_files) - 1:
                ctk.CTkButton(
                    row_frame,
                    text="▼",
                    width=28,
                    height=24,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, 1),
                ).grid(row=0, column=3, padx=2)

            # Botão Remover
            ctk.CTkButton(
                row_frame,
                text="✕",
                width=28,
                height=24,
                font=FONT_SMALL,
                corner_radius=4,
                fg_color=COLORS["btn_secondary_bg"],
                hover_color=COLORS["error"][0],
                text_color=COLORS["btn_secondary_text"],
                command=lambda i=idx: self._remove_file(i),
            ).grid(row=0, column=4, padx=(2, 6))

    def _move_file(self, index: int, offset: int):
        target = index + offset
        if 0 <= target < len(self.merge_files):
            self.merge_files[index], self.merge_files[target] = (
                self.merge_files[target],
                self.merge_files[index],
            )
            self._refresh_merge_list_ui()

    def _remove_file(self, index: int):
        if 0 <= index < len(self.merge_files):
            self.merge_files.pop(index)
            self._refresh_merge_list_ui()

    def _execute_merge(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning(
                "Seleção Insuficiente", "Selecione ao menos 2 arquivos PDF para unir."
            )
            return

        dest = self._resolve_output_filepath(
            self.merge_folder_entry, self.merge_filename_entry, default_ext=".pdf"
        )
        self._run_async_task(
            "União de PDFs", lambda: self.service.merge_pdfs(self.merge_files, dest)
        )

    # ==========================================
    # MODO 2: EXTRAIR PÁGINAS
    # ==========================================
    def _render_extract_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 14))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Arquivo de Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.extract_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.extract_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_extract_source,
        ).grid(row=0, column=2, pady=(0, 8))

        # Status do documento
        self.extract_info_label = ctk.CTkLabel(
            grid,
            text="Selecione um arquivo PDF para analisar o número de páginas.",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"],
        )
        self.extract_info_label.grid(row=1, column=1, columnspan=2, pady=(0, 10), sticky="w")

        # 2. Intervalo de Páginas
        ctk.CTkLabel(
            grid, text="Páginas a Extrair:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=2, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.extract_range_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            placeholder_text="Ex: 1-3, 5, 8-10",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.extract_range_entry.grid(row=2, column=1, columnspan=2, pady=(0, 10), sticky="ew")

        # 3. Destino e Nome
        self.extract_folder_entry, self.extract_filename_entry = self._add_destination_controls(
            grid, default_filename="paginas_extraidas.pdf"
        )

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
            command=self._execute_extract,
        )
        self.action_btn.pack(fill="x")

    def _browse_extract_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o arquivo PDF de origem", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.extract_src_entry.delete(0, "end")
            self.extract_src_entry.insert(0, os.path.abspath(file_path))

            info = self.service.get_pdf_info(file_path)
            if info["error"]:
                self.extract_info_label.configure(
                    text=f"Erro ao ler PDF: {info['error']}", text_color=COLORS["error"][0]
                )
            else:
                self.extract_info_label.configure(
                    text=f"Documento carregado: {info['num_pages']} página(s) identificadas.",
                    text_color=COLORS["text_secondary"],
                )

    def _execute_extract(self):
        src = self.extract_src_entry.get().strip()
        ranges = self.extract_range_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not ranges:
            messagebox.showwarning(
                "Intervalo Obrigatório", "Digite o intervalo de páginas desejado (ex: 1-5)."
            )
            return

        dest = self._resolve_output_filepath(
            self.extract_folder_entry, self.extract_filename_entry, default_ext=".pdf"
        )
        self._run_async_task(
            "Extração de Páginas", lambda: self.service.extract_pages(src, ranges, dest)
        )

    # ==========================================
    # MODO 3: PROTEGER COM SENHA
    # ==========================================
    def _render_protect_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 14))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.protect_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.protect_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_protect_source,
        ).grid(row=0, column=2, pady=(0, 8))

        # 2. Senha
        ctk.CTkLabel(
            grid, text="Senha de Proteção:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.protect_pass_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            show="•",
            placeholder_text="Digite a senha para criptografar o documento",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.protect_pass_entry.grid(row=1, column=1, columnspan=2, pady=(0, 10), sticky="ew")

        # 3. Destino e Nome
        self.protect_folder_entry, self.protect_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_protegido.pdf"
        )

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
            command=self._execute_protect,
        )
        self.action_btn.pack(fill="x")

    def _browse_protect_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF para proteger", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.protect_src_entry.delete(0, "end")
            self.protect_src_entry.insert(0, os.path.abspath(file_path))

    def _execute_protect(self):
        src = self.protect_src_entry.get().strip()
        pwd = self.protect_pass_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not pwd:
            messagebox.showwarning(
                "Senha Obrigatória", "Digite uma senha para proteger o documento."
            )
            return

        dest = self._resolve_output_filepath(
            self.protect_folder_entry, self.protect_filename_entry, default_ext=".pdf"
        )
        self._run_async_task(
            "Criptografia de PDF", lambda: self.service.protect_pdf(src, pwd, dest)
        )

    # ==========================================
    # MODO 4: DESBLOQUEAR PDF
    # ==========================================
    def _render_unlock_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 14))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="PDF Criptografado:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.unlock_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            placeholder_text="Selecione o arquivo protegido por senha...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.unlock_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_unlock_source,
        ).grid(row=0, column=2, pady=(0, 8))

        # 2. Senha Atual
        ctk.CTkLabel(
            grid, text="Senha do Arquivo:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.unlock_pass_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            show="•",
            placeholder_text="Digite a senha atual do documento",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.unlock_pass_entry.grid(row=1, column=1, columnspan=2, pady=(0, 10), sticky="ew")

        # 3. Destino e Nome
        self.unlock_folder_entry, self.unlock_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_desbloqueado.pdf"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Descriptografar e Remover Senha",
            font=FONT_BODY_BOLD,
            height=38,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_unlock,
        )
        self.action_btn.pack(fill="x")

    def _browse_unlock_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF criptografado", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.unlock_src_entry.delete(0, "end")
            self.unlock_src_entry.insert(0, os.path.abspath(file_path))

    def _execute_unlock(self):
        src = self.unlock_src_entry.get().strip()
        pwd = self.unlock_pass_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not pwd:
            messagebox.showwarning(
                "Senha Obrigatória", "Digite a senha atual para descriptografar."
            )
            return

        dest = self._resolve_output_filepath(
            self.unlock_folder_entry, self.unlock_filename_entry, default_ext=".pdf"
        )
        self._run_async_task("Desbloqueio de PDF", lambda: self.service.unlock_pdf(src, pwd, dest))

    # ==========================================
    # MODO 5: EXTRAIR TEXTO
    # ==========================================
    def _render_text_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 14))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        self.text_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=32,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.text_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=32,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_text_source,
        ).grid(row=0, column=2, pady=(0, 8))

        # 2. Destino e Nome (.txt)
        self.text_folder_entry, self.text_filename_entry = self._add_destination_controls(
            grid, default_filename="texto_extraido.txt", label_prefix="Texto"
        )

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
            command=self._execute_text,
        )
        self.action_btn.pack(fill="x")

    def _browse_text_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF para extrair texto", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.text_src_entry.delete(0, "end")
            self.text_src_entry.insert(0, os.path.abspath(file_path))

    def _execute_text(self):
        src = self.text_src_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        dest = self._resolve_output_filepath(
            self.text_folder_entry, self.text_filename_entry, default_ext=".txt"
        )
        self._run_async_task("Extração de Texto", lambda: self.service.extract_text(src, dest))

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

        header = ctk.CTkFrame(activity_card, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(14, 8), sticky="ew")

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

        self.log_textbox = ctk.CTkTextbox(
            activity_card,
            font=FONT_MONO,
            corner_radius=6,
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
            wrap="word",
        )
        self.log_textbox.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="nsew")
        self._append_log("[PRONTO] Módulo de PDF inicializado. Selecione a operação acima.")

    def _open_output_folder(self):
        # Determina a pasta ativa baseada no modo atual
        folder = self.default_output_folder
        if hasattr(self, "merge_folder_entry") and self.merge_folder_entry.winfo_exists():
            folder = self.merge_folder_entry.get().strip() or folder
        elif hasattr(self, "extract_folder_entry") and self.extract_folder_entry.winfo_exists():
            folder = self.extract_folder_entry.get().strip() or folder
        elif hasattr(self, "protect_folder_entry") and self.protect_folder_entry.winfo_exists():
            folder = self.protect_folder_entry.get().strip() or folder
        elif hasattr(self, "unlock_folder_entry") and self.unlock_folder_entry.winfo_exists():
            folder = self.unlock_folder_entry.get().strip() or folder
        elif hasattr(self, "text_folder_entry") and self.text_folder_entry.winfo_exists():
            folder = self.text_folder_entry.get().strip() or folder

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
            "Desbloquear PDF": "Descriptografar e Remover Senha",
            "Extrair Texto": "Extrair Conteúdo Textual",
        }
        self.action_btn.configure(state="normal", text=action_names.get(mode, "Executar"))

        if success:
            self._append_log("[STATUS] Operação concluída com sucesso.")
        else:
            self._append_log("[STATUS] Operação concluída com erros.")
