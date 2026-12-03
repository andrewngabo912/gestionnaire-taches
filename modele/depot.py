"""Modèle : persistance SQLite (BNF5). Toutes les requêtes de tâches filtrent
par utilisateur_id, ce qui garantit RM2."""
import sqlite3
from contextlib import contextmanager
from datetime import date

from modele.tache import Statut, Tache
from modele.utilisateur import Utilisateur


class DepotSQLite:
    def __init__(self, chemin):
        self.chemin = chemin

    @contextmanager
    def _connexion(self):
        conn = sqlite3.connect(self.chemin)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def initialiser(self):
        with self._connexion() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identifiant TEXT UNIQUE NOT NULL,
                mot_de_passe_hash TEXT NOT NULL)""")
            c.execute("""CREATE TABLE IF NOT EXISTS taches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                utilisateur_id INTEGER NOT NULL REFERENCES utilisateurs(id),
                titre TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                date_echeance TEXT,
                statut TEXT NOT NULL DEFAULT 'A_FAIRE')""")

    # --- utilisateurs ---
    def creer_utilisateur(self, identifiant, mot_de_passe):
        with self._connexion() as c:
            c.execute("INSERT INTO utilisateurs (identifiant, mot_de_passe_hash) VALUES (?, ?)",
                      (identifiant, Utilisateur.hasher(mot_de_passe)))

    def compter_utilisateurs(self):
        with self._connexion() as c:
            return c.execute("SELECT COUNT(*) FROM utilisateurs").fetchone()[0]

    def _vers_utilisateur(self, ligne):
        if ligne is None:
            return None
        return Utilisateur(ligne["identifiant"], ligne["mot_de_passe_hash"], ligne["id"])

    def trouver_utilisateur(self, id_):
        with self._connexion() as c:
            return self._vers_utilisateur(
                c.execute("SELECT * FROM utilisateurs WHERE id = ?", (id_,)).fetchone())

    def trouver_utilisateur_par_identifiant(self, identifiant):
        with self._connexion() as c:
            return self._vers_utilisateur(
                c.execute("SELECT * FROM utilisateurs WHERE identifiant = ?", (identifiant,)).fetchone())

    # --- tâches ---
    def _vers_tache(self, l):
        if l is None:
            return None
        echeance = date.fromisoformat(l["date_echeance"]) if l["date_echeance"] else None
        return Tache(l["titre"], l["description"], echeance, Statut(l["statut"]),
                     l["utilisateur_id"], l["id"])

    def lister_taches(self, utilisateur_id):
        with self._connexion() as c:
            lignes = c.execute(
                """SELECT * FROM taches WHERE utilisateur_id = ?
                   ORDER BY (statut = 'TERMINEE'), date_echeance IS NULL, date_echeance, id""",
                (utilisateur_id,)).fetchall()
        return [self._vers_tache(l) for l in lignes]

    def trouver_tache(self, tache_id, utilisateur_id):
        with self._connexion() as c:
            return self._vers_tache(c.execute(
                "SELECT * FROM taches WHERE id = ? AND utilisateur_id = ?",
                (tache_id, utilisateur_id)).fetchone())

    def ajouter_tache(self, t):
        with self._connexion() as c:
            cur = c.execute(
                "INSERT INTO taches (utilisateur_id, titre, description, date_echeance, statut) "
                "VALUES (?, ?, ?, ?, ?)",
                (t.utilisateur_id, t.titre, t.description,
                 t.date_echeance.isoformat() if t.date_echeance else None, t.statut.value))
            t.id = cur.lastrowid
        return t

    def mettre_a_jour_tache(self, t):
        with self._connexion() as c:
            c.execute(
                "UPDATE taches SET titre = ?, description = ?, date_echeance = ?, statut = ? "
                "WHERE id = ? AND utilisateur_id = ?",
                (t.titre, t.description,
                 t.date_echeance.isoformat() if t.date_echeance else None,
                 t.statut.value, t.id, t.utilisateur_id))

    def supprimer_tache(self, tache_id, utilisateur_id):
        with self._connexion() as c:
            c.execute("DELETE FROM taches WHERE id = ? AND utilisateur_id = ?",
                      (tache_id, utilisateur_id))
