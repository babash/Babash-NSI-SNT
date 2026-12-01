#!/usr/bin/env python3
"""Exercices de conversion (débits et coût OSPF) : les réponses de la page, par exécution.

Usage : python3 -I verifier.py   (Python 3.13). Calculs exacts avec fractions.
Coût OSPF = débit de référence / débit réel, sans arrondi (comme la page et la fiche de cours :
Giga Ethernet 0,1 ; fibre 0,01). Chaque réponse est comparée à celle écrite dans la page.
"""
from fractions import Fraction as F
from math import log10

k, M, G = 10**3, 10**6, 10**9
REF = 10**8          # débit de référence : 100 Mbits/s


def joli(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else str(float(x))


def cout(debit, ref=REF):
    return F(ref, debit)


def egal(calcule, page, quoi):
    assert F(calcule) == F(page), f'{quoi} : calculé {joli(calcule)}, page {page}'


print('Ex1 :', joli(F(10_000_000, M)), 'Mbits/s ;', joli(F(100 * M, G)), 'Gbits/s ;', joli(F(10 * G, M)), 'Mbits/s ;', 20 * M, 'bits/s')
print('Ex2 exposants (q2) :', int(log10(M)), int(log10(G)), int(log10(G // M)), int(log10(100 * M)), int(log10(2 * G // 2)))

# q3 : « coût = 100 / (débit réel en Mbit/s) » ; page : 10, 1, 0.1, 0.01
for nom, debit, page in (('Ethernet', 10 * M, '10'), ('Fast Ethernet', 100 * M, '1'),
                         ('Giga Ethernet', G, '0.1'), ('Fibre', 10 * G, '0.01')):
    egal(cout(debit), page, f'q3 {nom}')
    print(f'Ex2 tableau (q3) {nom} : 100 / {joli(F(debit, M))} = {joli(cout(debit))}')

# q4 : 10**8 / 10**b ; page : 1, 100, 0.1
for b, page in ((8, '1'), (6, '100'), (9, '0.1')):
    egal(F(10**8, 10**b), page, f'q4 10**8 / 10**{b}')
    print(f'Ex3 (q4) 10**8 / 10**{b} = 10**{8 - b} = {joli(F(10**8, 10**b))}')

# q5, q6 ; page : 50 000 000 bit/s et 2 ; 10**10 bit/s et 0.01
for nom, debit, page in (('Satellite', 50 * M, '2'), ('Backbone', 10 * G, '0.01')):
    egal(cout(debit), page, f'q5-q6 {nom}')
    print(f'Ex4 {nom} : {debit} bits/s, coût {joli(cout(debit))}')

# q7 : coût 100 ; page : 10**6 bit/s, 1 Mbit/s
egal(F(REF, 100) / M, '1', 'q7')
print('Ex5 (q7) : débit =', REF // 100, 'bits/s =', joli(F(REF // 100, M)), 'Mbits/s')
print('Ex6.1 (q8) : 100 Mbits/s / 1 Gbits/s =', joli(F(100 * M, G)), '(et non 100)')

# q10 : OSPF additionne les coûts ; page : 0,1 par lien Giga, 10 par lien Ethernet,
# chemin Giga « moins de 1 », chemin Ethernet « au moins 10 »
cg, ce = cout(G), cout(10 * M)
egal(cg, '0.1', 'q10 lien Giga')
egal(ce, '10', 'q10 lien Ethernet')
assert 3 * cg < 1 <= 10 <= ce, 'q10 : chemin Giga < 1, chemin Ethernet >= 10'
print(f'Ex6.2 (q10) coût par lien : Giga {joli(cg)}, Ethernet {joli(ce)} ; '
      f'chemin Giga (2 à 3 liens) : {joli(2 * cg)} à {joli(3 * cg)} ; chemin Ethernet (1 à 2 liens) : {joli(ce)} à {joli(2 * ce)}')

# q11, q12 ; page : 10**6 et 1, 10**7 et 10, 10**8 et 100 ; référence 10**9, coût 50 : 2*10**7 et 20
for c, ref, page in ((100, REF, '1'), (10, REF, '10'), (1, REF, '100'), (50, G, '20')):
    d = F(ref, c)
    egal(d / M, page, f'Ex7 coût {c}')
    print(f'Ex7 (q11, q12) coût {c}, référence {ref} : débit {joli(d)} bits/s = {joli(d / M)} Mbits/s')
print('tout est juste')
