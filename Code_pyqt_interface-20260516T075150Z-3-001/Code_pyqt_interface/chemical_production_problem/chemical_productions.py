import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QTabWidget
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from gurobipy import Model, GRB
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# =============== STYLE GLOBAL =================
GLOBAL_STYLE = """
    QMainWindow {
        background-color: #f8fafc;
    }
    QWidget {
        background-color: #f8fafc;
        color: #1e293b;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 12pt;
    }
    QLabel {
        color: #475569;
        font-weight: 500;
    }
    QTableWidget {
        background-color: white;
        alternate-background-color: #f1f5f9;
        border: 2px solid #cbd5e1;
        border-radius: 8px;
        gridline-color: #e2e8f0;
        color: #1e293b;
        selection-background-color: #3b82f6;
        padding: 5px;
        font-size: 11pt;
    }
    QTableWidget::item {
        padding: 8px;
        border: none;
    }
    QTableWidget::item:selected {
        background-color: #3b82f6;
        color: white;
    }
    QHeaderView::section {
        background-color: #3b82f6;
        color: white;
        padding: 10px;
        border: none;
        font-weight: bold;
        font-size: 11pt;
    }
    QPushButton {
        background-color: #3b82f6;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: bold;
        font-size: 11pt;
        min-height: 35px;
    }
    QPushButton:hover {
        background-color: #2563eb;
    }
    QPushButton:pressed {
        background-color: #1d4ed8;
    }
    QPushButton#solveButton {
        background-color: #22c55e;
        font-size: 13pt;
        padding: 12px 24px;
        min-height: 45px;
    }
    QPushButton#solveButton:hover {
        background-color: #16a34a;
    }
    QPushButton#addButton {
        background-color: #f59e0b;
    }
    QPushButton#addButton:hover {
        background-color: #d97706;
    }
    QPushButton#delButton {
        background-color: #ef4444;
    }
    QPushButton#delButton:hover {
        background-color: #dc2626;
    }
    QPushButton#clearButton {
        background-color: #6b7280;
    }
    QPushButton#clearButton:hover {
        background-color: #4b5563;
    }
    QMessageBox {
        background-color: white;
        color: #1e293b;
    }
    QMessageBox QLabel {
        color: #1e293b;
    }
    QMessageBox QPushButton {
        background-color: #3b82f6;
        min-width: 80px;
    }
    QTabBar::tab {
        background-color: #e2e8f0;
        border: 1px solid #cbd5e1;
        padding: 8px 25px;
        margin-right: 2px;
        border-radius: 8px 8px 0 0;
        font-size: 12pt;
        font-weight: bold;
        min-height: 35px;
    }
    QTabBar::tab:selected {
        background-color: #3b82f6;
        color: white;
        border: 1px solid #3b82f6;
    }
    QTabBar::tab:hover {
        background-color: #93c5fd;
    }
    QTabWidget::pane {
        border: 2px solid #cbd5e1;
        border-radius: 0 0 8px 8px;
    }
"""


# =============== THREAD DE RÉSOLUTION =================
class SolverThread(QThread):
    result_ready = pyqtSignal(dict, float)

    def __init__(self, produits, profit, ressources, besoins, disponibilite):
        super().__init__()
        self.produits = produits
        self.profit = profit
        self.ressources = ressources
        self.besoins = besoins
        self.disponibilite = disponibilite

    def run(self):
        try:
            model = Model("Production_PL")
            model.setParam('OutputFlag', 0)

            # Variables
            x = {p: model.addVar(vtype=GRB.CONTINUOUS, name=f"x_{p}", lb=0)
                 for p in self.produits}

            # Objectif : maximiser profit
            model.setObjective(sum(self.profit[p] * x[p] for p in self.produits), GRB.MAXIMIZE)

            # Contraintes
            for r in self.ressources:
                model.addConstr(sum(self.besoins[(p, r)] * x[p] for p in self.produits)
                                <= self.disponibilite[r], name=f"R_{r}")

            model.optimize()

            if model.status == GRB.OPTIMAL:
                solution = {p: x[p].x for p in self.produits}
                self.result_ready.emit(solution, model.objVal)
            else:
                self.result_ready.emit({}, 0.0)

        except Exception as e:
            print("Erreur solveur :", e)
            self.result_ready.emit({}, 0.0)


# =============== WIDGET DE GRAPHIQUE =================
class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.fig = Figure(figsize=(10, 6), facecolor='#f8fafc')
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        
        layout.addWidget(self.canvas)
        
    def plot_solution(self, solution, obj_val):
        self.ax.clear()
        self.ax.set_facecolor('#f8fafc')
        
        if not solution:
            self.ax.text(0.5, 0.5, 'Aucune solution trouvée', 
                        ha='center', va='center', 
                        fontsize=14, color='#ef4444', fontweight='bold')
            self.ax.axis('off')
        else:
            products = list(solution.keys())
            quantities = list(solution.values())
            
            bars = self.ax.bar(products, quantities, 
                             color='#3b82f6', edgecolor='#1d4ed8', 
                             linewidth=2, alpha=0.8)
            
            # Ajouter les valeurs sur les barres
            for bar, val in zip(bars, quantities):
                self.ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                           f'{val:.1f}', ha='center', va='bottom', 
                           fontweight='bold', color='#1e293b')
            
            self.ax.set_title("Quantités optimales produites", 
                            fontsize=14, fontweight='bold', color='#1e293b')
            self.ax.set_xlabel("Produits", fontsize=12, color='#475569')
            self.ax.set_ylabel("Quantité", fontsize=12, color='#475569')
            
            # Style des axes
            self.ax.spines['top'].set_visible(False)
            self.ax.spines['right'].set_visible(False)
            self.ax.spines['left'].set_color('#cbd5e1')
            self.ax.spines['bottom'].set_color('#cbd5e1')
            self.ax.tick_params(colors='#64748b')
            
            # Grille
            self.ax.grid(True, axis='y', linestyle='--', alpha=0.3, color='#cbd5e1')
            
            # Titre secondaire
            self.ax.text(0.5, 1.02, f'Profit total: {obj_val:.2f} €', 
                        transform=self.ax.transAxes, ha='center', 
                        fontsize=12, color='#22c55e', fontweight='bold')
        
        self.fig.tight_layout()
        self.canvas.draw()


# =============== APPLICATION PRINCIPALE =================
class ProductionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Optimisation de Production (Gurobi + PyQt) - Version Moderne")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(GLOBAL_STYLE)
        
        self.central = QWidget()
        self.setCentralWidget(self.central)
        
        self.layout = QVBoxLayout(self.central)
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(20, 20, 20, 20)

        # --- Barre supérieure ---
        top_bar = self.create_top_bar()
        self.layout.addWidget(top_bar)
        
        # --- Onglets ---
        self.tabs = QTabWidget()
        
        # Onglet 1: Configuration
        config_tab = QWidget()
        self.setup_config_tab(config_tab)
        self.tabs.addTab(config_tab, "Configuration")
        
        # Onglet 2: Résultats
        results_tab = QWidget()
        self.setup_results_tab(results_tab)
        self.tabs.addTab(results_tab, "Résultats & Graphiques")
        
        self.layout.addWidget(self.tabs)
        
        # Initialiser le widget de graphique
        self.plot_widget = PlotWidget()
        self.results_layout.addWidget(self.plot_widget)

    def create_top_bar(self):
        """Crée la barre supérieure"""
        bar = QWidget()
        bar.setFixedHeight(50)
        
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Titre
        title = QLabel("Optimisation de Production - Solveur Gurobi")
        title.setStyleSheet("""
            font-size: 16pt;
            font-weight: bold;
            color: #3b82f6;
            padding: 5px;
        """)
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Bouton d'exemple
        example_btn = QPushButton("Charger Exemple")
        example_btn.setObjectName("addButton")
        example_btn.clicked.connect(self.load_example)
        layout.addWidget(example_btn)
        
        return bar

    def setup_config_tab(self, tab):
        """Configure l'onglet de configuration"""
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # --- Section ressources ---
        ressource_frame = QWidget()
        ressource_layout = QVBoxLayout(ressource_frame)
        
        title_ressources = QLabel("Ressources disponibles")
        title_ressources.setStyleSheet("""
            color: #3b82f6; 
            font-size: 14pt; 
            font-weight: bold;
            padding: 10px 0;
        """)
        ressource_layout.addWidget(title_ressources)
        
        self.table_ressources = QTableWidget(2, 2)
        self.table_ressources.setHorizontalHeaderLabels(["Ressource", "Disponibilité"])
        self.table_ressources.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_ressources.setAlternatingRowColors(True)
        ressource_layout.addWidget(self.table_ressources)

        # Boutons ressources
        btn_r_layout = QHBoxLayout()
        btn_add_r = QPushButton("Ajouter Ressource")
        btn_add_r.setObjectName("addButton")
        btn_del_r = QPushButton("Supprimer")
        btn_del_r.setObjectName("delButton")
        btn_add_r.clicked.connect(self.add_resource)
        btn_del_r.clicked.connect(self.del_resource)
        btn_r_layout.addWidget(btn_add_r)
        btn_r_layout.addWidget(btn_del_r)
        btn_r_layout.addStretch()
        ressource_layout.addLayout(btn_r_layout)
        
        layout.addWidget(ressource_frame)

        # --- Section produits ---
        product_frame = QWidget()
        product_layout = QVBoxLayout(product_frame)
        
        title_produits = QLabel("Produits")
        title_produits.setStyleSheet("""
            color: #3b82f6; 
            font-size: 14pt; 
            font-weight: bold;
            padding: 10px 0;
        """)
        product_layout.addWidget(title_produits)
        
        self.table_produits = QTableWidget(2, 3)
        self.table_produits.setHorizontalHeaderLabels(["Produit", "Profit (€)", "Besoins (par ressource)"])
        self.table_produits.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_produits.setAlternatingRowColors(True)
        product_layout.addWidget(self.table_produits)

        # Instructions pour les besoins
        help_label = QLabel("Pour les besoins: séparez les valeurs par des virgules (ex: 2,4)")
        help_label.setStyleSheet("color: #64748b; font-size: 10pt; font-style: italic;")
        product_layout.addWidget(help_label)

        # Boutons produits
        btn_p_layout = QHBoxLayout()
        btn_add_p = QPushButton("Ajouter Produit")
        btn_add_p.setObjectName("addButton")
        btn_del_p = QPushButton("Supprimer")
        btn_del_p.setObjectName("delButton")
        btn_add_p.clicked.connect(self.add_product)
        btn_del_p.clicked.connect(self.del_product)
        btn_p_layout.addWidget(btn_add_p)
        btn_p_layout.addWidget(btn_del_p)
        btn_p_layout.addStretch()
        product_layout.addLayout(btn_p_layout)
        
        layout.addWidget(product_frame)

        # --- Boutons d'action ---
        action_layout = QHBoxLayout()
        
        clear_btn = QPushButton("Tout Effacer")
        clear_btn.setObjectName("clearButton")
        clear_btn.clicked.connect(self.clear_all)
        
        self.btn_solve = QPushButton("Résoudre avec Gurobi")
        self.btn_solve.setObjectName("solveButton")
        self.btn_solve.clicked.connect(self.solve_problem)
        
        action_layout.addWidget(clear_btn)
        action_layout.addStretch()
        action_layout.addWidget(self.btn_solve)
        
        layout.addLayout(action_layout)

        # Valeurs initiales
        self.load_example()

    def setup_results_tab(self, tab):
        """Configure l'onglet des résultats"""
        self.results_layout = QVBoxLayout(tab)
        self.results_layout.setSpacing(15)
        
        # Section des résultats textuels
        results_frame = QWidget()
        results_frame_layout = QVBoxLayout(results_frame)
        
        title_results = QLabel("Résultats de l'optimisation")
        title_results.setStyleSheet("""
            color: #3b82f6; 
            font-size: 14pt; 
            font-weight: bold;
            padding: 10px 0;
        """)
        results_frame_layout.addWidget(title_results)
        
        self.result_label = QLabel("Cliquez sur 'Résoudre avec Gurobi' pour obtenir les résultats d'optimisation.")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("""
            color: #64748b;
            font-size: 11pt;
            background-color: white;
            border: 2px solid #cbd5e1;
            border-radius: 10px;
            padding: 30px;
            margin: 10px;
        """)
        self.result_label.setWordWrap(True)
        results_frame_layout.addWidget(self.result_label)
        
        self.results_layout.addWidget(results_frame)
        
        # Le graphique sera ajouté après

    # ----------------- Fonctions pour gérer les tables -----------------
    def add_product(self):
        if self.table_produits.rowCount() >= 10:
            QMessageBox.warning(self, "Limite atteinte", "Maximum 10 produits autorisés.")
            return
        row = self.table_produits.rowCount()
        self.table_produits.insertRow(row)
        self.table_produits.setItem(row, 0, QTableWidgetItem(f"P{row+1}"))
        self.table_produits.setItem(row, 1, QTableWidgetItem("0"))
        self.table_produits.setItem(row, 2, QTableWidgetItem("0"))

    def del_product(self):
        if self.table_produits.rowCount() > 1:
            self.table_produits.removeRow(self.table_produits.rowCount() - 1)

    def add_resource(self):
        if self.table_ressources.rowCount() >= 10:
            QMessageBox.warning(self, "Limite atteinte", "Maximum 10 ressources autorisées.")
            return
        row = self.table_ressources.rowCount()
        self.table_ressources.insertRow(row)
        self.table_ressources.setItem(row, 0, QTableWidgetItem(f"R{row+1}"))
        self.table_ressources.setItem(row, 1, QTableWidgetItem("0"))

    def del_resource(self):
        if self.table_ressources.rowCount() > 1:
            self.table_ressources.removeRow(self.table_ressources.rowCount() - 1)

    def load_example(self):
        """Charge l'exemple par défaut"""
        # Réinitialiser les tables
        self.table_ressources.setRowCount(2)
        self.table_produits.setRowCount(2)
        
        # Ressources
        self.table_ressources.setItem(0, 0, QTableWidgetItem("Essence"))
        self.table_ressources.setItem(0, 1, QTableWidgetItem("100"))
        self.table_ressources.setItem(1, 0, QTableWidgetItem("Additif"))
        self.table_ressources.setItem(1, 1, QTableWidgetItem("90"))
        
        # Produits
        self.table_produits.setItem(0, 0, QTableWidgetItem("A"))
        self.table_produits.setItem(0, 1, QTableWidgetItem("50"))
        self.table_produits.setItem(0, 2, QTableWidgetItem("2,4"))
        self.table_produits.setItem(1, 0, QTableWidgetItem("B"))
        self.table_produits.setItem(1, 1, QTableWidgetItem("40"))
        self.table_produits.setItem(1, 2, QTableWidgetItem("3,3"))

    def clear_all(self):
        """Efface toutes les données"""
        reply = QMessageBox.question(
            self,
            "Confirmation",
            "Êtes-vous sûr de vouloir effacer toutes les données ?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Réinitialiser les tables avec une seule ligne vide
            self.table_ressources.setRowCount(1)
            self.table_produits.setRowCount(1)
            
            self.table_ressources.setItem(0, 0, QTableWidgetItem("R1"))
            self.table_ressources.setItem(0, 1, QTableWidgetItem("0"))
            
            self.table_produits.setItem(0, 0, QTableWidgetItem("P1"))
            self.table_produits.setItem(0, 1, QTableWidgetItem("0"))
            self.table_produits.setItem(0, 2, QTableWidgetItem("0"))
            
            # Effacer les résultats
            self.result_label.setText("Les données ont été effacées. Ajoutez de nouvelles données et cliquez sur 'Résoudre avec Gurobi'.")
            self.plot_widget.ax.clear()
            self.plot_widget.canvas.draw()

    # ----------------- Lecture des données et lancement solveur -----------------
    def solve_problem(self):
        try:
            produits, profit, ressources, besoins, disponibilite = self.read_tables()
            
            # Validation
            if not all(disponibilite.values()):
                QMessageBox.warning(self, "Attention", "Certaines ressources ont une disponibilité nulle.")
            
            if not all(profit.values()):
                QMessageBox.warning(self, "Attention", "Certains produits ont un profit nul.")

            self.btn_solve.setEnabled(False)
            self.btn_solve.setText("Résolution en cours...")
            
            self.thread = SolverThread(produits, profit, ressources, besoins, disponibilite)
            self.thread.result_ready.connect(self.display_results)
            self.thread.finished.connect(self.enable_solve_button)
            self.thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la lecture des données:\n{str(e)}")
            self.enable_solve_button()

    def enable_solve_button(self):
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("Résoudre avec Gurobi")

    def read_tables(self):
        produits = []
        profit = {}
        ressources = []
        besoins = {}
        disponibilite = {}

        # Lecture ressources
        for i in range(self.table_ressources.rowCount()):
            r = self.table_ressources.item(i, 0).text()
            if not r:
                raise Exception(f"Nom de ressource manquant à la ligne {i+1}")
            ressources.append(r)
            
            val_text = self.table_ressources.item(i, 1).text() if self.table_ressources.item(i, 1) else "0"
            disponibilite[r] = float(val_text.replace(',', '.'))

        # Lecture produits
        for i in range(self.table_produits.rowCount()):
            p = self.table_produits.item(i, 0).text()
            if not p:
                raise Exception(f"Nom de produit manquant à la ligne {i+1}")
            produits.append(p)
            
            profit_text = self.table_produits.item(i, 1).text() if self.table_produits.item(i, 1) else "0"
            profit[p] = float(profit_text.replace(',', '.'))

            besoin_text = self.table_produits.item(i, 2).text() if self.table_produits.item(i, 2) else ""
            besoin_vals = [float(v.strip().replace(',', '.')) for v in besoin_text.split(',') if v.strip()]
            
            if len(besoin_vals) != len(ressources):
                raise Exception(f"Le produit {p} doit avoir exactement {len(ressources)} valeurs de besoins (séparées par des virgules).")
            
            for j, r in enumerate(ressources):
                besoins[(p, r)] = besoin_vals[j]

        return produits, profit, ressources, besoins, disponibilite

    # ----------------- Affichage des résultats -----------------
    def display_results(self, solution, obj_val):
        # Basculer vers l'onglet résultats
        self.tabs.setCurrentIndex(1)
        
        if not solution:
            self.result_label.setText(
                "<div style='color: #ef4444; text-align: center;'>"
                "<h3>Aucune solution optimale trouvée</h3>"
                "<p>Le problème peut être :</p>"
                "<ul style='text-align: left; margin: 10px 50px;'>"
                "<li>Ressources insuffisantes</li>"
                "<li>Besoins trop élevés</li>"
                "<li>Contraintes incompatibles</li>"
                "</ul>"
                "</div>"
            )
            self.plot_widget.plot_solution({}, 0)
            return

        # Texte des résultats
        text = (
            "<div style='text-align: center;'>"
            f"<h3 style='color: #22c55e;'>Solution optimale trouvée !</h3>"
            f"<h2 style='color: #3b82f6;'>Profit total : <b>{obj_val:.2f} €</b></h2>"
            "<hr style='border: 1px solid #cbd5e1; margin: 15px 50px;'>"
            "<h4>Quantités à produire :</h4>"
        )
        
        for p, val in solution.items():
            text += f"<p style='font-size: 13pt;'><b>{p}</b> = {val:.2f} unités</p>"
        
        text += "</div>"
        self.result_label.setText(text)
        
        # Mettre à jour le graphique
        self.plot_widget.plot_solution(solution, obj_val)


# =============== MAIN =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = ProductionApp()
    window.show()
    sys.exit(app.exec_())