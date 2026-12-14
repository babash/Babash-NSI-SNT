-- Après base_unique_0015_quizz_deux_z : vérification en lecture seule (le catalogue, métadonnées et count(*) ;
-- aucune valeur d'une colonne de données d'élèves n'est lue). Se colle dans l'éditeur SQL, ou se lance par l'outil
-- execute_sql. Tout doit être « ok ». Les comptes du catalogue (148, 33, 9, 134) sont ceux du 14/12 : une migration
-- qui ajoute des éléments, des hauts faits ou des activités (0011, 0012…) les change.
with attendus(texte, cle1, cle2, apres) as (values
    ('elements.description', 'autour:flamme_apprivoisee', '', 'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
    ('elements.description', 'main:de_flottille', '', 'Se gagne avec un haut fait : Suis ton premier cours-quizz jusqu’au bout, en classe.'),
    ('elements.description', 'tete:chapeau_pion', '', 'Se gagne avec un haut fait : Suis en classe des cours-quizz de trois thèmes différents du programme.'),
    ('hauts_faits.description', 'quizz_nsi', 'jusqu-au-bout', 'Suis ton premier cours-quizz jusqu’au bout, en classe.'),
    ('hauts_faits.description', 'quizz_nsi', 'rebond', 'Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
    ('hauts_faits.description', 'quizz_nsi', 'tour-du-plateau', 'Suis en classe des cours-quizz de trois thèmes différents du programme.'),
    ('baremes.nom', 'quizz_nsi', 'cours_quiz_suivi', 'Cours-quizz suivi jusqu''au bout'),
    ('activites.nom', 'quizz_nsi', 'quiz:abr', 'Cours-quizz : Arbres binaires de recherche'),
    ('activites.nom', 'quizz_nsi', 'quiz:arbres-binaires', 'Cours-quizz : Arbres binaires'),
    ('activites.nom', 'quizz_nsi', 'quiz:binaire', 'Cours-quizz : Binaire et hexadécimal'),
    ('activites.nom', 'quizz_nsi', 'quiz:chaines', 'Cours-quizz : Chaînes de caractères'),
    ('activites.nom', 'quizz_nsi', 'quiz:conditions-boucles', 'Cours-quizz : Conditions et boucles'),
    ('activites.nom', 'quizz_nsi', 'quiz:dichotomie', 'Cours-quizz : Recherche dichotomique'),
    ('activites.nom', 'quizz_nsi', 'quiz:dictionnaires', 'Cours-quizz : Dictionnaires'),
    ('activites.nom', 'quizz_nsi', 'quiz:fonctions', 'Cours-quizz : Fonctions'),
    ('activites.nom', 'quizz_nsi', 'quiz:gloutons', 'Cours-quizz : Algorithmes gloutons'),
    ('activites.nom', 'quizz_nsi', 'quiz:graphes', 'Cours-quizz : Graphes'),
    ('activites.nom', 'quizz_nsi', 'quiz:listes', 'Cours-quizz : Tableaux (listes)'),
    ('activites.nom', 'quizz_nsi', 'quiz:parcours-tableau', 'Cours-quizz : Parcours d’un tableau'),
    ('activites.nom', 'quizz_nsi', 'quiz:piles-files', 'Cours-quizz : Piles et files'),
    ('activites.nom', 'quizz_nsi', 'quiz:poo', 'Cours-quizz : Programmation objet'),
    ('activites.nom', 'quizz_nsi', 'quiz:processus', 'Cours-quizz : Processus et ordonnancement'),
    ('activites.nom', 'quizz_nsi', 'quiz:recursivite', 'Cours-quizz : Récursivité'),
    ('activites.nom', 'quizz_nsi', 'quiz:revision-conditions-boucles', 'Cours-quizz : Séance de révision : conditions, boucles, fonctions'),
    ('activites.nom', 'quizz_nsi', 'quiz:revision-piles-files', 'Cours-quizz : Piles et files'),
    ('activites.nom', 'quizz_nsi', 'quiz:revision-poo-piles-files', 'Cours-quizz : POO, piles, files et rappels'),
    ('activites.nom', 'quizz_nsi', 'quiz:routage', 'Cours-quizz : Routage : RIP et OSPF'),
    ('activites.nom', 'quizz_nsi', 'quiz:sql', 'Cours-quizz : Bases de données et SQL'),
    ('activites.nom', 'quizz_nsi', 'quiz:tri-fusion', 'Cours-quizz : Tri fusion'),
    ('activites.nom', 'quizz_nsi', 'quiz:tris', 'Cours-quizz : Tris par sélection et insertion'),
    ('activites.nom', 'quizz_nsi', 'quiz:tuples', 'Cours-quizz : P-uplets (tuples)'),
    ('activites.nom', 'quizz_nsi', 'quiz:variables', 'Cours-quizz : Variables et opérateurs')
),
courants as (
  select t.texte, t.apres, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
    from attendus t
),
r(controle, attendu, trouve) as (
  select 'textes à deux z en place (3 objets, 3 hauts faits, 1 barème, 25 activités)', '3/3/1/25',
         (select count(*) filter (where texte = 'elements.description' and courant = apres) || '/'
              || count(*) filter (where texte = 'hauts_faits.description' and courant = apres) || '/'
              || count(*) filter (where texte = 'baremes.nom' and courant = apres) || '/'
              || count(*) filter (where texte = 'activites.nom' and courant = apres) from courants)
  union all select 'textes affichés du catalogue encore à un z', '0',
         ((select count(*) from commun.elements where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)')
          + (select count(*) from commun.hauts_faits where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)' or coalesce(indice, '') ~* 'quiz(?!z)')
          + (select count(*) from commun.baremes where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.activites where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.emplacements where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.applications where nom ~* 'quiz(?!z)'))::text
  union all select 'clés gardées : activités quiz:… de quizz_nsi', '25',
         (select count(*) from commun.activites where application = 'quizz_nsi' and cle like 'quiz:%')::text
  union all select 'clés gardées : barème quizz_nsi/cours_quiz_suivi (15, activité connue)', '15/true',
         (select xp || '/' || activite_connue from commun.baremes where application = 'quizz_nsi' and evenement = 'cours_quiz_suivi')
  union all select 'clés gardées : hauts faits jusqu-au-bout, tour-du-plateau, rebond', '3',
         (select count(*) from commun.hauts_faits where application = 'quizz_nsi' and id in ('jusqu-au-bout', 'tour-du-plateau', 'rebond'))::text
  union all select 'clés gardées : objets de_flottille, chapeau_pion, flamme_apprivoisee', '3',
         (select count(*) from commun.elements where id in ('main:de_flottille', 'tete:chapeau_pion', 'autour:flamme_apprivoisee'))::text
  union all select 'catalogue : éléments / hauts faits / barèmes / activités (rien d''effacé)', '148/33/9/134',
         (select count(*) from commun.elements) || '/' || (select count(*) from commun.hauts_faits) || '/'
           || (select count(*) from commun.baremes) || '/' || (select count(*) from commun.activites)
  union all select 'tables de commun sans RLS ou ouvertes', '0', (select count(*) from pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r'
       and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select,insert,update,delete')))::text
)
select controle, attendu, trouve, case when attendu = trouve then 'ok' else 'ÉCART' end as verdict from r;
