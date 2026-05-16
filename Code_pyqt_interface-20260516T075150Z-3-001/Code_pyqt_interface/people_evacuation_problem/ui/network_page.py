from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QSplitter,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIntValidator

from ui.components import ModernButton, ModernLineEdit, ModernSpinBox, HeaderWidget
from ui.styles import COLORS
from network_graph import NetworkVisualizer


class NetworkPage(QWidget):
    """Page de configuration et visualisation du réseau"""
    
    # Signal emis quand on demande de resoudre
    solve_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Données du réseau
        self.sources = {}
        self.sinks = []
        self.edges = []
        self.max_time = 60
        
        # Visualiseur
        self.network_viz = NetworkVisualizer()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # En-tete
        header = HeaderWidget(
            "Configuration du Réseau",
            "Définissez les sources, puits et connexions du réseau d'évacuation"
        )
        main_layout.addWidget(header)
        
        # Splitter principal
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Panneau gauche - Configuration
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 10, 0)
        
        # Onglets de configuration
        config_tabs = QTabWidget()
        config_tabs.addTab(self.create_sources_tab(), "Sources")
        config_tabs.addTab(self.create_sinks_tab(), "Sorties")
        config_tabs.addTab(self.create_edges_tab(), "Arêtes")
        config_tabs.addTab(self.create_params_tab(), "Paramètres")
        
        left_layout.addWidget(config_tabs)
        
        # Boutons d'action
        buttons_layout = QHBoxLayout()
        
        refresh_btn = ModernButton("Rafraîchir", COLORS['primary'], COLORS['primary_hover'])
        refresh_btn.clicked.connect(self.refresh_network)
        buttons_layout.addWidget(refresh_btn)
        
        clear_btn = ModernButton("Effacer tout", COLORS['danger'], COLORS['danger_hover'])
        clear_btn.clicked.connect(self.clear_all)
        buttons_layout.addWidget(clear_btn)
        
        solve_btn = ModernButton("RÉSOUDRE", COLORS['success'], COLORS['success_hover'])
        solve_btn.setMinimumHeight(50)
        solve_btn.clicked.connect(lambda: self.solve_requested.emit())
        buttons_layout.addWidget(solve_btn, stretch=2)
        
        left_layout.addLayout(buttons_layout)
        
        splitter.addWidget(left_panel)
        
        # Panneau droit - Visualisation du réseau
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 0, 0, 0)
        
        network_group = QGroupBox("Visualisation du Réseau")
        network_layout = QVBoxLayout(network_group)
        network_layout.setContentsMargins(0, 0, 0, 0)
        
        network_canvas = self.network_viz.create_canvas()
        network_layout.addWidget(network_canvas)
        
        right_layout.addWidget(network_group)
        
        splitter.addWidget(right_panel)
        splitter.setSizes([350, 1000])
        
        main_layout.addWidget(splitter)
        
        # Initialize network visualization
        self.update_network_view()
        
        # Connecter le signal d'édition des tableaux pour validation
        self.sources_table.itemChanged.connect(self._validate_sources_table_edit)
        self.edges_table.itemChanged.connect(self._validate_edges_table_edit)
    
    def create_sources_tab(self) -> QWidget:
        """Cree l'onglet de configuration des sources"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Formulaire d'ajout
        form_group = QGroupBox("Ajouter une Source (Zone a evacuer)")
        form_layout = QHBoxLayout(form_group)
        
        self.source_name_input = ModernLineEdit("Nom de la zone")
        self.source_people_input = ModernSpinBox(1, 1000)
        self.source_people_input.setValue(10)
        
        add_source_btn = ModernButton("Ajouter", COLORS['success'], COLORS['success_hover'])
        add_source_btn.clicked.connect(self.add_source)
        
        form_layout.addWidget(QLabel("Nom:"))
        form_layout.addWidget(self.source_name_input)
        form_layout.addWidget(QLabel("Personnes:"))
        form_layout.addWidget(self.source_people_input)
        form_layout.addWidget(add_source_btn)
        
        layout.addWidget(form_group)
        
        # Table des sources
        self.sources_table = QTableWidget()
        self.sources_table.setColumnCount(3)
        self.sources_table.setHorizontalHeaderLabels(["Zone", "Personnes", "Supprimer"])
        self.sources_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sources_table)
        
        return tab
    
    def create_sinks_tab(self) -> QWidget:
        """Cree l'onglet de configuration des puits"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Formulaire d'ajout
        form_group = QGroupBox("Ajouter une Sortie de Secours")
        form_layout = QHBoxLayout(form_group)
        
        self.sink_name_input = ModernLineEdit("Nom de la sortie")
        
        add_sink_btn = ModernButton("Ajouter", COLORS['primary'], COLORS['primary_hover'])
        add_sink_btn.clicked.connect(self.add_sink)
        
        form_layout.addWidget(QLabel("Nom:"))
        form_layout.addWidget(self.sink_name_input)
        form_layout.addWidget(add_sink_btn)
        
        layout.addWidget(form_group)
        
        # Table des puits
        self.sinks_table = QTableWidget()
        self.sinks_table.setColumnCount(2)
        self.sinks_table.setHorizontalHeaderLabels(["Sortie", "Action"])
        self.sinks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sinks_table)
        
        return tab
    
    def create_edges_tab(self) -> QWidget:
        """Cree l'onglet de configuration des aretes"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)
        
        # Formulaire d'ajout
        form_group = QGroupBox("Ajouter un Passage (Couloir)")
        form_layout = QVBoxLayout(form_group)
        
        row1 = QHBoxLayout()
        self.edge_from_input = ModernLineEdit("Noeud depart")
        self.edge_to_input = ModernLineEdit("Noeud arrivee")
        row1.addWidget(QLabel("De:"))
        row1.addWidget(self.edge_from_input)
        row1.addWidget(QLabel("Vers:"))
        row1.addWidget(self.edge_to_input)
        form_layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        self.edge_capacity_input = ModernSpinBox(1, 1000)
        self.edge_capacity_input.setValue(20)
        self.edge_time_input = ModernSpinBox(1, 1000)
        self.edge_time_input.setValue(10)
        
        add_edge_btn = ModernButton("Ajouter", COLORS['warning'], COLORS['warning_hover'])
        add_edge_btn.clicked.connect(self.add_edge)
        
        row2.addWidget(QLabel("Capacite:"))
        row2.addWidget(self.edge_capacity_input)
        row2.addWidget(QLabel("Temps (s):"))
        row2.addWidget(self.edge_time_input)
        row2.addWidget(add_edge_btn)
        form_layout.addLayout(row2)
        
        layout.addWidget(form_group)
        
        # Table des arêtes
        self.edges_table = QTableWidget()
        self.edges_table.setColumnCount(5)
        self.edges_table.setHorizontalHeaderLabels(["De", "Vers", "Capacite", "Temps", "Supprimer"])
        self.edges_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.edges_table)
        
        return tab
    
    def create_params_tab(self) -> QWidget:
        """Cree l'onglet des parametres"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Temps maximum
        time_group = QGroupBox("Contrainte de Temps")
        time_layout = QHBoxLayout(time_group)
        
        self.max_time_input = ModernSpinBox(1, 3600)
        self.max_time_input.setValue(60)
        
        time_layout.addWidget(QLabel("Temps maximum d'evacuation (secondes):"))
        time_layout.addWidget(self.max_time_input)
        time_layout.addStretch()
        
        layout.addWidget(time_group)
        
        # Informations
        info_group = QGroupBox("Informations sur le Modele")
        info_layout = QVBoxLayout(info_group)
        
        info_text = QLabel("""
        <b>Contraintes du modele:</b><br><br>
        - Chaque source doit évacuer au moins 1 personne<br>
        - Le temps total ne doit pas dépasser le seuil défini<br>
        - Toutes les valeurs doivent être des entiers<br><br>
        <b>Objectifs:</b><br><br>
        - Maximiser le nombre de personnes évacuées<br>
        - Minimiser le temps total d'évacuation
        """)
        info_text.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px; padding: 10px;")
        info_layout.addWidget(info_text)
        
        layout.addWidget(info_group)
        layout.addStretch()
        
        return tab
    
    def add_source(self):
        """Ajoute une source"""
        name = self.source_name_input.text().strip()
        people = self.source_people_input.value()
        
        if not name:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un nom pour la source.")
            return
        if name in self.sources:
            QMessageBox.warning(self, "Erreur", "Cette source existe deja.")
            return
        
        self.sources[name] = people
        self.update_sources_table()
        self.update_network_view()
        self.source_name_input.clear()
    
    def add_sink(self):
        """Ajoute un puits"""
        name = self.sink_name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un nom pour la sortie.")
            return
        if name in self.sinks:
            QMessageBox.warning(self, "Erreur", "Cette sortie existe deja.")
            return
        
        self.sinks.append(name)
        self.update_sinks_table()
        self.update_network_view()
        self.sink_name_input.clear()
    
    def add_edge(self):
        """Ajoute une arête"""
        from_node = self.edge_from_input.text().strip()
        to_node = self.edge_to_input.text().strip()
        capacity = self.edge_capacity_input.value()
        time = self.edge_time_input.value()
        
        if not from_node or not to_node:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return
        
        for (u, v, _, _) in self.edges:
            if u == from_node and v == to_node:
                QMessageBox.warning(self, "Erreur", "Cette arête existe déjà.")
                return
        
        self.edges.append((from_node, to_node, capacity, time))
        self.update_edges_table()
        self.update_network_view()
        self.edge_from_input.clear()
        self.edge_to_input.clear()
    
    def update_sources_table(self):
        """Met a jour la table des sources"""
        self.sources_table.setRowCount(len(self.sources))
        for i, (name, people) in enumerate(self.sources.items()):
            self.sources_table.setItem(i, 0, QTableWidgetItem(name))
            self.sources_table.setItem(i, 1, QTableWidgetItem(str(people)))
            
            delete_btn = ModernButton("Supprimer", COLORS['danger'], COLORS['danger_hover'])
            delete_btn.clicked.connect(lambda checked, n=name: self.delete_source(n))
            self.sources_table.setCellWidget(i, 2, delete_btn)
    
    def update_sinks_table(self):
        """Met a jour la table des puits"""
        self.sinks_table.setRowCount(len(self.sinks))
        for i, name in enumerate(self.sinks):
            self.sinks_table.setItem(i, 0, QTableWidgetItem(name))
            
            delete_btn = ModernButton("Supprimer", COLORS['danger'], COLORS['danger_hover'])
            delete_btn.clicked.connect(lambda checked, n=name: self.delete_sink(n))
            self.sinks_table.setCellWidget(i, 1, delete_btn)
    
    def update_edges_table(self):
        """Met à jour la table des arêtes"""
        self.edges_table.setRowCount(len(self.edges))
        for i, (u, v, cap, time) in enumerate(self.edges):
            self.edges_table.setItem(i, 0, QTableWidgetItem(u))
            self.edges_table.setItem(i, 1, QTableWidgetItem(v))
            self.edges_table.setItem(i, 2, QTableWidgetItem(str(cap)))
            self.edges_table.setItem(i, 3, QTableWidgetItem(str(time)))
            
            delete_btn = ModernButton("Supprimer", COLORS['danger'], COLORS['danger_hover'])
            delete_btn.clicked.connect(lambda checked, idx=i: self.delete_edge(idx))
            self.edges_table.setCellWidget(i, 4, delete_btn)
    
    def delete_source(self, name):
        """Supprime une source"""
        del self.sources[name]
        self.update_sources_table()
        self.update_network_view()
    
    def delete_sink(self, name):
        """Supprime un puits"""
        self.sinks.remove(name)
        self.update_sinks_table()
        self.update_network_view()
    
    def delete_edge(self, index):
        """Supprime une arete"""
        del self.edges[index]
        self.update_edges_table()
        self.update_network_view()
    
    def refresh_network(self):
        """
        CORRIGÉ: Rafraîchit la visualisation du réseau en relisant 
        les valeurs modifiées directement dans les tableaux
        """
        # Relire les sources depuis le tableau
        new_sources = {}
        for i in range(self.sources_table.rowCount()):
            name_item = self.sources_table.item(i, 0)
            people_item = self.sources_table.item(i, 1)
            if name_item and people_item:
                name = name_item.text().strip()
                try:
                    people = int(people_item.text().strip())
                    if name and people > 0:
                        new_sources[name] = people
                except ValueError:
                    pass
        self.sources = new_sources
        
        # Relire les puits depuis le tableau
        new_sinks = []
        for i in range(self.sinks_table.rowCount()):
            name_item = self.sinks_table.item(i, 0)
            if name_item:
                name = name_item.text().strip()
                if name:
                    new_sinks.append(name)
        self.sinks = new_sinks
        
        # Relire les arêtes depuis le tableau
        new_edges = []
        for i in range(self.edges_table.rowCount()):
            from_item = self.edges_table.item(i, 0)
            to_item = self.edges_table.item(i, 1)
            cap_item = self.edges_table.item(i, 2)
            time_item = self.edges_table.item(i, 3)
            
            if from_item and to_item and cap_item and time_item:
                from_node = from_item.text().strip()
                to_node = to_item.text().strip()
                try:
                    # Nettoyer le texte (enlever 's' si présent pour le temps)
                    cap_text = cap_item.text().strip()
                    time_text = time_item.text().strip().replace('s', '')
                    capacity = int(cap_text)
                    time_val = int(time_text)
                    if from_node and to_node and capacity > 0 and time_val > 0:
                        new_edges.append((from_node, to_node, capacity, time_val))
                except ValueError:
                    pass
        self.edges = new_edges
        
        # Mettre à jour la visualisation
        self.update_network_view()
        
        # Message de confirmation
        QMessageBox.information(
            self, 
            "Rafraîchi", 
            f"Réseau mis à jour:\n• {len(self.sources)} sources\n• {len(self.sinks)} puits\n• {len(self.edges)} arêtes"
        )
    
    def update_network_view(self, solution=None):
        """Met a jour la visualisation du reseau"""
        self.network_viz.draw_network(
            self.sources, self.sinks, self.edges, solution,
            title="Réseau d'Évacuation"
        )
    
    def clear_all(self):
        """Efface toutes les donnees"""
        reply = QMessageBox.question(
            self, 
            "Confirmation", 
            "Êtes-vous sûr de vouloir effacer tout le réseau ?\nCette action ne peut pas être annulée.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.sources = {}
            self.sinks = []
            self.edges = []
            self.update_sources_table()
            self.update_sinks_table()
            self.update_edges_table()
            self.update_network_view()
    
    def load_example(self, sources, sinks, edges, max_time):
        """Charge un exemple dans le reseau"""
        self.sources = sources.copy()
        self.sinks = sinks.copy()
        self.edges = edges.copy()
        self.max_time = max_time
        self.max_time_input.setValue(max_time)
        
        self.update_sources_table()
        self.update_sinks_table()
        self.update_edges_table()
        self.update_network_view()
    
    def get_network_data(self):
        """Retourne les données du réseau"""
        return {
            'sources': self.sources,
            'sinks': self.sinks,
            'edges': self.edges,
            'max_time': self.max_time_input.value()
        }
    
    def _validate_sources_table_edit(self, item):
        """Valide et limite l'édition des sources aux nombres entiers"""
        # Vérifier si c'est la colonne Personnes (colonne 1)
        if item.column() != 1:
            return
        
        text = item.text().strip()
        
        # Accepter seulement les nombres entiers positifs
        if text:
            try:
                value = int(text)
                if value > 0:
                    # C'est valide
                    return
            except ValueError:
                pass
        
        # Si ce n'est pas valide, afficher une erreur et restaurer la valeur précédente
        QMessageBox.warning(self, "Erreur", "Veuillez entrer un nombre entier positif pour le nombre de personnes.")
        item.setText("1")
    
    def _validate_edges_table_edit(self, item):
        """Valide et limite l'édition des arêtes aux nombres entiers"""
        # Vérifier si c'est une colonne numérique (Capacité ou Temps)
        if item.column() not in [2, 3]:  # Colonnes Capacité et Temps
            return
        
        text = item.text().strip()
        
        # Accepter seulement les nombres entiers positifs
        if text:
            try:
                value = int(text)
                if value > 0:
                    # C'est valide
                    return
            except ValueError:
                pass
        
        # Si ce n'est pas valide, afficher une erreur et restaurer la valeur précédente
        col_name = "Capacité" if item.column() == 2 else "Temps"
        QMessageBox.warning(self, "Erreur", f"Veuillez entrer un nombre entier positif pour la {col_name}.")
        item.setText("1")
