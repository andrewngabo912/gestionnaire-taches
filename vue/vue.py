"""Vue : affiche les informations. Aucune règle métier ici."""
from flask import flash, redirect, render_template, url_for


class Vue:
    def afficher_connexion(self, erreur=None, avertissement=False):
        return render_template("connexion.html", erreur=erreur, avertissement=avertissement)

    def afficher_liste(self, taches, utilisateur):
        return render_template("liste.html", taches=taches, utilisateur=utilisateur)

    def afficher_formulaire(self, tache=None, erreur=None, valeurs=None):
        return render_template("formulaire.html", tache=tache, erreur=erreur, valeurs=valeurs or {})

    def afficher_message(self, texte, categorie="info"):
        flash(texte, categorie)

    def rediriger(self, endpoint, message=None, categorie="info"):
        if message:
            self.afficher_message(message, categorie)
        return redirect(url_for(endpoint))
