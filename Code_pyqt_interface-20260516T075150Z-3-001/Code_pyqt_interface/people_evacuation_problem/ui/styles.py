"""
Module de styles pour l'application PyQt6
Centralise tous les styles CSS et composants visuels
"""

# Couleurs principales
COLORS = {
    'primary': '#3b82f6',       # Bleu
    'primary_hover': '#2563eb',
    'success': '#22c55e',       # Vert
    'success_hover': '#16a34a',
    'warning': '#f59e0b',       # Orange
    'warning_hover': '#d97706',
    'danger': '#ef4444',        # Rouge
    'danger_hover': '#dc2626',
    'background': '#f8fafc',
    'surface': '#ffffff',
    'border': '#e2e8f0',
    'border_focus': '#3b82f6',
    'text_primary': '#1e293b',
    'text_secondary': '#475569',
    'text_muted': '#64748b',
    'disabled': '#94a3b8',
}

# Style global de l'application
GLOBAL_STYLE = f"""
    QMainWindow {{
        background-color: {COLORS['background']};
    }}
    QWidget {{
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    QGroupBox {{
        font-size: 14px;
        font-weight: bold;
        color: {COLORS['text_primary']};
        border: 2px solid {COLORS['border']};
        border-radius: 12px;
        margin-top: 15px;
        padding-top: 15px;
        background-color: {COLORS['surface']};
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 15px;
        padding: 0 10px;
        background-color: {COLORS['surface']};
    }}
    QLabel {{
        color: {COLORS['text_secondary']};
        font-size: 13px;
    }}
    QTableWidget {{
        background-color: {COLORS['surface']};
        border: 2px solid {COLORS['border']};
        border-radius: 8px;
        gridline-color: #f1f5f9;
    }}
    QTableWidget::item {{
        padding: 8px;
        color: {COLORS['text_primary']};
    }}
    QTableWidget::item:selected {{
        background-color: #dbeafe;
        color: {COLORS['text_primary']};
    }}
    QHeaderView::section {{
        background-color: #f1f5f9;
        color: {COLORS['text_primary']};
        padding: 10px;
        border: none;
        font-weight: bold;
    }}
    QTabWidget::pane {{
        border: 2px solid {COLORS['border']};
        border-radius: 12px;
        background-color: {COLORS['surface']};
    }}
    QTabBar::tab {{
        background-color: #f1f5f9;
        color: {COLORS['text_muted']};
        padding: 12px 25px;
        margin-right: 4px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        font-weight: bold;
    }}
    QTabBar::tab:selected {{
        background-color: {COLORS['surface']};
        color: {COLORS['primary']};
    }}
    QTabBar::tab:hover:!selected {{
        background-color: {COLORS['border']};
    }}
    QScrollArea {{
        border: none;
        background-color: transparent;
    }}
    QTextEdit {{
        background-color: {COLORS['surface']};
        border: 2px solid {COLORS['border']};
        border-radius: 8px;
        padding: 10px;
        font-size: 12px;
        color: {COLORS['text_primary']};
    }}
"""


def get_button_style(color: str, hover_color: str) -> str:
    """Retourne le style CSS pour un bouton"""
    return f"""
        QPushButton {{
            background-color: {color};
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {hover_color};
        }}
        QPushButton:pressed {{
            background-color: {hover_color};
            padding-top: 14px;
        }}
        QPushButton:disabled {{
            background-color: {COLORS['disabled']};
        }}
    """


def get_line_edit_style() -> str:
    """Retourne le style CSS pour un champ de texte"""
    return f"""
        QLineEdit {{
            background-color: {COLORS['surface']};
            border: 2px solid {COLORS['border']};
            border-radius: 8px;
            padding: 10px 15px;
            font-size: 13px;
            color: {COLORS['text_primary']};
        }}
        QLineEdit:focus {{
            border-color: {COLORS['border_focus']};
        }}
    """


def get_spinbox_style() -> str:
    """Retourne le style CSS pour un SpinBox avec boutons + et -"""
    return f"""
        QSpinBox {{
            background-color: {COLORS['surface']};
            border: 2px solid {COLORS['border']};
            border-radius: 8px;
            padding: 8px 12px;
            font-size: 13px;
            color: {COLORS['text_primary']};
        }}
        QSpinBox:focus {{
            border-color: {COLORS['border_focus']};
        }}
        QSpinBox::up-button {{
            width: 28px;
            border: none;
            background-color: #6b7280;
            border-radius: 4px;
        }}
        QSpinBox::down-button {{
            width: 28px;
            border: none;
            background-color: #6b7280;
            border-radius: 4px;
        }}
        QSpinBox::up-button:hover {{
            background-color: #4b5563;
        }}
        QSpinBox::down-button:hover {{
            background-color: #4b5563;
        }}
    """
