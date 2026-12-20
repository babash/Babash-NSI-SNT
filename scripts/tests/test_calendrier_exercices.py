"""Essais du contrôle des banques du Calendrier des vacances (scripts/calendrier_exercices.py).

Lancement : python3 -m unittest scripts/tests/test_calendrier_exercices.py
"""
import copy
import importlib.util
import json
import os
import tempfile
import unittest

ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ce", os.path.join(ICI, "..", "calendrier_exercices.py"))
ce = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ce)
EXEMPLE = json.load(open(os.path.join(ICI, "calendrier", "exemple-boucles.json"), encoding="utf-8"))
NOUVEAUX = json.load(open(os.path.join(ICI, "calendrier", "exemple-nouveaux-types.json"), encoding="utf-8"))
SCHEMA = json.load(open(ce.SCHEMA, encoding="utf-8"))


def erreurs(donnees):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False)
    rp = ce.Rapport()
    ce.controler(f.name, rp, None, True, SCHEMA)
    os.unlink(f.name)
    return rp.erreurs


def un_exercice(n):
    d = copy.deepcopy(EXEMPLE)
    d["exercices"] = [d["exercices"][n - 1]]
    d["exercices"][0]["id"] = d["theme"]["id"] + "-001"
    return d


class Controle(unittest.TestCase):
    def test_exemple_juste(self):
        self.assertEqual(erreurs(un_exercice(4)), [])

    def test_mauvaise_option_annoncee(self):
        d = un_exercice(4)  # sortie
        d["exercices"][0]["niveaux"][0]["items"][0]["bonne"] = 1
        self.assertTrue(any("options justes" in e for e in erreurs(d)))

    def test_reponse_tapee_fausse(self):
        d = un_exercice(4)
        d["exercices"][0]["niveaux"][2]["items"][0]["reponse"] = "5"
        self.assertTrue(any("réponse annoncée" in e for e in erreurs(d)))

    def test_deux_corrections_justes(self):
        d = un_exercice(2)  # erreur
        it = d["exercices"][0]["niveaux"][0]["items"][0]
        it["corrections"][1] = it["corrections"][0] + " "
        self.assertTrue(any("donne aussi le bon résultat" in e for e in erreurs(d)))

    def test_piece_ambigue(self):
        d = un_exercice(6)  # completer : range(1, {0}) avec 3, 4, 5 ; 4 juste
        it = d["exercices"][0]["niveaux"][0]["items"][1]
        it["trous"][0]["options"] = ["3", "4", "4 "]
        self.assertTrue(any("donne aussi le bon résultat" in e for e in erreurs(d)))

    def test_identifiant_et_invisible(self):
        d = un_exercice(3)
        d["exercices"][0]["id"] = "exemple-boucles-007"
        d["exercices"][0]["titre"] += chr(0x200B)
        e = erreurs(d)
        self.assertTrue(any("identifiant attendu" in x for x in e))
        self.assertTrue(any("invisible" in x for x in e))

    def test_verifier_faux(self):
        d = un_exercice(3)
        for it in d["exercices"][0]["niveaux"][2]["items"]:
            if it.get("verifier") == "s == 10":
                it["reponse"] = True
        self.assertTrue(any("réponse annoncée" in e for e in erreurs(d)))

    def test_sql(self):
        d = {"theme": {"id": "essai-sql", "titre": "Essai SQL", "nature": "notion", "niveaux": ["nsi-tle"], "langage": "sql"},
             "base_sql": "CREATE TABLE livre (titre TEXT, annee INT); INSERT INTO livre VALUES ('A', 1990), ('B', 2005), ('C', 2010);",
             "exercices": [{"id": "essai-sql-001", "type": "sortie", "titre": "Requête", "objectif": "Lire une requête simple.", "relu": False,
                            "niveaux": [{"duree": 2, "items": [{"code": "SELECT titre FROM livre WHERE annee > 2000 ORDER BY titre;",
                                                                "options": ["B / C", "A", "A / B / C", "C"], "bonne": 0,
                                                                "retours": ["Juste.", "1990 < 2000.", "Le WHERE filtre.", "2005 > 2000 aussi."]}]}] * 3}]}
        self.assertEqual(erreurs(d), [])
        d["exercices"][0]["niveaux"] = copy.deepcopy(d["exercices"][0]["niveaux"])
        d["exercices"][0]["niveaux"][1]["items"][0]["bonne"] = 3
        self.assertTrue(erreurs(d))


    def test_message_obligatoire(self):
        d = un_exercice(2)  # erreur
        it = d["exercices"][0]["niveaux"][0]["items"][0]
        it.pop("message", None)
        self.assertTrue(any("un seul champ" in e for e in erreurs(d)))
        it["message"] = "NameError: name 'x' is not defined"
        self.assertTrue(any("annonce" in e for e in erreurs(d)))

    def test_affiche_fautif(self):
        d = un_exercice(2)
        it = d["exercices"][0]["niveaux"][1]["items"][0]  # range(10) au lieu de 1 à 10 : erreur de logique
        it["affiche_fautif"] = "faux"
        self.assertTrue(any("affiche_fautif" in e for e in erreurs(d)))

    def test_ordre_ambigu(self):
        d = un_exercice(5)  # ordre
        it = d["exercices"][0]["niveaux"][0]["items"][1]
        it["lignes"] = ["a = 1", "b = 2", "print(a + b)"]
        it["affiche"] = "3"
        self.assertTrue(any("autre disposition" in e for e in erreurs(d)))

    def test_sql_mise_a_jour_et_verifier(self):
        base = "CREATE TABLE t (n INT); INSERT INTO t VALUES (1), (2);"
        d = {"theme": {"id": "essai-sql", "titre": "Essai", "nature": "notion", "niveaux": ["nsi-tle"], "langage": "sql"}, "base_sql": base,
             "exercices": [{"id": "essai-sql-001", "type": "vraifaux", "titre": "Vrai ou faux", "objectif": "Lire une mise à jour.", "relu": False,
                            "niveaux": [{"duree": 2, "items": [{"texte": "Après ce code, t a 3 lignes.", "reponse": True, "explication": "Une ligne ajoutée.",
                                                                "code": "INSERT INTO t VALUES (5);", "verifier": "SELECT COUNT(*) = 3 FROM t;"}]}] * 3}]}
        self.assertEqual(erreurs(d), [])
        d["exercices"][0]["niveaux"] = copy.deepcopy(d["exercices"][0]["niveaux"])
        d["exercices"][0]["niveaux"][0]["items"][0]["reponse"] = False
        self.assertTrue(any("réponse annoncée" in e for e in erreurs(d)))
        out, err = ce.executer_sql(base, "UPDATE t SET n = n * 10; SELECT n FROM t ORDER BY n;")
        self.assertEqual((out, err), ("10\n20", None))


def un_nouveau(t):
    """L'exercice d'exemple du type t (trace, combien, paniers, intrus, memo, bits), seul dans sa banque."""
    d = copy.deepcopy(NOUVEAUX)
    d["exercices"] = [e for e in d["exercices"] if e["type"] == t]
    d["exercices"][0]["id"] = d["theme"]["id"] + "-001"
    return d


class NouveauxTypes(unittest.TestCase):
    def test_exemples_justes(self):
        for t in ("trace", "combien", "paniers", "intrus", "memo", "bits"):
            with self.subTest(t=t):
                self.assertEqual(erreurs(un_nouveau(t)), [])

    def test_trace_fausse(self):
        d = un_nouveau("trace")
        d["exercices"][0]["niveaux"][0]["items"][0]["tours"][2][1] = "4"
        self.assertTrue(any("ne suit pas le code" in e for e in erreurs(d)))

    def test_trace_depart(self):
        d = un_nouveau("trace")
        d["exercices"][0]["niveaux"][1]["items"][0]["depart"] = False
        self.assertTrue(any("ne suit pas le code" in e for e in erreurs(d)))

    def test_combien_faux(self):
        d = un_nouveau("combien")
        d["exercices"][0]["niveaux"][1]["items"][0]["reponse"] = 7
        self.assertTrue(any("réponse annoncée" in e for e in erreurs(d)))

    def test_combien_depart_sur_la_reponse(self):
        d = un_nouveau("combien")
        d["exercices"][0]["niveaux"][0]["items"][0]["depart"] = 4
        self.assertTrue(any("commence sur la réponse" in e for e in erreurs(d)))

    def test_paniers_un_seul(self):
        d = un_nouveau("paniers")
        for c in d["exercices"][0]["niveaux"][0]["items"][0]["cartes"]:
            c["panier"] = 0
        self.assertTrue(any("au moins une carte" in e for e in erreurs(d)))

    def test_intrus_execute(self):
        d = un_nouveau("intrus")
        d["exercices"][0]["niveaux"][0]["items"][0]["intrus"] = 0
        self.assertTrue(any("intrus" in e for e in erreurs(d)))

    def test_memo_execute(self):
        d = un_nouveau("memo")
        d["exercices"][0]["niveaux"][0]["items"][0]["paires"][0][1] = "0 1"
        self.assertTrue(erreurs(d))

    def test_bits_cible(self):
        d = un_nouveau("bits")
        d["exercices"][0]["niveaux"][0]["items"][0]["reponse"] = "1100"
        self.assertTrue(any("pas la cible" in e for e in erreurs(d)))
        d = un_nouveau("bits")
        d["exercices"][0]["niveaux"][2]["items"][0]["reponse"] = "11111111"
        self.assertTrue(erreurs(d))


PRE = {"titre": "la classe Noeud", "code": "class Noeud:\n    def __init__(self, valeur, g=None, d=None):\n"
       "        self.valeur = valeur\n        self.gauche = g\n        self.droit = d"}
POURQUOI = {"options": ["Il affiche 2.", "Il a un enfant.", "Il affiche None."], "bonne": 0, "retours": ["Juste.", "Non.", "Non."]}
# une question juste par type qui montre un programme ; chacune a besoin de la classe Noeud du préambule
QUESTIONS = {
    "sortie": {"code": "a = Noeud(3, Noeud(1), Noeud(5))\nprint(a.gauche.valeur, a.droit.valeur)", "reponse": "1 5", "explication": "Gauche, puis droit.",
               "retour": "Suis chaque flèche depuis la racine.", "retours_par_reponse": {"5 1": "Lequel des deux s'affiche en premier ?"}},
    "erreur": {"but": "Afficher la valeur de l'enfant de 2.", "lignes": ["a = Noeud(2, None, Noeud(9))", "print(a.gauche.valeur)"], "ligne": 1,
               "corrections": ["print(a.droit.valeur)", "print(a.valeur)", "print(a.gauche)"], "bonne": 0, "affiche": "9",
               "message": "AttributeError: 'NoneType' object has no attribute 'valeur'", "explication": "L'enfant est à droite."},
    "completer": {"but": "Afficher 1.", "lignes": ["a = Noeud(4, {0}, Noeud(8))", "print(a.{1}.valeur)"], "affiche": "1", "explication": "1 est à gauche.",
                  "trous": [{"options": ["Noeud(1)", "None"], "bonne": 0}, {"options": ["gauche", "droit"], "bonne": 0}]},
    "ordre": {"but": "Afficher 3.", "lignes": ["a = Noeud(7)", "a.gauche = Noeud(3)", "print(a.gauche.valeur)"], "affiche": "3"},
    "trace": {"code": "a = Noeud(5, Noeud(3, Noeud(1)))\nn = a\nv = n.valeur\nwhile n.gauche is not None:\n    n = n.gauche\n    v = n.valeur",
              "colonnes": ["v"], "depart": True, "tours": [["5"], ["3"], ["1"]], "visibles": [[0, 0]], "explication": "On descend à gauche."},
    "combien": {"texte": "Combien de nœuds a cet arbre ?", "code": "a = Noeud(1, Noeud(2), Noeud(3, Noeud(4)))", "reponse": 4, "min": 0, "max": 10,
                "verifier": "(lambda f: f(f, a))(lambda f, n: 0 if n is None else 1 + f(f, n.gauche) + f(f, n.droit))",
                "retour": "Compte chaque Noeud( du code.", "retours_par_reponse": {"3": "As-tu compté la racine ?"}, "explication": "Quatre Noeud(."},
    "vraifaux": {"texte": "6 n'a pas d'enfant gauche.", "code": "a = Noeud(6, None, Noeud(2))", "verifier": "a.gauche is None", "reponse": True, "explication": "None à gauche."},
    "associer": {"consigne": "Associe.", "executer": True, "entetes": ["Les programmes", "Ce qu'ils affichent"], "explication": "Suivre les flèches.",
                 "paires": [["print(Noeud(4).valeur)", "4"], ["print(Noeud(4).gauche)", "None"], ["print(Noeud(4, Noeud(2)).gauche.valeur)", "2"]]},
    "memo": {"consigne": "Retrouve les paires.", "executer": True, "explication": "Suivre les flèches.",
             "paires": [["print(Noeud(4).valeur)", "4"], ["print(Noeud(4).gauche)", "None"], ["print(Noeud(4, Noeud(2)).gauche.valeur)", "2"]]},
    "intrus": {"consigne": "Lequel n'affiche pas 1 ?", "executer": True, "intrus": 2, "pourquoi": POURQUOI, "explication": "Les autres affichent 1.",
               "elements": ["print(Noeud(1).valeur)", "print(Noeud(1, None).valeur)", "print(Noeud(2).valeur)"]},
}


def banque_preambule(types=None, preambule=PRE):
    types = types or list(QUESTIONS)
    exs = []
    for r, t in enumerate(types, 1):
        ex = {"id": "essai-arbres-%03d" % r, "type": t, "titre": "Essai " + t, "objectif": "Lire un arbre en Python.", "relu": False,
              "niveaux": [{"duree": 3, "items": [copy.deepcopy(QUESTIONS[t])]} for _ in range(3)]}
        if preambule:
            ex["preambule"] = copy.deepcopy(preambule)
        exs.append(ex)
    return {"theme": {"id": "essai-arbres", "titre": "Arbres", "nature": "chapitre", "niveaux": ["nsi-tle"], "langage": "python"}, "exercices": exs}


def avertissements(donnees):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False)
    rp = ce.Rapport()
    ce.controler(f.name, rp, None, True, SCHEMA)
    os.unlink(f.name)
    return rp.avertissements


class Preambule(unittest.TestCase):
    """T408 : le préambule replié (la classe Noeud), les retours propres, les arbres trop grands."""

    def test_banque_juste(self):
        self.assertEqual(erreurs(banque_preambule()), [])

    def test_le_preambule_est_execute(self):
        # sans préambule, aucun de ces programmes ne marche : la preuve que le contrôle exécute préambule + code
        e = erreurs(banque_preambule(preambule=None))
        for t in QUESTIONS:
            with self.subTest(t=t):
                self.assertTrue(any(f"essai-arbres-{list(QUESTIONS).index(t) + 1:03d}" in x for x in e), t)

    def test_trace_decalee(self):
        self.assertEqual(ce.tracer(QUESTIONS["trace"], PRE["code"]), ([["5"], ["3"], ["1"]], None))

    def test_preambule_de_question_null(self):
        d = banque_preambule(["sortie"])
        d["exercices"][0]["niveaux"][1]["items"][0]["preambule"] = None
        self.assertTrue(any("niveau 2" in x and "ne marche pas" in x for x in erreurs(d)))

    def test_preambule_qui_affiche(self):
        d = banque_preambule(["sortie"], {"titre": "la classe Noeud", "code": PRE["code"] + "\nprint('bonjour')"})
        self.assertTrue(any("ne doit rien afficher" in x for x in erreurs(d)))

    def test_deux_textes_pour_un_titre(self):
        d = banque_preambule(["sortie", "erreur"])
        d["exercices"][1]["preambule"]["code"] += "\n        self.x = 0"
        self.assertTrue(any("deux préambules" in x for x in erreurs(d)))

    def test_preambule_sans_programme(self):
        d = banque_preambule(["vraifaux"])
        for niv in d["exercices"][0]["niveaux"]:
            for k in ("code", "verifier"):
                niv["items"][0].pop(k)
        self.assertTrue(any("aucun programme" in x for x in erreurs(d)))

    def test_retours_par_reponse(self):
        d = banque_preambule(["combien", "sortie"])
        d["exercices"][0]["niveaux"][0]["items"][0]["retours_par_reponse"] = {"4": "x x x", "11": "x x x"}
        d["exercices"][1]["niveaux"][0]["items"][0]["retours_par_reponse"] = {" 1   5 ": "x x x"}
        e = erreurs(d)
        self.assertTrue(any("est la bonne réponse" in x for x in e))
        self.assertTrue(any("n'est pas une valeur du compteur" in x for x in e))
        self.assertTrue(any("s'écrit comme la bonne réponse" in x for x in e))

    def test_formes(self):
        """T425 : les écritures justes autrement (« formes »), leurs clés et la limite de 12."""
        d = banque_preambule(["sortie"])
        q = d["exercices"][0]["niveaux"][0]["items"][0]
        q["retours_par_reponse"] = {"1 et 5": "Tes deux valeurs sont les bonnes. Mais print écrit-il le mot et ?", "5 1": "x x x"}
        q["formes"] = ["1 et 5"]
        self.assertEqual(erreurs(d), [])
        q["formes"] = ["1 et 5", "1, 5"]
        self.assertTrue(any("« 1, 5 » n'est pas une clé" in x for x in erreurs(d)))
        # une clé de forme égale à la réponse : refusée (la page l'accepte, ce n'est pas une autre écriture)
        q["retours_par_reponse"]["1  5"] = "x x x"
        q["formes"] = ["1  5"]
        e = erreurs(d)
        self.assertTrue(any("formes : « 1  5 » s'écrit comme la bonne réponse" in x for x in e))
        self.assertTrue(any("retours_par_reponse : « 1  5 » s'écrit comme la bonne réponse" in x for x in e))
        # deux clés que la page confond (sans la casse ni les espaces autour de « = »)
        d = banque_preambule(["sortie"])
        q = d["exercices"][0]["niveaux"][0]["items"][0]
        q["retours_par_reponse"] = {"x = 1, y = 5": "x x x", "X=1, y=5": "x x x"}
        self.assertTrue(any("sont la même clé pour la page" in x for x in erreurs(d)))
        # 12 clés au plus
        q["retours_par_reponse"] = {str(k) + " 0": "x x x" for k in range(13)}
        self.assertTrue(any("13 clés, 12 au plus" in x for x in erreurs(d)))
        q["retours_par_reponse"] = {str(k) + " 0": "x x x" for k in range(12)}
        self.assertEqual(erreurs(d), [])
        # « formes » : une sortie à taper seulement ; un compteur garde 6 clés
        d = banque_preambule(["combien"])
        q = d["exercices"][0]["niveaux"][0]["items"][0]
        q["formes"] = ["3"]
        self.assertTrue(any("« formes » ne sert qu'à une sortie à taper" in x for x in erreurs(d)))
        q.pop("formes")
        q["retours_par_reponse"] = {str(k): "x x x" for k in range(5, 12)}
        self.assertTrue(any("6 au plus" in x for x in erreurs(d)))

    def test_cle_retour_comme_la_page(self):
        for a, b in (("x=3, y=6", "x = 3, y = 6"), ("Vide", "vide"), ("a==b", "a == b"), ("a != b", "a!=b"), ("NONE", "none")):
            self.assertEqual(ce.cle_retour(a), ce.cle_retour(b))
        self.assertNotEqual(ce.cle_retour("3 6"), ce.cle_retour("3, 6"))
        self.assertNotEqual(ce.cle_retour("x = 3"), ce.cle_retour("x = 36"))

    def test_ligne_fausse_toujours_au_milieu(self):
        d = banque_preambule(["erreur"])
        ex = d["exercices"][0]
        q = ex["niveaux"][0]["items"][0]
        q["lignes"] = ["a = Noeud(2, None, Noeud(9))", "print(a.gauche.valeur)", "print('fin')"]
        q["affiche"] = "9\nfin"
        for niv in ex["niveaux"]:
            niv["items"] = [copy.deepcopy(q), copy.deepcopy(q)]
        self.assertTrue(any("la ligne fausse est au milieu du programme" in x for x in avertissements(d)))

    def test_retour_qui_donne_la_reponse(self):
        d = banque_preambule(["combien"])
        d["exercices"][0]["niveaux"][0]["items"][0]["retour"] = "Il y en a 4."
        self.assertTrue(any("contient la bonne réponse" in x for x in avertissements(d)))

    def test_norm_reponse_comme_la_page(self):
        for a, b in (("[3,6]", "[3, 6]"), ("[ 3 , 6 , ]", "[3, 6]"), ('"P"', "'P'"), ("3  6", "3 6")):
            self.assertEqual(ce.norm_reponse(a), ce.norm_reponse(b))
        self.assertNotEqual(ce.norm_reponse("3, 6"), ce.norm_reponse("3 6"))
        self.assertNotEqual(ce.norm_reponse("p"), ce.norm_reponse("P"))

    def test_retour_avec_options(self):
        d = un_exercice(4)
        d["exercices"][0]["niveaux"][0]["items"][0]["retour"] = "Relis la boucle."
        self.assertTrue(any("ne servent qu'à une sortie à taper" in e for e in erreurs(d)))

    def test_arbre_trop_grand(self):
        def peigne(n):
            return None if n == 0 else {"v": "N%02d" % n, "g": peigne(n - 1)}
        d = banque_preambule(["sortie"])
        q = d["exercices"][0]["niveaux"][0]["items"][0]
        q["arbre"] = peigne(10)  # étiquettes de 3 caractères (N01…N10) : colonnes de 40, 8,6 px
        self.assertTrue(any("10 nœuds" in x and "illisibles" in x for x in erreurs(d)))
        q["arbre"] = peigne(9)  # 9,6 px : signalé
        self.assertEqual(erreurs(d), [])
        self.assertTrue(any("9 nœuds" in x and "9,6 px" in x for x in avertissements(d)))
        def court(n):
            return None if n == 0 else {"v": n, "g": court(n - 1)}
        q["arbre"] = court(9)  # étiquettes courtes : colonnes de 32, 12 px, rien à signaler
        self.assertEqual(erreurs(d), [])
        self.assertFalse(any("nœuds" in x for x in avertissements(d)))
        q["arbre"] = court(12)  # 9 px
        self.assertTrue(any("12 nœuds" in x for x in erreurs(d)))
        self.assertEqual([ce.police_320(court(k)) for k in (7, 8, 9, 10, 11)], [12, 12, 12, 10.8, 9.8])

    def test_etiquette_comme_la_page(self):
        # T417 : la page écrit String(v) ; une étiquette 10.0 (lue en float par Python) s'affiche « 10 »
        def flottants(n):
            return None if n == 0 else {"v": float(n + 9), "g": flottants(n - 1)}
        a = json.loads(json.dumps(flottants(9)))  # étiquettes 10.0 à 18.0
        self.assertEqual(sorted(ce.etiquettes(a)), [str(k) for k in range(10, 19)])
        self.assertEqual(ce.police_320(a), 12)  # 2 caractères : colonnes de 32, comme dans la page
        self.assertEqual([ce.etiquette(v) for v in (2.5, -3.0, 7, "10.0", "A")], ["2.5", "-3", "7", "10.0", "A"])

    def test_numero_de_ligne_du_message(self):
        # T414 : le message cite le numéro de l'écran (préambule de 5 lignes + code) ; calculé sur le code seul, il est faux
        d = banque_preambule(["erreur"])
        for niv in d["exercices"][0]["niveaux"]:
            niv["items"][0].update({
                "but": "Afficher 0, puis 1.", "lignes": ["a = Noeud(0)", "for k in range(2):", "print(k)"], "ligne": 2,
                "corrections": ["    print(k)", "    print(a.valeur)", "    print(k + 1)"], "bonne": 0, "affiche": "0\n1",
                "message": "IndentationError: expected an indented block after 'for' statement on line 7"})
        self.assertEqual(erreurs(d), [])  # à l'endroit : le `for` est la ligne 7 de l'écran
        self.assertFalse(any("diffère un peu" in x for x in avertissements(d)))
        d["exercices"][0]["niveaux"][1]["items"][0]["message"] = "IndentationError: expected an indented block after 'for' statement on line 2"
        e = erreurs(d)  # à l'envers : « on line 2 » compte sans le préambule
        self.assertEqual(len(e), 1)
        self.assertIn("niveau 2", e[0])
        self.assertIn("autre numéro de ligne", e[0])
        self.assertEqual(ce.sans_numero_de_ligne("SyntaxError: unterminated string literal (detected at line 3)"),
                         ce.sans_numero_de_ligne("SyntaxError: unterminated string literal (detected at line 8)"))
        self.assertNotEqual(ce.sans_numero_de_ligne("IndexError: list index out of range"),
                            ce.sans_numero_de_ligne("IndexError: tuple index out of range"))

    def test_sql_sans_preambule(self):
        d = banque_preambule(["sortie"])
        d["theme"]["langage"] = "sql"
        d["base_sql"] = "CREATE TABLE t (n INT);"
        self.assertTrue(any("qu'en Python" in x for x in erreurs(d)))


if __name__ == "__main__":
    unittest.main()
