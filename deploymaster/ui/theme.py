"""Color palette, fonts, spacing constants for the UI."""

# ─── Color Palette ───────────────────────────────────────────────
COLOR_BG_PRIMARY = "#1a1a2e"        # Main window background
COLOR_BG_SECONDARY = "#16213e"      # Card/panel background
COLOR_BG_TERTIARY = "#0f3460"       # Input field background
COLOR_ACCENT = "#e94560"            # Primary action button color
COLOR_ACCENT_HOVER = "#ff6b81"      # Button hover state
COLOR_SUCCESS = "#2ecc71"           # Step success / green
COLOR_WARNING = "#f39c12"           # Running / amber
COLOR_ERROR = "#e74c3c"             # Failure / red
COLOR_INFO = "#3498db"              # Info / blue
COLOR_TEXT_PRIMARY = "#ffffff"       # Main text
COLOR_TEXT_SECONDARY = "#b0b0b0"    # Subdued labels
COLOR_TEXT_MUTED = "#666666"        # Placeholder / disabled
COLOR_BORDER = "#2a2a4a"            # Border color
COLOR_CARD_HOVER = "#1a2744"        # Card hover background

# ─── Fonts ───────────────────────────────────────────────────────
FONT_FAMILY = "Segoe UI"
FONT_MONO_FAMILY = "Consolas"

FONT_HEADING = (FONT_FAMILY, 18, "bold")
FONT_SUBHEADING = (FONT_FAMILY, 14, "bold")
FONT_BODY = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL = (FONT_FAMILY, 10)
FONT_MONO = (FONT_MONO_FAMILY, 11)
FONT_MONO_SMALL = (FONT_MONO_FAMILY, 10)

# ─── Spacing ─────────────────────────────────────────────────────
PADDING_SM = 5
PADDING_MD = 10
PADDING_LG = 20
PADDING_XL = 30

# ─── Sizing ──────────────────────────────────────────────────────
BORDER_RADIUS = 8
BORDER_RADIUS_SM = 4
BORDER_RADIUS_LG = 12
BUTTON_HEIGHT = 36
INPUT_HEIGHT = 34
CARD_WIDTH = 280
CARD_HEIGHT = 160

# ─── CustomTkinter Theme Override ────────────────────────────────
CUSTOM_TKINTER_THEME = {
    "CTk": {
        "fg_color": COLOR_BG_PRIMARY,
    },
    "CTkFrame": {
        "fg_color": COLOR_BG_SECONDARY,
        "border_color": COLOR_BORDER,
        "corner_radius": BORDER_RADIUS,
    },
    "CTkLabel": {
        "text_color": COLOR_TEXT_PRIMARY,
        "font": FONT_BODY,
    },
    "CTkEntry": {
        "fg_color": COLOR_BG_TERTIARY,
        "text_color": COLOR_TEXT_PRIMARY,
        "border_color": COLOR_BORDER,
        "placeholder_text_color": COLOR_TEXT_MUTED,
        "corner_radius": BORDER_RADIUS_SM,
    },
    "CTkButton": {
        "fg_color": COLOR_ACCENT,
        "hover_color": COLOR_ACCENT_HOVER,
        "text_color": COLOR_TEXT_PRIMARY,
        "corner_radius": BORDER_RADIUS,
        "font": FONT_BODY_BOLD,
    },
    "CTkTextbox": {
        "fg_color": COLOR_BG_TERTIARY,
        "text_color": COLOR_TEXT_PRIMARY,
        "corner_radius": BORDER_RADIUS_SM,
    },
    "CTkOptionMenu": {
        "fg_color": COLOR_BG_TERTIARY,
        "text_color": COLOR_TEXT_PRIMARY,
        "dropdown_fg_color": COLOR_BG_SECONDARY,
        "dropdown_text_color": COLOR_TEXT_PRIMARY,
        "button_color": COLOR_ACCENT,
        "corner_radius": BORDER_RADIUS_SM,
    },
    "CTkProgressBar": {
        "fg_color": COLOR_BG_TERTIARY,
        "progress_color": COLOR_ACCENT,
        "corner_radius": BORDER_RADIUS_SM,
    },
    "CTkScrollbar": {
        "fg_color": COLOR_BG_TERTIARY,
        "button_color": COLOR_ACCENT,
        "button_hover_color": COLOR_ACCENT_HOVER,
    },
    "CTkSwitch": {
        "fg_color": COLOR_BG_TERTIARY,
        "progress_color": COLOR_ACCENT,
        "button_color": COLOR_TEXT_PRIMARY,
        "corner_radius": BORDER_RADIUS_SM,
    },
}