"""Modèle : un utilisateur. Le mot de passe n'est jamais stocké en clair (BNF1)."""
from dataclasses import dataclass
from typing import Optional

from werkzeug.security import check_password_hash, generate_password_hash


@dataclass
class Utilisateur:
    identifiant: str
    mot_de_passe_hash: str
    id: Optional[int] = None

    @staticmethod
    def hasher(mot_de_passe):
        return generate_password_hash(mot_de_passe)

    def verifier_mot_de_passe(self, mot_de_passe):
        return check_password_hash(self.mot_de_passe_hash, mot_de_passe)
