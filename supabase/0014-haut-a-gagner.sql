begin;
-- =============================================================================
--  Base unique : un haut à gagner, le tee-shirt noir à tête de mort
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Nom de migration : base_unique_0014_haut_a_gagner
--  Fichier proposé : supabase/0014-haut-a-gagner.sql du dépôt du site (T217)
-- =============================================================================
--  PROPOSITION : rien n'est appliqué. À montrer à l'enseignant (règle M4),
--  après relecture par un Gardien.
--  Suppose 0007, 0008 et le catalogue 0010 appliqués. Ne modifie pas 0010.
--  Ordre décidé (1/12) : se colle juste après 0010 (et sa vérification),
--  avant 0012. Le moteur d'avatars 2.3 (T214) et les pages (T217b) se
--  publient ensuite, ensemble, une fois 0014 vérifiée ; on n'offre le
--  tee-shirt qu'après cette publication.
--
--  En bref, pour l'enseignant (décision du 1/12 : le tee-shirt noir à tête de
--  mort est un vrai haut à gagner) :
--   1. Le catalogue connaît désormais un emplacement « Le haut », de genre
--      « tenue », et un élément : « Tee-shirt noir à tête de mort », trophée
--      des gimmicks de la classe (famille classe), sans haut fait pour
--      l'instant. Il ne s'achète pas : il s'offre (« Offrir un trophée »,
--      déjà là avec 0010) ou se gagnera plus tard par un haut fait.
--   2. La vérification de l'avatar refuse ce haut à qui ne l'a pas reçu. Les
--      autres hauts (tee-shirt, maillots, veste…) restent gratuits pour tout
--      avatar : seul un haut inscrit au catalogue est vérifié.
--   3. Un compte qui porterait déjà ce haut sans l'avoir reçu (seulement en
--      écrivant la requête à la main, puisque les pages ne le proposent pas)
--      retrouve le haut par défaut. On s'attend à 0 compte : le chef
--      d'orchestre le compte en lecture juste avant le collage (supabase/
--      LISEZMOI.md, « 0014 »). Le collage peut aussi l'afficher (NOTICE),
--      mais l'éditeur SQL ne la montre pas toujours : le comptage fait foi.
--   4. Aucune table, aucune colonne, aucune fonction d'entrée nouvelle ; aucun
--      droit nouveau. Les commentaires des emplacements, des éléments, de la
--      vérification et de l'avatar sont mis à jour. Données d'élèves
--      nouvelles : aucune (le trophée offert porte le motif déjà prévu par
--      0010).
--   5. Au moindre écart, le contrôle final annule tout.
--   6. Retour en arrière : 0014-haut-a-gagner-inverse.sql (refusé dès que le
--      tee-shirt a été offert à quelqu'un : rien n'est retiré à un·e élève).
--
--  Risque accepté, comme pour 0010 : l'espace enseignant·e est ouvert à tous
--  (décision du 24/11) : qui en crée un peut s'offrir ce trophée, dans ses
--  propres classes ; c'est visible au journal de la classe.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.elements') is null or not exists (select 1 from commun.elements where id = 'tete:bandana') then
    raise exception 'Le catalogue (0010) manque : l''appliquer d''abord. Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.emplacements where id = 'haut') or exists (select 1 from commun.elements where emplacement = 'haut') then
    raise exception 'La migration 0014 (le haut à gagner) est déjà là : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Un emplacement de genre « tenue » : le haut
-- -----------------------------------------------------------------------------
alter table commun.emplacements drop constraint emplacements_genre_check;
alter table commun.emplacements add constraint emplacements_genre_check check (genre in ('objet', 'compagnon', 'tenue'));

insert into commun.emplacements (id, nom, genre, ordre) values
  ('haut', 'Le haut', 'tenue', 10);

comment on table commun.emplacements is
  'Commun. Les emplacements des objets de l''avatar (sur la tête, dans la main…), celui du compagnon, et celui du haut pour les hauts à gagner, ceux du moteur d''avatars du site. L''identité et les tenues (lignée, teint, corps, coiffure, haut, bas, chaussures, couleurs) sont gratuites pour tout avatar, sauf un haut inscrit au catalogue (emplacement haut, genre tenue) : un trophée, porté seulement par qui l''a. Le dessin n''est pas ici : la page le fait avec le moteur. Données d''élèves : non.';
comment on column commun.emplacements.genre is 'objet : un objet porté, un seul par emplacement ; compagnon : l''animal ou le robot qui accompagne l''avatar ; tenue : une pièce de la tenue (le haut) qui se gagne, alors que les autres pièces de la tenue sont libres.';
comment on table commun.elements is
  'Commun. Le catalogue des objets, des compagnons et des hauts à gagner de l''avatar : un identifiant, un nom, une famille et la façon de l''obtenir (libre, gagné par un haut fait, ou acheté avec des crédits). Aucun n''est réservé à une lignée ni à un genre. Le dessin n''est pas ici : le moteur d''avatars le trouve par l''identifiant. Un élément n''est jamais supprimé : retiré du catalogue, il reste à qui l''a. Rempli par la migration du catalogue (0010), sauf le margouillat, et par 0014 pour le haut à gagner. Données d''élèves : non.';

-- -----------------------------------------------------------------------------
-- 2. L'élément : le tee-shirt noir à tête de mort, trophée de la classe
-- -----------------------------------------------------------------------------
insert into commun.elements (id, emplacement, famille, nom, description, acces, prix, ordre) values
  ('haut:tshirt_tete_de_mort', 'haut', 'classe', 'Tee-shirt noir à tête de mort',
   'Un tee-shirt noir, la tête de mort blanche du pavillon de la Flottille : un trophée de la classe.', 'haut_fait', null, 1);

-- -----------------------------------------------------------------------------
-- 3. La vérification de l'avatar : un haut du catalogue doit être à soi
-- -----------------------------------------------------------------------------
-- Vérifie un avatar (la description du moteur d'avatars) pour un compte.
-- Renvoie l'avatar propre, ou null. L'identité et les tenues sont libres pour
-- tout avatar : seule leur forme est vérifiée (un identifiant court, une
-- couleur), et une valeur que le moteur ne connaît pas n'est pas dessinée.
-- Sauf un haut inscrit au catalogue (emplacement haut) : il doit être libre,
-- gagné ou offert à ce compte (0014).
-- Un objet ou un compagnon doit être libre, gagné ou acheté par ce compte.
create or replace function commun.verifier_avatar(p_compte uuid, p_avatar jsonb)
returns jsonb language plpgsql stable set search_path = '' as $$
declare k text; v jsonb;
begin
  if p_avatar is null or jsonb_typeof(p_avatar) <> 'object' or octet_length(p_avatar::text) > 600
     or (p_avatar ->> 'v') is distinct from '1'
     or exists (select 1 from jsonb_object_keys(p_avatar) x
                where x not in ('v', 'lignee', 'teint', 'corps', 'coiffure', 'cheveux', 'haut', 'bas', 'chaussures',
                                'objets', 'fauteuil', 'compagnon', 'couleurs')) then
    return null;
  end if;
  -- L'identité et les tenues : un identifiant court (ou, pour les cheveux, une couleur).
  for k, v in select * from jsonb_each(p_avatar - array['v', 'teint', 'objets', 'fauteuil', 'couleurs']) loop
    if jsonb_typeof(v) <> 'string' or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then return null; end if;
  end loop;
  -- Un haut à gagner (0014) : inscrit au catalogue, il doit être libre, gagné ou offert à ce compte.
  -- Un haut absent du catalogue reste gratuit.
  if p_avatar ? 'haut'
     and exists (select 1 from commun.elements x where x.id = 'haut:' || (p_avatar ->> 'haut'))
     and not exists (select 1 from commun.elements x
                      where x.id = 'haut:' || (p_avatar ->> 'haut')
                        and ((x.acces = 'libre' and x.actif)
                             or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
    return null;
  end if;
  if p_avatar ? 'teint' and ((p_avatar ->> 'teint') !~ '^[1-8]$' or jsonb_typeof(p_avatar -> 'teint') <> 'number') then
    return null;
  end if;
  if p_avatar ? 'fauteuil' and jsonb_typeof(p_avatar -> 'fauteuil') <> 'boolean' then return null; end if;
  if p_avatar ? 'couleurs' then
    if jsonb_typeof(p_avatar -> 'couleurs') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'couleurs') loop
      if k !~ '^[a-z_]{1,20}$' or jsonb_typeof(v) <> 'string'
         or (v #>> '{}') !~ '^([a-z0-9_]{1,30}|#[0-9a-fA-F]{6})$' then
        return null;
      end if;
    end loop;
  end if;
  -- Les objets : un par emplacement, aucun, ou un objet libre, gagné ou acheté.
  if p_avatar ? 'objets' then
    if jsonb_typeof(p_avatar -> 'objets') <> 'object' then return null; end if;
    for k, v in select * from jsonb_each(p_avatar -> 'objets') loop
      if jsonb_typeof(v) <> 'string'
         or not exists (select 1 from commun.emplacements m where m.id = k and m.genre = 'objet') then
        return null;
      end if;
      continue when (v #>> '{}') = 'aucun';
      if not exists (select 1 from commun.elements x
                      where x.id = k || ':' || (v #>> '{}')
                        and ((x.acces = 'libre' and x.actif)
                             or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
        return null;
      end if;
    end loop;
  end if;
  -- Le compagnon : aucun, ou un compagnon libre (le margouillat), gagné ou offert.
  if p_avatar ? 'compagnon' and (p_avatar ->> 'compagnon') is distinct from 'aucun' then
    if jsonb_typeof(p_avatar -> 'compagnon') <> 'string'
       or not exists (select 1 from commun.elements x
                       where x.id = 'compagnon:' || (p_avatar ->> 'compagnon')
                         and ((x.acces = 'libre' and x.actif)
                              or exists (select 1 from commun.elements_debloques d where d.compte_id = p_compte and d.element_id = x.id))) then
      return null;
    end if;
  end if;
  return p_avatar;
end $$;
revoke all on function commun.verifier_avatar(uuid, jsonb) from public, anon, authenticated;
comment on function commun.verifier_avatar(uuid, jsonb) is 'Commun, interne. L''avatar (description du moteur d''avatars, 600 octets au plus) si ses clés sont connues, ses valeurs bien formées, chaque objet et le compagnon libres ou débloqués pour ce compte, et le haut libre ou débloqué s''il est inscrit au catalogue (0014) ; sinon null. Aucune vérification de lignée ni de genre.';
comment on column commun.comptes.avatar is 'L''avatar porté : la description du moteur d''avatars du site (assets/equipage.js, version 1) : lignée, teint, corps, coiffure, cheveux, haut, bas, chaussures, fauteuil, couleurs (gratuits, pour tout avatar, sauf un haut inscrit au catalogue, qui se gagne), objets (8 emplacements) et compagnon (libres, gagnés ou achetés). Que des identifiants, jamais de texte libre. Vérifié par commun.verifier_avatar. 600 octets au plus.';

-- -----------------------------------------------------------------------------
-- 4. Un compte qui porterait déjà ce haut sans l'avoir reçu : le haut par défaut
-- -----------------------------------------------------------------------------
-- Avant 0014, rien ne vérifiait le haut : il ne pouvait être porté qu'en écrivant la requête à la main.
-- Le haut est retiré de la description (le moteur dessine alors son haut par défaut) ; rien d'autre ne change.
do $$
declare n integer;
begin
  update commun.comptes c set avatar = c.avatar - 'haut'
   where c.avatar ->> 'haut' = 'tshirt_tete_de_mort'
     and not exists (select 1 from commun.elements_debloques d where d.compte_id = c.id and d.element_id = 'haut:tshirt_tete_de_mort');
  get diagnostics n = row_count;
  raise notice 'Comptes qui portaient le tee-shirt à tête de mort sans l''avoir reçu, remis au haut par défaut : %', n;
end $$;

-- -----------------------------------------------------------------------------
-- 5. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare src text;
begin
  if (select pg_get_constraintdef(c.oid) from pg_constraint c
       where c.conrelid = 'commun.emplacements'::regclass and c.conname = 'emplacements_genre_check')
     not like '%tenue%' then
    raise exception 'Contrôle final : le genre « tenue » manque. Tout est annulé.';
  end if;
  if (select count(*) from commun.emplacements where genre = 'tenue') <> 1
     or not exists (select 1 from commun.emplacements where id = 'haut' and genre = 'tenue') then
    raise exception 'Contrôle final : l''emplacement du haut est faux. Tout est annulé.';
  end if;
  if not exists (select 1 from commun.elements where id = 'haut:tshirt_tete_de_mort' and emplacement = 'haut'
                   and famille = 'classe' and acces = 'haut_fait' and prix is null and actif)
     or (select count(*) from commun.elements where emplacement = 'haut') <> 1 then
    raise exception 'Contrôle final : le tee-shirt à tête de mort est mal inscrit. Tout est annulé.';
  end if;
  select pg_get_functiondef('commun.verifier_avatar(uuid, jsonb)'::regprocedure) into src;
  if position('''haut:'' ||' in src) = 0 then
    raise exception 'Contrôle final : la vérification du haut manque. Tout est annulé.';
  end if;
  if has_function_privilege('anon', 'commun.verifier_avatar(uuid, jsonb)', 'execute')
     or has_function_privilege('authenticated', 'commun.verifier_avatar(uuid, jsonb)', 'execute') then
    raise exception 'Contrôle final : commun.verifier_avatar est ouverte à l''API. Tout est annulé.';
  end if;
  if exists (select 1 from commun.comptes c where c.avatar ->> 'haut' = 'tshirt_tete_de_mort'
               and not exists (select 1 from commun.elements_debloques d where d.compte_id = c.id and d.element_id = 'haut:tshirt_tete_de_mort')) then
    raise exception 'Contrôle final : un compte porte encore le haut sans l''avoir. Tout est annulé.';
  end if;
end $$;

commit;
