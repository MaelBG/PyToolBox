"""
Design System e Tokens Visuais da Aplicação.
Paleta de cores ultra-moderna inspirada no JetBrains New UI (PyCharm / IntelliJ) e Windows 11 Fluent Design.
"""

import sys

# Tipografia Moderna (prioriza Segoe UI Variable Text no Windows 11 / Inter / Segoe UI)
FONT_FAMILY = "Segoe UI Variable Text" if sys.platform == "win32" else "Inter"
FONT_FAMILY_DISPLAY = "Segoe UI Variable Display" if sys.platform == "win32" else "Inter"
FONT_MONO_FAMILY = "JetBrains Mono" if sys.platform == "win32" else "Consolas"

FONT_HERO = (FONT_FAMILY_DISPLAY, 22, "bold")
FONT_TITLE = (FONT_FAMILY_DISPLAY, 16, "bold")
FONT_SECTION = (FONT_FAMILY, 14, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 11)
FONT_MONO = (FONT_MONO_FAMILY, 11)

# Design Tokens de Cantos Arredondados
RADIUS_CARD = 10
RADIUS_BUTTON = 8
RADIUS_INPUT = 8
RADIUS_BADGE = 6

# Cores Adaptativas (Light Mode, Dark Mode) - Paleta JetBrains / PyCharm New UI
COLORS = {
    # Superfícies e Fundo
    "bg_root": ("#F7F8FA", "#1E1F22"),
    "bg_sidebar": ("#EBECF0", "#18191B"),
    "bg_card": ("#FFFFFF", "#2B2D30"),
    "bg_card_secondary": ("#F2F3F5", "#242629"),
    "bg_input": ("#FFFFFF", "#1E1F22"),
    "input_bg": ("#FFFFFF", "#1E1F22"),
    # Bordas Sutis e Divisores
    "border": ("#D5D7DF", "#393B40"),
    "border_focus": ("#3574F0", "#3574F0"),
    # Tipografia e Cores de Texto
    "text_primary": ("#1E1F22", "#DFE1E5"),
    "text_secondary": ("#6C707E", "#9DA0A8"),
    "text_muted": ("#9DA0A8", "#6C707E"),
    # Cores de Ação e Destaque (JetBrains Electric Blue)
    "accent": ("#3574F0", "#3574F0"),
    "accent_hover": ("#3068D9", "#407BFF"),
    "accent_text": "#FFFFFF",
    # Botão de Ação Instagram (Rosa/Roxo refinado)
    "insta_primary": ("#D92D65", "#E1306C"),
    "insta_hover": ("#BE185D", "#C13584"),
    # Botões Secundários e Utilitários
    "btn_secondary_bg": ("#E8EAEF", "#35373C"),
    "btn_secondary_hover": ("#DCE0E7", "#43454A"),
    "btn_secondary_text": ("#1E1F22", "#DFE1E5"),
    # Status e Feedback
    "success": ("#059669", "#10B981"),
    "warning": ("#D97706", "#F59E0B"),
    "error": ("#DC2626", "#EF4444"),
    # Navegação Sidebar
    "nav_active_bg": ("#DFE1E5", "#35373C"),
    "nav_active_text": ("#1E1F22", "#FFFFFF"),
    "nav_inactive_text": ("#475569", "#9DA0A8"),
    "nav_hover_bg": ("#EAEFF5", "#26282D"),
}
