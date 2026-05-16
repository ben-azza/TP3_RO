"""
Composants UI reutilisables pour PyQt6
"""

from PyQt6.QtWidgets import (
    QPushButton, QLineEdit, QSpinBox, QLabel, QFrame, QVBoxLayout, QHBoxLayout, QWidget
)
from PyQt6.QtGui import QIntValidator
from PyQt6.QtCore import Qt, pyqtSignal

from ui.styles import (
    COLORS, get_button_style, get_line_edit_style, get_spinbox_style
)


class ModernButton(QPushButton):
    """Bouton stylise moderne"""
    def __init__(self, text: str, color: str = None, hover_color: str = None, parent=None):
        super().__init__(text, parent)
        color = color or COLORS['primary']
        hover_color = hover_color or COLORS['primary_hover']
        self.setStyleSheet(get_button_style(color, hover_color))


class ModernLineEdit(QLineEdit):
    """Champ de texte stylise"""
    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setStyleSheet(get_line_edit_style())


class ModernSpinBox(QWidget):
    """SpinBox personnalisé avec boutons + et - clairs"""
    
    valueChanged = pyqtSignal(int)
    
    def __init__(self, min_val: int = 0, max_val: int = 1000, parent=None):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.value_var = min_val
        
        # Layout principal
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Champ de texte pour afficher la valeur
        self.input = QLineEdit()
        self.input.setText(str(min_val))
        self.input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['surface']};
                border: 2px solid {COLORS['border']};
                border-top-left-radius: 8px;
                border-bottom-left-radius: 8px;
                border-right: none;
                padding: 8px 12px;
                font-size: 13px;
                color: {COLORS['text_primary']};
            }}
            QLineEdit:focus {{
                border-color: {COLORS['border_focus']};
                border-right: none;
            }}
        """)
        self.input.setValidator(QIntValidator(min_val, max_val))
        self.input.textChanged.connect(self.on_input_changed)
        layout.addWidget(self.input)
        
        # Bouton -
        minus_btn = QPushButton("−")
        minus_btn.setFixedWidth(28)
        minus_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #a0aec0;
                color: white;
                border: 2px solid {COLORS['border']};
                border-left: none;
                border-right: none;
                border-radius: 0;
                padding: 8px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #8896ac;
            }}
        """)
        minus_btn.clicked.connect(self.decrease)
        layout.addWidget(minus_btn)
        
        # Bouton +
        plus_btn = QPushButton("+")
        plus_btn.setFixedWidth(28)
        plus_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #a0aec0;
                color: white;
                border: 2px solid {COLORS['border']};
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;
                border-left: none;
                padding: 8px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #8896ac;
            }}
        """)
        plus_btn.clicked.connect(self.increase)
        layout.addWidget(plus_btn)
    
    def on_input_changed(self, text):
        """Valide et met à jour la valeur"""
        if text:
            try:
                val = int(text)
                if self.min_val <= val <= self.max_val:
                    self.value_var = val
                    self.valueChanged.emit(val)
            except ValueError:
                pass
    
    def increase(self):
        """Augmente la valeur"""
        if self.value_var < self.max_val:
            self.value_var += 1
            self.input.setText(str(self.value_var))
    
    def decrease(self):
        """Diminue la valeur"""
        if self.value_var > self.min_val:
            self.value_var -= 1
            self.input.setText(str(self.value_var))
    
    def value(self):
        """Retourne la valeur actuelle"""
        return self.value_var
    
    def setValue(self, val):
        """Définit la valeur"""
        if self.min_val <= val <= self.max_val:
            self.value_var = val
            self.input.setText(str(val))
    
    def setMinimum(self, val):
        """Définit la valeur minimale"""
        self.min_val = val
    
    def setMaximum(self, val):
        """Définit la valeur maximale"""
        self.max_val = val


class HeaderWidget(QFrame):
    """Widget d'en-tete avec titre et sous-titre"""
    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {COLORS['text_primary']};
            padding: 5px;
        """)
        layout.addWidget(title_label)
        
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet(f"""
                font-size: 14px;
                color: {COLORS['text_muted']};
                padding: 2px 5px;
            """)
            layout.addWidget(subtitle_label)


class StatCard(QFrame):
    """Carte de statistique avec icone, valeur et label"""
    def __init__(self, icon: str, value: str, label: str, color: str = None, parent=None):
        super().__init__(parent)
        color = color or COLORS['primary']
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['surface']};
                border: 2px solid {COLORS['border']};
                border-radius: 12px;
                padding: 15px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"""
            font-size: 24px;
            font-weight: bold;
            color: {color};
        """)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value_label)
        
        text_label = QLabel(label)
        text_label.setStyleSheet(f"""
            font-size: 12px;
            color: {COLORS['text_muted']};
        """)
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(text_label)
    
    def set_value(self, value: str):
        """Met a jour la valeur"""
        self.value_label.setText(value)
