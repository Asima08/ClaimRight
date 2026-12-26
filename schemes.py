# Starter data: verify every rule on the official site before your demo.
def S(id, name, about, docs, link, tags, rule, why):
    return dict(id=id, name=name, about=about, docs=docs, link=link, tags=tags, rule=rule, why=why)

SCHEMES = [
    S("nsp", "National Scholarship Portal", "One website to apply for many government scholarships.",
      "Aadhaar, income certificate, community certificate, mark sheet, bank passbook", "https://scholarships.gov.in",
      "student scholarship college school education study",
      lambda p: p["job"] == "student", "You are a student. Each scholarship has its own rules."),
    S("pmkisan", "PM-KISAN", "Eligible farmer families with land get 6,000 rupees a year.",
      "Aadhaar, land records, bank passbook", "https://pmkisan.gov.in", "farmer farm land agriculture",
      lambda p: p["job"] == "farmer" and not p["taxpayer"], "You are a farmer and do not pay income tax. You must own farm land."),
    S("pmjay", "Ayushman Bharat PM-JAY", "Hospital treatment cover of up to 5 lakh rupees per family per year.",
      "Aadhaar, ration card, mobile number", "https://pmjay.gov.in", "health hospital medical treatment old",
      lambda p: p["low"] or p["age"] >= 70, "Your income or age may qualify you. Check your name on the official site."),
    S("apy", "Atal Pension Yojana", "Save monthly and get a pension after age 60.",
      "Aadhaar, bank passbook, mobile number", "https://www.myscheme.gov.in", "pension retirement old age save",
      lambda p: 18 <= p["age"] <= 40 and not p["taxpayer"], "You are 18 to 40 and do not pay income tax."),
    S("pmjjby", "PM Jeevan Jyoti Bima", "Low cost life insurance of 2 lakh rupees.",
      "Aadhaar, bank passbook", "https://jansuraksha.gov.in", "life insurance death family",
      lambda p: 18 <= p["age"] <= 50, "You are 18 to 50. You need a bank account."),
    S("pmsby", "PM Suraksha Bima", "Very low cost accident insurance of up to 2 lakh rupees.",
      "Aadhaar, bank passbook", "https://jansuraksha.gov.in", "accident insurance injury",
      lambda p: 18 <= p["age"] <= 70, "You are 18 to 70. You need a bank account."),
    S("pmuy", "PM Ujjwala Yojana", "Cooking gas connection for women from poor households.",
      "Aadhaar, ration card, bank passbook", "https://www.pmuy.gov.in", "gas cooking cylinder woman",
      lambda p: p["gender"] == "female" and p["age"] >= 18 and p["low"] and not p["gas"], "You are an adult woman in a low income home without a gas connection."),
    S("ssy", "Sukanya Samriddhi", "Savings account for the future of a girl child.",
      "Birth certificate, parent's Aadhaar, address proof", "https://www.nsiindia.gov.in", "girl child daughter savings",
      lambda p: p["girl"], "Your family has a girl child under 10."),
    S("oap", "Old Age Pension (IGNOAPS)", "Monthly pension for older people from poor households.",
      "Aadhaar, age proof, BPL card, bank passbook", "https://nsap.nic.in", "old age pension senior grandparent",
      lambda p: p["age"] >= 60 and p["low"], "You are 60 or above with low income."),
]
