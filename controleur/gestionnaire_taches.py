"""Contrôleur : reçoit les demandes de la Vue, applique les règles (RM1 à RM7),
met à jour le Modèle puis demande à la Vue d'afficher le résultat."""
from datetime import date

from flask import abort, request, session

from modele.tache import Tache

MAX_ECHECS = 3  # RM6


class GestionnaireTaches:
    def __init__(self, depot, vue):
        self.depot = depot
        self.vue = vue

    # --- session ---
    def _utilisateur_connecte(self):
        uid = session.get("uid")
        return self.depot.trouver_utilisateur(uid) if uid else None

    def _refus(self):
        return self.vue.rediriger("connexion", "Connectez-vous pour accéder à vos tâches.", "erreur")  # RM1

    def se_connecter(self):  # CU1
        if request.method == "GET":
            return self.vue.afficher_connexion()
        identifiant = request.form.get("identifiant", "").strip()
        mot_de_passe = request.form.get("mot_de_passe", "")
        if not identifiant or not mot_de_passe:
            return self.vue.afficher_connexion(erreur="Identifiant et mot de passe obligatoires.")
        utilisateur = self.depot.trouver_utilisateur_par_identifiant(identifiant)
        if utilisateur and utilisateur.verifier_mot_de_passe(mot_de_passe):
            session.clear()
            session["uid"] = utilisateur.id
            return self.vue.rediriger("liste")
        session["echecs"] = session.get("echecs", 0) + 1
        return self.vue.afficher_connexion(
            erreur="Identifiant ou mot de passe incorrect.",
            avertissement=session["echecs"] >= MAX_ECHECS)

    def se_deconnecter(self):  # CU7
        session.clear()
        return self.vue.rediriger("connexion", "Vous êtes déconnecté.", "ok")

    # --- tâches ---
    def consulter_taches(self):  # CU5
        utilisateur = self._utilisateur_connecte()
        if not utilisateur:
            return self._refus()
        return self.vue.afficher_liste(self.depot.lister_taches(utilisateur.id), utilisateur)

    @staticmethod
    def _lire_formulaire():
        titre = request.form.get("titre", "")
        description = request.form.get("description", "")
        brut = request.form.get("date_echeance", "").strip()
        try:
            echeance = date.fromisoformat(brut) if brut else None
            erreur_date = None
        except ValueError:
            echeance, erreur_date = None, "Date invalide."
        return titre, description, echeance, erreur_date

    def ajouter_tache(self):  # CU2
        utilisateur = self._utilisateur_connecte()
        if not utilisateur:
            return self._refus()
        if request.method == "GET":
            return self.vue.afficher_formulaire()
        titre, description, echeance, erreur = self._lire_formulaire()
        erreur = erreur or Tache.valider(titre, echeance)
        if erreur:
            return self.vue.afficher_formulaire(erreur=erreur, valeurs=request.form)
        tache = Tache(titre.strip(), description.strip(), echeance, utilisateur_id=utilisateur.id)
        self.depot.ajouter_tache(tache)
        return self.vue.rediriger("liste", "Tâche ajoutée.", "ok")

    def modifier_tache(self, tache_id):  # CU3
        utilisateur = self._utilisateur_connecte()
        if not utilisateur:
            return self._refus()
        tache = self.depot.trouver_tache(tache_id, utilisateur.id) or abort(404)
        if tache.est_terminee():  # RM5
            return self.vue.rediriger("liste", "Remettez la tâche à faire avant de la modifier.", "erreur")
        if request.method == "GET":
            return self.vue.afficher_formulaire(tache=tache)
        titre, description, echeance, erreur = self._lire_formulaire()
        try:
            if erreur:
                raise ValueError(erreur)
            tache.modifier(titre, description, echeance)
        except ValueError as e:
            return self.vue.afficher_formulaire(tache=tache, erreur=str(e), valeurs=request.form)
        self.depot.mettre_a_jour_tache(tache)
        return self.vue.rediriger("liste", "Tâche modifiée.", "ok")

    def supprimer_tache(self, tache_id):  # CU4
        utilisateur = self._utilisateur_connecte()
        if not utilisateur:
            return self._refus()
        self.depot.supprimer_tache(tache_id, utilisateur.id)
        return self.vue.rediriger("liste", "Tâche supprimée.", "ok")

    def terminer_tache(self, tache_id):  # CU6 (et retour à "à faire")
        utilisateur = self._utilisateur_connecte()
        if not utilisateur:
            return self._refus()
        tache = self.depot.trouver_tache(tache_id, utilisateur.id) or abort(404)
        if tache.est_terminee():
            tache.remettre_a_faire()
            message = "Tâche remise à faire."
        else:
            tache.marquer_terminee()
            message = "Tâche terminée."
        self.depot.mettre_a_jour_tache(tache)
        return self.vue.rediriger("liste", message, "ok")
