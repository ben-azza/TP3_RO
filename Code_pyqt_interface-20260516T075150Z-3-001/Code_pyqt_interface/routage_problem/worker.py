from PyQt5.QtCore import QThread, pyqtSignal
from model import build_and_solve

class SolverThread(QThread):
    finished = pyqtSignal(object)

    def __init__(self, missions, troupes, equipments, precedences=None, weights=None, time_limit=60):
        super().__init__()
        self.missions = missions
        self.troupes = troupes
        self.equipments = equipments
        self.precedences = precedences
        self.weights = weights
        self.time_limit = time_limit

    def run(self):
        sol, _ = build_and_solve(
            self.missions, self.troupes, self.equipments,
            precedences=self.precedences, weights=self.weights,
            time_limit=self.time_limit
        )
        self.finished.emit(sol)
