/* T300b : compare, image par image, le moteur à une référence (tous les états de la référence, 24 à 112 px, avec et sans compagnon, toutes les lignées, corps et fauteuil).
   Usage : node charte/essais/comparer-moteur.js $PWD/assets/equipage.js /chemin/vers/equipage-de-reference.js */
var E=require(process.argv[2]), R=require(process.argv[3]);
var etats=R.ETATS.map(e=>e.id), d=[], n=0, diff=0;
Object.keys(R.modeles).forEach(k=>d.push(R.modeles[k].description));
for (var g=0; g<200; g++) d.push(R.aleatoire(g*104729+7));
R.catalogue.lignee.forEach(l=>['fine','moyenne','ronde'].forEach(c=>[false,true].forEach(f=>d.push(R.normaliser({lignee:l.id,corps:c,fauteuil:f,haut:'tshirt_tete_de_mort',objets:{epaule:'kishali',tete:'kishali_tete',pieds:'ballon_foot'}})))));
d.forEach(x=>[24,32,48,56,112].forEach(t=>etats.forEach(e=>[true,false].forEach(cp=>{var o={taille:t,etat:e,compagnon:cp,decalage:0};n++;if(E.svg(x,o)!==R.svg(x,o))diff++;}))));
console.log(n+' images, '+diff+' différence(s) ; états de référence : '+etats.join(','));
