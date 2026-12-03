"""Modèle : une tâche et ses règles métier (RM3, RM4, RM5, RM7)."""
from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional


class Statut(Enum):
    A_FAIRE = "A_FAIRE"
    TERMINEE = "TERMINEE"


@dataclass
class Tache:
    titre: str
    description: str = ""
    date_echeance: Optional[date] = None
    statut: Statut = Statut.A_FAIRE          # RM4 : "à faire" par défaut
    utilisateur_id: int = 0
    id: Optional[int] = None

    @staticmethod
    def valider(titre, date_echeance, ancienne_date=None):
        """Retourne un message d'erreur, ou None si les données sont valides."""
        if not titre or not titre.strip():                       # RM3
            return "Le titre est obligatoire."
        if (date_echeance is not None and date_echeance != ancienne_date
                and date_echeance < date.today()):               # RM7
            return "La date d'échéance ne peut pas être dans le passé."
        return None

    def modifier(self, titre, description, date_echeance):
        if self.est_terminee():                                  # RM5
            raise ValueError("Une tâche terminée ne peut pas être modifiée. "
                             "Remettez-la d'abord à faire.")
        erreur = Tache.valider(titre, date_echeance, self.date_echeance)
        if erreur:
            raise ValueError(erreur)
        self.titre = titre.strip()
        self.description = (description or "").strip()
        self.date_echeance = date_echeance

    def marquer_terminee(self):
        self.statut = Statut.TERMINEE

    def remettre_a_faire(self):
        self.statut = Statut.A_FAIRE

    def est_terminee(self):
        return self.statut == Statut.TERMINEE
