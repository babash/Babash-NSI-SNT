begin;
-- =============================================================================
--  Base unique : retour en arrière de 0015 (« quizz » avec deux z)
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Fichier proposé : supabase/0015-quizz-deux-z-inverse.sql du dépôt du site (T333)
-- =============================================================================
--  Rend les 32 textes tels qu'avant 0015 (« cours-quiz » à un z), chacun par
--  sa clé, seulement s'il est exactement le texte que 0015 a mis. Arrêt sans
--  rien modifier si 0015 n'est pas là, si une ligne manque ou si un texte a
--  changé depuis. Aucun effacement, aucune donnée d'élève.
--  À passer avant l'inverse de 0014 et celui de 0010.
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
-- 1. Les 32 textes : la table, la clé, le texte laissé par 0015, le texte d'avant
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
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.',
   'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.'),
  ('elements.description', 'main:de_flottille', '',
   'Se gagne avec un haut fait : Suis ton premier cours-quizz jusqu’au bout, en classe.',
   'Se gagne avec un haut fait : Suis ton premier cours-quiz jusqu’au bout, en classe.'),
  ('elements.description', 'tete:chapeau_pion', '',
   'Se gagne avec un haut fait : Suis en classe des cours-quizz de trois thèmes différents du programme.',
   'Se gagne avec un haut fait : Suis en classe des cours-quiz de trois thèmes différents du programme.'),
  ('hauts_faits.description', 'quizz_nsi', 'jusqu-au-bout',
   'Suis ton premier cours-quizz jusqu’au bout, en classe.',
   'Suis ton premier cours-quiz jusqu’au bout, en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'rebond',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quizz en classe.',
   'Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.'),
  ('hauts_faits.description', 'quizz_nsi', 'tour-du-plateau',
   'Suis en classe des cours-quizz de trois thèmes différents du programme.',
   'Suis en classe des cours-quiz de trois thèmes différents du programme.'),
  ('baremes.nom', 'quizz_nsi', 'cours_quiz_suivi',
   'Cours-quizz suivi jusqu''au bout',
   'Cours-quiz suivi jusqu''au bout'),
  ('activites.nom', 'quizz_nsi', 'quiz:abr',
   'Cours-quizz : Arbres binaires de recherche',
   'Cours-quiz : Arbres binaires de recherche'),
  ('activites.nom', 'quizz_nsi', 'quiz:arbres-binaires',
   'Cours-quizz : Arbres binaires',
   'Cours-quiz : Arbres binaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:binaire',
   'Cours-quizz : Binaire et hexadécimal',
   'Cours-quiz : Binaire et hexadécimal'),
  ('activites.nom', 'quizz_nsi', 'quiz:chaines',
   'Cours-quizz : Chaînes de caractères',
   'Cours-quiz : Chaînes de caractères'),
  ('activites.nom', 'quizz_nsi', 'quiz:conditions-boucles',
   'Cours-quizz : Conditions et boucles',
   'Cours-quiz : Conditions et boucles'),
  ('activites.nom', 'quizz_nsi', 'quiz:dichotomie',
   'Cours-quizz : Recherche dichotomique',
   'Cours-quiz : Recherche dichotomique'),
  ('activites.nom', 'quizz_nsi', 'quiz:dictionnaires',
   'Cours-quizz : Dictionnaires',
   'Cours-quiz : Dictionnaires'),
  ('activites.nom', 'quizz_nsi', 'quiz:fonctions',
   'Cours-quizz : Fonctions',
   'Cours-quiz : Fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:gloutons',
   'Cours-quizz : Algorithmes gloutons',
   'Cours-quiz : Algorithmes gloutons'),
  ('activites.nom', 'quizz_nsi', 'quiz:graphes',
   'Cours-quizz : Graphes',
   'Cours-quiz : Graphes'),
  ('activites.nom', 'quizz_nsi', 'quiz:listes',
   'Cours-quizz : Tableaux (listes)',
   'Cours-quiz : Tableaux (listes)'),
  ('activites.nom', 'quizz_nsi', 'quiz:parcours-tableau',
   'Cours-quizz : Parcours d’un tableau',
   'Cours-quiz : Parcours d’un tableau'),
  ('activites.nom', 'quizz_nsi', 'quiz:piles-files',
   'Cours-quizz : Piles et files',
   'Cours-quiz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:poo',
   'Cours-quizz : Programmation objet',
   'Cours-quiz : Programmation objet'),
  ('activites.nom', 'quizz_nsi', 'quiz:processus',
   'Cours-quizz : Processus et ordonnancement',
   'Cours-quiz : Processus et ordonnancement'),
  ('activites.nom', 'quizz_nsi', 'quiz:recursivite',
   'Cours-quizz : Récursivité',
   'Cours-quiz : Récursivité'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-conditions-boucles',
   'Cours-quizz : Séance de révision : conditions, boucles, fonctions',
   'Cours-quiz : Séance de révision : conditions, boucles, fonctions'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-piles-files',
   'Cours-quizz : Piles et files',
   'Cours-quiz : Piles et files'),
  ('activites.nom', 'quizz_nsi', 'quiz:revision-poo-piles-files',
   'Cours-quizz : POO, piles, files et rappels',
   'Cours-quiz : POO, piles, files et rappels'),
  ('activites.nom', 'quizz_nsi', 'quiz:routage',
   'Cours-quizz : Routage : RIP et OSPF',
   'Cours-quiz : Routage : RIP et OSPF'),
  ('activites.nom', 'quizz_nsi', 'quiz:sql',
   'Cours-quizz : Bases de données et SQL',
   'Cours-quiz : Bases de données et SQL'),
  ('activites.nom', 'quizz_nsi', 'quiz:tri-fusion',
   'Cours-quizz : Tri fusion',
   'Cours-quiz : Tri fusion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tris',
   'Cours-quizz : Tris par sélection et insertion',
   'Cours-quiz : Tris par sélection et insertion'),
  ('activites.nom', 'quizz_nsi', 'quiz:tuples',
   'Cours-quizz : P-uplets (tuples)',
   'Cours-quiz : P-uplets (tuples)'),
  ('activites.nom', 'quizz_nsi', 'quiz:variables',
   'Cours-quizz : Variables et opérateurs',
   'Cours-quiz : Variables et opérateurs');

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
    raise exception 'La migration 0015 n''est pas là (les textes sont déjà à un z) : arrêt, rien n''a été modifié.';
  end if;
  if n_attendu <> 32 then
    raise exception 'Une ligne manque ou un texte n''est pas celui que 0015 a mis (%) : arrêt, rien n''a été modifié.', ecart;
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
declare n_fait integer;
begin
  select count(*) filter (where x.courant = x.apres) into n_fait
    from (select t.*, case t.texte
             when 'elements.description' then (select e.description from commun.elements e where e.id = t.cle1)
             when 'hauts_faits.description' then (select h.description from commun.hauts_faits h where h.application = t.cle1 and h.id = t.cle2)
             when 'baremes.nom' then (select b.nom from commun.baremes b where b.application = t.cle1 and b.evenement = t.cle2)
             when 'activites.nom' then (select a.nom from commun.activites a where a.application = t.cle1 and a.cle = t.cle2)
           end as courant
            from textes_0015 t) x;
  if n_fait <> 32 then
    raise exception 'Contrôle final du retour en arrière : % texte(s) sur 32 revenus à un z. Tout est annulé.', n_fait;
  end if;
end $$;

commit;
