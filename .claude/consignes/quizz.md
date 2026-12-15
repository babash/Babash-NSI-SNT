# Quizz : cours-quizz et QCM Pronote, le résumé

Pour qui écrit, révise, relit ou publie un cours-quizz de QuizzNSI (dépôt `babash/quizz-nsi`) ou un QCM Pronote (`qcm/`). À lire avec `exigence-de-qualite.md` et `ecriture.md`. Détail : `detail/quizz.md`. Formats : `cours/FORMAT.md` du dépôt `quizz-nsi`, `qcm/LISEZMOI.md`.

## Ce que l'enseignant cherche
Apprendre par la question, avec peu de texte, et corriger l'erreur avec bienveillance : chaque distracteur vient d'une erreur typique, chaque retour explique comment raisonner. Un QCM Pronote tourne seul, sans intervention de l'enseignant·e.

## Pour tous les quizz
1. **Une note de cadrage validée avant toute génération** ; pour les QCM Pronote, le chef d'orchestre la valide par délégation. (règle 22, 20/11)
2. **Des questions à choix unique à 4 options par défaut**, un retour par option. D'autres types (association, nombre simple, réponse courte de 1 à 3 mots) se décident, avec mesure, dans la note de cadrage. (règle 22, 8/12)
3. **Le nom et l'objectif affichés d'une question ne contiennent jamais sa réponse ; le retour d'une option fausse ne donne pas la bonne.** (N6, N7)
4. **La bonne option ne se repère pas à sa forme** ; une option fausse n'est jamais une phrase vraie « mais pas la bonne raison ». (règle 22, QCM-1, QCM-2, QCM-6 ; contrôle : `.github/gardien/qcu_forme.py`)
5. **La révision d'un quizz existant ne touche que la forme**, jamais le fond ; une erreur de fond se corrige avec l'accord du chef d'orchestre. Exception décidée : le QCM « Bases 2 et 16 », à condenser. (règle 22, 20/11, 15/12)
6. Deux quizz voisins ne posent pas la même question ; un même quizz ne reprend pas deux fois la même forme d'exemple. (N10, QCM-5)
7. **« Trouve l'erreur »** : une erreur dont le symptôme dépend de l'entrée, et le message réel. (N8)
8. **Écriture** : « quizz » avec deux z dans tout texte affiché ; « QCM » reste « QCM ». Titres : « QCM Pronote : … » ; « Cours-quizz : … » et « Révision-Quizz : … » dans la bibliothèque du site seulement, sans préfixe dans QuizzNSI. (7/12, 8/12, 15/12)
9. **Une durée compte le travail**, pas seulement la lecture : un calcul à étapes a son temps au barème, essayé sur la question la plus calculatoire. (QCM-10)

## Les QCM Pronote
10. **Tous s'autocorrigent** : aucun type à correction manuelle ; une réponse saisie seulement si Pronote accepte seul toutes les écritures justes raisonnables. (8/12)
11. **Ils tutoient** : consignes et retours. (8/12 ; remplace « énoncés impersonnels »)
12. **L'ouverture** (à quoi sert le quizz, notions, durée, comment on répond ; adressée à l'élève) va en tête de la question 1 et dans la consigne du devoir. Pronote ne garde que le nom, le niveau et la matière. (8/12)
13. **Ce qui passe dans Pronote** est écrit dans `qcm/LISEZMOI.md` : dessins en SVG en ligne, jamais de dessin dans un retour (l'import échoue). (8/12)
14. **Le retour d'une réponse presque juste dit d'abord ce qui est juste**, sans désigner la bonne case. (8/12, QCM-7)
15. **Le corrigé et la fiche ne décrivent que ce que contient le fichier importé** ; le corrigé donne l'erreur visée par chaque option-dessin. (QCM-4, QCM-9)
16. Format XML Moodle, toutes les balises obligatoires ; code coloré lisible en noir et blanc. (règle 22 ; contrôle : `qcm/outils/verifier_qcm.py`)
17. Type de ressource « QCM Pronote », seul. (7/12)
18. **Un texte de générateur se lit dans le fichier produit** (type, ordre, notation) ; le non-essayé dans Pronote est dit « à essayer ». (QCM-11)

## Les cours-quizz
19. **En tête de séquence**, et en tête de chaque thème de la vitrine. (20/11)
20. **Deux gabarits** : `introduction` (12 questions, 8 écrans de cours de 25 mots au plus, « 20 minutes environ ») et `revision` (20 questions à choix). (20/11, 1/12 ; contrôle : le vérificateur du dépôt)
21. **Aucun renvoi à « l'écran suivant » ou « précédent »** : il est faux en « Rejouer », en « Questions seules » et à l'impression. (1/12)
22. **La première question est courte** : 40 mots au plus, options comprises. (N9)
23. Code : 27 caractères au plus par ligne. L'écran de question garde son style : une couleur et une forme par réponse. (20/11, C4)
24. Types : introduction = « Cours » et « Quizz » ; révision = « Quizz ». (7/12)
25. En séance : le podium, les points et les flammes sont des exceptions assumées ; une séance tient à 40 élèves. (24/11, 8/12 ; voir `applications.md`)

## Quand lire le détail
Pour un type de question nouveau dans Pronote, un retour à plusieurs causes, la frontière entre forme et fond, les réglages d'une séance, ou pour relire comme Critique ou Gardien : `detail/quizz.md`.
