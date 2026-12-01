# Le voyage, du courant à la programmation : sources

Par Babash - NSI Tani Malandi. Contenu sous licence CC BY-SA 4.0, code (`voyage.js`, `voyage.css`, `calculs.py`) sous licence MIT. Pages produites avec l'aide de l'IA (T223, 1/12/2026).

## Les fichiers

- `../index.html` : l'accueil du voyage et ses trois escales (2 et 3 : à venir).
- `../escale-1.html` : escale 1, « Il n'y a que des interrupteurs ».
- `../voyage.css` : la mise en page propre au voyage, chargée après `assets/signal-commun.css` et `assets/applis.css` (piste B), couleurs du site seulement.
- `../voyage.js` : le choix clair / obscur, les bancs d'interrupteurs, les questions et leur échelle d'aide (la même que les TD en ligne). Rien n'est envoyé ni enregistré.
- `calculs.py` : calcule chaque nombre affiché (réponses, exemple résolu, anecdotes) et vérifie qu'il est dans la page. À relancer après toute modification :
  `python3 -I nsi-premiere/fichiers/voyage-courant-programmation/source/calculs.py`

## Les faits de l'escale 1 et leurs sources (vérifiées le 1/12/2026)

| Fait affiché | Source |
|---|---|
| ENIAC (1946) : 17 468 tubes ; un ou deux tubes perdus par jour en marche continue | [ENIAC, Wikipédia](https://fr.wikipedia.org/wiki/ENIAC) |
| Six programmeuses de l'ENIAC | [ENIAC, Wikipédia](https://fr.wikipedia.org/wiki/ENIAC) ; fiche « Les programmeuses de l'ENIAC » de la Timeline (dépôt `timeline-nsi`) |
| Premier transistor, Bell Labs, décembre 1947 (démonstration du 23/12) ; Bardeen, Brattain, Shockley ; Nobel 1956 | [History of the transistor, Wikipedia](https://en.wikipedia.org/wiki/History_of_the_transistor) |
| Le « transistron » de Mataré et Welker, Aulnay-sous-Bois, brevet du 13/08/1948 | [History of the transistor, Wikipedia](https://en.wikipedia.org/wiki/History_of_the_transistor) |
| Premier circuit intégré de Jack Kilby, 12/09/1958 | [Invention of the integrated circuit, Wikipedia](https://en.wikipedia.org/wiki/Invention_of_the_integrated_circuit) |
| Premier microprocesseur, novembre 1971, 2 300 transistors | [Intel, « The story of the Intel 4004 »](https://www.intel.com/content/www/us/en/history/museum-story-of-intel-4004.html) |
| Puces de téléphone de plus de 15 milliards de transistors (15 milliards en 2021, 19 milliards en 2023) | [Transistor count, Wikipedia](https://en.wikipedia.org/wiki/Transistor_count) |
| Le clip « Gangnam Style » dépasse 2 147 483 647 vues (décembre 2014) ; la plateforme annonce le passage du compteur à 64 bits | [Guinness World Records](https://guinnessworldrecords.com/world-records/381953-first-youtube-video-to-require-a-64-bit-counter), [CBS News, 3/12/2014](https://www.cbsnews.com/news/how-gangnam-style-broke-youtubes-view-counter/) |
| … mais selon la plateforme, le changement était fait avant ; les chiffres « fous » venaient d'une animation au survol (plaisanterie) | [Make Tech Easier](https://maketecheasier.com/mte-q-how-did-one-music-video-expose-youtubes-32-bit-ceiling-at-2147483647-views-in-late-2014-without-actually-breaking-the-counter/), [Yahoo Tech](https://www.yahoo.com/tech/gangnam-style-broke-youtubes-view-counter-104249364939.html) |
| Le niveau 256 d'un jeu d'arcade de 1980 : compteur sur un octet, moitié droite de l'écran brouillée, niveau impossible à finir | [« The Pac-Man Dossier », Game Developer](https://www.gamedeveloper.com/design/the-pac-man-dossier), chapitre 5 |
| Bug de 2038 : secondes depuis le 1/1/1970 sur 32 bits signés, 19/01/2038 à 3 h 14 min 7 s UTC, retour en 1901 | [Bug de l'an 2038, Wikipédia](https://fr.wikipedia.org/wiki/Bug_de_l%27an_2038) ; date et heure calculées par `calculs.py` |
| Vidéo : « Electronic Computing », Crash Course Computer Science n° 2, 10 min 44 s, en anglais | [thecrashcourse.com](https://thecrashcourse.com/courses/electronic-computing-crash-course-computer-science-2/), durée : [Lesson Planet](https://lessonplanet.com/teachers/electronic-computing-crash-course-computer-science-2) |

Le nom du jeu d'arcade n'est pas écrit dans la page (il n'est pas nécessaire pour comprendre). Le titre du clip y est écrit à la demande de l'enseignant (1/12).
