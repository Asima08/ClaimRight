"""Page content and eligibility status. The rules themselves stay in schemes.py."""
from itertools import product

import talk
from schemes import SCHEMES
from more_schemes import CATEGORY_OF, DEPARTMENTS
import tn_schemes

CATEGORY_OF.update(tn_schemes.CATEGORY_OF)
DEPARTMENTS.update(tn_schemes.DEPARTMENTS)

CATEGORIES = [("🎓", "Education", "கல்வி", "Scholarships for students", ["nsp"]),
              ("🌾", "Agriculture", "விவசாயம்", "Support for farmer families", ["pmkisan"]),
              ("🏥", "Health", "சுகாதாரம்", "Hospital treatment cover", ["pmjay"]),
              ("🛡️", "Insurance", "காப்பீடு", "Low cost life and accident cover", ["pmjjby", "pmsby"]),
              ("👵", "Pension", "ஓய்வூதியம்", "Income in old age", ["apy", "oap"]),
              ("👩", "Women and Girls", "பெண்கள்", "Gas connection and girl child savings", ["pmuy", "ssy"])]

DEPARTMENT = {
    "nsp": "Government of India scholarship portal", "pmkisan": "Ministry of Agriculture and Farmers Welfare",
    "pmjay": "National Health Authority", "pmjjby": "Department of Financial Services",
    "pmsby": "Department of Financial Services", "apy": "Pension Fund Regulatory and Development Authority",
    "pmuy": "Ministry of Petroleum and Natural Gas", "ssy": "Ministry of Finance",
    "oap": "Ministry of Rural Development"}

DEPARTMENT.update(DEPARTMENTS)
CATEGORIES += [("🏛️", "Tamil Nadu", "தமிழ்நாடு", "State government schemes", []),
               ("💼", "Jobs and Business", "வேலை, தொழில்", "Training, work and loans", []),
               ("🏠", "Housing and Basics", "வீடு, அடிப்படைத் தேவைகள்", "Home, ration, power and banking", [])]
for sid, name in CATEGORY_OF.items():
    next(c for c in CATEGORIES if c[1] == name)[4].append(sid)


def category(sid):
    return next(c[1] for c in CATEGORIES if sid in c[4])


def status(scheme, p):
    """likely / more / no, trying every possible value of the unanswered questions."""
    unknown = [k for k in talk.CHOICES if k not in p]
    seen = {bool(scheme["rule"]({**p, **dict(zip(unknown, combo))}))
            for combo in product(*(talk.CHOICES[k] for k in unknown))}
    if len(seen) == 2 or (True in seen and scheme["id"] in CATEGORY_OF):
        return "more"  # has conditions the form does not ask about
    return "likely" if True in seen else "no"
