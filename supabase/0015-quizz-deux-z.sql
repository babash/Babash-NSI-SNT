begin;
-- =============================================================================
--  Base unique : « quizz » avec deux z dans 32 textes du catalogue
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Nom de migration : base_unique_0015_quizz_deux_z
--  Fichier proposé : supabase/0015-quizz-deux-z.sql du dépôt du site (T333)
-- =============================================================================
--  PROPOSITION : rien n'est appliqué. Relu par un Gardien (T336) le 14/12
--  pour le code ; à montrer à l'enseignant (règle M4) ; pas collé.
--  Suppose 0007, 0008, le catalogue 0010 et 0014 appliqués (en base depuis le
--  8/12). Ne modifie pas 0010. Indépendant de 0011, 0012, 0013,
--  vacances_0003 et vacances_0004 : se colle avant ou après eux.
--
--  En bref, pour l'enseignant (décision du 7/12 : « Quizz avec deux z
--  partout » ; « QCM reste QCM ») :
--   1. 32 textes du catalogue passent de « cours-quiz » à « cours-quizz », dans
--      4 tables du catalogue, et rien d'autre :
--      - 3 descriptions d'objets d'avatar (le chapeau-pion, le dé de la
--        Flottille, la flamme apprivoisée : « Se gagne avec un haut fait : … ») ;
--      - 3 descriptions de hauts faits de QuizzNSI (Jusqu’au bout, Tour du
--        plateau, Rebond) ;
--      - 1 ligne du barème (« Cours-quizz suivi jusqu'au bout ») ;
--      - 25 noms d'activités reconnues (« Cours-quizz : Graphes »…).
--      Où ils s'affichent aujourd'hui : seules les 3 descriptions de hauts
--      faits, dans la planque de l'élève (onglet « Hauts faits », partie
--      QuizzNSI, si une de ses classes utilise QuizzNSI). Les 25 noms
--      d'activités s'afficheront dans le journal de ses crédits quand QuizzNSI
--      donnera des crédits (séances, 0011). Aucune page n'affiche les 3
--      descriptions d'objets ni la ligne du barème (le journal montre le nom
--      de l'activité) ; l'espace enseignant·e montre la clé, pas ces textes.
--   2. Aucune clé ne change : ni les identifiants (quiz:graphes,
--      cours_quiz_suivi, jusqu-au-bout…), ni le code de l'application
--      (quizz_nsi), ni aucune fonction, table, colonne ou droit. Les
--      commentaires techniques des tables (invisibles des élèves) ne changent
--      pas.
--   3. Aucun effacement ; aucune donnée d'élève lue, écrite ni nouvelle : les
--      gains pointent vers ces lignes par leur clé (aucun gain de QuizzNSI
--      en base le 14/12 : il ne peut pas encore en donner) et afficheront le
--      nouveau nom.
--   4. Chaque texte est changé par sa clé, seulement s'il est exactement le
--      texte attendu. Si une ligne manque ou si un texte n'est pas celui
--      attendu, arrêt avant toute modification ; si la migration est déjà là,
--      arrêt aussi, sans rien modifier.
--   5. Au moindre écart, le contrôle final annule tout.
--   6. Retour en arrière : 0015-quizz-deux-z-inverse.sql (les 32 textes
--      reviennent à un z). Vérification : 0015-quizz-deux-z-verification.sql.
--
--  Risques : aucun effacement, aucune donnée d'élève. Risque accepté, comme
--  pour 0010 : l'espace enseignant·e reste ouvert tel quel (décision du 24/11) ;
--  cette migration n'y change rien.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.activites') is null or not exists (select 1 from commun.elements where id = 'tete:bandana') then
    raise exception 'Le catalogue (0010) manque : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Les 32 textes : la table, la clé, le texte avant, le texte après
-- -----------------------------------------------------------------------------
-- Une table de travail, effacée à la fin de la transaction.
create temporary table textes_0015 (
  texte  text not null check (texte in ('elements.description', 'hauts_faits.description', 'baremes.nom', 'activites.nom')),
  cle1   text not null,
  cle2   text not null,
  avant  text not null,
  apres  text not null,
  primary key (texte, cle1, cle2)
) on commit drop;

insert into textes_0015 (texte, cle1, cle2, avant, apres) values
  ('elements.description', 'autour:flamme_apprivoisee', '',
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.',
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
  ('elements.description', 'main:de_flottille', '',
   'Se gagne avec un haut fait : Suis ton premier cours-quiz jusqu’au bout, en classe.',
   'Se gagne avec un haut fait : Suis ton premier cours-quizz jusqu’au bout, en classe.'),
  ('elements.description', 'tete:chapeau_pion', '',
   'Se gagne avec un haut fait : Suis en classe des cours-quiz de trois thèmes différents du programme.',
   'Se gagne avec un haut fait : Suis en classe des cours-quizz de trois thèmes différents du programme.'),
  ('hauts_faits.description', 'quizz_nsi', 'jusqu-au-bout',
   'Suis ton premier cours-quiz jusqu’au bout, en classe.',
   'Suis ton premier cours-quizz jusqu’au bout, en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'rebond',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'tour-du-plateau',
   'Suis en classe des cours-quiz de trois thèmes différents du programme.',
   'Suis en classe des cours-quizz de trois thèmes différents du programme.'),
  ('baremes.nom', 'quizz_nsi', 'cours_quiz_suivi',
   'Cours-quiz suivi jusqu''au bout',
   'Cours-quizz suivi jusqu''au bout'),
  ('activites.nom', 'quizz_nsi', 'quiz:abr',
   'Cours-quiz : Arbres binaires de recherche',
   'Cours-quizz : Arbres binaires de recherche'),
  ('activites.nom', 'quizz_nsi', 'quiz:arbres-binaires',
   'Cours-quiz : Arbres binaires',
   'Cours-quizz : Arbres binaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:binaire',
   'Cours-quiz : Binaire et hexadécimal',
   'Cours-quizz : Binaire et hexadécimal'),
  ('activites.nom', 'quizz_nsi', 'quiz:chaines',
   'Cours-quiz : Chaînes de caractères',
   'Cours-quizz : Chaînes de caractères'),
  ('activites.nom', 'quizz_nsi', 'quiz:conditions-boucles',
   'Cours-quiz : Conditions et boucles',
   'Cours-quizz : Conditions et boucles'),
  ('activites.nom', 'quizz_nsi', 'quiz:dichotomie',
   'Cours-quiz : Recherche dichotomique',
   'Cours-quizz : Recherche dichotomique'),
  ('activites.nom', 'quizz_nsi', 'quiz:dictionnaires',
   'Cours-quiz : Dictionnaires',
   'Cours-quizz : Dictionnaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:fonctions',
   'Cours-quiz : Fonctions',
   'Cours-quizz : Fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:gloutons',
   'Cours-quiz : Algorithmes gloutons',
   'Cours-quizz : Algorithmes gloutons'),
  ('activites.nom', 'quizz_nsi', 'quiz:graphes',
   'Cours-quiz : Graphes',
   'Cours-quizz : Graphes'),
  ('activites.nom', 'quizz_nsi', 'quiz:listes',
   'Cours-quiz : Tableaux (listes)',
   'Cours-quizz : Tableaux (listes)'),
  ('activites.nom', 'quizz_nsi', 'quiz:parcours-tableau',
   'Cours-quiz : Parcours d’un tableau',
   'Cours-quizz : Parcours d’un tableau'),
  ('activites.nom', 'quizz_nsi', 'quiz:piles-files',
   'Cours-quiz : Piles et files',
   'Cours-quizz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:poo',
   'Cours-quiz : Programmation objet',
   'Cours-quizz : Programmation objet'),
  ('activites.nom', 'quizz_nsi', 'quiz:processus',
   'Cours-quiz : Processus et ordonnancement',
   'Cours-quizz : Processus et ordonnancement'),
  ('activites.nom', 'quizz_nsi', 'quiz:recursivite',
   'Cours-quiz : Récursivité',
   'Cours-quizz : Récursivité'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-conditions-boucles',
   'Cours-quiz : Séance de révision : conditions, boucles, fonctions',
   'Cours-quizz : Séance de révision : conditions, boucles, fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-piles-files',
   'Cours-quiz : Piles et files',
   'Cours-quizz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-poo-piles-files',
   'Cours-quiz : POO, piles, files et rappels',
   'Cours-quizz : POO, piles, files et rappels'),
  ('activites.nom', 'quizz_nsi', 'quiz:routage',
   'Cours-quiz : Routage : RIP et OSPF',
   'Cours-quizz : Routage : RIP et OSPF'),
  ('activites.nom', 'quizz_nsi', 'quiz:sql',
   'Cours-quiz : Bases de données et SQL',
   'Cours-quizz : Bases de données et SQL'),
  ('activites.nom', 'quizz_nsi', 'quiz:tri-fusion',
   'Cours-quiz : Tri fusion',
   'Cours-quizz : Tri fusion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tris',
   'Cours-quiz : Tris par sélection et insertion',
   'Cours-quizz : Tris par sélection et insertion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tuples',
   'Cours-quiz : P-uplets (tuples)',
   'Cours-quizz : P-uplets (tuples)'),
  ('activites.nom', 'quizz_nsi', 'quiz:variables',
   'Cours-quiz : Variables et opérateurs',
   'Cours-quizz : Variables et opérateurs');

-- -----------------------------------------------------------------------------
-- 2. Garde-fou : chaque ligne est là, avec exactement le texte attendu
-- -----------------------------------------------------------------------------
do $$
declare n_attendu integer; n_autre integer; ecart text;
begin
  if (select count(*) from textes_0015) <> 32 then
    raise exception 'La liste des textes n''a pas 32 lignes : arrêt, rien n''a été modifié.';
  end if;
  select count(*) filter (where x.courant = x.avant), count(*) filter (where x.courant = x.apres),
         min(case when x.courant is distinct from x.avant then x.texte || ' ' || x.cle1 || ' ' || x.cle2 end)
    into n_attendu, n_autre, ecart
    from (select t.*, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
            from textes_0015 t) x;
  if n_autre = 32 then
    raise exception 'La migration 0015 (quizz avec deux z) est déjà là : arrêt, rien n''a été modifié.';
  end if;
  if n_attendu <> 32 then
    raise exception 'Une ligne manque ou un texte n''est pas celui attendu (%) : arrêt, rien n''a été modifié.', ecart;
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 3. Les textes, un par un, par leur clé (seulement s'ils sont exactement ceux attendus)
-- -----------------------------------------------------------------------------
update commun.elements e set description = t.apres from textes_0015 t
 where t.texte = 'elements.description' and e.id = t.cle1 and e.description = t.avant;
update commun.hauts_faits h set description = t.apres from textes_0015 t
 where t.texte = 'hauts_faits.description' and h.application = t.cle1 and h.id = t.cle2 and h.description = t.avant;
update commun.baremes b set nom = t.apres from textes_0015 t
 where t.texte = 'baremes.nom' and b.application = t.cle1 and b.evenement = t.cle2 and b.nom = t.avant;
update commun.activites a set nom = t.apres from textes_0015 t
 where t.texte = 'activites.nom' and a.application = t.cle1 and a.cle = t.cle2 and a.nom = t.avant;

-- -----------------------------------------------------------------------------
-- 4. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare n_fait integer; n_reste integer;
begin
  select count(*) filter (where x.courant = x.apres) into n_fait
    from (select t.*, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
            from textes_0015 t) x;
  n_reste := (select count(*) from commun.elements where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)')
          + (select count(*) from commun.hauts_faits where nom ~* 'quiz(?!z)' or description ~* 'quiz(?!z)' or coalesce(indice, '') ~* 'quiz(?!z)')
          + (select count(*) from commun.baremes where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.activites where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.emplacements where nom ~* 'quiz(?!z)')
          + (select count(*) from commun.applications where nom ~* 'quiz(?!z)');
  if n_fait <> 32 or n_reste <> 0 then
    raise exception 'Contrôle final : % texte(s) sur 32 à deux z, % texte(s) encore à un z. Tout est annulé.', n_fait, n_reste;
  end if;
end $$;

commit;
