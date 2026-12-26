"""Voice interview: Sarvam 105B reads the facts, the rules in schemes.py decide."""
import json
import re
from itertools import product

from schemes import SCHEMES

CHOICES = {"job": ["student", "farmer", "other"], "gender": ["female", "male", "other"],
           "low": [True, False], "taxpayer": [True, False],
           "girl": [True, False], "gas": [True, False]}

QUESTIONS = {
    "age": "உங்கள் வயது என்ன?",
    "job": "நீங்கள் மாணவரா, விவசாயியா, அல்லது வேறு வேலையா?",
    "gender": "நீங்கள் ஆணா, பெண்ணா?",
    "low": "உங்கள் குடும்பம் குறைந்த வருமானக் குடும்பமா, அல்லது ரேஷன் அட்டை உள்ளதா?",
    "taxpayer": "நீங்கள் வருமான வரி கட்டுகிறீர்களா?",
    "girl": "உங்கள் வீட்டில் பத்து வயதுக்குள் பெண் குழந்தை உள்ளதா?",
    "gas": "உங்கள் வீட்டில் எரிவாயு இணைப்பு உள்ளதா?",
}

PROMPT = """Extract facts about the speaker from what they said (Tamil, English or mixed).
Reply with ONLY a JSON object. Allowed keys:
age (whole number), job ("student", "farmer" or "other"), gender ("female", "male" or "other"),
low (true if low income or has a ration card), taxpayer (pays income tax),
girl (a girl under 10 lives at home), gas (home has a cooking gas connection).
Include a key only if the speaker stated it or it directly answers the question just asked.
Never guess. A relative's age is not the speaker's age."""


def clean(data):
    """Keep only known keys with valid values."""
    if not isinstance(data, dict):
        return {}
    out = {k: v for k, v in data.items()
           if k in CHOICES and type(v) is type(CHOICES[k][0]) and v in CHOICES[k]}
    age = data.get("age")
    if type(age) is int and 0 <= age <= 120:
        out["age"] = age
    return out


def parse(reply):
    found = re.search(r"\{.*\}", reply or "", re.S)
    try:
        return clean(json.loads(found.group())) if found else {}
    except ValueError:
        return {}


def matches(p):
    return tuple(s["id"] for s in SCHEMES if s["rule"](p))


def next_question(p):
    """Ask only what could still change the result."""
    if "age" not in p:
        return "age"
    unknown = [k for k in CHOICES if k not in p]
    for key in unknown:
        others = [k for k in unknown if k != key]
        for combo in product(*(CHOICES[k] for k in others)):
            base = {**p, **dict(zip(others, combo))}
            if len({matches({**base, key: v}) for v in CHOICES[key]}) > 1:
                return key
    return None


def answer(p):
    """Return (ids, Tamil-framed sentence) once nothing more needs asking."""
    full = {"job": "other", "gender": "other", "low": False, "taxpayer": False,
            "girl": False, "gas": False, **p}
    found = [s for s in SCHEMES if s["rule"](full)]
    if not found:
        return [], "இந்தப் பட்டியலில் உங்களுக்கான திட்டம் எதுவும் தெரியவில்லை."
    names = ", ".join(s["name"] for s in found[:5])
    if len(found) > 5:
        names += f" மற்றும் இன்னும் {len(found) - 5} திட்டங்கள்"
    return ([s["id"] for s in found],
            f"நீங்கள் இந்தத் திட்டங்களைச் சரிபார்க்கலாம்: {names}. "
            "தேவையான ஆவணங்கள் திரையில் உள்ளன. இறுதி முடிவு அதிகாரப்பூர்வ இணையதளத்தில்.")
