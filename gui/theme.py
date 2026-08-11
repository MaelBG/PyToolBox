"""
Design System e Tokens Visuais da Aplicação.
Paleta de cores sóbria e moderna inspirada em interfaces desktop profissionais (Linear, Raycast, Vercel).
"""

# Tipografia
FONT_FAMILY = "Segoe UI"  # Fonte padrão moderna do Windows

FONT_HERO = (FONT_FAMILY, 20, "bold")
FONT_TITLE = (FONT_FAMILY, 15, "bold")
FONT_SECTION = (FONT_FAMILY, 13, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 11)
FONT_MONO = ("Consolas", 11)

# Cores Adaptativas (Light Mode, Dark Mode)
COLORS = {
    # Superfícies e Fundo
    "bg_root": ("#F8FAFC", "#0F1115"),
    "bg_sidebar": ("#F1F5F9", "#15171C"),
    "bg_card": ("#FFFFFF", "#1A1D24"),
    "bg_card_secondary": ("#F8FAFC", "#20242D"),
    "bg_input": ("#FFFFFF", "#13151A"),
    
    # Bordas e Divisores
    "border": ("#E2E8F0", "#282C37"),
    "border_focus": ("#94A3B8", "#475569"),
    
    # Tipografia e Cores de Texto
    "text_primary": ("#0F172A", "#F1F5F9"),
    "text_secondary": ("#64748B", "#94A3B8"),
    "text_muted": ("#94A3B8", "#64748B"),
    
    # Cores de Ação e Destaque
    "accent": ("#2563EB", "#3B82F6"),         # Azul moderno
    "accent_hover": ("#1D4ED8", "#2563EB"),
    "accent_text": "#FFFFFF",
    
    # Botão de Ação Instagram (Rosa/Roxo refinado e sóbrio)
    "insta_primary": ("#D92D65", "#E1306C"),
    "insta_hover": ("#BE185D", "#C13584"),
    
    # Botões Secundários e Utilitários
    "btn_secondary_bg": ("#E2E8F0", "#262A35"),
    "btn_secondary_hover": ("#CBD5E1", "#323846"),
    "btn_secondary_text": ("#1E293B", "#E2E8F0"),
    
    # Status e Feedback
    "success": ("#059669", "#10B981"),
    "warning": ("#D97706", "#F59E0B"),
    "error": ("#DC2626", "#EF4444"),
    
    # Navegação Sidebar
    "nav_active_bg": ("#E2E8F0", "#262A36"),
    "nav_active_text": ("#0F172A", "#FFFFFF"),
    "nav_inactive_text": ("#475569", "#94A3B8"),
    "nav_hover_bg": ("#EAEFF5", "#1E222B"),
}
