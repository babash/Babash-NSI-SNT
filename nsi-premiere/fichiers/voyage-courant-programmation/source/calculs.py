"""Le voyage, escale 1 : chaque nombre affiché est calculé ici, puis cherché dans la page.

Lancer depuis la racine du dépôt :
    python3 -I nsi-premiere/fichiers/voyage-courant-programmation/source/calculs.py

Le script calcule les réponses des questions, l'exemple résolu de l'encadré
« Ce qu'il faut savoir pour le bac » et les nombres des anecdotes, puis vérifie
que chaque texte attendu figure bien dans escale-1.html (et que les réponses
des questions sont celles que la page accepte, attribut data-reponse).
Il s'arrête sur la première différence.

Auteur : Babash - NSI Tani Malandi. Licence MIT.
"""
import datetime
import html
import itertools
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
PAGE = (ICI.parent / "escale-1.html").read_text(encoding="utf-8")
TEXTE = re.sub(r"<sup>(.*?)</sup>", r"^\1", PAGE)  # 2<sup>8</sup> -> 2^8
TEXTE = html.unescape(re.sub(r"<[^>]+>", " ", TEXTE))
TEXTE = re.sub(r"\s+", " ", TEXTE.replace(chr(0xA0), " ").replace(chr(0x202F), " "))


def octet(n, bits=8):
    """Écriture binaire sur `bits` bits, en paquets de 4 : 0000 0101."""
    b = format(n, "0%db" % bits)
    return " ".join(b[i:i + 4] for i in range(0, len(b), 4))


def messages(n):
    """Nombre de rangées différentes de n interrupteurs, en les énumérant."""
    return len(list(itertools.product("01", repeat=n)))


def milliers(n):
    """2147483647 -> '2 147 483 647' (espaces ordinaires après normalisation)."""
    return f"{n:,}".replace(",", " ")


erreurs = []


def dans_la_page(attendu, quoi):
    if attendu not in TEXTE:
        erreurs.append(f"absent de la page : {attendu!r} ({quoi})")


def reponse(num, attendue):
    m = re.search(r'id="q%d"[^>]*data-reponse="([^"]*)"' % num, PAGE)
    if not m:
        erreurs.append(f"question {num} : pas de data-reponse")
        return
    acceptees = m.group(1).split("|")
    if attendue not in acceptees:
        erreurs.append(f"question {num} : {attendue!r} n'est pas accepté ({acceptees})")


# ── 1. Combien de messages ? (questions 1 à 5) ──
for num, n in [(1, 1), (2, 2), (3, 3), (5, 8)]:
    assert messages(n) == 2 ** n
    reponse(num, str(messages(n)))
for n in range(1, 8):
    assert messages(n + 1) == 2 * messages(n)          # question 4 : « multiplié par 2 »
dans_la_page("2 × 2 × 2 = 8", "correction q3")
dans_la_page("2^8 = 256", "à retenir")

# ── 2. Un octet, quatre lectures (questions 6 à 11) ──
assert int("00000101", 2) == 5
reponse(6, "5")
reponse(7, format(3, "08b"))
reponse(8, format(8, "08b"))
assert ord("A") == 65 and ord("B") == 66
reponse(9, format(ord("B"), "08b"))
dans_la_page("0100 0001", "octet de A")
dans_la_page(f"{octet(ord('A'))} : {ord('A')}", "correction q9")
reponse(10, str(2 ** 8 - 1))
reponse(11, format(0b01000001, "X"))
dans_la_page(f"0101 + 0011 = 1000", "5 + 3 = 8 en binaire")
assert 0b0101 + 0b0011 == 0b1000

# ── 3. L'encadré du bac : l'exemple résolu ──
assert int("10110010", 2) == 128 + 32 + 16 + 2 == 178
dans_la_page("1011 0010 = 128 + 32 + 16 + 2 = 178", "exemple base 2 -> 10")
n, lignes = 77, []
while n > 0:
    lignes.append((n, n // 2, n % 2))
    n //= 2
for a, q, r in lignes:
    dans_la_page(f"{a} ÷ 2 {q} {r}", "divisions de 77 (division, quotient, reste)")
restes = "".join(str(r) for _, _, r in reversed(lignes))
assert restes == format(77, "b") == "1001101"
dans_la_page("77 = 100 1101", "77 en binaire")
dans_la_page(f"{octet(77)}", "77 sur un octet")
assert format(77, "X") == "4D" and 4 * 16 + 13 == 77
dans_la_page("4D", "77 en hexadécimal")
dans_la_page("4 × 16 + 13 = 77", "4D en décimal")
dans_la_page("de 0 à 255", "octet")
dans_la_page("de 00 à FF", "octet en hexadécimal")

# ── 4. À ton tour (questions 12 à 15) ──
reponse(12, str(int("10011010", 2)))
reponse(13, format(180, "08b"))
reponse(14, format(180, "X"))
reponse(15, str(2 ** 10))
assert 128 + 16 + 8 + 2 == 154 and 128 + 32 + 16 + 4 == 180 and 11 * 16 + 4 == 180 and 2 ** 10 - 1 == 1023
assert int("01011001", 2) == 89  # retour de q12 : octet lu à l'envers
dans_la_page("1001 1010 = 128 + 16 + 8 + 2 = 154", "correction q12")
dans_la_page("180 = 128 + 32 + 16 + 4", "correction q13")
dans_la_page("11 × 16 + 4 = 180", "correction q14")
dans_la_page("2^10 = 1 024 valeurs, de 0 à 1 023", "correction q15")
dans_la_page("1111 1111 = 128 + 64 + 32 + 16 + 8 + 4 + 2 + 1 = 255", "correction q10")
dans_la_page("66 = 64 + 2", "correction q9")
print("q12 :", int("10011010", 2), "· q13 :", octet(180), "· q14 :", format(180, "X"), "· q15 :", 2 ** 10)

n, h = 180, ""
while n > 0:
    h += str(n % 2)
    n //= 2
assert h == "00101101"  # retour de q13 : restes lus de haut en bas

# ── 5. Tu l'as déjà vu : quand les bits manquent ──
max31 = 2 ** 31 - 1
dans_la_page(milliers(max31), "plus grand entier signé sur 32 bits")
dans_la_page("2^31 − 1", "notation")
epoque = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
fin = epoque + datetime.timedelta(seconds=max31)
avant = epoque + datetime.timedelta(seconds=-2 ** 31)
print("2038 :", fin.isoformat(), "· retour en :", avant.isoformat())
assert (fin.year, fin.month, fin.day, fin.hour, fin.minute, fin.second) == (2038, 1, 19, 3, 14, 7)
assert avant.year == 1901 and (avant.month, avant.day) == (12, 13)
dans_la_page("19 janvier 2038", "bug de 2038")
dans_la_page("3 h 14 min 7 s", "bug de 2038 : l'heure")
dans_la_page("1901", "bug de 2038 : retour")
assert 2 ** 8 - 1 == 255
dans_la_page("niveau 256", "jeu d'arcade")
assert 2 ** 63 - 1 == 9223372036854775807
dans_la_page("9 223 372 036 854 775 807", "compteur sur 64 bits")

if erreurs:
    print("\n".join(erreurs))
    sys.exit(1)
print("Tout est juste : chaque nombre de la page est calculé ici.")
