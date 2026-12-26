"""Tamil Nadu state schemes. Simplified: verify on official sites, names and rules change."""
from schemes import S, SCHEMES

M = "https://www.myscheme.gov.in"
female = lambda p: p["gender"] == "female"
DEPARTMENTS, CATEGORY_OF = {}, {}

for sid, name, dept, rule, about, who, docs, link in [
    ("tnurimai", "Magalir Urimai Thittam", "Social Welfare and Women Empowerment",
     lambda p: female(p) and p["age"] >= 21 and p["low"], "1,000 rupees a month for women heads of families.",
     "Income and family conditions apply. Check whether new applications are open.", "Aadhaar, ration card, bank passbook", M),
    ("tnbus", "Vettri Payanam Free Bus Travel", "Transport Department", female,
     "Free travel for women on covered government buses.", "Only on covered bus services.", "None for travel on covered buses", M),
    ("tnpenn", "Pudhumai Penn", "Social Welfare and Women Empowerment",
     lambda p: female(p) and p["job"] == "student", "1,000 rupees a month for girls in higher education.",
     "Studied in a government school or an eligible school.", "Aadhaar, school certificates, college ID, bank passbook",
     "https://www.tnsocialwelfare.tn.gov.in"),
    ("tnpudhalvan", "Tamil Pudhalvan", "Social Welfare and Women Empowerment",
     lambda p: p["gender"] == "male" and p["job"] == "student", "1,000 rupees a month for boys in higher education.",
     "Studied in a government school or an eligible school.", "Aadhaar, school certificates, college ID, bank passbook",
     "https://www.tnsocialwelfare.tn.gov.in"),
    ("tncmchis", "Chief Minister's Health Insurance", "Health and Family Welfare", lambda p: p["low"],
     "Cashless hospital treatment cover of up to 5 lakh rupees per family per year.",
     "Tamil Nadu families within the income limit.", "Aadhaar, ration card, income certificate", "https://www.cmchistn.com"),
    ("tnbreakfast", "Kamarajar Breakfast Scheme", "Social Welfare Department", lambda p: True,
     "Free breakfast for school children in Classes 1 to 8.", "Government and aided schools covered by the scheme.", "School enrolment", M),
    ("tnmtm", "Makkalai Thedi Maruthuvam", "Health and Family Welfare", lambda p: True,
     "Health care at your doorstep for long term illness.", "Residents who need regular care, such as for diabetes or blood pressure.",
     "Aadhaar, medical records", "https://nhm.tn.gov.in"),
]:
    SCHEMES.append(S(sid, name, about, docs, link, f"{name} {about} tamil nadu".lower().replace(".", ""),
                     rule, "Also needed: " + who))
    DEPARTMENTS[sid], CATEGORY_OF[sid] = dept, "Tamil Nadu"

C = "https://www.cra.tn.gov.in"
old_low = lambda p: p["age"] >= 60 and p["low"]
for sid, name, dept, rule, about, who, docs, link in [
    ("tnpower", "200 Units Free Electricity", "Energy Department", lambda p: True,
     "200 units of free electricity every two months for homes.", "Domestic connections; check the current usage limit.", "Electricity connection number", M),
    ("tnoap", "Tamil Nadu Old Age Pension", "Revenue Department", old_low, "1,200 rupees a month for poor older people.",
     "Destitution and income conditions.", "Aadhaar, age proof, ration card, bank passbook", C),
    ("tnwidow", "Destitute Widow Pension", "Revenue Department", lambda p: female(p) and p["age"] >= 18 and p["low"],
     "1,200 rupees a month for destitute widows.", "Widows meeting the income conditions.", "Husband's death certificate, Aadhaar, bank passbook", C),
    ("tndisability", "Differently Abled Pension", "Revenue Department", lambda p: p["age"] >= 18 and p["low"],
     "1,500 rupees a month for persons with disabilities.", "Disability and income conditions.", "Disability certificate, Aadhaar, bank passbook", C),
    ("tnunmarried", "Unmarried Women Pension", "Revenue Department", lambda p: female(p) and p["age"] >= 50 and p["low"],
     "1,200 rupees a month for poor unmarried women aged 50 or above.", "Unmarried and without support.", "Aadhaar, age proof, bank passbook", C),
    ("tndeserted", "Deserted Wives Pension", "Revenue Department", lambda p: female(p) and p["age"] >= 30 and p["low"],
     "1,200 rupees a month for destitute or deserted wives.", "Age and separation conditions apply.", "Proof of desertion, Aadhaar, bank passbook", C),
    ("tnuzhavar", "Uzhavar Padhukappu Old Age Pension", "Revenue Department", lambda p: p["job"] in ("farmer", "other") and old_low(p),
     "1,200 rupees a month for older members of farming families.", "Registered under the farmers security scheme.", "Farmer security card, Aadhaar, bank passbook", C),
    ("tnseer", "Annan Seer Marriage Assistance", "Social Welfare Department", lambda p: female(p) and p["age"] >= 18 and p["low"],
     "8 gram gold coin and a silk saree for a bride's marriage.", "Announced in the 2026-27 budget; check conditions and whether it has started.", "Aadhaar, income certificate, marriage details", M),
    ("tnring", "Thai Maaman Gold Ring", "Health and Family Welfare", lambda p: female(p) and p["age"] >= 18,
     "1 gram gold ring for a child born in a government hospital.", "Announced in the 2026-27 budget; check the start and conditions.", "Birth record, mother's Aadhaar", M),
    ("tnskill", "Vetri Nichayam Skill Training", "Skill Development Corporation", lambda p: 18 <= p["age"] <= 35,
     "Skill training to help youth get jobs.", "Course and age conditions apply.", "Aadhaar, education certificates", M),
]:
    SCHEMES.append(S(sid, name, about, docs, link, f"{name} {about} tamil nadu".lower().replace(".", ""),
                     rule, "Also needed: " + who))
    DEPARTMENTS[sid], CATEGORY_OF[sid] = dept, "Tamil Nadu"

# Government school student schemes
def pupil(low, high):
    return lambda p: p["job"] == "student" and low <= p["age"] <= high

K = "https://krishnagiri.nic.in/departments/school-education-department/"
for sid, name, rule, about, who, link in [
    ("tnbooks", "Free Textbooks", pupil(5, 19), "Free textbooks for Classes 1 to 12.", "Government and aided school students.", K),
    ("tnuniform", "Free School Uniforms", pupil(5, 15), "Four sets of free uniforms for Classes 1 to 8.", "Students in the noon meal scheme.", K),
    ("tnbuspass", "Free Student Bus Pass", pupil(5, 19), "Free bus travel between home and school.", "School students; apply through the school.", K),
    ("tnnoon", "Nutritious Noon Meal", pupil(5, 16), "Free noon meal at school.", "Eligible government and aided school students.", K),
    ("tncycle", "Free Bicycle", pupil(15, 18), "Free bicycle for Class 11 students.", "Government and aided schools; check distribution status.", M),
    ("tnmodel", "Kamarajar Schools of Excellence", pupil(13, 18), "Announced residential schools for Classes 9 to 12.", "Talented students from disadvantaged backgrounds; check whether admissions are open.", M),
]:
    SCHEMES.append(S(sid, name, about, "School enrolment (confirm with the school)", link,
                     f"{name} {about} tamil nadu school student".lower(), rule, "Also needed: " + who))
    DEPARTMENTS[sid], CATEGORY_OF[sid] = "School Education Department", "Tamil Nadu"

# More student schemes. Items marked "Announced" come from the August 2026 budget.
O = "https://www.oneindia.com/chennai/from-laptops-to-ai-how-tvk-s-first-tamil-nadu-budget-targets-youth-highlights-8167061.html"
for sid, name, low, high, about, who, link in [
    ("tnnotebooks", "Free Notebooks", 5, 16, "Free notebooks for Classes 1 to 10.", "Government school students; confirm with the school.", "https://krishnagiri.nic.in/departments/school-education-department/"),
    ("tnspark", "TN SPARK AI and Robotics", 10, 19, "AI, robotics and online tools training from Class 6.", "Only at covered government schools.", O),
    ("tnsports", "School Sports Talent Training", 8, 18, "Announced training for selected students aged 8 to 18.", "Selection based on sports aptitude.", O),
    ("tnlaptop", "Vetri Laptop Scheme", 17, 25, "Announced laptops for college students.", "Check eligibility and whether distribution has started.", O),
    ("tnoverseas", "Ambedkar Overseas Scholarship", 18, 35, "Up to 36 lakh rupees for study at renowned universities abroad.", "For Adi Dravidar and Tribal students; other conditions apply.", O),
]:
    SCHEMES.append(S(sid, name, about, "Proof of study (confirm other documents officially)", link,
                     f"{name} {about} tamil nadu student".lower().replace(".", ""), pupil(low, high), "Also needed: " + who))
    DEPARTMENTS[sid], CATEGORY_OF[sid] = "Government of Tamil Nadu", "Tamil Nadu"