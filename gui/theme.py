"""
Design System e Tokens Visuais da Aplicação.
Paleta de cores e tipografia ultra-moderna inspirada no JetBrains New UI (PyCharm 2025) e Windows 11 Fluent Design.
"""

import sys

# Tipografia Moderna com Alta Legibilidade
# No Windows, Segoe UI é a fonte com renderização suave e kerning vetorial perfeito.
FONT_FAMILY = "Segoe UI" if sys.platform == "win32" else "Inter"
FONT_MONO_FAMILY = "Cascadia Code" if sys.platform == "win32" else "Consolas"

# Fontes em Tuplas (Auto-inicializadas com suporte total a DPI pelo CustomTkinter)
FONT_HERO = (FONT_FAMILY, 24, "bold")
FONT_TITLE = (FONT_FAMILY, 17, "bold")
FONT_SECTION = (FONT_FAMILY, 15, "bold")
FONT_BODY = (FONT_FAMILY, 13)
FONT_BODY_BOLD = (FONT_FAMILY, 13, "bold")
FONT_SMALL = (FONT_FAMILY, 12)
FONT_SMALL_BOLD = (FONT_FAMILY, 12, "bold")
FONT_MONO = (FONT_MONO_FAMILY, 12)

# Design Tokens de Cantos Arredondados
RADIUS_CARD = 12
RADIUS_BUTTON = 8
RADIUS_INPUT = 8
RADIUS_BADGE = 6

# Cores Adaptativas (Light Mode, Dark Mode) - Paleta JetBrains / PyCharm New UI
COLORS = {
    # Superfícies e Fundo
    "bg_root": ("#F3F4F6", "#1E1F22"),
    "bg_sidebar": ("#EAECEF", "#161719"),
    "bg_card": ("#FFFFFF", "#26282C"),
    "bg_card_secondary": ("#F9FAFB", "#2E3035"),
    "bg_input": ("#FFFFFF", "#181A1D"),
    "input_bg": ("#FFFFFF", "#181A1D"),
    # Bordas e Divisores com Alta Definição
    "border": ("#D1D5DB", "#383B40"),
    "border_focus": ("#3A7AFE", "#3A7AFE"),
    # Tipografia e Cores de Texto Nítidas
    "text_primary": ("#111827", "#FFFFFF"),
    "text_secondary": ("#4B5563", "#B2B6BE"),
    "text_muted": ("#6B7280", "#787D87"),
    # Cores de Ação e Destaque (JetBrains Electric Blue)
    "accent": ("#2563EB", "#3574F0"),
    "accent_hover": ("#1D4ED8", "#2962D6"),
    "accent_text": "#FFFFFF",
    # Botão de Ação Instagram (Rosa/Roxo vibrante)
    "insta_primary": ("#D92D65", "#E1306C"),
    "insta_hover": ("#BE185D", "#C13584"),
    # Botões Secundários e Utilitários
    "btn_secondary_bg": ("#E5E7EB", "#33363C"),
    "btn_secondary_hover": ("#D1D5DB", "#3F434B"),
    "btn_secondary_text": ("#1F2937", "#ECEEF2"),
    # Status e Feedback
    "success": ("#059669", "#10B981"),
    "warning": ("#D97706", "#F59E0B"),
    "error": ("#DC2626", "#EF4444"),
    # Navegação Sidebar
    "nav_active_bg": ("#DDE1E7", "#31343A"),
    "nav_active_text": ("#111827", "#FFFFFF"),
    "nav_inactive_text": ("#4B5563", "#A8ACB4"),
    "nav_hover_bg": ("#E3E6EC", "#24262A"),
}
