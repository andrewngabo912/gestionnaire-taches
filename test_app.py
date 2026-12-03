import os, tempfile
from datetime import date, timedelta

os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["SEED_MOT_DE_PASSE"] = "secret123"
from app import app, creer_app  # noqa

app.testing = True


def client():
    return app.test_client()


def connecter(c, mdp="secret123"):
    return c.post("/connexion", data={"identifiant": "lea", "mot_de_passe": mdp}, follow_redirects=True)


def test_rm1_acces_sans_connexion():
    r = client().get("/", follow_redirects=True)
    assert "Connectez-vous" in r.get_data(as_text=True)


def test_cu1_echec_et_rm6():
    c = client()
    for _ in range(3):
        r = connecter(c, "mauvais")
    t = r.get_data(as_text=True)
    assert "incorrect" in t and "Plusieurs échecs" in t


def test_cu1_succes_puis_cu7():
    c = client()
    assert "Les tâches de lea" in connecter(c).get_data(as_text=True)
    assert "déconnecté" in c.post("/deconnexion", follow_redirects=True).get_data(as_text=True)


def test_cu2_rm3_rm7_et_ajout():
    c = client(); connecter(c)
    assert "titre est obligatoire" in c.post("/taches/ajouter", data={"titre": " "}).get_data(as_text=True)
    hier = (date.today() - timedelta(days=1)).isoformat()
    assert "passé" in c.post("/taches/ajouter", data={"titre": "x", "date_echeance": hier}).get_data(as_text=True)
    r = c.post("/taches/ajouter", data={"titre": "Réviser UML"}, follow_redirects=True)
    assert "Réviser UML" in r.get_data(as_text=True)


def test_cu3_cu4_cu6_et_rm5():
    c = client(); connecter(c)
    c.post("/taches/ajouter", data={"titre": "A"})
    tid = 1
    r = c.post(f"/taches/{tid}/terminer", follow_redirects=True)
    assert "Terminée" in r.get_data(as_text=True)
    r = c.get(f"/taches/{tid}/modifier", follow_redirects=True)
    assert "avant de la modifier" in r.get_data(as_text=True)          # RM5
    c.post(f"/taches/{tid}/terminer")                                   # retour à faire
    r = c.post(f"/taches/{tid}/modifier", data={"titre": "B"}, follow_redirects=True)
    assert "Tâche modifiée" in r.get_data(as_text=True)
    r = c.post(f"/taches/{tid}/supprimer", follow_redirects=True)
    assert "Tâche supprimée" in r.get_data(as_text=True)


def test_rm2_isolation_entre_utilisateurs():
    from app import creer_app
    app2 = creer_app()
    depot = app2.view_functions["liste"].__self__.depot
    depot.creer_utilisateur("max", "pw123456")
    c = client(); connecter(c)
    c.post("/taches/ajouter", data={"titre": "Privée de Léa"})
    c2 = client()
    c2.post("/connexion", data={"identifiant": "max", "mot_de_passe": "pw123456"})
    assert "Privée de Léa" not in c2.get("/").get_data(as_text=True)
    assert c2.post("/taches/1/terminer").status_code == 404


def test_mot_de_passe_hache():
    from app import app as a
    depot = a.view_functions["liste"].__self__.depot
    u = depot.trouver_utilisateur_par_identifiant("lea")
    assert u.mot_de_passe_hash != "secret123"
