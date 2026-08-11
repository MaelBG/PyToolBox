import os
import sys
import threading
from datetime import datetime
from pathlib import Path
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
    Interface para manipulação completa de arquivos PDF com Prévia Visual em Tempo Real:
    - Unir múltiplos documentos (Merge) com strip de miniaturas ordenadas
    - Extração de páginas específicas (Split/Extract) com visualização das páginas fatiadas
    - Proteção e criptografia por senha
    - Desbloqueio com senha conhecida
    - Remoção Automática de Restrições (Sem Senha / Owner Password)
    - Recuperador de Senhas de Abertura (Brute-force / Dicionário / Datas / PINs)
    - Extração de conteúdo textual para TXT
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.service = PdfService(log_callback=self._append_log)
        self.is_processing = False
        self.cancel_requested = False

        # Pasta padrão para salvar saídas de PDF
        self.default_output_folder = os.path.abspath(
            os.path.join(os.path.expanduser("~"), "Documents", "PyToolbox_PDFs")
        )

        # Cache de imagens de prévia para manter referências do Tkinter
        self.preview_image_refs: list[ctk.CTkImage] = []

        # Lista de arquivos para o modo de união
        self.merge_files: list[str] = []
        self.custom_wordlist: list[str] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_main_card()
        self._build_activity_card()

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=32, pady=(22, 10), sticky="ew")

        title = ctk.CTkLabel(
            header_frame,
            text="Utilitários de PDF",
            font=FONT_HERO,
            text_color=COLORS["text_primary"],
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Mescle PDFs com prévia em tempo real, extraia páginas, remova travas sem senha e proteja seus arquivos.",
            font=FONT_BODY,
            text_color=COLORS["text_secondary"],
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def _build_main_card(self):
        self.main_card = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=COLORS["border"],
        )
        self.main_card.grid(row=1, column=0, padx=32, pady=(0, 10), sticky="ew")
        self.main_card.grid_columnconfigure(0, weight=1)

        # Seletor de Modo
        self.mode_segmented = ctk.CTkSegmentedButton(
            self.main_card,
            values=[
                "Unir PDFs",
                "Extrair Páginas",
                "Sem Senha (Liberar)",
                "Recuperar Senha",
                "Com Senha",
                "Proteger PDF",
                "Extrair Texto",
            ],
            command=self._on_mode_change,
            font=FONT_BODY,
            height=32,
        )
        self.mode_segmented.set("Unir PDFs")
        self.mode_segmented.pack(fill="x", padx=16, pady=(14, 10))

        # Container dinâmico para os modos
        self.form_container = ctk.CTkFrame(self.main_card, fg_color="transparent")
        self.form_container.pack(fill="x", padx=16, pady=(0, 12))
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
        elif mode == "Sem Senha (Liberar)":
            self._render_remove_restrictions_mode()
        elif mode == "Recuperar Senha":
            self._render_recover_password_mode()
        elif mode == "Com Senha":
            self._render_unlock_mode()
        elif mode == "Proteger PDF":
            self._render_protect_mode()
        elif mode == "Extrair Texto":
            self._render_text_mode()

    # ==========================================
    # UTILITÁRIOS DE DESTINO E NOMENCLATURA DINÂMICA
    # ==========================================
    def _add_destination_controls(
        self, parent, default_filename: str, label_prefix: str = "Arquivo"
    ):
        """Adiciona campos de Pasta de Destino e Nome do Arquivo."""
        dest_row = parent.grid_size()[1]
        ctk.CTkLabel(
            parent,
            text="Pasta de Destino:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=dest_row, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        folder_frame = ctk.CTkFrame(parent, fg_color="transparent")
        folder_frame.grid(row=dest_row, column=1, columnspan=2, pady=(0, 6), sticky="ew")

        dest_folder_entry = ctk.CTkEntry(
            folder_frame,
            font=FONT_BODY,
            height=30,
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
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=_browse_folder,
        ).pack(side="right")

        name_row = parent.grid_size()[1]
        ctk.CTkLabel(
            parent,
            text=f"Nome do {label_prefix}:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=name_row, column=0, padx=(0, 14), pady=(0, 8), sticky="w")

        filename_entry = ctk.CTkEntry(
            parent,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        filename_entry.insert(0, default_filename)
        filename_entry.grid(row=name_row, column=1, columnspan=2, pady=(0, 8), sticky="ew")

        return dest_folder_entry, filename_entry

    def _update_filename_from_source(
        self, entry: ctk.CTkEntry, file_path: str, action_suffix: str, ext: str = ".pdf"
    ):
        """Atualiza dinamicamente o nome no formato: {nome_documento}_{acao}{ext}."""
        if file_path:
            stem = Path(file_path).stem
            new_name = f"{stem}_{action_suffix}{ext}"
            entry.delete(0, "end")
            entry.insert(0, new_name)

    def _resolve_output_filepath(
        self, folder_entry: ctk.CTkEntry, filename_entry: ctk.CTkEntry, default_ext: str = ".pdf"
    ) -> str:
        """Gera e valida o caminho absoluto final."""
        folder = folder_entry.get().strip() or self.default_output_folder
        filename = filename_entry.get().strip() or f"saida{default_ext}"

        if not filename.lower().endswith(default_ext.lower()):
            filename += default_ext

        os.makedirs(folder, exist_ok=True)
        return os.path.abspath(os.path.join(folder, filename))

    # ==========================================
    # CONTAINER DE PRÉVIA VISUAL EM TEMPO REAL
    # ==========================================
    def _create_preview_panel(self, parent, title: str = "Prévia Visual das Páginas"):
        """Cria o painel de miniaturas visuais em tempo real."""
        preview_container = ctk.CTkFrame(
            parent,
            fg_color=COLORS["bg_card_secondary"],
            corner_radius=6,
            border_width=1,
            border_color=COLORS["border"],
        )
        preview_container.pack(fill="x", pady=(0, 10))

        header = ctk.CTkFrame(preview_container, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(8, 4))

        ctk.CTkLabel(
            header,
            text=f"👁️ {title}",
            font=FONT_SECTION,
            text_color=COLORS["text_primary"],
        ).pack(side="left")

        self.preview_summary_label = ctk.CTkLabel(
            header,
            text="Carregando visualização...",
            font=FONT_SMALL,
            text_color=COLORS["text_muted"],
        )
        self.preview_summary_label.pack(side="right")

        scroll_strip = ctk.CTkScrollableFrame(
            preview_container,
            orientation="horizontal",
            height=140,
            fg_color="transparent",
        )
        scroll_strip.pack(fill="x", padx=8, pady=(0, 8))

        return preview_container, scroll_strip

    def _render_thumbnails_in_strip(self, scroll_strip: ctk.CTkScrollableFrame, items: list[dict]):
        """Renderiza cards visuais com imagem da página, badge e numeração."""
        for widget in scroll_strip.winfo_children():
            widget.destroy()

        self.preview_image_refs.clear()

        if not items:
            ctk.CTkLabel(
                scroll_strip,
                text="Nenhuma página para pré-visualização no momento.",
                font=FONT_SMALL,
                text_color=COLORS["text_muted"],
            ).pack(pady=40, padx=20)
            return

        for idx, item in enumerate(items, start=1):
            card = ctk.CTkFrame(
                scroll_strip,
                fg_color=COLORS["bg_card"],
                corner_radius=6,
                border_width=1,
                border_color=COLORS["border"],
            )
            card.pack(side="left", padx=6, pady=4)

            pil_img = item["image"]
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
            self.preview_image_refs.append(ctk_img)

            # Imagem da Página
            img_label = ctk.CTkLabel(card, image=ctk_img, text="")
            img_label.pack(padx=6, pady=(6, 4))

            # Legenda da Página
            doc_name = item.get("doc_name", "")
            page_num = item.get("page_num", idx)
            short_name = (doc_name[:12] + "..") if len(doc_name) > 14 else doc_name

            tag_text = f"Pág. {page_num}" if not doc_name else f"{short_name} • P.{page_num}"
            ctk.CTkLabel(
                card,
                text=tag_text,
                font=FONT_SMALL,
                text_color=COLORS["text_secondary"],
            ).pack(padx=4, pady=(0, 4))

    # ==========================================
    # MODO 1: UNIR PDFS COM LIVE PREVIEW
    # ==========================================
    def _render_merge_mode(self):
        actions_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        actions_bar.pack(fill="x", pady=(0, 6))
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
            height=28,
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
            height=28,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._clear_merge_list,
        ).grid(row=0, column=2)

        self.merge_scroll_frame = ctk.CTkScrollableFrame(
            self.form_container,
            height=100,
            corner_radius=6,
            fg_color=COLORS["bg_card_secondary"],
            border_width=1,
            border_color=COLORS["border"],
        )
        self.merge_scroll_frame.pack(fill="x", pady=(0, 8))
        self._refresh_merge_list_ui()

        # Painel de Prévia Visual Dinâmica
        _, self.merge_preview_strip = self._create_preview_panel(
            self.form_container, title="Prévia do Documento Unificado (Ordem das Páginas)"
        )
        self._update_merge_preview_async()

        # Configurações de Destino
        dest_grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        dest_grid.pack(fill="x", pady=(0, 8))
        dest_grid.grid_columnconfigure(1, weight=1)

        self.merge_folder_entry, self.merge_filename_entry = self._add_destination_controls(
            dest_grid, default_filename="documento_unificado.pdf"
        )

        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Unir Documentos PDF",
            font=FONT_BODY_BOLD,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_merge,
        )
        self.action_btn.pack(fill="x")

    def _update_merge_preview_async(self):
        def _bg():
            items = self.service.render_merged_preview(self.merge_files, max_pages_per_doc=4)
            total_pages = sum(
                self.service.get_pdf_info(f)["num_pages"]
                for f in self.merge_files
                if os.path.exists(f)
            )
            summary = (
                f"{len(self.merge_files)} arquivo(s) • {total_pages} página(s) no total"
                if self.merge_files
                else "Nenhum arquivo"
            )

            def _ui():
                if hasattr(self, "merge_preview_strip") and self.merge_preview_strip.winfo_exists():
                    self._render_thumbnails_in_strip(self.merge_preview_strip, items)
                if (
                    hasattr(self, "preview_summary_label")
                    and self.preview_summary_label.winfo_exists()
                ):
                    self.preview_summary_label.configure(text=summary)

            self.after(0, _ui)

        threading.Thread(target=_bg, daemon=True).start()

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
            if self.merge_files and hasattr(self, "merge_filename_entry"):
                self._update_filename_from_source(
                    self.merge_filename_entry, self.merge_files[0], "unificado", ".pdf"
                )
            self._update_merge_preview_async()

    def _clear_merge_list(self):
        self.merge_files.clear()
        self._refresh_merge_list_ui()
        if hasattr(self, "merge_filename_entry"):
            self.merge_filename_entry.delete(0, "end")
            self.merge_filename_entry.insert(0, "documento_unificado.pdf")
        self._update_merge_preview_async()

    def _refresh_merge_list_ui(self):
        for widget in self.merge_scroll_frame.winfo_children():
            widget.destroy()

        if not self.merge_files:
            ctk.CTkLabel(
                self.merge_scroll_frame,
                text="Nenhum arquivo adicionado. Clique em '+ Adicionar PDFs'.",
                font=FONT_BODY,
                text_color=COLORS["text_muted"],
            ).pack(pady=16)
            return

        for idx, file_path in enumerate(self.merge_files):
            row_frame = ctk.CTkFrame(self.merge_scroll_frame, fg_color="transparent", height=28)
            row_frame.pack(fill="x", pady=2)
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row_frame,
                text=f"{idx + 1}.",
                font=FONT_BODY_BOLD,
                width=24,
                text_color=COLORS["text_secondary"],
            ).grid(row=0, column=0, padx=(4, 6))

            ctk.CTkLabel(
                row_frame,
                text=os.path.basename(file_path),
                font=FONT_BODY,
                anchor="w",
                text_color=COLORS["text_primary"],
            ).grid(row=0, column=1, sticky="w")

            if idx > 0:
                ctk.CTkButton(
                    row_frame,
                    text="▲",
                    width=28,
                    height=22,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, -1),
                ).grid(row=0, column=2, padx=2)

            if idx < len(self.merge_files) - 1:
                ctk.CTkButton(
                    row_frame,
                    text="▼",
                    width=28,
                    height=22,
                    font=FONT_SMALL,
                    corner_radius=4,
                    fg_color=COLORS["btn_secondary_bg"],
                    hover_color=COLORS["btn_secondary_hover"],
                    text_color=COLORS["btn_secondary_text"],
                    command=lambda i=idx: self._move_file(i, 1),
                ).grid(row=0, column=3, padx=2)

            ctk.CTkButton(
                row_frame,
                text="✕",
                width=28,
                height=22,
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
            self._update_merge_preview_async()

    def _remove_file(self, index: int):
        if 0 <= index < len(self.merge_files):
            self.merge_files.pop(index)
            self._refresh_merge_list_ui()
            self._update_merge_preview_async()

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
    # MODO 2: EXTRAIR PÁGINAS COM LIVE PREVIEW
    # ==========================================
    def _render_extract_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.extract_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.extract_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_extract_source,
        ).grid(row=0, column=2, pady=(0, 6))

        # Status
        self.extract_info_label = ctk.CTkLabel(
            grid,
            text="Selecione um arquivo PDF para analisar e pré-visualizar.",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"],
        )
        self.extract_info_label.grid(row=1, column=1, columnspan=2, pady=(0, 6), sticky="w")

        # 2. Intervalo
        ctk.CTkLabel(
            grid, text="Páginas a Extrair:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=2, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.extract_range_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Ex: 1-3, 5, 8-10",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.extract_range_entry.grid(row=2, column=1, columnspan=2, pady=(0, 6), sticky="ew")
        self.extract_range_entry.bind(
            "<KeyRelease>", lambda e: self._update_extract_preview_async()
        )

        # Painel de Prévia
        _, self.extract_preview_strip = self._create_preview_panel(
            self.form_container, title="Prévia das Páginas Selecionadas para Extração"
        )

        # 3. Destino e Nome
        self.extract_folder_entry, self.extract_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_extraido.pdf"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Extrair Páginas Selecionadas",
            font=FONT_BODY_BOLD,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_extract,
        )
        self.action_btn.pack(fill="x")

    def _update_extract_preview_async(self):
        src = self.extract_src_entry.get().strip() if hasattr(self, "extract_src_entry") else ""
        ranges = (
            self.extract_range_entry.get().strip()
            if hasattr(self, "extract_range_entry")
            else "1-10"
        )
        if not src or not os.path.exists(src):
            return

        def _bg():
            items = self.service.render_extracted_preview(src, ranges or "1-5")

            def _ui():
                if (
                    hasattr(self, "extract_preview_strip")
                    and self.extract_preview_strip.winfo_exists()
                ):
                    self._render_thumbnails_in_strip(self.extract_preview_strip, items)
                if (
                    hasattr(self, "preview_summary_label")
                    and self.preview_summary_label.winfo_exists()
                ):
                    self.preview_summary_label.configure(
                        text=f"{len(items)} página(s) selecionada(s)"
                    )

            self.after(0, _ui)

        threading.Thread(target=_bg, daemon=True).start()

    def _browse_extract_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o arquivo PDF de origem", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.extract_src_entry.delete(0, "end")
            self.extract_src_entry.insert(0, os.path.abspath(file_path))
            self._update_filename_from_source(
                self.extract_filename_entry, file_path, "extraido", ".pdf"
            )

            info = self.service.get_pdf_info(file_path)
            if info["error"]:
                self.extract_info_label.configure(
                    text=f"Erro ao ler PDF: {info['error']}", text_color=COLORS["error"][0]
                )
            else:
                total = info["num_pages"]
                self.extract_info_label.configure(
                    text=f"Documento carregado: {total} página(s) identificadas.",
                    text_color=COLORS["text_secondary"],
                )
                if not self.extract_range_entry.get().strip():
                    self.extract_range_entry.insert(0, f"1-{min(3, total)}")

            self._update_extract_preview_async()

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
    # MODO 3: REMOVER RESTRIÇÕES (SEM SENHA)
    # ==========================================
    def _render_remove_restrictions_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="PDF com Restrições:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.restr_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o PDF bloqueado para cópia/impressão...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.restr_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_restr_source,
        ).grid(row=0, column=2, pady=(0, 6))

        hint_label = ctk.CTkLabel(
            grid,
            text="💡 Remove travas de cópia de texto, anotação e impressão instantaneamente sem pedir senha.",
            font=FONT_SMALL,
            text_color=COLORS["accent"],
            justify="left",
        )
        hint_label.grid(row=1, column=1, columnspan=2, pady=(0, 8), sticky="w")

        # 2. Destino e Nome
        self.restr_folder_entry, self.restr_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_liberado.pdf"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Remover Restrições e Liberar PDF",
            font=FONT_BODY_BOLD,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_remove_restrictions,
        )
        self.action_btn.pack(fill="x")

    def _browse_restr_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF com restrições", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.restr_src_entry.delete(0, "end")
            self.restr_src_entry.insert(0, os.path.abspath(file_path))
            self._update_filename_from_source(
                self.restr_filename_entry, file_path, "liberado", ".pdf"
            )

    def _execute_remove_restrictions(self):
        src = self.restr_src_entry.get().strip()
        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        dest = self._resolve_output_filepath(
            self.restr_folder_entry, self.restr_filename_entry, default_ext=".pdf"
        )
        self._run_async_task(
            "Remoção de Restrições", lambda: self.service.remove_restrictions(src, dest)
        )

    # ==========================================
    # MODO 4: RECUPERAR SENHA (BRUTE-FORCE / DICIONÁRIO)
    # ==========================================
    def _render_recover_password_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="PDF Bloqueado:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.recov_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o PDF com senha de abertura...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.recov_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_recov_source,
        ).grid(row=0, column=2, pady=(0, 6))

        # 2. Estratégia de Busca
        ctk.CTkLabel(
            grid,
            text="Método de Busca:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        method_frame = ctk.CTkFrame(grid, fg_color="transparent")
        method_frame.grid(row=1, column=1, columnspan=2, pady=(0, 6), sticky="ew")

        self.recov_mode_dropdown = ctk.CTkOptionMenu(
            method_frame,
            values=[
                "Senhas Comuns & PINs Frequentes",
                "PIN Numérico de 4 Dígitos (0000-9999)",
                "PIN Numérico de 6 Dígitos (000000-999999)",
                "Datas de Nascimento (DDMMAAAA / DDMMAA)",
                "Carregar Dicionário TXT Personalizado...",
            ],
            font=FONT_BODY,
            height=30,
            fg_color=COLORS["btn_secondary_bg"],
            button_color=COLORS["accent"],
            button_hover_color=COLORS["accent_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._on_recov_mode_change,
        )
        self.recov_mode_dropdown.set("Senhas Comuns & PINs Frequentes")
        self.recov_mode_dropdown.pack(side="left", fill="x", expand=True)

        self.load_wordlist_btn = ctk.CTkButton(
            method_frame,
            text="Arquivo .txt",
            font=FONT_BODY,
            width=100,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_custom_wordlist,
        )

        # 3. Status de Progresso
        self.recov_status_label = ctk.CTkLabel(
            grid,
            text="Pronto para iniciar busca de senha.",
            font=FONT_SMALL,
            text_color=COLORS["text_secondary"],
        )
        self.recov_status_label.grid(row=2, column=1, columnspan=2, pady=(0, 6), sticky="w")

        # 4. Destino
        self.recov_folder_entry, self.recov_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_recuperado.pdf"
        )

        # Botões de Ação (Iniciar / Parar)
        action_bar = ctk.CTkFrame(self.form_container, fg_color="transparent")
        action_bar.pack(fill="x")
        action_bar.grid_columnconfigure(0, weight=1)

        self.action_btn = ctk.CTkButton(
            action_bar,
            text="Iniciar Busca de Senha",
            font=FONT_BODY_BOLD,
            height=36,
            corner_radius=6,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            text_color=COLORS["accent_text"],
            command=self._execute_recover_password,
        )
        self.action_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.stop_btn = ctk.CTkButton(
            action_bar,
            text="Parar",
            font=FONT_BODY_BOLD,
            width=90,
            height=36,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["error"][0],
            text_color=COLORS["btn_secondary_text"],
            state="disabled",
            command=self._stop_recovery,
        )
        self.stop_btn.grid(row=0, column=1)

    def _on_recov_mode_change(self, choice: str):
        if "TXT Personalizado" in choice:
            self.load_wordlist_btn.pack(side="right", padx=(8, 0))
        else:
            self.load_wordlist_btn.pack_forget()

    def _browse_custom_wordlist(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o arquivo de dicionário (.txt)",
            filetypes=[("Arquivo de Texto", "*.txt"), ("Todos os Arquivos", "*.*")],
        )
        if file_path:
            try:
                with open(file_path, encoding="utf-8", errors="ignore") as f:
                    self.custom_wordlist = [line.strip() for line in f if line.strip()]
                self.recov_status_label.configure(
                    text=f"Dicionário carregado: {len(self.custom_wordlist)} senhas prontas.",
                    text_color=COLORS["accent"],
                )
            except Exception as e:
                messagebox.showerror("Erro ao Carregar", f"Falha ao ler arquivo: {e}")

    def _browse_recov_source(self):
        file_path = filedialog.askopenfilename(
            title="Selecione o PDF bloqueado", filetypes=[("Arquivo PDF", "*.pdf")]
        )
        if file_path:
            self.recov_src_entry.delete(0, "end")
            self.recov_src_entry.insert(0, os.path.abspath(file_path))
            self._update_filename_from_source(
                self.recov_filename_entry, file_path, "recuperado", ".pdf"
            )

    def _stop_recovery(self):
        self.cancel_requested = True
        self._append_log("[AVISO] Solicitando interrupção da busca...")

    def _execute_recover_password(self):
        src = self.recov_src_entry.get().strip()
        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        choice = self.recov_mode_dropdown.get()
        mode_key = "common"
        if "4 Dígitos" in choice:
            mode_key = "numeric_4"
        elif "6 Dígitos" in choice:
            mode_key = "numeric_6"
        elif "Datas" in choice:
            mode_key = "dates"
        elif "TXT Personalizado" in choice:
            mode_key = "wordlist"
            if not self.custom_wordlist:
                messagebox.showwarning(
                    "Dicionário Vazio",
                    "Clique no botão 'Arquivo .txt' e selecione um dicionário com senhas.",
                )
                return

        dest = self._resolve_output_filepath(
            self.recov_folder_entry, self.recov_filename_entry, default_ext=".pdf"
        )
        self.cancel_requested = False
        self.stop_btn.configure(state="normal")

        def _prog_cb(tested, total, msg):
            self.after(
                0,
                lambda: self.recov_status_label.configure(
                    text=f"Progresso: {msg}", text_color=COLORS["text_primary"]
                ),
            )

        def _task():
            try:
                success, found = self.service.recover_pdf_password(
                    pdf_path=src,
                    output_path=dest,
                    mode=mode_key,
                    custom_wordlist=self.custom_wordlist,
                    cancel_check=lambda: self.cancel_requested,
                    progress_callback=_prog_cb,
                )
                if success and found:
                    self.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Senha Descoberta!",
                            f"A senha do documento é:\n\n👉 {found}\n\nO PDF descriptografado foi salvo em:\n{dest}",
                        ),
                    )
                return success
            finally:
                self.after(0, lambda: self.stop_btn.configure(state="disabled"))

        self._run_async_task("Recuperação de Senha", _task)

    # ==========================================
    # MODO 5: DESBLOQUEAR (COM SENHA CONHECIDA)
    # ==========================================
    def _render_unlock_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid,
            text="PDF Criptografado:",
            font=FONT_BODY_BOLD,
            text_color=COLORS["text_primary"],
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.unlock_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o arquivo protegido por senha...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.unlock_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_unlock_source,
        ).grid(row=0, column=2, pady=(0, 6))

        # 2. Senha Atual
        ctk.CTkLabel(
            grid, text="Senha do Arquivo:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.unlock_pass_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            show="•",
            placeholder_text="Digite a senha do documento",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.unlock_pass_entry.grid(row=1, column=1, columnspan=2, pady=(0, 6), sticky="ew")

        # 3. Destino e Nome
        self.unlock_folder_entry, self.unlock_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_desbloqueado.pdf"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Descriptografar e Salvar PDF",
            font=FONT_BODY_BOLD,
            height=36,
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
            self._update_filename_from_source(
                self.unlock_filename_entry, file_path, "desbloqueado", ".pdf"
            )

    def _execute_unlock(self):
        src = self.unlock_src_entry.get().strip()
        pwd = self.unlock_pass_entry.get().strip()

        if not src or not os.path.exists(src):
            messagebox.showwarning("Arquivo Inválido", "Selecione um arquivo PDF válido.")
            return

        if not pwd:
            messagebox.showwarning("Senha Obrigatória", "Digite a senha do documento.")
            return

        dest = self._resolve_output_filepath(
            self.unlock_folder_entry, self.unlock_filename_entry, default_ext=".pdf"
        )
        self._run_async_task("Desbloqueio de PDF", lambda: self.service.unlock_pdf(src, pwd, dest))

    # ==========================================
    # MODO 6: PROTEGER COM SENHA
    # ==========================================
    def _render_protect_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.protect_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.protect_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_protect_source,
        ).grid(row=0, column=2, pady=(0, 6))

        # 2. Senha
        ctk.CTkLabel(
            grid, text="Senha de Proteção:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=1, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.protect_pass_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            show="•",
            placeholder_text="Digite a senha para criptografar o documento",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.protect_pass_entry.grid(row=1, column=1, columnspan=2, pady=(0, 6), sticky="ew")

        # 3. Destino e Nome
        self.protect_folder_entry, self.protect_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_protegido.pdf"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Criptografar e Salvar PDF",
            font=FONT_BODY_BOLD,
            height=36,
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
            self._update_filename_from_source(
                self.protect_filename_entry, file_path, "protegido", ".pdf"
            )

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
    # MODO 7: EXTRAIR TEXTO
    # ==========================================
    def _render_text_mode(self):
        grid = ctk.CTkFrame(self.form_container, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 8))
        grid.grid_columnconfigure(1, weight=1)

        # 1. Origem
        ctk.CTkLabel(
            grid, text="Arquivo de Origem:", font=FONT_BODY_BOLD, text_color=COLORS["text_primary"]
        ).grid(row=0, column=0, padx=(0, 14), pady=(0, 6), sticky="w")

        self.text_src_entry = ctk.CTkEntry(
            grid,
            font=FONT_BODY,
            height=30,
            corner_radius=6,
            placeholder_text="Selecione o arquivo PDF...",
            border_color=COLORS["border"],
            fg_color=COLORS["bg_input"],
            text_color=COLORS["text_primary"],
        )
        self.text_src_entry.grid(row=0, column=1, padx=(0, 8), pady=(0, 6), sticky="ew")

        ctk.CTkButton(
            grid,
            text="Selecionar...",
            font=FONT_BODY,
            width=90,
            height=30,
            corner_radius=6,
            fg_color=COLORS["btn_secondary_bg"],
            hover_color=COLORS["btn_secondary_hover"],
            text_color=COLORS["btn_secondary_text"],
            command=self._browse_text_source,
        ).grid(row=0, column=2, pady=(0, 6))

        # 2. Destino e Nome (.txt)
        self.text_folder_entry, self.text_filename_entry = self._add_destination_controls(
            grid, default_filename="documento_texto.txt", label_prefix="Texto"
        )

        # Botão Principal
        self.action_btn = ctk.CTkButton(
            self.form_container,
            text="Extrair Conteúdo Textual",
            font=FONT_BODY_BOLD,
            height=36,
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
            self._update_filename_from_source(self.text_filename_entry, file_path, "texto", ".txt")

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
        self.log_textbox.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="nsew")
        self._append_log("[PRONTO] Módulo de PDF inicializado. Selecione a operação acima.")

    def _open_output_folder(self):
        folder = self.default_output_folder
        entries = [
            getattr(self, "merge_folder_entry", None),
            getattr(self, "extract_folder_entry", None),
            getattr(self, "restr_folder_entry", None),
            getattr(self, "recov_folder_entry", None),
            getattr(self, "unlock_folder_entry", None),
            getattr(self, "protect_folder_entry", None),
            getattr(self, "text_folder_entry", None),
        ]
        for e in entries:
            if e and e.winfo_exists():
                val = e.get().strip()
                if val:
                    folder = val
                    break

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
            "Sem Senha (Liberar)": "Remover Restrições e Liberar PDF",
            "Recuperar Senha": "Iniciar Busca de Senha",
            "Com Senha": "Descriptografar e Salvar PDF",
            "Proteger PDF": "Criptografar e Salvar PDF",
            "Extrair Texto": "Extrair Conteúdo Textual",
        }
        self.action_btn.configure(state="normal", text=action_names.get(mode, "Executar"))

        if success:
            self._append_log("[STATUS] Operação concluída com sucesso.")
        else:
            self._append_log("[STATUS] Operação concluída com erros ou finalizada.")
