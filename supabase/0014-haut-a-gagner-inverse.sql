begin;
-- =============================================================================
--  Base unique : retour en arrière de 0014 (le haut à gagner)
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Fichier proposé : supabase/0014-haut-a-gagner-inverse.sql du dépôt du site (T217)
-- =============================================================================
--  Rend la base telle qu'avant 0014 : la vérification de l'avatar de 0007
--  (le haut n'est plus vérifié), sans l'élément « haut:tshirt_tete_de_mort »,
--  sans l'emplacement « haut », et le genre d'un emplacement redevient objet
--  ou compagnon. Les commentaires d'avant reviennent.
--  Refusé dès que le tee-shirt a été offert ou gagné par un compte : rien
--  n'est jamais retiré à un·e élève. À passer avant l'inverse de 0010.
--  Le commentaire de commun.elements redevient celui de 0007.
--  Les avatars remis au haut par défaut par 0014 (on en attend 0) ne
--  reprennent pas ce haut.
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.emplacements') is null or not exists (select 1 from commun.emplacements where id = 'haut') then
    raise exception 'La migration 0014 n''est pas là : arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.elements_debloques where element_id like 'haut:%') then
    raise exception 'Un haut à gagner a déjà été offert ou gagné : le retour en arrière le retirerait à un·e élève. Arrêt, rien n''a été modifié.';
  end if;
  if exists (select 1 from commun.elements where emplacement = 'haut' and id <> 'haut:tshirt_tete_de_mort')
     or exists (select 1 from commun.emplacements where genre = 'tenue' and id <> 'haut') then
    raise exception 'D''autres hauts ou tenues ont été ajoutés après 0014 : les retirer d''abord. Arrêt, rien n''a été modifié.';
  end if;
end $$;

-- La vérification de l'avatar de 0007 (version 2.3), mot pour mot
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
comment on function commun.verifier_avatar(uuid, jsonb) is 'Commun, interne. L''avatar (description du moteur d''avatars, 600 octets au plus) si ses clés sont connues, ses valeurs bien formées, et chaque objet et le compagnon libres ou débloqués pour ce compte ; sinon null. Aucune vérification de lignée ni de genre.';
comment on column commun.comptes.avatar is 'L''avatar porté : la description du moteur d''avatars du site (assets/equipage.js, version 1) : lignée, teint, corps, coiffure, cheveux, haut, bas, chaussures, fauteuil, couleurs (gratuits, pour tout avatar), objets (8 emplacements) et compagnon (libres, gagnés ou achetés). Que des identifiants, jamais de texte libre. Vérifié par commun.verifier_avatar. 600 octets au plus.';

delete from commun.elements where id = 'haut:tshirt_tete_de_mort';
delete from commun.emplacements where id = 'haut';
alter table commun.emplacements drop constraint emplacements_genre_check;
alter table commun.emplacements add constraint emplacements_genre_check check (genre in ('objet', 'compagnon'));
comment on table commun.emplacements is
  'Commun. Les emplacements des objets de l''avatar (sur la tête, dans la main…) et celui du compagnon, ceux du moteur d''avatars du site. L''identité et les tenues (lignée, teint, corps, coiffure, haut, bas, chaussures, couleurs) ne sont pas des emplacements : elles sont gratuites pour tout avatar. Le dessin n''est pas ici : la page le fait avec le moteur. Données d''élèves : non.';
comment on column commun.emplacements.genre is 'objet : un objet porté, un seul par emplacement ; compagnon : l''animal ou le robot qui accompagne l''avatar.';
comment on table commun.elements is
  'Commun. Le catalogue des objets et des compagnons de l''avatar : un identifiant, un nom, une famille et la façon de l''obtenir (libre, gagné par un haut fait, ou acheté avec des crédits). Aucun n''est réservé à une lignée ni à un genre. Le dessin n''est pas ici : le moteur d''avatars le trouve par l''identifiant. Un élément n''est jamais supprimé : retiré du catalogue, il reste à qui l''a. Rempli par la migration du catalogue (0010), sauf le margouillat. Données d''élèves : non.';

do $$
begin
  if exists (select 1 from commun.emplacements where id = 'haut') or exists (select 1 from commun.elements where emplacement = 'haut')
     or position('''haut:'' ||' in pg_get_functiondef('commun.verifier_avatar(uuid, jsonb)'::regprocedure)) > 0
     or has_function_privilege('anon', 'commun.verifier_avatar(uuid, jsonb)', 'execute') then
    raise exception 'Contrôle final du retour en arrière : un reste de 0014. Tout est annulé.';
  end if;
end $$;

commit;
