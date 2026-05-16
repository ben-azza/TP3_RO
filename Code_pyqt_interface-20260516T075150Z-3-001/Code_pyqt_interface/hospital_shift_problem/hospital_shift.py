from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtGui import QColor, QBrush, QPen, QFont
from PyQt5.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsTextItem
import pandas as pd
from data import DAYS, SHIFTS, COMPETENCES, DEFAULT_CANDIDATES, DEMAND, default_availability
from scheduler import HiringScheduler
import sys

# Style global moderne
GLOBAL_STYLE = """
    QMainWindow {
        background-color: #f8fafc;
    }
    QGroupBox {
        font-weight: bold;
        font-size: 13px;
        padding: 10px;
        border: 2px solid #e2e8f0;
        border-radius: 10px;
        margin-top: 10px;
        background-color: white;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px 0 5px;
        color: #1e293b;
    }
    QPushButton {
        font-weight: bold;
        padding: 8px 16px;
        border-radius: 6px;
        border: none;
        font-size: 13px;
    }
    QPushButton:hover {
        opacity: 0.9;
    }
    QListWidget {
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 5px;
        background-color: white;
        font-size: 12px;
    }
    QListWidget::item {
        padding: 5px;
        border-bottom: 1px solid #f1f5f9;
    }
    QListWidget::item:selected {
        background-color: #3b82f6;
        color: white;
        border-radius: 4px;
    }
    QTableWidget {
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        background-color: white;
        font-size: 11px;
    }
    QTableWidget::item {
        padding: 5px;
    }
    QHeaderView::section {
        background-color: #f1f5f9;
        padding: 8px;
        border: none;
        font-weight: bold;
    }
    QLineEdit, QComboBox {
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 6px;
        background-color: white;
        font-size: 12px;
    }
    QTabWidget::pane {
        border: 2px solid #e2e8f0;
        border-radius: 8px;
        background-color: white;
    }
    QTabBar::tab {
        background-color: #f1f5f9;
        padding: 8px 25px;
        margin-right: 2px;
        border-radius: 8px 8px 0 0;
        font-size: 13px;
        font-weight: bold;
        min-height: 35px;
    }
    QTabBar::tab:selected {
        background-color: #3b82f6;
        color: white;
        border: 1px solid #3b82f6;
    }
    QTabBar::tab:hover {
        background-color: #60a5fa;
    }
    QTextEdit {
        border: 1px solid #cbd5e1;
        border-radius: 6px;
        padding: 8px;
        background-color: white;
        font-size: 11px;
    }
    QCheckBox {
        font-size: 12px;
        padding: 2px;
    }
"""

# Couleurs modernes
COLORS = {
    'primary': '#3b82f6',
    'primary_hover': '#2563eb',
    'success': '#22c55e',
    'success_hover': '#16a34a',
    'warning': '#f59e0b',
    'warning_hover': '#d97706',
    'danger': '#ef4444',
    'danger_hover': '#dc2626',
    'surface': '#ffffff',
    'background': '#f8fafc',
    'border': '#e2e8f0',
    'text': '#1e293b',
    'text_secondary': '#64748b'
}


class ModernButton(QtWidgets.QPushButton):
    """Bouton avec style moderne"""
    def __init__(self, text, color, hover_color, parent=None):
        super().__init__(text, parent)
        self.color = color
        self.hover_color = hover_color
        self.set_custom_style()
        self.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
    
    def set_custom_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.color};
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 6px;
                border: none;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {self.hover_color};
            }}
        """)


def parse_shift_times(shift_name):
    """Simple time parser for shifts: Matin (08-14) and Garde (14-08 next day)."""
    mapping = {
        "Matin": (8, 14, False),
        "Garde": (14, 8, True),  
    }
    return mapping.get(shift_name, (8, 16, False))


class WeekCalendarView(QGraphicsView):
    """Compact weekly calendar to visualize assignments."""

    def __init__(self, days, periods, parent=None):
        super().__init__(parent)
        self.days = days
        self.periods = periods
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHints(QtGui.QPainter.Antialiasing | QtGui.QPainter.TextAntialiasing)
        self.cell_width = 110
        self.hour_height = 10.0
        self.left_margin = 50
        self.top_margin = 24
        self.staff_colors = {}
        self.setMinimumHeight(int(self.top_margin + self.hour_height * 24 + 20))
        self.setMaximumHeight(320)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.mode = "WEEKLY"
        self.personal_staff = None

    def clear_scene(self):
        self.scene.clear()

    def assign_color(self, name):
        if name in self.staff_colors:
            return self.staff_colors[name]
        h = abs(hash(name)) % 360
        color = QColor.fromHsl(h, 140, 200)
        self.staff_colors[name] = color
        return color

    def draw_grid(self):
        self.clear_scene()
        days = self.days
        cols = len(days)
        total_width = self.left_margin + cols * self.cell_width
        total_height = self.top_margin + self.hour_height * 24 + 30
        rect = QtCore.QRectF(0, 0, total_width, total_height)
        self.scene.addRect(rect, QPen(QtCore.Qt.NoPen), QBrush(QColor(250, 250, 250)))
        font = QFont("Sans", 8)
        for i, d in enumerate(days):
            x = self.left_margin + i * self.cell_width
            header = QGraphicsTextItem(f"{d}")
            header.setFont(font)
            header.setPos(x + 6, 2)
            self.scene.addItem(header)
            pen = QPen(QColor(210, 210, 210))
            self.scene.addLine(x, self.top_margin, x, self.top_margin + 24 * self.hour_height, pen)
        x_end = self.left_margin + cols * self.cell_width
        self.scene.addLine(x_end, self.top_margin, x_end, self.top_margin + 24 * self.hour_height, QPen(QColor(210, 210, 210)))
        for hour in range(0, 25, 2):
            y = self.top_margin + hour * self.hour_height
            pen = QPen(QColor(230, 230, 230))
            self.scene.addLine(self.left_margin, y, self.left_margin + cols * self.cell_width, y, pen)
            t = QGraphicsTextItem(f"{hour:02d}h")
            t.setFont(QFont("Sans", 7))
            t.setPos(2, y - 7)
            self.scene.addItem(t)
        pen = QPen(QColor(180, 180, 180))
        self.scene.addRect(self.left_margin, self.top_margin, cols * self.cell_width, 24 * self.hour_height, pen)
        self.scene.setSceneRect(0, 0, total_width + 10, total_height + 10)

    def draw_assignments(self, assignments, staff_focus=None):
        self.draw_grid()
        days = self.days
        for t, names in assignments.items():
            if "_" not in t:
                continue
            d, p = t.split("_", 1)
            if d not in days:
                continue
            if staff_focus and all(staff_focus != n for n in names):
                continue
            start_h, end_h, wraps = parse_shift_times(p)
            col_idx = days.index(d)
            x = self.left_margin + col_idx * self.cell_width + 5
            width = self.cell_width - 10
            text = ", ".join(names)
            color = self.assign_color(text)
            if not wraps:
                y = self.top_margin + start_h * self.hour_height
                height = max(12.0, (end_h - start_h) * self.hour_height)
                rect = QGraphicsRectItem(x, y, width, height)
                rect.setBrush(QBrush(color))
                rect.setPen(QPen(QColor(80, 80, 80)))
                rect.setOpacity(0.9)
                self.scene.addItem(rect)
                txt = QGraphicsTextItem(text)
                txt.setDefaultTextColor(QtCore.Qt.white)
                txt.setFont(QFont("Sans", 8))
                txt.setPos(x + 4, y + 2)
                self.scene.addItem(txt)
                rect.setToolTip(f"{text}\n{d} {p}: {int(start_h)}:00 - {int(end_h)}:00")
            else:
                y1 = self.top_margin + start_h * self.hour_height
                h1 = (24.0 - start_h) * self.hour_height
                rect1 = QGraphicsRectItem(x, y1, width, h1)
                rect1.setBrush(QBrush(color))
                rect1.setPen(QPen(QColor(80, 80, 80)))
                rect1.setOpacity(0.9)
                self.scene.addItem(rect1)
                txt1 = QGraphicsTextItem(text)
                txt1.setDefaultTextColor(QtCore.Qt.white)
                txt1.setFont(QFont("Sans", 8))
                txt1.setPos(x + 4, y1 + 2)
                self.scene.addItem(txt1)
                rect1.setToolTip(f"{text}\n{d} {p}: {int(start_h)}:00 - 24:00")
                idx = days.index(d)
                next_idx = idx + 1
                if next_idx < len(days):
                    x2 = self.left_margin + next_idx * self.cell_width + 5
                    y2 = self.top_margin
                    h2 = end_h * self.hour_height
                    rect2 = QGraphicsRectItem(x2, y2, width, h2)
                    rect2.setBrush(QBrush(color))
                    rect2.setPen(QPen(QColor(80, 80, 80)))
                    rect2.setOpacity(0.9)
                    self.scene.addItem(rect2)
                    txt2 = QGraphicsTextItem(text)
                    txt2.setDefaultTextColor(QtCore.Qt.white)
                    txt2.setFont(QFont("Sans", 8))
                    txt2.setPos(x2 + 4, y2 + 2)
                    self.scene.addItem(txt2)
                    rect2.setToolTip(f"{text}\n{days[next_idx]} {p}: 00:00 - {int(end_h)}:00")

    def set_mode(self, mode, staff_name=None):
        self.mode = mode
        self.personal_staff = staff_name


class PlanningTab(QtWidgets.QWidget):
    """Onglet pour la planification des quarts"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()
    
    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        # Zone principale
        main_content = QtWidgets.QHBoxLayout()
        main_content.setSpacing(20)
        
        # === COLONNE GAUCHE ===
        left_widget = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_widget)
        left_layout.setSpacing(15)
        
        # Gestion des candidats
        candidate_grp = QtWidgets.QGroupBox("Gestion des candidats")
        candidate_grp.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #1e293b;
            }
        """)
        candidate_layout = QtWidgets.QVBoxLayout(candidate_grp)
        candidate_layout.setSpacing(12)
        
        # Liste des candidats
        self.list_candidates = QtWidgets.QListWidget()
        self.list_candidates.setMaximumHeight(200)
        candidate_layout.addWidget(self.list_candidates)
        
        # Formulaire d'ajout
        form = QtWidgets.QFormLayout()
        form.setLabelAlignment(QtCore.Qt.AlignRight)
        form.setSpacing(10)
        
        self.input_id = QtWidgets.QLineEdit()
        self.input_id.setPlaceholderText("Ex: I11")
        self.input_name = QtWidgets.QLineEdit()
        self.input_name.setPlaceholderText("Ex: Infirmier_11")
        
        qual_layout = QtWidgets.QHBoxLayout()
        self.chk_infirmier = QtWidgets.QCheckBox("Infirmier")
        self.chk_infirmier.setStyleSheet("QCheckBox { color: #1e293b; }")
        self.chk_medecin = QtWidgets.QCheckBox("Medecin")
        self.chk_medecin.setStyleSheet("QCheckBox { color: #1e293b; }")
        qual_layout.addWidget(self.chk_infirmier)
        qual_layout.addWidget(self.chk_medecin)
        qual_layout.addStretch()
        
        self.input_hire_cost = QtWidgets.QLineEdit("1200")
        self.input_hire_cost.setPlaceholderText("Coût d'embauche")
        
        form.addRow("ID:", self.input_id)
        form.addRow("Nom:", self.input_name)
        form.addRow("Qualification:", qual_layout)
        form.addRow("Coût embauche:", self.input_hire_cost)
        candidate_layout.addLayout(form)
        
        # Boutons
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_add = ModernButton("Ajouter", COLORS['success'], COLORS['success_hover'])
        self.btn_remove = ModernButton("Supprimer", COLORS['danger'], COLORS['danger_hover'])
        self.btn_add.clicked.connect(self.add_candidate)
        self.btn_remove.clicked.connect(self.remove_candidate)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_remove)
        candidate_layout.addLayout(btn_layout)
        
        left_layout.addWidget(candidate_grp)
        
        # Exigences
        demand_grp = QtWidgets.QGroupBox("Exigences")
        demand_layout = QtWidgets.QVBoxLayout(demand_grp)
        
        self.demand_table = QtWidgets.QTableWidget(len(DAYS), 4)
        self.demand_table.setHorizontalHeaderLabels(["Matin INF","Matin MED","Garde INF","Garde MED"])
        self.demand_table.setVerticalHeaderLabels(DAYS)
        self.demand_table.horizontalHeader().setStyleSheet("""
            QHeaderView::section {
                background-color: #f1f5f9;
                padding: 10px;
                font-weight: bold;
                border: none;
            }
        """)
        
        for r,d in enumerate(DAYS):
            for c,(shift,comp) in enumerate([("Matin","infirmier"),("Matin","medecin"),
                                            ("Garde","infirmier"),("Garde","medecin")]):
                item = QtWidgets.QTableWidgetItem(str(self.main_window.demand[d][shift][comp]))
                item.setTextAlignment(QtCore.Qt.AlignCenter)
                item.setFont(QFont("Segoe UI", 10))
                self.demand_table.setItem(r,c,item)
        
        demand_layout.addWidget(self.demand_table)
        left_layout.addWidget(demand_grp)
        
        main_content.addWidget(left_widget, 1)
        
        # === COLONNE DROITE ===
        right_widget = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_widget)
        right_layout.setSpacing(15)
        
        # Planification des quarts
        planning_grp = QtWidgets.QGroupBox("Planification des quarts")
        planning_layout = QtWidgets.QVBoxLayout(planning_grp)
        
        self.plan_tabs = QtWidgets.QTabWidget()
        self.plan_tabs.setTabPosition(QtWidgets.QTabWidget.North)
        
        # Vue équipe
        team_widget = QtWidgets.QWidget()
        team_layout = QtWidgets.QVBoxLayout(team_widget)
        self.plan_view = WeekCalendarView(DAYS, SHIFTS)
        team_layout.addWidget(self.plan_view)
        self.plan_tabs.addTab(team_widget, "Vue equipe")
        
        # Vue personnelle
        personal_widget = QtWidgets.QWidget()
        personal_layout = QtWidgets.QVBoxLayout(personal_widget)
        selector_layout = QtWidgets.QHBoxLayout()
        selector_layout.addWidget(QtWidgets.QLabel("Personnel:"))
        self.personal_combo = QtWidgets.QComboBox()
        self.personal_combo.setMaximumWidth(200)
        selector_layout.addWidget(self.personal_combo, 1)
        selector_layout.addStretch()
        personal_layout.addLayout(selector_layout)
        self.personal_view = WeekCalendarView(DAYS, SHIFTS)
        personal_layout.addWidget(self.personal_view)
        self.plan_tabs.addTab(personal_widget, "Vue personnelle")
        
        self.plan_tabs.currentChanged.connect(self.update_personal_view)
        self.personal_combo.currentTextChanged.connect(self.update_personal_view)
        
        planning_layout.addWidget(self.plan_tabs, 1)
        right_layout.addWidget(planning_grp, 1)
        
        main_content.addWidget(right_widget, 1)
        layout.addLayout(main_content)
        
        # Table pour export (cachée)
        self.table = QtWidgets.QTableWidget(len(DAYS), len(SHIFTS))
        self.table.setHorizontalHeaderLabels(SHIFTS)
        self.table.setVerticalHeaderLabels(DAYS)
        self.table.setVisible(False)
        layout.addWidget(self.table)
        
    def add_candidate(self):
        cid = self.input_id.text().strip()
        name = self.input_name.text().strip() or cid
        if not cid or cid in self.main_window.candidates:
            QtWidgets.QMessageBox.warning(self,"Erreur","ID invalide ou deja present")
            return
        qual = {"infirmier":int(self.chk_infirmier.isChecked()),"medecin":int(self.chk_medecin.isChecked())}
        try: hire_cost=float(self.input_hire_cost.text())
        except: hire_cost=1200
        self.main_window.candidates[cid]={"id":cid,"name":name,"qual":qual,"hire_cost":hire_cost,"shift_cost":{"Matin":80,"Garde":120}}
        self.main_window.avail[cid]={d:1 for d in DAYS}
        self.refresh_candidate_list()
    
    def remove_candidate(self):
        sel = self.list_candidates.currentItem()
        if sel:
            cid = sel.text().split(" - ")[0]
            if cid in self.main_window.candidates: del self.main_window.candidates[cid]
            if cid in self.main_window.avail: del self.main_window.avail[cid]
            self.refresh_candidate_list()
    
    def refresh_candidate_list(self):
        self.list_candidates.clear()
        for cid,c in sorted(self.main_window.candidates.items()):
            quals=[]
            if c["qual"].get("infirmier",0): quals.append("INF")
            if c["qual"].get("medecin",0): quals.append("MED")
            self.list_candidates.addItem(f"{cid} - {c['name']} ({','.join(quals)}) - cost={c['hire_cost']}")
        
        current = self.personal_combo.currentText()
        self.personal_combo.blockSignals(True)
        self.personal_combo.clear()
        for cid,c in sorted(self.main_window.candidates.items()):
            self.personal_combo.addItem(c["name"], cid)
        if self.personal_combo.count() > 0:
            if current and any(self.personal_combo.itemText(i) == current for i in range(self.personal_combo.count())):
                self.personal_combo.setCurrentText(current)
            else:
                self.personal_combo.setCurrentIndex(0)
        self.personal_combo.blockSignals(False)
        self.update_personal_view()
    
    def update_personal_view(self, *args):
        if not hasattr(self, 'plan_tabs') or self.plan_tabs.currentIndex() != 1:
            return
        staff_name = self.personal_combo.currentText()
        if not hasattr(self.main_window, 'assign_map') or not self.main_window.assign_map:
            self.personal_view.clear_scene()
            self.personal_view.draw_grid()
            return
        self.personal_view.draw_assignments(self.main_window.assign_map, staff_focus=staff_name)


class ResultsTab(QtWidgets.QWidget):
    """Onglet pour les résultats des embauches"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()
    
    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Contenu principal
        main_content = QtWidgets.QHBoxLayout()
        main_content.setSpacing(20)
        
        # === COLONNE GAUCHE ===
        left_widget = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_widget)
        left_layout.setSpacing(15)
        
        # Résultats d'embauche
        hired_grp = QtWidgets.QGroupBox("Resultats des embauches")
        hired_layout = QtWidgets.QVBoxLayout(hired_grp)
        
        self.hired_list = QtWidgets.QListWidget()
        self.hired_list.setMaximumHeight(250)
        hired_layout.addWidget(self.hired_list)
        
        self.stats_lbl = QtWidgets.QLabel("Nombre total: INF=0 | MED=0")
        self.stats_lbl.setStyleSheet(f"""
            font-size: 13px;
            font-weight: bold;
            color: {COLORS['primary']};
            padding: 10px;
            background-color: white;
            border-radius: 6px;
            border: 1px solid {COLORS['border']};
        """)
        hired_layout.addWidget(self.stats_lbl)
        
        # Bouton export
        btn_export_layout = QtWidgets.QHBoxLayout()
        self.btn_export = ModernButton("Exporter CSV", COLORS['warning'], COLORS['warning_hover'])
        self.btn_export.clicked.connect(self.export_csv)
        btn_export_layout.addWidget(self.btn_export)
        hired_layout.addLayout(btn_export_layout)
        
        left_layout.addWidget(hired_grp)
        main_content.addWidget(left_widget, 1)
        
        # === COLONNE DROITE ===
        right_widget = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_widget)
        right_layout.setSpacing(15)
        
        # Diagnostic
        log_grp = QtWidgets.QGroupBox("Diagnostic IIS")
        log_layout = QtWidgets.QVBoxLayout(log_grp)
        self.log_box = QtWidgets.QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMaximumHeight(250)
        self.log_box.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                padding: 10px;
                font-family: 'Consolas', 'Monospace';
                font-size: 11px;
            }
        """)
        log_layout.addWidget(self.log_box)
        right_layout.addWidget(log_grp)
        
        main_content.addWidget(right_widget, 1)
        layout.addLayout(main_content)
    
    def export_csv(self):
        rows=[]
        for d in DAYS:
            for s in SHIFTS:
                item = self.main_window.planning_tab.table.item(DAYS.index(d), SHIFTS.index(s))
                val=item.text() if item else ""
                rows.append({"day":d,"shift":s,"assigned":val})
        df=pd.DataFrame(rows)
        fname,_=QtWidgets.QFileDialog.getSaveFileName(self,"Enregistrer CSV","planning.csv","CSV Files (*.csv)")
        if fname: df.to_csv(fname,index=False)
    
    def append_log(self, text):
        self.log_box.append(text)
    
    def show_diagnostics(self, messages):
        if not messages:
            self.log_box.setPlainText("Aucun detail de diagnostic disponible.")
            return
        html = "<ul>" + "".join(f"<li>{m}</li>" for m in messages) + "</ul>"
        self.log_box.setHtml(html)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Planification des Quarts")
        self.resize(1600, 950)
        self.setStyleSheet(GLOBAL_STYLE)
        
        # Données
        self.candidates = {c["id"]:c.copy() for c in DEFAULT_CANDIDATES}
        self.avail = default_availability(DEFAULT_CANDIDATES)
        self.demand = DEMAND.copy()
        self.assign_map = {}
        
        self.setup_ui()
        self.refresh_candidate_list()
    
    def setup_ui(self):
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QtWidgets.QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Barre supérieure
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)
        
        # Onglets principaux
        self.main_tabs = QtWidgets.QTabWidget()
        self.main_tabs.setStyleSheet(f"""
            QTabBar::tab {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                padding: 8px 25px;
                margin-right: 2px;
                border-radius: 8px 8px 0 0;
                font-size: 13px;
                font-weight: bold;
                min-height: 35px;
            }}
            QTabBar::tab:selected {{
                background-color: {COLORS['primary']};
                color: white;
                border: 1px solid {COLORS['primary']};
            }}
            QTabBar::tab:hover {{
                background-color: {COLORS['primary_hover']};
            }}
            QTabWidget::pane {{
                border: 2px solid {COLORS['border']};
                border-radius: 0 0 8px 8px;
            }}
        """)
        
        # Onglet Planification
        self.planning_tab = PlanningTab(self)
        self.main_tabs.addTab(self.planning_tab, "Planification")
        
        # Onglet Résultats
        self.results_tab = ResultsTab(self)
        self.main_tabs.addTab(self.results_tab, "Resultats")
        
        main_layout.addWidget(self.main_tabs)
        
        # Afficher l'onglet planification par défaut
        self.main_tabs.setCurrentIndex(0)
    
    def create_top_bar(self):
        bar = QtWidgets.QWidget()
        bar.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['surface']};
                border-bottom: 2px solid {COLORS['border']};
            }}
        """)
        bar.setFixedHeight(60)
        
        layout = QtWidgets.QHBoxLayout(bar)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(10)
        
        # Titre
        title = QtWidgets.QLabel("Planification des quarts")
        title.setStyleSheet(f"""
            font-size: 18px;
            font-weight: bold;
            color: {COLORS['primary']};
        """)
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Bouton Résoudre
        self.solve_btn = ModernButton("Resoudre", COLORS['primary'], COLORS['primary_hover'])
        self.solve_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.solve_btn.setFixedHeight(40)
        self.solve_btn.clicked.connect(self.solve_and_display)
        layout.addWidget(self.solve_btn)
        
        # Statut
        self.status_lbl = QtWidgets.QLabel("Statut: pret")
        self.status_lbl.setStyleSheet(f"""
            font-size: 13px;
            font-weight: bold;
            color: {COLORS['success']};
            padding: 8px 15px;
            background-color: white;
            border-radius: 6px;
            border: 1px solid {COLORS['border']};
        """)
        layout.addWidget(self.status_lbl)
        
        return bar
    
    def refresh_candidate_list(self):
        self.planning_tab.refresh_candidate_list()
    
    def solve_and_display(self):
        for r,d in enumerate(DAYS):
            for c,(shift,comp) in enumerate([("Matin","infirmier"),("Matin","medecin"),("Garde","infirmier"),("Garde","medecin")]):
                try: val=int(self.planning_tab.demand_table.item(r,c).text())
                except: val=0
                self.demand[d][shift][comp]=max(0,val)

        candidates_list=[self.candidates[k] for k in sorted(self.candidates.keys())]
        scheduler = HiringScheduler(candidates=candidates_list,demand=self.demand,availability=self.avail)
        self.status_lbl.setText("Resolution en cours...")
        QtWidgets.QApplication.processEvents()
        res = scheduler.solve(time_limit=60, verbose=False)

        if not res or res.get("status") in ("infeasible","infeasible_or_unbounded"):
            iis = res.get("iis",[]) if res else []
            msgs = res.get("messages",[]) if res else []
            msg = "Modele infaisable."
            if iis:
                msg += " Voir details ci-dessous."
            else:
                msg += " Impossible d'identifier les contraintes actives."
            self.status_lbl.setText(msg)
            QtWidgets.QMessageBox.warning(self,"In faisable",msg)
            self.results_tab.show_diagnostics(msgs if msgs else iis)
            return
        if res.get("status","") not in ("optimal","suboptimal","time_limit"):
            self.status_lbl.setText(f"Resolution interrompue (statut={res.get('status')})")
            self.results_tab.append_log(self.status_lbl.text())
            return

        for r in range(len(DAYS)):
            for c in range(len(SHIFTS)):
                self.planning_tab.table.setItem(r,c,QtWidgets.QTableWidgetItem(""))

        for (d,s),emps in res["assigns"].items():
            r=DAYS.index(d); c=SHIFTS.index(s)
            names=[next((emp for emp in candidates_list if emp["id"]==eid),{"name":eid})["name"] for eid in emps]
            self.planning_tab.table.setItem(r,c,QtWidgets.QTableWidgetItem(", ".join(names)))
        
        self.assign_map = {f"{d}_{s}":[next((emp for emp in candidates_list if emp["id"]==eid),{"name":eid})["name"] for eid in emps]
                           for (d,s),emps in res["assigns"].items()}
        self.planning_tab.plan_view.draw_assignments(self.assign_map)
        self.planning_tab.update_personal_view()

        self.results_tab.hired_list.clear()
        for eid in res["hired"]:
            emp=next((emp for emp in candidates_list if emp["id"]==eid),{"name":eid})
            self.results_tab.hired_list.addItem(f"{eid} - {emp['name']} - cost {emp.get('hire_cost',0)}")

        self.results_tab.stats_lbl.setText(f"Nombre total embauches: INF={res['total_infirmiers']} | MED={res['total_medecins']}")
        self.status_lbl.setText(f"Resolution terminee — cout total={res['objective']:.1f}")
        self.results_tab.append_log(f"Statut: {res.get('status')} | Cout={res.get('objective'):.1f}")
        
        # Basculer vers l'onglet résultats
        self.main_tabs.setCurrentIndex(1)


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    
    app.setStyleSheet(GLOBAL_STYLE)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()