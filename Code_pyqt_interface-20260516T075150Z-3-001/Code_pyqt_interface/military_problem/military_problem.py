"""
Système d'Ordonnancement Militaire avec Simulation en Temps Réel
Architecture moderne avec PyQt6 et design cohérent
"""

import sys
import ast
import time
from typing import Dict, List, Tuple, Any, Optional
from gurobipy import Model, GRB, quicksum

from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QGroupBox,
    QMessageBox, QSlider, QFrame, QHeaderView
)

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import numpy as np

# =========================
# Styles et Configuration
# =========================
COLORS = {
    'primary': '#3b82f6',
    'primary_hover': '#2563eb',
    'secondary': '#10b981',
    'secondary_hover': '#059669',
    'warning': '#f59e0b',
    'warning_hover': '#d97706',
    'danger': '#ef4444',
    'danger_hover': '#dc2626',
    'success': '#22c55e',
    'success_hover': '#16a34a',
    'surface': '#ffffff',
    'surface2': '#f8fafc',
    'border': '#e2e8f0',
    'text': '#1e293b',
    'text_secondary': '#475569',
}

GLOBAL_STYLE = f"""
    QMainWindow, QWidget {{
        background-color: {COLORS['surface2']};
        color: {COLORS['text']};
        font-family: 'Segoe UI', Arial, sans-serif;
    }}
    
    QGroupBox {{
        background-color: {COLORS['surface']};
        border: 2px solid {COLORS['border']};
        border-radius: 10px;
        margin-top: 10px;
        padding-top: 15px;
        font-weight: bold;
        color: {COLORS['text']};
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 15px;
        padding: 0 10px 0 10px;
        color: {COLORS['primary']};
    }}
    
    QTableWidget {{
        background-color: {COLORS['surface']};
        border: 1px solid {COLORS['border']};
        border-radius: 8px;
        gridline-color: {COLORS['border']};
        font-size: 12px;
    }}
    
    QTableWidget::item {{
        padding: 6px;
        border-bottom: 1px solid {COLORS['border']};
    }}
    
    QTableWidget::item:selected {{
        background-color: {COLORS['primary']};
        color: white;
    }}
    
    QHeaderView::section {{
        background-color: {COLORS['surface2']};
        padding: 8px;
        border: 1px solid {COLORS['border']};
        font-weight: bold;
        color: {COLORS['text']};
    }}
    
    QPushButton {{
        background-color: {COLORS['primary']};
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: bold;
        font-size: 13px;
        min-height: 40px;
    }}
    
    QPushButton:hover {{
        background-color: {COLORS['primary_hover']};
    }}
    
    QPushButton:pressed {{
        background-color: {COLORS['primary']};
    }}
    
    QPushButton:disabled {{
        background-color: {COLORS['border']};
        color: {COLORS['text_secondary']};
    }}
    
    QLabel {{
        color: {COLORS['text']};
        font-size: 13px;
    }}
    
    QSlider::groove:horizontal {{
        border: 1px solid {COLORS['border']};
        height: 8px;
        background: {COLORS['surface']};
        border-radius: 4px;
    }}
    
    QSlider::handle:horizontal {{
        background: {COLORS['primary']};
        border: 2px solid white;
        width: 20px;
        height: 20px;
        margin: -8px 0;
        border-radius: 10px;
    }}
"""

# =========================
# Composants Personnalisés
# =========================
class ModernButton(QPushButton):
    def __init__(self, text, color=COLORS['primary'], hover_color=COLORS['primary_hover']):
        super().__init__(text)
        self.color = color
        self.hover_color = hover_color
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.color};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
                min-height: 40px;
            }}
            QPushButton:hover {{
                background-color: {self.hover_color};
            }}
        """)

# =========================
# Thread d'Optimisation
# =========================
class OptimizeThread(QThread):
    finished_signal = pyqtSignal(dict, float)
    error_signal = pyqtSignal(str)
    
    def __init__(self, missions, resources, horizon=24):
        super().__init__()
        self.missions = missions
        self.resources = resources
        self.horizon = horizon
    
    def run(self):
        try:
            schedule, objVal = self.optimize(self.missions, self.resources, self.horizon)
            self.finished_signal.emit(schedule, objVal)
        except Exception as e:
            self.error_signal.emit(str(e))
    
    def optimize(self, missions, resources, horizon=24):
        model = Model("MilitaryAssignment")
        model.Params.OutputFlag = 0
        
        # Variables
        x = {}
        for m in missions:
            dur = missions[m]["dur"]
            x[m] = {}
            for t in range(max(0, horizon - dur + 1)):
                x[m][t] = model.addVar(vtype=GRB.BINARY, name=f"x_{m}_{t}")
        model.update()
        
        # Contraintes ressources
        for r in resources:
            for t in range(horizon):
                expr = quicksum(
                    x[m][s] * missions[m]["req"].get(r, 0)
                    for m in missions
                    for s in range(max(0, t - missions[m]["dur"] + 1), min(t + 1, horizon - missions[m]["dur"] + 1))
                )
                model.addConstr(expr <= resources[r], name=f"res_{r}_t{t}")
        
        # Contraintes deadlines
        for m in missions:
            dur = missions[m]["dur"]
            deadline = missions[m].get("deadline", horizon)
            for t in x[m]:
                if t + dur > deadline:
                    model.addConstr(x[m][t] == 0, name=f"dead_{m}_{t}")
        
        # Chaque mission au plus une fois
        for m in missions:
            model.addConstr(quicksum(x[m][t] for t in x[m]) <= 1, name=f"once_{m}")
        
        # Objectif
        priority_obj = quicksum(x[m][t] * missions[m]["priority"] for m in missions for t in x[m])
        model.setObjective(priority_obj, GRB.MAXIMIZE)
        
        model.optimize()
        
        if model.status not in (GRB.OPTIMAL, GRB.TIME_LIMIT, GRB.SUBOPTIMAL):
            raise RuntimeError(f"Gurobi n'a pas trouvé de solution (status {model.status}).")
        
        # Extraire solution
        schedule = {}
        for m in missions:
            schedule[m] = None
            for t in x[m]:
                if x[m][t].X > 0.5:
                    schedule[m] = int(t)
        
        objVal = model.ObjVal if model.SolCount > 0 else 0.0
        return schedule, objVal

# =========================
# Thread de Simulation
# =========================
class SimulationThread(QThread):
    update_signal = pyqtSignal(int, dict, dict)
    finished_signal = pyqtSignal()
    
    def __init__(self, schedule, missions, resources, horizon=24, speed=1.0):
        super().__init__()
        self.schedule = schedule
        self.missions = missions
        self.resources = resources
        self.horizon = horizon
        self.speed = speed
        self.is_running = True
    
    def run(self):
        for current_hour in range(self.horizon + 1):
            if not self.is_running:
                break
            
            # Déterminer les missions actives
            active_missions = {}
            resource_usage = {r: 0 for r in self.resources}
            
            for mission, start_time in self.schedule.items():
                if start_time is not None:
                    dur = self.missions[mission]["dur"]
                    if start_time <= current_hour < start_time + dur:
                        active_missions[mission] = {
                            "progress": current_hour - start_time,
                            "total": dur,
                            "resources": self.missions[mission]["req"]
                        }
                        for resource, amount in self.missions[mission]["req"].items():
                            if resource in resource_usage:
                                resource_usage[resource] += amount
            
            self.update_signal.emit(current_hour, active_missions, resource_usage)
            time.sleep(1.0 / self.speed)
        
        self.finished_signal.emit()
    
    def stop(self):
        self.is_running = False
    
    def set_speed(self, speed):
        self.speed = speed

# =========================
# Canvas de Visualisation
# =========================
class EnhancedCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.fig = plt.figure(figsize=(12, 8), facecolor=COLORS['surface2'])
        self.ax1 = self.fig.add_subplot(211)
        self.ax2 = self.fig.add_subplot(212)
        super().__init__(self.fig)
        self.setParent(parent)
        self.fig.tight_layout()

# =========================
# Page d'Ordonnancement
# =========================
class SchedulePage(QWidget):
    def __init__(self):
        super().__init__()
        self.horizon = 24
        self.current_schedule = None
        self.missions_data = {}
        self.resources_data = {}
        self.simulation_thread = None
        self.is_simulating = False
        
        self.init_ui()
    
    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)
        
        # Panel gauche - Contrôles
        left_panel = QWidget()
        left_panel.setMaximumWidth(500)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(15)
        
        # Section Missions
        missions_group = QGroupBox("Missions")
        missions_layout = QVBoxLayout()
        
        self.missions_table = QTableWidget()
        self.missions_table.setColumnCount(6)
        self.missions_table.setHorizontalHeaderLabels(["ID", "Durée", "Priorité", "Deadline", "Ressources", "Fenêtre"])
        self.missions_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        missions_layout.addWidget(self.missions_table)
        
        mission_btns = QHBoxLayout()
        add_btn = ModernButton("+ Ajouter", COLORS['success'])
        del_btn = ModernButton("× Supprimer", COLORS['danger'])
        example_btn = ModernButton("Exemple", COLORS['warning'])
        add_btn.clicked.connect(self.add_mission_row)
        del_btn.clicked.connect(self.delete_mission_row)
        example_btn.clicked.connect(self.load_example_data)
        mission_btns.addWidget(add_btn)
        mission_btns.addWidget(del_btn)
        mission_btns.addWidget(example_btn)
        missions_layout.addLayout(mission_btns)
        
        missions_group.setLayout(missions_layout)
        left_layout.addWidget(missions_group)
        
        # Section Ressources
        resources_group = QGroupBox("Ressources")
        resources_layout = QVBoxLayout()
        
        self.resources_table = QTableWidget()
        self.resources_table.setColumnCount(2)
        self.resources_table.setHorizontalHeaderLabels(["Ressource", "Quantité"])
        self.resources_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        resources_layout.addWidget(self.resources_table)
        
        resources_group.setLayout(resources_layout)
        left_layout.addWidget(resources_group)
        
        # Section Contrôles
        controls_group = QGroupBox("Contrôles")
        controls_layout = QVBoxLayout()
        
        # Contrôle de vitesse
        speed_layout = QHBoxLayout()
        speed_label = QLabel("Vitesse de simulation:")
        speed_label.setStyleSheet("font-weight: bold;")
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(1, 10)
        self.speed_slider.setValue(5)
        self.speed_label = QLabel("Moyenne")
        self.speed_slider.valueChanged.connect(self.update_speed_label)
        speed_layout.addWidget(speed_label)
        speed_layout.addWidget(self.speed_slider)
        speed_layout.addWidget(self.speed_label)
        controls_layout.addLayout(speed_layout)
        
        # Boutons simulation
        sim_btns = QHBoxLayout()
        self.sim_btn = ModernButton("Démarrer Simulation", COLORS['success'])
        self.sim_btn.clicked.connect(self.toggle_simulation)
        self.reset_btn = ModernButton("Réinitialiser", COLORS['secondary'])
        self.reset_btn.clicked.connect(self.reset_simulation)
        sim_btns.addWidget(self.sim_btn)
        sim_btns.addWidget(self.reset_btn)
        controls_layout.addLayout(sim_btns)
        
        # Heure actuelle
        self.current_hour_label = QLabel("Heure actuelle: --:00")
        self.current_hour_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #1e293b;
            padding: 10px;
            background-color: #f1f5f9;
            border-radius: 8px;
            border: 2px solid #e2e8f0;
        """)
        controls_layout.addWidget(self.current_hour_label)
        
        # Missions actives
        self.active_missions_label = QLabel("Missions actives: Aucune")
        self.active_missions_label.setStyleSheet("font-size: 14px; color: #475569;")
        controls_layout.addWidget(self.active_missions_label)
        
        controls_group.setLayout(controls_layout)
        left_layout.addWidget(controls_group)
        
        # Bouton d'optimisation
        self.optimize_btn = ModernButton("OPTIMISER L'ORDONNANCEMENT", COLORS['primary'])
        self.optimize_btn.clicked.connect(self.launch_optimization)
        self.optimize_btn.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            padding: 15px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                        stop:0 #3b82f6, stop:1 #8b5cf6);
        """)
        left_layout.addWidget(self.optimize_btn)
        
        # Panel droit - Visualisation
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Canvas de visualisation
        self.canvas = EnhancedCanvas(self)
        right_layout.addWidget(self.canvas)
        
        # Ajouter les panels au layout principal
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        self.setLayout(main_layout)
        
        # Charger les données d'exemple
        self.load_example_data()
    
    def update_speed_label(self, value):
        speeds = ["Très lente", "Lente", "Moyenne", "Rapide", "Très rapide"]
        index = min(int(value / 2), 4)
        self.speed_label.setText(speeds[index])
    
    def load_example_data(self):
        default_missions = {
            "M1": {"dur": 6, "priority": 3, "deadline": 24, "req": {"soldats":10, "drones":2}},
            "M2": {"dur": 4, "priority": 2, "deadline": 12, "req": {"soldats":5, "véhicules":1}},
            "M3": {"dur": 8, "priority": 1, "deadline": 20, "req": {"soldats":8, "hélicoptères":1, "médecins":1}},
            "M4": {"dur": 5, "priority": 2, "deadline": 18, "req": {"soldats":6, "drones":1}},
            "M5": {"dur": 3, "priority": 4, "deadline": 10, "req": {"soldats":4, "véhicules":1, "médecins":1}}
        }
        
        default_resources = {
            "soldats": 25,
            "drones": 4,
            "véhicules": 3,
            "hélicoptères": 2,
            "médecins": 2
        }
        
        self.missions_table.setRowCount(0)
        for m_id, data in default_missions.items():
            row = self.missions_table.rowCount()
            self.missions_table.insertRow(row)
            self.missions_table.setItem(row, 0, QTableWidgetItem(m_id))
            self.missions_table.setItem(row, 1, QTableWidgetItem(str(data["dur"])))
            self.missions_table.setItem(row, 2, QTableWidgetItem(str(data["priority"])))
            self.missions_table.setItem(row, 3, QTableWidgetItem(str(data["deadline"])))
            self.missions_table.setItem(row, 4, QTableWidgetItem(str(data["req"])))
            self.missions_table.setItem(row, 5, QTableWidgetItem(str((0, self.horizon))))
        
        self.resources_table.setRowCount(0)
        for resource, quantity in default_resources.items():
            row = self.resources_table.rowCount()
            self.resources_table.insertRow(row)
            self.resources_table.setItem(row, 0, QTableWidgetItem(resource))
            self.resources_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
    
    def add_mission_row(self):
        row = self.missions_table.rowCount()
        self.missions_table.insertRow(row)
        self.missions_table.setItem(row, 0, QTableWidgetItem(f"M{row+1}"))
        self.missions_table.setItem(row, 1, QTableWidgetItem("1"))
        self.missions_table.setItem(row, 2, QTableWidgetItem("1"))
        self.missions_table.setItem(row, 3, QTableWidgetItem(str(self.horizon)))
        self.missions_table.setItem(row, 4, QTableWidgetItem(str({"soldats":1})))
        self.missions_table.setItem(row, 5, QTableWidgetItem(str((0, self.horizon))))
    
    def delete_mission_row(self):
        row = self.missions_table.currentRow()
        if row >= 0:
            self.missions_table.removeRow(row)
    
    def read_data(self):
        missions = {}
        for r in range(self.missions_table.rowCount()):
            m_id = self.missions_table.item(r, 0).text().strip()
            try:
                missions[m_id] = {
                    "dur": int(self.missions_table.item(r, 1).text()),
                    "priority": float(self.missions_table.item(r, 2).text()),
                    "deadline": int(self.missions_table.item(r, 3).text()),
                    "req": ast.literal_eval(self.missions_table.item(r, 4).text()),
                    "priority_window": ast.literal_eval(self.missions_table.item(r, 5).text())
                }
            except:
                QMessageBox.warning(self, "Erreur", f"Format invalide pour la mission {m_id}")
                return {}, {}
        
        resources = {}
        for r in range(self.resources_table.rowCount()):
            key = self.resources_table.item(r, 0).text().strip()
            try:
                val = int(self.resources_table.item(r, 1).text())
                resources[key] = val
            except:
                QMessageBox.warning(self, "Erreur", f"Quantité invalide pour {key}")
                return {}, {}
        
        return missions, resources
    
    def launch_optimization(self):
        try:
            missions, resources = self.read_data()
            if not missions or not resources:
                return
            
            self.optimize_btn.setEnabled(False)
            self.optimize_btn.setText("Optimisation en cours...")
            
            self.thread = OptimizeThread(missions, resources, self.horizon)
            self.thread.finished_signal.connect(self.on_optimization_finished)
            self.thread.error_signal.connect(self.on_optimization_error)
            self.thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur de données: {str(e)}")
            self.optimize_btn.setEnabled(True)
            self.optimize_btn.setText("OPTIMISER L'ORDONNANCEMENT")
    
    def on_optimization_error(self, msg):
        self.optimize_btn.setEnabled(True)
        self.optimize_btn.setText("OPTIMISER L'ORDONNANCEMENT")
        QMessageBox.critical(self, "Erreur d'optimisation", msg)
    
    def on_optimization_finished(self, schedule, objVal):
        self.optimize_btn.setEnabled(True)
        self.optimize_btn.setText("OPTIMISER L'ORDONNANCEMENT")
        
        self.current_schedule = schedule
        self.missions_data, self.resources_data = self.read_data()
        
        # Afficher les résultats
        scheduled = [m for m, t in schedule.items() if t is not None]
        
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Optimisation réussie!")
        msg.setText(f"**Optimisation terminée avec succès!**\n\n"
                   f"**Valeur objectif:** {objVal:.2f}\n"
                   f"**Missions programmées:** {len(scheduled)}/{len(schedule)}\n"
                   f"**Priorité totale maximisée!**")
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
        
        # Dessiner le planning
        self.draw_schedule(schedule)
    
    def draw_schedule(self, schedule):
        ax1, ax2 = self.canvas.ax1, self.canvas.ax2
        ax1.clear()
        ax2.clear()
        
        # Style des axes
        for ax in [ax1, ax2]:
            ax.set_facecolor(COLORS['surface'])
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['left'].set_color(COLORS['border'])
            ax.spines['bottom'].set_color(COLORS['border'])
        
        # Diagramme de Gantt
        missions = list(schedule.keys())
        colors = plt.cm.Set3(np.linspace(0, 1, len(missions)))
        
        for i, mission in enumerate(missions):
            start_time = schedule[mission]
            if start_time is not None and mission in self.missions_data:
                duration = self.missions_data[mission]["dur"]
                priority = self.missions_data[mission]["priority"]
                
                # Barre de mission
                rect = patches.Rectangle((start_time, i-0.4), duration, 0.8,
                                       facecolor=colors[i], alpha=0.8,
                                       edgecolor='black', linewidth=1.5)
                ax1.add_patch(rect)
                
                # Texte au centre
                ax1.text(start_time + duration/2, i,
                        f"{mission}\n({priority:.1f})",
                        ha='center', va='center',
                        fontsize=9, fontweight='bold', color='white')
            else:
                # Mission non planifiée
                ax1.text(0.5, i, f"{mission} (Non planifiée)",
                        ha='left', va='center',
                        color='#dc2626', style='italic', fontsize=10)
        
        # Configuration du graphique supérieur
        ax1.set_xlabel("Heure", fontsize=11, fontweight='bold', color=COLORS['text'])
        ax1.set_ylabel("Missions", fontsize=11, fontweight='bold', color=COLORS['text'])
        ax1.set_title("Ordonnancement des Missions", fontsize=14, fontweight='bold', color=COLORS['primary'])
        ax1.set_yticks(range(len(missions)))
        ax1.set_yticklabels(missions)
        ax1.set_xlim(0, self.horizon)
        ax1.set_ylim(-0.5, len(missions) - 0.5)
        ax1.grid(True, alpha=0.2, linestyle='--')
        
        # Graphique d'utilisation des ressources
        if schedule:
            resources = list(self.resources_data.keys())
            peak_usage = []
            
            for resource in resources:
                max_used = 0
                for hour in range(self.horizon + 1):
                    used = 0
                    for mission, start in schedule.items():
                        if start is not None:
                            dur = self.missions_data[mission]["dur"]
                            if start <= hour < start + dur:
                                used += self.missions_data[mission]["req"].get(resource, 0)
                    max_used = max(max_used, used)
                
                peak_usage.append(max_used)
            
            bars = ax2.bar(resources, peak_usage, color='#3b82f6', alpha=0.7, edgecolor='white', linewidth=2)
            ax2.bar(resources, list(self.resources_data.values()), 
                   color='none', edgecolor='#ef4444', linewidth=2, linestyle='--', alpha=0.5)
            
            for i, (bar, max_avail) in enumerate(zip(bars, self.resources_data.values())):
                height = bar.get_height()
                percentage = (height / max_avail * 100) if max_avail > 0 else 0
                color = '#22c55e' if percentage < 70 else '#f59e0b' if percentage < 90 else '#ef4444'
                ax2.text(i, height + 0.1, f"{height}/{max_avail}\n({percentage:.0f}%)",
                        ha='center', va='bottom', fontsize=8, color=color, fontweight='bold')
        
        ax2.set_xlabel("Ressources", fontsize=11, fontweight='bold', color=COLORS['text'])
        ax2.set_ylabel("Utilisation maximale", fontsize=11, fontweight='bold', color=COLORS['text'])
        ax2.set_title("Utilisation des Ressources (Pic)", fontsize=14, fontweight='bold', color=COLORS['warning'])
        ax2.set_xticklabels(resources, rotation=45, ha='right')
        ax2.grid(True, alpha=0.2, linestyle='--')
        
        self.canvas.fig.tight_layout()
        self.canvas.draw()
    
    def toggle_simulation(self):
        if not self.current_schedule:
            QMessageBox.warning(self, "Avertissement",
                              "Veuillez d'abord optimiser pour obtenir un ordonnancement!")
            return
        
        if not self.is_simulating:
            # Démarrer la simulation
            self.is_simulating = True
            self.sim_btn.setText("Pause Simulation")
            self.sim_btn.setStyleSheet(f"""
                background-color: {COLORS['warning']};
                font-weight: bold;
                padding: 12px;
            """)
            
            # Démarrer le thread de simulation
            speed = self.speed_slider.value()
            self.simulation_thread = SimulationThread(
                self.current_schedule,
                self.missions_data,
                self.resources_data,
                self.horizon,
                speed
            )
            self.simulation_thread.update_signal.connect(self.update_simulation)
            self.simulation_thread.finished_signal.connect(self.simulation_finished)
            self.simulation_thread.start()
            
        else:
            # Arrêter la simulation
            self.is_simulating = False
            self.sim_btn.setText("Démarrer Simulation")
            self.sim_btn.setStyleSheet(f"""
                background-color: {COLORS['success']};
                font-weight: bold;
                padding: 12px;
            """)
            if self.simulation_thread:
                self.simulation_thread.stop()
    
    def reset_simulation(self):
        if self.simulation_thread:
            self.simulation_thread.stop()
            self.simulation_thread = None
        
        self.is_simulating = False
        self.sim_btn.setText("Démarrer Simulation")
        self.sim_btn.setStyleSheet(f"background-color: {COLORS['success']};")
        self.current_hour_label.setText("Heure actuelle: --:00")
        self.active_missions_label.setText("Missions actives: Aucune")
        
        # Redessiner le planning original
        if self.current_schedule:
            self.draw_schedule(self.current_schedule)
    
    def update_simulation(self, current_hour, active_missions, resource_usage):
        """Mettre à jour l'interface pendant la simulation"""
        # Mettre à jour l'heure actuelle
        self.current_hour_label.setText(f"Heure actuelle: {current_hour:02d}:00")
        
        # Mettre à jour les missions actives
        if active_missions:
            active_text = f"Missions actives ({len(active_missions)}): "
            active_text += ", ".join([f"{m} ({info['progress']+1}/{info['total']}h)" 
                                     for m, info in active_missions.items()])
            self.active_missions_label.setText(active_text)
        else:
            self.active_missions_label.setText("Missions actives: Aucune")
        
        # Mettre à jour la visualisation avec les données de resource_usage
        self.update_visualization(current_hour, active_missions, resource_usage)
    
    def update_visualization(self, current_hour, active_missions, resource_usage):
        """Mettre à jour les graphiques pendant la simulation"""
        ax1, ax2 = self.canvas.ax1, self.canvas.ax2
        
        # Effacer la ligne d'heure précédente
        if hasattr(ax1, 'current_line'):
            ax1.current_line.remove()
        
        # Ajouter la ligne d'heure actuelle
        ax1.current_line = ax1.axvline(x=current_hour, color='#ef4444', 
                                      linestyle='--', linewidth=2, alpha=0.7)
        
        # Mettre à jour l'utilisation des ressources (graphique du bas)
        ax2.clear()
        ax2.set_facecolor(COLORS['surface'])
        
        if resource_usage:
            resources = list(self.resources_data.keys())
            current_usage = [resource_usage.get(r, 0) for r in resources]
            max_available = [self.resources_data.get(r, 0) for r in resources]
            
            x = np.arange(len(resources))
            width = 0.35
            
            bars1 = ax2.bar(x - width/2, current_usage, width, 
                          label='Utilisation actuelle', color='#3b82f6', alpha=0.8)
            bars2 = ax2.bar(x + width/2, max_available, width,
                          label='Disponible', color='#94a3b8', alpha=0.3)
            
            ax2.set_xlabel("Ressources", fontsize=11, fontweight='bold', color=COLORS['text'])
            ax2.set_ylabel("Quantité", fontsize=11, fontweight='bold', color=COLORS['text'])
            ax2.set_title(f"Utilisation des Ressources à H+{current_hour}", 
                         fontsize=13, fontweight='bold', color=COLORS['warning'])
            ax2.set_xticks(x)
            ax2.set_xticklabels(resources, rotation=45, ha='right')
            ax2.legend()
            
            # Ajouter les valeurs
            for i, (used, avail) in enumerate(zip(current_usage, max_available)):
                ax2.text(i - width/2, used + 0.1, str(used),
                        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#1e293b')
                ax2.text(i + width/2, avail + 0.1, str(avail),
                        ha='center', va='bottom', fontsize=9, fontweight='bold', color='#64748b')
        else:
            ax2.text(0.5, 0.5, "Aucune mission active",
                    ha='center', va='center', transform=ax2.transAxes,
                    fontsize=12, style='italic', color=COLORS['text_secondary'])
            ax2.set_title(f"Utilisation des Ressources à H+{current_hour}", 
                         fontsize=13, fontweight='bold', color=COLORS['warning'])
        
        ax2.grid(True, alpha=0.2, linestyle='--')
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        
        self.canvas.fig.tight_layout()
        self.canvas.draw()
    
    def simulation_finished(self):
        self.is_simulating = False
        self.sim_btn.setText("Démarrer Simulation")
        self.sim_btn.setStyleSheet(f"background-color: {COLORS['success']};")
        self.current_hour_label.setText("Heure actuelle: Simulation terminée ✓")
        
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Simulation terminée")
        msg.setText("**Simulation terminée avec succès!**\n\n"
                   "L'exécution complète des missions a été simulée.")
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

# =========================
# Fenêtre Principale
# =========================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Système d'Ordonnancement Militaire - RO")
        self.setMinimumSize(1400, 900)
        self.setStyleSheet(GLOBAL_STYLE)
        
        self.setup_ui()
    
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Barre supérieure
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)
        
        # Page d'ordonnancement (remplit tout l'espace)
        self.schedule_page = SchedulePage()
        main_layout.addWidget(self.schedule_page)
    
    def create_top_bar(self):
        bar = QWidget()
        bar.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS['surface']};
                border: 2px solid {COLORS['border']};
                border-radius: 12px;
                padding: 15px;
            }}
        """)
        
        layout = QHBoxLayout(bar)
        
        # Titre
        title = QLabel("ORDONNANCEMENT MILITAIRE - RECHERCHE OPÉRATIONNELLE")
        title.setStyleSheet(f"""
            font-size: 22px;
            font-weight: bold;
            color: {COLORS['primary']};
            padding: 5px;
        """)
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Bouton d'aide
        help_btn = ModernButton("Aide", COLORS['secondary'])
        help_btn.clicked.connect(self.show_help)
        layout.addWidget(help_btn)
        
        return bar
    
    def show_help(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Aide - Ordonnancement Militaire")
        msg.setText(
            "<h2>Guide d'utilisation</h2>"
            "<h3>Étapes :</h3>"
            "<ol>"
            "<li><b>Ajouter/Modifier les missions</b> dans le tableau</li>"
            "<li><b>Définir les ressources disponibles</b></li>"
            "<li><b>Cliquer sur OPTIMISER</b> pour trouver le meilleur planning</li>"
            "<li><b>Démarrer la simulation</b> pour visualiser l'exécution</li>"
            "</ol>"
            "<h3>Colonnes missions :</h3>"
            "<ul>"
            "<li><b>Durée :</b> Temps d'exécution en heures</li>"
            "<li><b>Priorité :</b> Importance de la mission</li>"
            "<li><b>Deadline :</b> Heure maximale de fin</li>"
            "<li><b>Ressources :</b> Besoins en format {'ressource': quantité}</li>"
            "</ul>"
        )
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

# =========================
# Point d'entrée
# =========================
def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()