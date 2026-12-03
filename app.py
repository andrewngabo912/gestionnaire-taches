"""Point d'entrée : assemble Modèle, Vue et Contrôleur."""
import os
import secrets

from flask import Flask

from controleur.gestionnaire_taches import GestionnaireTaches
from modele.depot import DepotSQLite
from vue.vue import Vue


def creer_app():
    app = Flask(__name__, template_folder="vue/templates", static_folder="vue/static")
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    depot = DepotSQLite(os.environ.get("DATABASE_PATH", "taches.db"))
    depot.initialiser()
    if depot.compter_utilisateurs() == 0:  # le compte de Léa existe déjà (hypothèse)
        identifiant = os.environ.get("SEED_IDENTIFIANT", "lea")
        mot_de_passe = os.environ.get("SEED_MOT_DE_PASSE")
        if not mot_de_passe:
            mot_de_passe = "changeme123"
            print("ATTENTION : mot de passe par défaut. Définissez SEED_MOT_DE_PASSE.")
        depot.creer_utilisateur(identifiant, mot_de_passe)

    c = GestionnaireTaches(depot, Vue())
    r = app.add_url_rule
    r("/", "liste", c.consulter_taches)
    r("/connexion", "connexion", c.se_connecter, methods=["GET", "POST"])
    r("/deconnexion", "deconnexion", c.se_deconnecter, methods=["POST"])
    r("/taches/ajouter", "ajouter", c.ajouter_tache, methods=["GET", "POST"])
    r("/taches/<int:tache_id>/modifier", "modifier", c.modifier_tache, methods=["GET", "POST"])
    r("/taches/<int:tache_id>/supprimer", "supprimer", c.supprimer_tache, methods=["POST"])
    r("/taches/<int:tache_id>/terminer", "terminer", c.terminer_tache, methods=["POST"])
    return app


app = creer_app()

if __name__ == "__main__":
    app.run(debug=False)
