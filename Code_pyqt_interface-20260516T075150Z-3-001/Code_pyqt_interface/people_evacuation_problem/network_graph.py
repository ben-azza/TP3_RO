"""
Module de visualisation du réseau d'évacuation avec matplotlib
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Any, Optional


class NetworkVisualizer:
    def __init__(self):
        self.fig = None
        self.ax = None
        self.canvas = None
        
    def create_canvas(self) -> FigureCanvas:
        """Crée un canvas matplotlib pour PyQt6"""
        self.fig = Figure(figsize=(14, 10), facecolor='#f8fafc')
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        return self.canvas
    
    def draw_network(
        self,
        sources: Dict[str, int],
        sinks: List[str],
        edges: List[Tuple[str, str, int, int]],
        solution: Optional[Dict[str, Any]] = None,
        title: str = "Réseau d'Évacuation"
    ):
        """
        Dessine le réseau d'évacuation
        """
        if self.ax is None:
            return
            
        self.ax.clear()
        self.ax.set_facecolor('#f8fafc')
        
        # Créer le graphe NetworkX
        G = nx.DiGraph()
        
        # Ajouter les noeuds
        for source, people in sources.items():
            G.add_node(source, type='source', people=people)
        
        for sink in sinks:
            G.add_node(sink, type='sink')
        
        # Ajouter les arêtes
        for (u, v, cap, time) in edges:
            if u not in G:
                G.add_node(u, type='intermediate')
            if v not in G:
                G.add_node(v, type='intermediate')
            G.add_edge(u, v, capacity=cap, time=time)
        
        # Positions des noeuds (layout hiérarchique)
        try:
            pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
        except:
            pos = nx.shell_layout(G)
        
        # Ajuster les positions pour une meilleure visualisation
        source_nodes = [n for n, d in G.nodes(data=True) if d.get('type') == 'source']
        sink_nodes = [n for n, d in G.nodes(data=True) if d.get('type') == 'sink']
        intermediate_nodes = [n for n, d in G.nodes(data=True) if d.get('type') == 'intermediate']
        
        # Couleurs modernes et gaies
        source_color = '#22c55e'      # Vert vif
        sink_color = '#3b82f6'        # Bleu vif
        intermediate_color = '#f59e0b' # Orange
        edge_color = '#94a3b8'        # Gris
        used_edge_color = '#ef4444'   # Rouge pour les arêtes utilisées
        
        # Dessiner les arêtes
        edge_colors = []
        edge_widths = []
        edge_labels = {}
        
        for (u, v, data) in G.edges(data=True):
            if solution and solution.get('status') == 'optimal':
                if solution['edge_used'].get((u, v), 0) == 1:
                    edge_colors.append(used_edge_color)
                    edge_widths.append(3)
                    flow = solution['flow_values'].get((u, v), 0)
                    edge_labels[(u, v)] = f"{flow}/{data['capacity']}\n({data['time']}s)"
                else:
                    edge_colors.append(edge_color)
                    edge_widths.append(1)
                    edge_labels[(u, v)] = f"0/{data['capacity']}\n({data['time']}s)"
            else:
                edge_colors.append(edge_color)
                edge_widths.append(1.5)
                edge_labels[(u, v)] = f"{data['capacity']}\n({data['time']}s)"
        
        # Dessiner les arêtes
        nx.draw_networkx_edges(
            G, pos, ax=self.ax,
            edge_color=edge_colors,
            width=edge_widths,
            arrows=True,
            arrowsize=20,
            arrowstyle='-|>',
            connectionstyle='arc3,rad=0.1',
            alpha=0.8
        )
        
        # Dessiner les noeuds sources
        if source_nodes:
            nx.draw_networkx_nodes(
                G, pos, ax=self.ax,
                nodelist=source_nodes,
                node_color=source_color,
                node_size=1800,
                node_shape='o',
                alpha=0.9
            )
        
        # Dessiner les puits
        if sink_nodes:
            nx.draw_networkx_nodes(
                G, pos, ax=self.ax,
                nodelist=sink_nodes,
                node_color=sink_color,
                node_size=1800,
                node_shape='s',
                alpha=0.9
            )
        
        # Dessiner les nœuds intermédiaires
        if intermediate_nodes:
            nx.draw_networkx_nodes(
                G, pos, ax=self.ax,
                nodelist=intermediate_nodes,
                node_color=intermediate_color,
                node_size=1800,
                node_shape='o',
                alpha=0.9
            )
        
        # Dessiner les labels des noeuds en NOIR
        labels = {n: n for n in G.nodes()}
        nx.draw_networkx_labels(
            G, pos, ax=self.ax,
            labels=labels,
            font_size=9,
            font_weight='bold',
            font_color='#000000'  # TEXTE EN NOIR
        )
        
        # Dessiner les labels des arêtes en noir
        nx.draw_networkx_edge_labels(
            G, pos, ax=self.ax,
            edge_labels=edge_labels,
            font_size=8,
            font_color='#000000'  # TEXTE EN NOIR
        )
        
        # Légende EN BAS POUR NE PAS COUVRIR LES NOEUDS
        legend_elements = [
            mpatches.Patch(color=source_color, label='Sources (zones à évacuer)'),
            mpatches.Patch(color=sink_color, label='Puits (sorties de secours)'),
            mpatches.Patch(color=intermediate_color, label='Noeuds intermédiaires'),
        ]
        
        if solution and solution.get('status') == 'optimal':
            legend_elements.append(
                mpatches.Patch(color=used_edge_color, label='Chemins utilisés')
            )
        
        self.ax.legend(
            handles=legend_elements,
            loc='lower right',  # EN BAS A DROITE
            framealpha=0.85,
            fontsize=8,
            bbox_to_anchor=(0.98, 0.02),  # BIEN POSITIONNER DANS LE COIN
            fancybox=True,
            shadow=False
        )
        
        self.ax.set_title(title, fontsize=14, fontweight='bold', color='#1e293b', pad=20)
        self.ax.axis('off')
        
        self.fig.subplots_adjust(bottom=0.05, top=0.95, left=0.05, right=0.95)
        self.canvas.draw()


class ResultsVisualizer:
    def __init__(self):
        self.fig = None
        self.canvas = None
        
    def create_canvas(self) -> FigureCanvas:
        """Crée un canvas pour les graphiques de résultats"""
        self.fig = Figure(figsize=(12, 5), facecolor='#f8fafc')
        self.canvas = FigureCanvas(self.fig)
        return self.canvas
    
    def draw_results(self, solution: Dict[str, Any]):
        """
        Dessine les graphiques de résultats
        """
        if solution.get('status') != 'optimal':
            return
            
        self.fig.clear()
        
        # Créer 3 sous-graphiques
        ax1 = self.fig.add_subplot(131)
        ax2 = self.fig.add_subplot(132)
        ax3 = self.fig.add_subplot(133)
        
        # Couleurs modernes
        colors = ['#22c55e', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        
        # 1. Graphique du pourcentage d'évacuation
        ax1.set_facecolor('#f8fafc')
        percentage = solution['percentage']
        remaining = 100 - percentage
        
        wedges, texts, autotexts = ax1.pie(
            [percentage, remaining],
            colors=['#22c55e', '#e2e8f0'],
            autopct='%1.1f%%',
            startangle=90,
            explode=(0.05, 0),
            shadow=True
        )
        autotexts[0].set_color('white')
        autotexts[0].set_fontweight('bold')
        ax1.set_title(f'Taux d\'évacuation\n{solution["total_flow"]}/{solution["total_people"]} personnes',
                      fontsize=11, fontweight='bold', color='#1e293b')
        
        # 2. Personnes par puits
        ax2.set_facecolor('#f8fafc')
        sinks = list(solution['received_per_sink'].keys())
        received = list(solution['received_per_sink'].values())
        
        bars = ax2.bar(sinks, received, color=colors[:len(sinks)], edgecolor='white', linewidth=2)
        ax2.set_ylabel('Nombre de personnes', fontsize=10, color='#475569')
        ax2.set_title('Personnes évacuées par sortie', fontsize=11, fontweight='bold', color='#1e293b')
        ax2.tick_params(axis='x', rotation=45)
        
        # Ajouter les valeurs sur les barres
        for bar, val in zip(bars, received):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(val), ha='center', va='bottom', fontweight='bold', color='#1e293b')
        
        # 3. Temps par puits
        ax3.set_facecolor('#f8fafc')
        times = [solution['time_per_sink'].get(s, 0) for s in sinks]
        
        bars = ax3.bar(sinks, times, color=colors[:len(sinks)], edgecolor='white', linewidth=2)
        ax3.set_ylabel('Temps (secondes)', fontsize=10, color='#475569')
        ax3.set_title(f'Temps par sortie\n(Total: {solution["total_time"]}s)',
                      fontsize=11, fontweight='bold', color='#1e293b')
        ax3.tick_params(axis='x', rotation=45)
        
        # Ajouter les valeurs sur les barres
        for bar, val in zip(bars, times):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    f'{val}s', ha='center', va='bottom', fontweight='bold', color='#1e293b')
        
        for ax in [ax1, ax2, ax3]:
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
        
        self.fig.tight_layout()
        self.canvas.draw()
