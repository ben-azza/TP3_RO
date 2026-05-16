"""
PROJET RECHERCHE OPÉRATIONNELLE - INSAT 2024/2025
Optimisation du Routage de Données dans un Réseau
Application complète avec interface modernisée
================================================================================

INSTALLATION:
1. pip install gurobipy PyQt5 matplotlib numpy
2. Obtenir licence Gurobi: https://www.gurobi.com/academia/
3. Exécuter: python app.py
================================================================================
"""

import sys
import time
import math
from collections import deque

# ============================================================================
# VÉRIFICATION DES BIBLIOTHÈQUES REQUISES
# ============================================================================

print("="*70)
print("VÉRIFICATION DES BIBLIOTHÈQUES REQUISES")
print("="*70)

# Tenter d'importer les bibliothèques
required_libs = {
    'PyQt5': True,
    'matplotlib': True,
    'numpy': True,
    'gurobipy': True,
}

try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QPushButton, QLabel, QTableWidget, QTableWidgetItem, QSpinBox,
        QGroupBox, QTextEdit, QTabWidget, QMessageBox, QProgressBar,
        QDoubleSpinBox, QComboBox, QCheckBox, QSplitter, QLineEdit,
        QHeaderView, QFrame
    )
    from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
    from PyQt5.QtGui import QFont, QColor, QPalette, QIcon
    print("✓ PyQt5 importé avec succès")
except ImportError:
    print("✗ PyQt5 n'est pas installé")
    print("  Installez avec: pip install pyqt5")
    required_libs['PyQt5'] = False

try:
    import numpy as np
    print("✓ NumPy importé avec succès")
except ImportError:
    print("✗ NumPy n'est pas installé")
    print("  Installez avec: pip install numpy")
    required_libs['numpy'] = False
    np = None

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    from matplotlib.patches import Circle, FancyArrowPatch
    print("✓ Matplotlib importé avec succès")
except ImportError:
    print("✗ Matplotlib n'est pas installé")
    print("  Installez avec: pip install matplotlib")
    required_libs['matplotlib'] = False

try:
    import gurobipy as gp
    from gurobipy import GRB
    print("✓ Gurobi importé avec succès")
except ImportError:
    print("✗ Gurobi n'est pas installé")
    print("  Installez avec: pip install gurobipy")
    print("  Licence académique gratuite: https://www.gurobi.com/academia/")
    required_libs['gurobipy'] = False

print("="*70)

# Vérifier les bibliothèques critiques
if not required_libs['PyQt5'] or not required_libs['gurobipy']:
    print("\n❌ Bibliothèques critiques manquantes!")
    print("Veuillez installer les dépendances requises.")
    sys.exit(1)

# ============================================================================
# STYLES ET COULEURS
# ============================================================================

STYLESHEET = """
/* Styles globaux */
QMainWindow {
    background-color: #f8fafc;
}

QLabel {
    color: #1e293b;
}

QGroupBox {
    font-weight: bold;
    font-size: 13px;
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    background-color: white;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
    color: #3b82f6;
}

QPushButton {
    background-color: #3b82f6;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    font-weight: bold;
    font-size: 12px;
}

QPushButton:hover {
    background-color: #2563eb;
}

QPushButton:pressed {
    background-color: #1d4ed8;
}

QPushButton#solveBtn {
    background-color: #10b981;
}

QPushButton#solveBtn:hover {
    background-color: #059669;
}

QPushButton#clearBtn {
    background-color: #ef4444;
}

QPushButton#clearBtn:hover {
    background-color: #dc2626;
}

QTableWidget {
    background-color: white;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    gridline-color: #e2e8f0;
}

QTableWidget::item {
    padding: 4px;
}

QHeaderView::section {
    background-color: #f1f5f9;
    padding: 8px;
    border: 1px solid #e2e8f0;
    font-weight: bold;
}

QSpinBox, QDoubleSpinBox, QComboBox, QLineEdit {
    border: 2px solid #e2e8f0;
    border-radius: 6px;
    padding: 6px;
    background-color: white;
    min-height: 30px;
}

QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover, QLineEdit:hover {
    border-color: #94a3b8;
}

QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QLineEdit:focus {
    border-color: #3b82f6;
}

QTextEdit {
    border: 2px solid #e2e8f0;
    border-radius: 6px;
    background-color: white;
    font-family: 'Courier New', monospace;
    font-size: 11px;
}

QProgressBar {
    border: 2px solid #e2e8f0;
    border-radius: 6px;
    background-color: white;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #3b82f6;
    border-radius: 4px;
}

QTabWidget::pane {
    border: 2px solid #e2e8f0;
    border-radius: 8px;
    background-color: white;
}

QTabBar::tab {
    background-color: #f1f5f9;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: bold;
}

QTabBar::tab:selected {
    background-color: white;
    color: #3b82f6;
    border-bottom: 3px solid #3b82f6;
}

QTabBar::tab:hover {
    background-color: #e2e8f0;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #94a3b8;
    border-radius: 4px;
}

QCheckBox::indicator:checked {
    background-color: #3b82f6;
    border-color: #3b82f6;
}

QFrame#separator {
    background-color: #e2e8f0;
    max-height: 2px;
    min-height: 2px;
}

QFrame#statusFrame {
    background-color: #f1f5f9;
    border-top: 2px solid #e2e8f0;
    border-radius: 0px;
}
"""

COLORS = {
    'primary': '#3b82f6',
    'primary_hover': '#2563eb',
    'success': '#10b981',
    'success_hover': '#059669',
    'danger': '#ef4444',
    'danger_hover': '#dc2626',
    'warning': '#f59e0b',
    'warning_hover': '#d97706',
    'surface': '#ffffff',
    'background': '#f8fafc',
    'border': '#e2e8f0',
    'text': '#1e293b',
    'text_secondary': '#64748b'
}

# ============================================================================
# MODULE 1: OPTIMISEUR RÉSEAU
# ============================================================================

class NetworkOptimizer:
    """
    Classe pour optimiser le routage de données dans un réseau
    avec minimisation des coûts de transmission
    """
    
    def __init__(self, num_nodes, edges, demand, objective_type=0, 
                 use_reliability=True, use_balance=False):
        """
        Initialisation de l'optimiseur
        
        Args:
            num_nodes: Nombre de nœuds dans le réseau
            edges: Liste de tuples (source, dest, capacity, cost, latency)
            demand: Demande totale à acheminer de la source (0) à la destination (n-1)
            objective_type: 0=coût, 1=latence, 2=multi-critère
            use_reliability: Utiliser contraintes de fiabilité
            use_balance: Utiliser équilibrage de charge
        """
        self.num_nodes = num_nodes
        self.edges = edges
        self.demand = demand
        self.objective_type = objective_type
        self.use_reliability = use_reliability
        self.use_balance = use_balance
        
        # Nœud source et destination
        self.source = 0
        self.destination = num_nodes - 1
        
        # Dictionnaires pour accès rapide
        self.edge_dict = {}
        for source, dest, capacity, cost, latency in edges:
            self.edge_dict[(source, dest)] = {
                'capacity': capacity,
                'cost': cost,
                'latency': latency
            }
        
        # Créer le modèle Gurobi
        try:
            self.model = gp.Model("Network_Routing")
            self.model.setParam('OutputFlag', 0)  # Désactiver sortie console
            self.gurobi_available = True
        except:
            self.gurobi_available = False
            print("⚠ Mode simulation (Gurobi non disponible)")
        
        # Variables et contraintes
        self.flow_vars = {}
        self.results = {}
        
    def build_model(self):
        """Construire le modèle d'optimisation"""
        if not self.gurobi_available:
            return False
        
        # ============================================
        # VARIABLES DE DÉCISION
        # ============================================
        
        # x[i,j] = flux sur l'arête (i,j)
        for (i, j) in self.edge_dict.keys():
            self.flow_vars[(i, j)] = self.model.addVar(
                lb=0.0, 
                ub=self.edge_dict[(i, j)]['capacity'],
                vtype=GRB.CONTINUOUS,
                name=f"flow_{i}_{j}"
            )
        
        # Variables binaires pour savoir si un lien est utilisé
        self.link_used = {}
        for (i, j) in self.edge_dict.keys():
            self.link_used[(i, j)] = self.model.addVar(
                vtype=GRB.BINARY,
                name=f"used_{i}_{j}"
            )
        
        self.model.update()
        
        # ============================================
        # CONTRAINTES DE CONSERVATION DU FLUX
        # ============================================
        
        for node in range(self.num_nodes):
            # Flux entrant
            inflow = gp.quicksum(
                self.flow_vars[(i, node)] 
                for (i, j) in self.edge_dict.keys() 
                if j == node
            )
            
            # Flux sortant
            outflow = gp.quicksum(
                self.flow_vars[(node, j)] 
                for (i, j) in self.edge_dict.keys() 
                if i == node
            )
            
            if node == self.source:
                # Nœud source: sortie = demande
                self.model.addConstr(
                    outflow - inflow == self.demand,
                    name=f"flow_balance_source_{node}"
                )
            elif node == self.destination:
                # Nœud destination: entrée = demande
                self.model.addConstr(
                    inflow - outflow == self.demand,
                    name=f"flow_balance_dest_{node}"
                )
            else:
                # Nœuds intermédiaires: conservation du flux
                self.model.addConstr(
                    inflow == outflow,
                    name=f"flow_balance_{node}"
                )
        
        # ============================================
        # CONTRAINTES DE CAPACITÉ
        # ============================================
        
        for (i, j), edge_data in self.edge_dict.items():
            capacity = edge_data['capacity']
            
            # Le flux ne peut pas dépasser la capacité
            self.model.addConstr(
                self.flow_vars[(i, j)] <= capacity,
                name=f"capacity_{i}_{j}"
            )
            
            # Lier la variable binaire au flux
            self.model.addConstr(
                self.flow_vars[(i, j)] <= capacity * self.link_used[(i, j)],
                name=f"link_activation_{i}_{j}"
            )
        
        # ============================================
        # CONTRAINTES DE FIABILITÉ (optionnel)
        # ============================================
        
        if self.use_reliability:
            # Assurer qu'au moins 2 chemins différents existent si possible
            for (i, j) in self.edge_dict.keys():
                self.model.addConstr(
                    self.flow_vars[(i, j)] <= 0.8 * self.demand,
                    name=f"reliability_{i}_{j}"
                )
        
        # ============================================
        # CONTRAINTES D'ÉQUILIBRAGE (optionnel)
        # ============================================
        
        if self.use_balance:
            # Équilibrage: éviter qu'un lien soit trop chargé
            for (i, j), edge_data in self.edge_dict.items():
                capacity = edge_data['capacity']
                # Limiter l'utilisation à 70% de la capacité
                self.model.addConstr(
                    self.flow_vars[(i, j)] <= 0.7 * capacity,
                    name=f"balance_{i}_{j}"
                )
        
        # ============================================
        # FONCTION OBJECTIF
        # ============================================
        
        if self.objective_type == 0:
            # Minimiser le coût total
            total_cost = gp.quicksum(
                self.flow_vars[(i, j)] * self.edge_dict[(i, j)]['cost']
                for (i, j) in self.edge_dict.keys()
            )
            self.model.setObjective(total_cost, GRB.MINIMIZE)
            
        elif self.objective_type == 1:
            # Minimiser la latence moyenne pondérée
            total_latency = gp.quicksum(
                self.flow_vars[(i, j)] * self.edge_dict[(i, j)]['latency']
                for (i, j) in self.edge_dict.keys()
            )
            self.model.setObjective(total_latency, GRB.MINIMIZE)
            
        else:
            # Multi-critère: minimiser coût + alpha * latence
            alpha = 0.1  # Poids de la latence
            
            total_cost = gp.quicksum(
                self.flow_vars[(i, j)] * self.edge_dict[(i, j)]['cost']
                for (i, j) in self.edge_dict.keys()
            )
            
            total_latency = gp.quicksum(
                self.flow_vars[(i, j)] * self.edge_dict[(i, j)]['latency']
                for (i, j) in self.edge_dict.keys()
            )
            
            # Normaliser la latence pour qu'elle soit comparable au coût
            normalized_latency = total_latency / 100.0
            
            self.model.setObjective(
                total_cost + alpha * normalized_latency, 
                GRB.MINIMIZE
            )
        
        self.model.update()
        return True
    
    def solve(self):
        """Résoudre le problème d'optimisation"""
        
        if not self.gurobi_available:
            return self.simulate_solution()
        
        # Construire le modèle
        if not self.build_model():
            return self.simulate_solution()
        
        # Mesurer le temps de résolution
        start_time = time.time()
        
        # Résoudre
        try:
            self.model.optimize()
        except Exception as e:
            print(f"Erreur Gurobi: {e}")
            return self.simulate_solution()
        
        solve_time = time.time() - start_time
        
        # Extraire les résultats
        results = {
            'status': self.get_status_string(),
            'solve_time': solve_time
        }
        
        if self.model.Status == GRB.OPTIMAL:
            # Récupérer les flux optimaux
            flows = {}
            for (i, j), var in self.flow_vars.items():
                flows[(i, j)] = var.X
            
            results['flows'] = flows
            
            # Calculer les métriques
            total_cost = sum(
                flows[(i, j)] * self.edge_dict[(i, j)]['cost']
                for (i, j) in flows.keys()
            )
            
            total_latency = sum(
                flows[(i, j)] * self.edge_dict[(i, j)]['latency']
                for (i, j) in flows.keys() if flows[(i, j)] > 0.01
            )
            
            active_flows = sum(1 for flow in flows.values() if flow > 0.01)
            total_flow = sum(flows.values())
            
            avg_latency = total_latency / total_flow if total_flow > 0 else 0
            
            # Calculer l'utilisation moyenne
            total_capacity = sum(e['capacity'] for e in self.edge_dict.values())
            total_capacity_used = sum(flows.values())
            avg_utilization = total_capacity_used / total_capacity if total_capacity > 0 else 0
            
            results['total_cost'] = total_cost
            results['avg_latency'] = avg_latency
            results['active_links'] = active_flows
            results['total_flow'] = total_flow
            results['avg_utilization'] = avg_utilization
            results['total_capacity'] = total_capacity
            results['total_capacity_used'] = total_capacity_used
            
            # Trouver les chemins principaux
            main_paths = self.find_main_paths(flows)
            results['main_paths'] = main_paths
            
        else:
            results['message'] = "Aucune solution optimale trouvée. Vérifiez les contraintes."
        
        return results
    
    def simulate_solution(self):
        """Simuler une solution quand Gurobi n'est pas disponible"""
        print("Simulation d'une solution...")
        
        # Créer des flux simulés
        import random
        
        flows = {}
        remaining_demand = self.demand
        
        # Créer un chemin principal
        path = [self.source]
        current = self.source
        
        while current != self.destination and remaining_demand > 0:
            # Trouver les arêtes sortantes
            outgoing = [(i, j) for (i, j) in self.edge_dict.keys() if i == current]
            if not outgoing:
                break
            
            # Choisir une arête aléatoire
            edge = random.choice(outgoing)
            capacity = self.edge_dict[edge]['capacity']
            
            # Allouer du flux
            flow = min(remaining_demand, capacity * 0.7)
            flows[edge] = flow
            remaining_demand -= flow
            current = edge[1]
            path.append(current)
        
        # Distribuer le reste sur d'autres arêtes
        for (i, j) in self.edge_dict.keys():
            if (i, j) not in flows and remaining_demand > 0:
                capacity = self.edge_dict[(i, j)]['capacity']
                flow = min(remaining_demand * 0.3, capacity * 0.4)
                if flow > 0:
                    flows[(i, j)] = flow
                    remaining_demand -= flow
        
        # Calculer les métriques
        total_cost = sum(
            flows.get((i, j), 0) * self.edge_dict[(i, j)]['cost']
            for (i, j) in self.edge_dict.keys()
        )
        
        total_latency = sum(
            flows.get((i, j), 0) * self.edge_dict[(i, j)]['latency']
            for (i, j) in self.edge_dict.keys()
        )
        
        total_flow = sum(flows.values())
        
        return {
            'status': 'simulated',
            'solve_time': 0.1,
            'flows': flows,
            'total_cost': total_cost,
            'avg_latency': total_latency / total_flow if total_flow > 0 else 0,
            'active_links': sum(1 for flow in flows.values() if flow > 0.01),
            'total_flow': total_flow,
            'avg_utilization': total_flow / sum(e['capacity'] for e in self.edge_dict.values()) if self.edge_dict else 0,
            'total_capacity': sum(e['capacity'] for e in self.edge_dict.values()),
            'total_capacity_used': total_flow,
            'main_paths': [f"Chemin simulé: {' → '.join(map(str, path))} | Flux: {self.demand:.2f}"]
        }
    
    def get_status_string(self):
        """Convertir le statut Gurobi en string lisible"""
        if not self.gurobi_available:
            return 'simulated'
        
        status_dict = {
            GRB.OPTIMAL: 'optimal',
            GRB.INFEASIBLE: 'infeasible',
            GRB.INF_OR_UNBD: 'inf_or_unbounded',
            GRB.UNBOUNDED: 'unbounded',
            GRB.CUTOFF: 'cutoff',
            GRB.ITERATION_LIMIT: 'iteration_limit',
            GRB.NODE_LIMIT: 'node_limit',
            GRB.TIME_LIMIT: 'time_limit',
            GRB.SOLUTION_LIMIT: 'solution_limit',
            GRB.INTERRUPTED: 'interrupted',
            GRB.NUMERIC: 'numeric',
            GRB.SUBOPTIMAL: 'suboptimal'
        }
        return status_dict.get(self.model.Status, 'unknown')
    
    def find_main_paths(self, flows):
        """Trouver les chemins principaux utilisés"""
        paths = []
        visited_edges = set()
        
        def dfs(node, current_path, current_flow):
            if node == self.destination:
                if current_flow > 0.01:
                    path_str = " → ".join(str(n) for n in current_path)
                    paths.append((current_path.copy(), current_flow))
                return
            
            for (i, j), flow in flows.items():
                if i == node and flow > 0.01 and (i, j) not in visited_edges:
                    min_flow = min(current_flow, flow)
                    visited_edges.add((i, j))
                    current_path.append(j)
                    dfs(j, current_path, min_flow)
                    current_path.pop()
                    visited_edges.remove((i, j))
        
        dfs(self.source, [self.source], self.demand)
        
        # Trier par flux décroissant et limiter à 5 chemins
        paths.sort(key=lambda x: x[1], reverse=True)
        
        formatted_paths = []
        for path, flow in paths[:5]:
            path_str = " → ".join(str(n) for n in path)
            formatted_paths.append(f"Chemin: {path_str} | Flux: {flow:.2f}")
        
        return formatted_paths if formatted_paths else ["Aucun chemin trouvé"]

# ============================================================================
# MODULE 2: THREAD D'OPTIMISATION
# ============================================================================

class OptimizationThread(QThread):
    """Thread pour exécuter l'optimisation sans bloquer l'interface"""
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(int)
    
    def __init__(self, optimizer):
        super().__init__()
        self.optimizer = optimizer
        
    def run(self):
        try:
            # Émettre une progression simulée
            for i in range(10):
                self.progress.emit(i * 10)
                time.sleep(0.1)
            
            results = self.optimizer.solve()
            self.progress.emit(100)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))

# ============================================================================
# MODULE 3: CANVAS DE VISUALISATION
# ============================================================================

class NetworkCanvas(FigureCanvas):
    """Canvas pour visualiser le réseau"""
    
    def __init__(self, parent=None, width=10, height=8, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#f8fafc')
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self.setStyleSheet("background-color: transparent;")
        
        # Configurer l'apparence
        self.ax.set_facecolor('#f8fafc')
        
    def plot_network(self, num_nodes, edges_data, flow_solution=None):
        """Dessiner le réseau"""
        self.ax.clear()
        
        # Positionner les nœuds en cercle avec plus d'espace
        angles = [2 * math.pi * i / num_nodes for i in range(num_nodes)]
        positions = {}
        radius = 1.2  # Augmenter le rayon pour plus d'espace
        for i in range(num_nodes):
            positions[i] = (
                radius * math.cos(angles[i]),
                radius * math.sin(angles[i])
            )
        
        # Dessiner les arêtes d'abord (pour qu'elles soient derrière les nœuds)
        max_capacity = max(edge[2] for edge in edges_data) if edges_data else 1
        
        for edge in edges_data:
            source, dest, capacity, cost, latency = edge
            x1, y1 = positions[source]
            x2, y2 = positions[dest]
            
            # Déterminer l'épaisseur selon l'utilisation
            edge_key = (source, dest)
            if flow_solution and edge_key in flow_solution and flow_solution[edge_key] > 0.01:
                # Lien utilisé - épais
                flow = flow_solution[edge_key]
                linewidth = 2.5 + 2.5 * (flow / max_capacity)
                alpha = 0.9
                arrow_style = '-|>'
                # Label pour les liens utilisés
                label = f"{flow:.1f}"
            else:
                # Lien non utilisé - fin
                linewidth = 1.0
                alpha = 0.6
                arrow_style = '->'
                label = ""
            
            # COULEUR DES TRAITS TOUJOURS NOIR
            edge_color = '#000000'  # NOIR
            
            # Dessiner la ligne avec une flèche
            arrow = FancyArrowPatch(
                (x1, y1), (x2, y2),
                arrowstyle=arrow_style,
                color=edge_color,
                linewidth=linewidth,
                alpha=alpha,
                connectionstyle="arc3,rad=0.15",
                zorder=1  # Bas zorder pour être derrière les nœuds
            )
            self.ax.add_patch(arrow)
            
            # Ajouter un label si nécessaire (pour les liens utilisés)
            if label:
                mid_x, mid_y = (x1 + x2)/2, (y1 + y2)/2
                # Décaler légèrement le label pour éviter la superposition
                offset_x = (y2 - y1) * 0.08
                offset_y = (x1 - x2) * 0.08
                self.ax.text(mid_x + offset_x, mid_y + offset_y, label, 
                           fontsize=9, ha='center', va='center',
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                                   edgecolor=edge_color, alpha=0.9),
                           zorder=4)
        
        # Dessiner les nœuds (CIRCLES PLUS PETITS)
        for i in range(num_nodes):
            x, y = positions[i]
            
            # Déterminer la couleur du nœud
            if i == 0:  # Source
                color = '#22c55e'  # Vert
                size = 0.06  # PLUS PETIT (était 0.07)
                label_color = 'white'
            elif i == num_nodes - 1:  # Destination
                color = '#3b82f6'  # Bleu
                size = 0.06  # PLUS PETIT
                label_color = 'white'
            else:
                color = '#f59e0b'  # Orange
                size = 0.05  # PLUS PETIT (était 0.05)
                label_color = 'white'
            
            # Dessiner le nœud avec un bord blanc
            circle = Circle((x, y), size, color=color, alpha=0.95, 
                          edgecolor='white', linewidth=2.5, zorder=5)
            self.ax.add_patch(circle)
            
            # Ajouter le label du nœud
            self.ax.text(x, y, str(i), ha='center', va='center',
                       color=label_color, fontweight='bold', fontsize=11,
                       zorder=6)
        
        # Configuration du graphique
        self.ax.set_title("Visualisation du Réseau de Routage", fontsize=14, fontweight='bold', 
                         color='#1e293b', pad=20)
        self.ax.set_xlim(-1.5, 1.5)
        self.ax.set_ylim(-1.5, 1.5)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        
        # Ajouter une légende améliorée
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#22c55e', edgecolor='white', label='Source (0)', alpha=0.95),
            Patch(facecolor='#f59e0b', edgecolor='white', label='Nœuds intermédiaires', alpha=0.95),
            Patch(facecolor='#3b82f6', edgecolor='white', label='Destination', alpha=0.95),
            Patch(color='#000000', linewidth=3, alpha=0.9, label='Liens utilisés (épais)'),
            Patch(color='#000000', linewidth=1, alpha=0.6, label='Liens disponibles (fins)')
        ]
        
        self.ax.legend(handles=legend_elements, loc='upper right',
                      fontsize=9, framealpha=0.95, facecolor='white',
                      edgecolor='#e2e8f0', fancybox=True, shadow=False)
        
        self.fig.tight_layout()
        self.draw()

# ============================================================================
# MODULE 4: WIDGETS PERSONNALISÉS
# ============================================================================

class MetricCard(QWidget):
    """Widget pour afficher une métrique"""
    
    def __init__(self, title, value, unit="", color=COLORS['primary']):
        super().__init__()
        self.color = color
        self.setup_ui(title, value, unit)
        
    def setup_ui(self, title, value, unit):
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Titre
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 12px;
            font-weight: bold;
        """)
        layout.addWidget(title_label)
        
        # Valeur
        value_label = QLabel(f"{value}")
        value_label.setStyleSheet(f"""
            color: {self.color};
            font-size: 24px;
            font-weight: bold;
        """)
        layout.addWidget(value_label)
        
        # Unité
        if unit:
            unit_label = QLabel(unit)
            unit_label.setStyleSheet(f"""
                color: {COLORS['text_secondary']};
                font-size: 12px;
            """)
            layout.addWidget(unit_label)
        
        self.setLayout(layout)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: white;
                border: 2px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)

class ModernButton(QPushButton):
    """Bouton modernisé"""
    
    def __init__(self, text, color=COLORS['primary'], hover_color=COLORS['primary_hover']):
        super().__init__(text)
        self.color = color
        self.hover_color = hover_color
        self.setup_style()
        
    def setup_style(self):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.color};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {self.hover_color};
            }}
            QPushButton:pressed {{
                background-color: {self.color};
            }}
            QPushButton:disabled {{
                background-color: {COLORS['border']};
                color: {COLORS['text_secondary']};
            }}
        """)

# ============================================================================
# MODULE 5: FENÊTRE PRINCIPALE
# ============================================================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.optimizer = None
        self.edges_data = []
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle("Optimisation du Routage de Données - INSAT 2024/2025")
        self.setGeometry(100, 100, 1600, 900)
        self.setStyleSheet(STYLESHEET)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Splitter pour redimensionner les sections
        splitter = QSplitter(Qt.Horizontal)
        
        # Panel gauche (paramètres)
        left_panel = QWidget()
        left_panel.setMinimumWidth(450)
        left_panel.setMaximumWidth(600)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(15)
        
        # En-tête
        header = QLabel("Configuration du Réseau")
        header.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #1e293b;
            padding: 10px 0;
        """)
        left_layout.addWidget(header)
        
        # Section de configuration
        config_group = QGroupBox("Paramètres Généraux")
        config_layout = QVBoxLayout()
        
        # Nombre de nœuds
        nodes_layout = QHBoxLayout()
        nodes_label = QLabel("Nombre de nœuds:")
        nodes_label.setStyleSheet("font-weight: bold;")
        nodes_layout.addWidget(nodes_label)
        self.nodes_spin = QSpinBox()
        self.nodes_spin.setRange(3, 20)
        self.nodes_spin.setValue(6)
        self.nodes_spin.valueChanged.connect(self.update_network_size)
        nodes_layout.addWidget(self.nodes_spin)
        config_layout.addLayout(nodes_layout)
        
        # Demande totale
        demand_layout = QHBoxLayout()
        demand_label = QLabel("Demande totale:")
        demand_label.setStyleSheet("font-weight: bold;")
        demand_layout.addWidget(demand_label)
        self.demand_spin = QDoubleSpinBox()
        self.demand_spin.setRange(1, 10000)
        self.demand_spin.setValue(200)
        self.demand_spin.setSingleStep(10)
        demand_layout.addWidget(self.demand_spin)
        config_layout.addLayout(demand_layout)
        
        # Objectif d'optimisation
        objective_layout = QHBoxLayout()
        objective_label = QLabel("Objectif:")
        objective_label.setStyleSheet("font-weight: bold;")
        objective_layout.addWidget(objective_label)
        self.objective_combo = QComboBox()
        self.objective_combo.addItems(["Minimiser le coût total", 
                                      "Minimiser la latence moyenne",
                                      "Optimisation multi-critère"])
        objective_layout.addWidget(self.objective_combo)
        config_layout.addLayout(objective_layout)
        
        # Options avancées
        options_group = QGroupBox("Options Avancées")
        options_layout = QVBoxLayout()
        self.reliability_check = QCheckBox("Fiabilité (chemins multiples)")
        self.reliability_check.setChecked(True)
        options_layout.addWidget(self.reliability_check)
        
        self.balance_check = QCheckBox("Équilibrage de charge")
        options_layout.addWidget(self.balance_check)
        options_group.setLayout(options_layout)
        config_layout.addWidget(options_group)
        
        config_group.setLayout(config_layout)
        left_layout.addWidget(config_group)
        
        # Section des arêtes
        edges_group = QGroupBox("Gestion des Arêtes")
        edges_layout = QVBoxLayout()
        
        # En-tête du tableau
        edges_header = QHBoxLayout()
        edges_header_label = QLabel("Source → Destination (Capacité, Coût, Latence)")
        edges_header_label.setStyleSheet("font-weight: bold; color: #64748b;")
        edges_header.addWidget(edges_header_label)
        edges_header.addStretch()
        edges_layout.addLayout(edges_header)
        
        self.edges_table = QTableWidget()
        self.edges_table.setColumnCount(5)
        self.edges_table.setHorizontalHeaderLabels(["Source", "Dest.", "Capacité", "Coût", "Latence"])
        self.edges_table.horizontalHeader().setStretchLastSection(True)
        self.edges_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.edges_table.verticalHeader().setVisible(False)
        edges_layout.addWidget(self.edges_table)
        
        # Boutons de gestion
        edges_buttons = QHBoxLayout()
        self.add_edge_btn = ModernButton("Ajouter", COLORS['success'])
        self.add_edge_btn.clicked.connect(self.add_edge_row)
        edges_buttons.addWidget(self.add_edge_btn)
        
        self.remove_edge_btn = ModernButton("Supprimer", COLORS['danger'])
        self.remove_edge_btn.clicked.connect(self.remove_edge_row)
        edges_buttons.addWidget(self.remove_edge_btn)
        
        self.generate_btn = ModernButton("Générer Aléatoire", COLORS['warning'])
        self.generate_btn.clicked.connect(self.generate_random_network)
        edges_buttons.addWidget(self.generate_btn)
        edges_layout.addLayout(edges_buttons)
        
        edges_group.setLayout(edges_layout)
        left_layout.addWidget(edges_group)
        
        # Boutons d'action
        action_layout = QHBoxLayout()
        self.solve_btn = ModernButton("RESOUDRE", COLORS['success'])
        self.solve_btn.setObjectName("solveBtn")
        self.solve_btn.clicked.connect(self.solve_optimization)
        self.solve_btn.setMinimumHeight(50)
        
        self.clear_btn = ModernButton("REINITIALISER", COLORS['danger'])
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.clicked.connect(self.clear_results)
        self.clear_btn.setMinimumHeight(50)
        
        action_layout.addWidget(self.solve_btn)
        action_layout.addWidget(self.clear_btn)
        left_layout.addLayout(action_layout)
        
        # Barre de progression
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Optimisation en cours... %p%")
        left_layout.addWidget(self.progress_bar)
        
        left_layout.addStretch()
        
        # Panel droit (visualisation et résultats)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(15)
        
        # Onglets
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabBar::tab {
                height: 40px;
                min-width: 120px;
            }
        """)
        
        # Tab 1: Visualisation
        vis_tab = QWidget()
        vis_layout = QVBoxLayout(vis_tab)
        self.network_canvas = NetworkCanvas()
        vis_layout.addWidget(self.network_canvas)
        self.tabs.addTab(vis_tab, "Visualisation")
        
        # Tab 2: Résultats
        results_tab = QWidget()
        results_layout = QVBoxLayout(results_tab)
        
        # Métriques
        metrics_frame = QFrame()
        metrics_frame.setStyleSheet("background-color: transparent;")
        metrics_layout = QHBoxLayout(metrics_frame)
        metrics_layout.setSpacing(15)
        
        self.cost_card = MetricCard("Coût Total", "0.00", "unités")
        self.latency_card = MetricCard("Latence Moyenne", "0.00", "ms")
        self.flow_card = MetricCard("Flux Total", "0.00", "unités")
        self.utilization_card = MetricCard("Utilisation", "0.00%")
        
        metrics_layout.addWidget(self.cost_card)
        metrics_layout.addWidget(self.latency_card)
        metrics_layout.addWidget(self.flow_card)
        metrics_layout.addWidget(self.utilization_card)
        
        results_layout.addWidget(metrics_frame)
        
        # Séparateur
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        results_layout.addWidget(separator)
        
        # Détails des résultats
        details_group = QGroupBox("Détails de la Solution")
        details_layout = QVBoxLayout()
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setFont(QFont("Consolas", 10))
        details_layout.addWidget(self.results_text)
        details_group.setLayout(details_layout)
        results_layout.addWidget(details_group)
        
        # Table des flux
        table_group = QGroupBox("Flux par Lien")
        table_layout = QVBoxLayout()
        self.flow_table = QTableWidget()
        self.flow_table.setColumnCount(6)
        self.flow_table.setHorizontalHeaderLabels(["Source", "Dest.", "Flux", "Capacité", "Utilisation", "Coût"])
        self.flow_table.horizontalHeader().setStretchLastSection(True)
        table_layout.addWidget(self.flow_table)
        table_group.setLayout(table_layout)
        results_layout.addWidget(table_group)
        
        self.tabs.addTab(results_tab, "Résultats")
        
        # Tab 3: Chemins
        paths_tab = QWidget()
        paths_layout = QVBoxLayout(paths_tab)
        self.paths_text = QTextEdit()
        self.paths_text.setReadOnly(True)
        self.paths_text.setFont(QFont("Consolas", 10))
        paths_layout.addWidget(self.paths_text)
        self.tabs.addTab(paths_tab, "Chemins")
        
        right_layout.addWidget(self.tabs)
        
        # Ajouter les panels au splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([400, 1000])
        
        main_layout.addWidget(splitter)
        
        # Barre de statut
        self.status_frame = QFrame()
        self.status_frame.setObjectName("statusFrame")
        status_layout = QHBoxLayout(self.status_frame)
        self.status_label = QLabel("Prêt - Configurez votre réseau et cliquez sur RESOUDRE")
        self.status_label.setStyleSheet("color: #64748b; padding: 5px;")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        
        main_layout.addWidget(self.status_frame)
        
        # Générer un réseau initial
        self.generate_sample_network()
        
    def update_network_size(self):
        """Mise à jour de la taille du réseau"""
        # Cette méthode peut être utilisée pour des validations
        pass
        
    def add_edge_row(self):
        """Ajouter une ligne dans la table des arêtes"""
        row = self.edges_table.rowCount()
        self.edges_table.insertRow(row)
        
        # Valeurs par défaut
        num_nodes = self.nodes_spin.value()
        source = 0
        dest = min(1, num_nodes - 1)
        capacity = 100
        cost = 1.0
        latency = 10
        
        self.edges_table.setItem(row, 0, QTableWidgetItem(str(source)))
        self.edges_table.setItem(row, 1, QTableWidgetItem(str(dest)))
        self.edges_table.setItem(row, 2, QTableWidgetItem(str(capacity)))
        self.edges_table.setItem(row, 3, QTableWidgetItem(str(cost)))
        self.edges_table.setItem(row, 4, QTableWidgetItem(str(latency)))
        
    def remove_edge_row(self):
        """Supprimer la ligne sélectionnée"""
        current_row = self.edges_table.currentRow()
        if current_row >= 0:
            self.edges_table.removeRow(current_row)
            
    def generate_sample_network(self):
        """Générer un réseau d'exemple"""
        num_nodes = 6
        self.nodes_spin.setValue(num_nodes)
        self.edges_table.setRowCount(0)
        
        # Exemple de réseau maillé
        edges = [
            (0, 1, 150, 1.0, 5),
            (0, 2, 120, 1.5, 8),
            (1, 2, 100, 0.8, 3),
            (1, 3, 130, 1.2, 6),
            (2, 3, 110, 1.0, 5),
            (2, 4, 140, 2.0, 12),
            (3, 4, 120, 1.1, 4),
            (3, 5, 160, 0.9, 3),
            (4, 5, 150, 1.0, 5)
        ]
        
        # Remplir la table
        for idx, (source, dest, capacity, cost, latency) in enumerate(edges):
            self.edges_table.insertRow(idx)
            self.edges_table.setItem(idx, 0, QTableWidgetItem(str(source)))
            self.edges_table.setItem(idx, 1, QTableWidgetItem(str(dest)))
            self.edges_table.setItem(idx, 2, QTableWidgetItem(str(capacity)))
            self.edges_table.setItem(idx, 3, QTableWidgetItem(str(cost)))
            self.edges_table.setItem(idx, 4, QTableWidgetItem(str(latency)))
        
        # Visualiser le réseau
        self.visualize_network()
        
    def generate_random_network(self):
        """Générer un réseau aléatoire"""
        num_nodes = self.nodes_spin.value()
        self.edges_table.setRowCount(0)
        
        # Créer un graphe connecté
        edges = set()
        
        # S'assurer que chaque nœud est connecté (graphe connexe)
        for i in range(num_nodes - 1):
            edges.add((i, i + 1))
        
        # Ajouter des connexions supplémentaires
        num_extra_edges = min(num_nodes * 2, 15)
        for _ in range(num_extra_edges):
            source = np.random.randint(0, num_nodes)
            dest = np.random.randint(0, num_nodes)
            if source != dest:
                edges.add((source, dest) if source < dest else (dest, source))
        
        # Remplir la table
        for idx, (source, dest) in enumerate(sorted(edges)):
            self.edges_table.insertRow(idx)
            capacity = np.random.randint(50, 200)
            cost = round(np.random.uniform(0.5, 5.0), 2)
            latency = np.random.randint(5, 50)
            
            self.edges_table.setItem(idx, 0, QTableWidgetItem(str(source)))
            self.edges_table.setItem(idx, 1, QTableWidgetItem(str(dest)))
            self.edges_table.setItem(idx, 2, QTableWidgetItem(str(capacity)))
            self.edges_table.setItem(idx, 3, QTableWidgetItem(str(cost)))
            self.edges_table.setItem(idx, 4, QTableWidgetItem(str(latency)))
        
        # Visualiser le réseau
        self.visualize_network()
        
    def get_edges_data(self):
        """Récupérer les données des arêtes depuis la table"""
        edges = []
        for row in range(self.edges_table.rowCount()):
            try:
                source = int(self.edges_table.item(row, 0).text())
                dest = int(self.edges_table.item(row, 1).text())
                capacity = float(self.edges_table.item(row, 2).text())
                cost = float(self.edges_table.item(row, 3).text())
                latency = float(self.edges_table.item(row, 4).text())
                edges.append((source, dest, capacity, cost, latency))
            except (ValueError, AttributeError) as e:
                QMessageBox.warning(self, "Erreur", 
                                  f"Données invalides à la ligne {row + 1}: {e}")
                return None
        return edges
    
    def visualize_network(self):
        """Visualiser le réseau sans solution"""
        edges = self.get_edges_data()
        if edges:
            num_nodes = self.nodes_spin.value()
            self.network_canvas.plot_network(num_nodes, edges)
            self.status_label.setText(f"Réseau configuré: {num_nodes} nœuds, {len(edges)} arêtes")
    
    def solve_optimization(self):
        """Lancer l'optimisation"""
        # Récupérer les données
        edges = self.get_edges_data()
        if not edges:
            QMessageBox.warning(self, "Erreur", "Aucune arête définie dans le réseau.")
            return
        
        num_nodes = self.nodes_spin.value()
        demand = self.demand_spin.value()
        objective = self.objective_combo.currentIndex()
        use_reliability = self.reliability_check.isChecked()
        use_balance = self.balance_check.isChecked()
        
        # Vérifier que la demande est raisonnable
        total_capacity = sum(edge[2] for edge in edges)
        if demand > total_capacity:
            reply = QMessageBox.question(self, "Attention", 
                f"Demande ({demand}) supérieure à la capacité totale ({total_capacity:.1f}).\n"
                f"Voulez-vous continuer quand même?",
                QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
        
        # Créer l'optimiseur
        self.optimizer = NetworkOptimizer(num_nodes, edges, demand, 
                                         objective, use_reliability, use_balance)
        
        # Désactiver les boutons
        self.solve_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Optimisation en cours...")
        
        # Lancer l'optimisation dans un thread séparé
        self.opt_thread = OptimizationThread(self.optimizer)
        self.opt_thread.finished.connect(self.on_optimization_finished)
        self.opt_thread.error.connect(self.on_optimization_error)
        self.opt_thread.progress.connect(self.progress_bar.setValue)
        self.opt_thread.start()
        
    def on_optimization_finished(self, results):
        """Callback quand l'optimisation est terminée"""
        self.solve_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if results['status'] == 'optimal' or results['status'] == 'simulated':
            self.display_results(results)
        else:
            QMessageBox.warning(self, "Attention", 
                              f"Statut: {results['status']}\n{results.get('message', '')}")
            self.status_label.setText(f"Échec: {results['status']}")
    
    def on_optimization_error(self, error_msg):
        """Callback en cas d'erreur"""
        self.solve_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        QMessageBox.critical(self, "Erreur", f"Erreur d'optimisation:\n{error_msg}")
        self.status_label.setText("Erreur lors de l'optimisation")
        
    def display_results(self, results):
        """Afficher les résultats"""
        # Mettre à jour les cartes de métriques
        self.cost_card.layout().itemAt(1).widget().setText(f"{results['total_cost']:.2f}")
        self.latency_card.layout().itemAt(1).widget().setText(f"{results['avg_latency']:.2f}")
        self.flow_card.layout().itemAt(1).widget().setText(f"{results['total_flow']:.2f}")
        self.utilization_card.layout().itemAt(1).widget().setText(f"{results['avg_utilization']:.1%}")
        
        # Texte des résultats
        status_text = "SIMULÉ" if results['status'] == 'simulated' else "OPTIMAL"
        
        result_text = f"""
╔══════════════════════════════════════════════════════════════╗
║            RÉSULTATS DE L'OPTIMISATION ({status_text})           ║
╚══════════════════════════════════════════════════════════════╝

STATISTIQUES GÉNÉRALES
{'─' * 60}
• Statut: {results['status'].upper()}
• Temps de calcul: {results['solve_time']:.3f} secondes
• Type d'objectif: {self.objective_combo.currentText()}

COÛT ET PERFORMANCE
{'─' * 60}
• Coût total: {results['total_cost']:.2f} unités monétaires
• Latence moyenne: {results['avg_latency']:.2f} ms
• Utilisation moyenne: {results['avg_utilization']:.1%}

UTILISATION DU RÉSEAU
{'─' * 60}
• Flux total acheminé: {results['total_flow']:.2f} unités
• Nombre de liens actifs: {results['active_links']}
• Capacité utilisée: {results['total_capacity_used']:.2f} / {results['total_capacity']:.2f}
"""
        
        self.results_text.setText(result_text)
        
        # Table des flux
        self.flow_table.setRowCount(0)
        row = 0
        edges_data = self.get_edges_data()
        
        for (source, dest), flow in results['flows'].items():
            if flow > 0.01:
                self.flow_table.insertRow(row)
                
                # Trouver les informations de l'arête
                capacity = cost = 0
                for edge in edges_data:
                    if edge[0] == source and edge[1] == dest:
                        capacity, cost = edge[2], edge[3]
                        break
                
                utilization = flow / capacity if capacity > 0 else 0
                total_cost = flow * cost
                
                self.flow_table.setItem(row, 0, QTableWidgetItem(str(source)))
                self.flow_table.setItem(row, 1, QTableWidgetItem(str(dest)))
                self.flow_table.setItem(row, 2, QTableWidgetItem(f"{flow:.2f}"))
                self.flow_table.setItem(row, 3, QTableWidgetItem(f"{capacity:.0f}"))
                self.flow_table.setItem(row, 4, QTableWidgetItem(f"{utilization:.1%}"))
                self.flow_table.setItem(row, 5, QTableWidgetItem(f"{total_cost:.2f}"))
                row += 1
        
        # Chemins principaux
        paths_text = "CHEMINS PRINCIPAUX UTILISÉS\n" + "═" * 60 + "\n\n"
        for i, path in enumerate(results.get('main_paths', []), 1):
            paths_text += f"Chemin {i}:\n"
            paths_text += f"  {path}\n\n"
        
        self.paths_text.setText(paths_text)
        
        # Visualisation du réseau avec la solution
        num_nodes = self.nodes_spin.value()
        edges = self.get_edges_data()
        if edges:
            self.network_canvas.plot_network(num_nodes, edges, results['flows'])
        
        # Passer à l'onglet visualisation
        self.tabs.setCurrentIndex(0)
        
        # Mettre à jour le statut
        mode = " (simulation)" if results['status'] == 'simulated' else ""
        self.status_label.setText(f"Optimisation terminée{mode} | Coût: {results['total_cost']:.2f} | Latence: {results['avg_latency']:.2f}ms")
        
    def clear_results(self):
        """Réinitialiser les résultats"""
        reply = QMessageBox.question(self, "Confirmation",
                                   "Voulez-vous vraiment réinitialiser tous les résultats?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            # Réinitialiser les cartes de métriques
            self.cost_card.layout().itemAt(1).widget().setText("0.00")
            self.latency_card.layout().itemAt(1).widget().setText("0.00")
            self.flow_card.layout().itemAt(1).widget().setText("0.00")
            self.utilization_card.layout().itemAt(1).widget().setText("0.00%")
            
            # Effacer les textes
            self.results_text.clear()
            self.paths_text.clear()
            self.flow_table.setRowCount(0)
            
            # Réinitialiser la visualisation
            self.visualize_network()
            
            self.status_label.setText("Réseau réinitialisé - Prêt pour une nouvelle optimisation")
            
            QMessageBox.information(self, "Succès", "Tous les résultats ont été réinitialisés.")

# ============================================================================
# MODULE 6: FONCTION PRINCIPALE
# ============================================================================

def main():
    """Fonction principale pour lancer l'application"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Afficher un message de démarrage
    print("="*70)
    print("PROJET RECHERCHE OPÉRATIONNELLE - INSAT 2024/2025")
    print("Optimisation du Routage de Données dans un Réseau")
    print("="*70)
    print("\nInterface modernisée avec:")
    print("   • Design responsive avec splitter")
    print("   • Cartes de métriques en temps réel")
    print("   • Visualisation améliorée du réseau")
    print("   • Interface utilisateur intuitive")
    print("="*70)
    
    # Créer et afficher la fenêtre principale
    window = MainWindow()
    window.show()
    
    print("\n✓ Application démarrée avec succès!")
    print("\nUtilisation:")
    print("   1. Ajustez les paramètres du réseau dans le panneau gauche")
    print("   2. Gérez les arêtes (liens) du réseau")
    print("   3. Cliquez 'RESOUDRE' pour lancer l'optimisation")
    print("   4. Explorez les résultats dans les 3 onglets")
    print("="*70)
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()