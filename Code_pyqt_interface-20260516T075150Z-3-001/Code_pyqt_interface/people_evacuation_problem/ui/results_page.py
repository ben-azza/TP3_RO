"""
Page des résultats - Avec cartes, tableau des flux et analyse détaillée
CORRIGÉ: Affichage correct des statistiques dans les cartes
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, QFrame,
    QScrollArea, QGridLayout, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from ui.styles import COLORS
from network_graph import NetworkVisualizer, ResultsVisualizer


class StatCard(QFrame):
    """Carte de statistique simplifiée: description + valeur"""
    def __init__(self, title: str, value: str, color: str = None, parent=None):
        super().__init__(parent)
        self.color = color if color else COLORS['primary']
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['surface']};
                border: 2px solid {COLORS['border']};
                border-radius: 12px;
                padding: 18px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Description (titre)
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: 13px;
            font-weight: 700;
            color: {COLORS['text_secondary']};
            text-align: center;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Valeur en gras
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(f"""
            font-size: 38px;
            font-weight: bold;
            color: {self.color};
            text-align: center;
        """)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value_label)
    
    def set_value(self, value: str, color: str = None):
        """Met à jour la valeur et optionnellement la couleur"""
        self.value_label.setText(value)
        if color:
            self.value_label.setStyleSheet(f"""
                font-size: 38px;
                font-weight: bold;
                color: {color};
                text-align: center;
            """)


class ResultsPage(QWidget):
    """Page d'affichage complet des résultats"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.solution = None
        self.network_data = None
        
        # Créer les visualiseurs matplotlib
        self.network_viz = NetworkVisualizer()
        self.results_viz = ResultsVisualizer()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Zone scrollable
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: white;
            }}
        """)
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.stat_flow = StatCard("Flot Maximum", "0", COLORS['success'])
        self.stat_population = StatCard("Population Totale", "0", COLORS['primary'])
        self.stat_rate = StatCard("Taux d'Évacuation", "0%", COLORS['primary'])
        self.stat_saturated = StatCard("Arêtes Saturées", "0", COLORS['warning'])
        self.stat_time = StatCard("Temps Optimisé", "0s", COLORS['primary'])
        
        # Redimensionner les cartes - TAILLE ÉQUILIBRÉE
        for card in [self.stat_flow, self.stat_population, self.stat_rate, self.stat_saturated, self.stat_time]:
            card.setMaximumHeight(210)
            card.setMinimumHeight(190)
            card.setMinimumWidth(170)
        
        # Créer un conteneur pour les cartes
        stats_container = QWidget()
        stats_layout = QHBoxLayout(stats_container)
        stats_layout.setSpacing(15)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.addWidget(self.stat_flow)
        stats_layout.addWidget(self.stat_population)
        stats_layout.addWidget(self.stat_rate)
        stats_layout.addWidget(self.stat_saturated)
        stats_layout.addWidget(self.stat_time)
        
        content_layout.addWidget(stats_container)
        
        # Section Réseau avec Flux Optimaux
        network_group = QGroupBox("Réseau avec Flux Optimaux")
        network_layout = QVBoxLayout(network_group)
        
        self.info_label = QLabel("0 sources | 0 puits | 0 arêtes | 0 personnes à évacuer")
        self.info_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px;")
        network_layout.addWidget(self.info_label)
        
        # Utiliser le vrai canvas matplotlib
        self.network_canvas = self.network_viz.create_canvas()
        self.network_canvas.setMinimumHeight(500)
        network_layout.addWidget(self.network_canvas)
        network_group.setMinimumHeight(550)
        
        content_layout.addWidget(network_group)
        
        # Section Analyse Graphique
        analysis_group = QGroupBox("Analyse Graphique")
        analysis_layout = QVBoxLayout(analysis_group)
        
        # Utiliser le vrai canvas matplotlib
        self.analysis_canvas = self.results_viz.create_canvas()
        self.analysis_canvas.setMinimumHeight(450)
        analysis_layout.addWidget(self.analysis_canvas)
        analysis_group.setMinimumHeight(500)
        
        content_layout.addWidget(analysis_group)
        
        # Section Détails des Flux par Arête
        details_group = QGroupBox("Détails des Flux par Arête")
        details_layout = QVBoxLayout(details_group)
        
        self.flux_table = QTableWidget()
        self.flux_table.setColumnCount(5)
        self.flux_table.setHorizontalHeaderLabels([
            "Origine", "Destination", "Flux", "Capacité", "Utilisation"
        ])
        self.flux_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.flux_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: white;
                gridline-color: {COLORS['border']};
                border: 1px solid {COLORS['border']};
            }}
            QHeaderView::section {{
                background-color: {COLORS['primary']};
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
            QTableWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {COLORS['border']};
            }}
            QTableWidget::item:selected {{
                background-color: {COLORS['primary']};
                color: white;
            }}
        """)
        details_layout.addWidget(self.flux_table)
        
        content_layout.addWidget(details_group)
        
        # Section Analyse et Recommandations
        recomm_group = QGroupBox("Analyse et Recommandations")
        recomm_layout = QVBoxLayout(recomm_group)
        
        self.analysis_text = QLabel("Analyse détaillée apparaîtra après résolution...")
        self.analysis_text.setStyleSheet(f"""
            color: {COLORS['text_muted']};
            padding: 10px;
            background-color: {COLORS['surface']};
            border-radius: 8px;
            min-height: 200px;
        """)
        self.analysis_text.setWordWrap(True)
        self.analysis_text.setAlignment(Qt.AlignmentFlag.AlignTop)
        recomm_layout.addWidget(self.analysis_text)
        
        content_layout.addWidget(recomm_group)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        main_layout.addWidget(scroll)
    
    def display_results(self, solution: dict, network_data: dict):
        """Affiche les résultats complets"""
        self.solution = solution
        self.network_data = network_data
        
        if solution.get('status') == 'optimal':
            total_people = solution.get('total_people', 0)
            if total_people == 0:
                # Calculer depuis les sources si pas fourni
                total_people = sum(network_data.get('sources', {}).values())
            
            total_flow = solution.get('total_flow', 0)
            percentage = solution.get('percentage', 0)
            if percentage == 0 and total_people > 0:
                percentage = (total_flow / total_people) * 100
            
            total_time = solution.get('total_time', 0)
            max_time = network_data.get('max_time', 0)
            
            self.stat_flow.set_value(str(int(total_flow)), COLORS['success'])
            
            self.stat_population.set_value(str(int(total_people)), COLORS['primary'])
            
            # Couleur du taux selon le pourcentage
            if percentage >= 90:
                rate_color = COLORS['success']
            elif percentage >= 70:
                rate_color = COLORS['warning']
            else:
                rate_color = COLORS['danger']
            self.stat_rate.set_value(f"{percentage:.1f}%", rate_color)
            
            saturated = 0
            flow_values = solution.get('flow_values', {})
            for (u, v), flow in flow_values.items():
                # Trouver la capacité de cette arête
                for (eu, ev, cap, time) in network_data.get('edges', []):
                    if eu == u and ev == v:
                        if flow >= cap * 0.99:  # 99% ou plus = saturée
                            saturated += 1
                        break
            
            # Couleur selon le nombre d'arêtes saturées
            if saturated == 0:
                sat_color = COLORS['success']
            elif saturated <= 2:
                sat_color = COLORS['warning']
            else:
                sat_color = COLORS['danger']
            self.stat_saturated.set_value(str(saturated), sat_color)
            
            # Temps avec indication si respecté ou dépassé
            if total_time <= max_time:
                time_color = COLORS['success']
            else:
                time_color = COLORS['danger']
            self.stat_time.set_value(f"{int(total_time)}s", time_color)
            
            # Mettre à jour le label d'info
            num_sources = len(network_data.get('sources', {}))
            num_sinks = len(network_data.get('sinks', []))
            num_edges = len(network_data.get('edges', []))
            self.info_label.setText(
                f"{num_sources} sources | {num_sinks} puits | {num_edges} arêtes | {int(total_people)} personnes à évacuer"
            )
            
            # Dessiner le réseau avec les flux optimaux
            self.network_viz.draw_network(
                network_data.get('sources', {}),
                network_data.get('sinks', []),
                network_data.get('edges', []),
                solution,
                title="Réseau d'Évacuation - Flux Optimaux"
            )
            
            # Dessiner les graphiques d'analyse
            self.results_viz.draw_results(solution)
            
            # Remplir le tableau des flux
            self.populate_flux_table(solution, network_data)
            
            # Generer l'analyse
            self.generate_analysis(solution, network_data, saturated)
        else:
            self.show_error(solution.get('message', 'Une erreur est survenue.'))
    
    def populate_flux_table(self, solution: dict, network_data: dict):
        """Remplit le tableau des flux par arête"""
        self.flux_table.setRowCount(0)
        
        flow_values = solution.get('flow_values', {})
        edges = network_data.get('edges', [])
        
        for (origin, dest), flow in flow_values.items():
            if flow > 0:
                # Trouver la capacité
                capacity = 0
                for (u, v, c, t) in edges:
                    if u == origin and v == dest:
                        capacity = c
                        break
                
                utilization = (flow / capacity * 100) if capacity > 0 else 0
                
                row = self.flux_table.rowCount()
                self.flux_table.insertRow(row)
                
                self.flux_table.setItem(row, 0, QTableWidgetItem(str(origin)))
                self.flux_table.setItem(row, 1, QTableWidgetItem(str(dest)))
                self.flux_table.setItem(row, 2, QTableWidgetItem(str(int(flow))))
                self.flux_table.setItem(row, 3, QTableWidgetItem(str(capacity)))
                
                util_item = QTableWidgetItem(f"{utilization:.1f}%")
                util_item.setForeground(QColor(self.get_color_for_utilization(utilization)))
                self.flux_table.setItem(row, 4, util_item)
    
    def get_color_for_utilization(self, utilization: float) -> str:
        """Retourne une couleur selon l'utilisation"""
        if utilization >= 100:
            return COLORS['danger']
        elif utilization >= 75:
            return COLORS['warning']
        else:
            return COLORS['success']
    
    def generate_analysis(self, solution: dict, network_data: dict, saturated: int):
        """Genere le texte d'analyse"""
        total_people = solution.get('total_people', sum(network_data.get('sources', {}).values()))
        total_flow = solution.get('total_flow', 0)
        percentage = solution.get('percentage', 0)
        total_time = solution.get('total_time', 0)
        max_time = network_data.get('max_time', 0)
        
        # Vérifier si temps optimisé <= temps maximal
        time_status = "RESPECTÉ" if total_time <= max_time else "DÉPASSÉ"
        
        # Détails par source
        source_details = ""
        evacuated_per_source = solution.get('evacuated_per_source', {})
        for source, evacuated in evacuated_per_source.items():
            original = network_data.get('sources', {}).get(source, 0)
            pct = (evacuated / original * 100) if original > 0 else 0
            source_details += f"  • {source}: {int(evacuated)}/{original} personnes ({pct:.0f}%)\n"
        
        # Détails par puits
        sink_details = ""
        received_per_sink = solution.get('received_per_sink', {})
        time_per_sink = solution.get('time_per_sink', {})
        for sink, received in received_per_sink.items():
            time_sink = time_per_sink.get(sink, 0)
            sink_details += f"  • {sink}: {int(received)} personnes (temps: {time_sink}s)\n"
        
        # Calcul des personnes manquantes
        missing = int(total_people - total_flow)
        
        analysis_text = f"""
SOLUTION OPTIMALE TROUVÉE

PERFORMANCE
• Flot maximum atteint: {int(total_flow)} personnes
• Population totale: {int(total_people)} personnes
• Taux d'évacuation: {percentage:.1f}%
• Temps total d'évacuation: {int(total_time)}s
• Seuil (temps maximal): {max_time}s {time_status}

PAR SOURCE
{source_details if source_details else "  Aucune donnée disponible"}

PAR SORTIE
{sink_details if sink_details else "  Aucune donnée disponible"}

GOULOTS D'ÉTRANGLEMENT
{saturated} arête(s) saturée(s) limitent le flux

RECOMMANDATIONS
{"• Évacuation complète réussie!" if missing == 0 else f"• Augmenter la capacité des chemins saturés pour évacuer les {missing} personnes restantes"}
• {"Optimiser les temps de parcours" if total_time > max_time * 0.8 else "Temps d'évacuation satisfaisant"}
• Créer des chemins alternatifs si possible

BILAN
{"100% de la population peut être évacuée dans le temps imparti!" if percentage >= 100 else f"Il manque {missing} places de capacité pour évacuer tout le monde"}
        """
        
        self.analysis_text.setText(analysis_text)
        self.analysis_text.setStyleSheet(f"""
            color: {COLORS['text_primary']};
            padding: 15px;
            background-color: {COLORS['surface']};
            border-radius: 8px;
            min-height: 200px;
            font-size: 13px;
            line-height: 1.5;
        """)
    
    def show_error(self, message: str):
        """Affiche un message d'erreur"""
        self.stat_flow.set_value("—", COLORS['danger'])
        self.stat_population.set_value("—", COLORS['text_muted'])
        self.stat_rate.set_value("—", COLORS['text_muted'])
        self.stat_saturated.set_value("—", COLORS['text_muted'])
        self.stat_time.set_value("—", COLORS['text_muted'])
        
        self.analysis_text.setText(f"Erreur: {message}")
        self.analysis_text.setStyleSheet(f"""
            color: {COLORS['danger']};
            padding: 15px;
            background-color: #FEE2E2;
            border-radius: 8px;
            min-height: 200px;
            font-size: 14px;
        """)
        self.flux_table.setRowCount(0)
        self.info_label.setText("Erreur lors de la résolution")
    
    def clear_results(self):
        """Efface les résultats"""
        self.solution = None
        self.network_data = None
        self.stat_flow.set_value("0", COLORS['success'])
        self.stat_population.set_value("0", COLORS['primary'])
        self.stat_rate.set_value("0%", COLORS['primary'])
        self.stat_saturated.set_value("0", COLORS['warning'])
        self.stat_time.set_value("0s", COLORS['primary'])
        self.flux_table.setRowCount(0)
        self.analysis_text.setText("Analyse détaillée apparaîtra après résolution...")
        self.info_label.setText("0 sources | 0 puits | 0 arêtes | 0 personnes à évacuer")
