"""41 more central schemes. Simplified starter data: verify each on its official site."""
from schemes import S, SCHEMES

RULES = {
    "any": lambda p: True,
    "student": lambda p: p["job"] == "student",
    "studentlow": lambda p: p["job"] == "student" and p["low"],
    "girlstudent": lambda p: p["job"] == "student" and p["gender"] == "female",
    "youth": lambda p: 18 <= p["age"] <= 25,
    "farmer": lambda p: p["job"] == "farmer",
    "smallfarmer": lambda p: p["job"] == "farmer" and 18 <= p["age"] <= 40 and not p["taxpayer"],
    "mother": lambda p: p["gender"] == "female" and p["age"] >= 18,
    "adult": lambda p: p["age"] >= 18,
    "trainee": lambda p: 15 <= p["age"] <= 45,
    "worker": lambda p: 18 <= p["age"] <= 40 and not p["taxpayer"] and p["job"] != "student",
    "unorganised": lambda p: 16 <= p["age"] <= 59 and not p["taxpayer"],
    "low": lambda p: p["low"],
    "lowadult": lambda p: p["low"] and p["age"] >= 18,
    "widow": lambda p: p["low"] and p["gender"] == "female" and 40 <= p["age"] <= 79,
    "disabled": lambda p: p["low"] and 18 <= p["age"] <= 79,
}

# id|name|department|category|rule|what it gives|who also qualifies|papers|site
M = "https://www.myscheme.gov.in"
NSP = "https://scholarships.gov.in"
ROWS = f"""
vidyalaxmi|PM Vidyalaxmi|Department of Higher Education|Education|student|Education loan without collateral or guarantor.|Admission to an eligible institution on merit.|Aadhaar, admission letter, mark sheets, income certificate|https://pmvidyalaxmi.co.in
csss|Central Sector Scholarship|Department of Higher Education|Education|student|Yearly scholarship for college and university students.|High Class 12 marks and family income within the limit.|Aadhaar, mark sheet, income certificate, bank passbook|{NSP}
scpost|Post Matric Scholarship for SC|Ministry of Social Justice|Education|student|Help with study costs after Class 10.|Scheduled Caste students within the income limit.|Community certificate, income certificate, mark sheet|{NSP}
scpre|Pre Matric Scholarship for SC|Ministry of Social Justice|Education|student|Help for school students in Classes 9 and 10.|Scheduled Caste and other listed groups.|Community certificate, income certificate, school certificate|{NSP}
yasasvi|PM YASASVI for OBC, EBC, DNT|Ministry of Social Justice|Education|student|Scholarships for school and college students.|OBC, EBC or DNT students within the income limit.|Community certificate, income certificate, mark sheet|{NSP}
nmms|National Means cum Merit Scholarship|Department of School Education|Education|studentlow|Scholarship to continue school from Class 9 to 12.|Selection through an exam taken in Class 8.|Income certificate, mark sheet, bank passbook|{NSP}
pragati|AICTE Pragati Scholarship|AICTE|Education|girlstudent|Scholarship for girls in technical courses.|Degree or diploma at an AICTE approved college, within the income limit.|Admission letter, income certificate, bank passbook|{NSP}
saksham|AICTE Saksham Scholarship|AICTE|Education|student|Scholarship for students with disabilities in technical courses.|Disability of 40 percent or more.|Disability certificate, admission letter, income certificate|{NSP}
internship|PM Internship Scheme|Ministry of Corporate Affairs|Jobs and Business|youth|Internship in a company with monthly support.|Age, education and family income conditions apply.|Aadhaar, education certificates|https://pminternship.mca.gov.in
nats|National Apprenticeship Training|Ministry of Education|Jobs and Business|youth|Paid practical training after diploma or degree.|Recent diploma holders and graduates.|Aadhaar, degree or diploma certificate|https://nats.education.gov.in
kcc|Kisan Credit Card|Ministry of Agriculture|Agriculture|farmer|Low interest short term loan for farming.|Bank approval is needed.|Aadhaar, land records, bank passbook|{M}
pmfby|PM Fasal Bima Yojana|Ministry of Agriculture|Agriculture|farmer|Insurance against crop loss.|Notified crops and areas, apply before the season cut-off.|Land records, sowing certificate, bank passbook|https://pmfby.gov.in
soil|Soil Health Card|Ministry of Agriculture|Agriculture|farmer|Soil test report with fertiliser advice.|Any farmer with farm land.|Aadhaar, land details|https://soilhealth.dac.gov.in
kusum|PM-KUSUM Solar Pump|Ministry of New and Renewable Energy|Agriculture|farmer|Subsidy for solar irrigation pumps.|Depends on state targets.|Aadhaar, land records, bank passbook|https://pmkusum.mnre.gov.in
drip|Per Drop More Crop|Ministry of Agriculture|Agriculture|farmer|Subsidy for drip and sprinkler irrigation.|Farm land with a water source.|Aadhaar, land records, bank passbook|https://pmksy.gov.in
enam|e-NAM Online Market|Ministry of Agriculture|Agriculture|farmer|Sell farm produce through an online market.|Register with a linked market.|Aadhaar, bank passbook|https://enam.gov.in
pmkmy|PM Kisan Maandhan|Ministry of Agriculture|Pension|smallfarmer|Pension of 3,000 rupees a month after age 60.|Small and marginal farmers who pay the monthly share.|Aadhaar, land records, bank passbook|https://maandhan.in
pmmsy|PM Matsya Sampada Yojana|Department of Fisheries|Agriculture|adult|Support for fishing and fish farming.|For fishers and fish farmers.|Aadhaar, bank passbook, project details|https://pmmsy.dof.gov.in
jsy|Janani Suraksha Yojana|Ministry of Health|Health|mother|Cash help for delivery in a hospital.|Pregnant women meeting the state rules.|Aadhaar, mother and child health card, bank passbook|https://nhm.gov.in
pmmvy|PM Matru Vandana Yojana|Ministry of Women and Child Development|Women and Girls|mother|Cash benefit for pregnant and nursing mothers.|For eligible pregnancies, usually the first child, or a second child if a girl.|Aadhaar, mother and child health card, bank passbook|https://pmmvy.wcd.gov.in
pmsma|PM Surakshit Matritva Abhiyan|Ministry of Health|Health|mother|Free pregnancy check-up on fixed days.|Pregnant women in the second or third trimester.|Mother and child health card|https://pmsma.mohfw.gov.in
janaushadhi|Jan Aushadhi Medicines|Department of Pharmaceuticals|Health|any|Quality generic medicines at lower prices.|Open to everyone.|Doctor's prescription|https://janaushadhi.gov.in
indradhanush|Mission Indradhanush|Ministry of Health|Health|any|Free vaccines for children and pregnant women.|Visit the nearest government health centre.|Vaccination card|https://nhm.gov.in
nikshay|Ni-kshay Poshan Yojana|Ministry of Health|Health|any|Monthly nutrition support during TB treatment.|Registered TB patients.|Aadhaar, bank passbook, treatment record|https://www.nikshay.in
pmkvy|PM Kaushal Vikas Yojana|Ministry of Skill Development|Jobs and Business|trainee|Free skill training and certificate.|Depends on courses open near you.|Aadhaar, education details|https://www.skillindiadigital.gov.in
ddugky|DDU Grameen Kaushalya Yojana|Ministry of Rural Development|Jobs and Business|low|Job linked training for rural youth.|Rural youth, usually aged 15 to 35.|Aadhaar, income proof, education details|{M}
mudra|PM MUDRA Loan|Department of Financial Services|Jobs and Business|adult|Loan to start or grow a small business.|A workable business plan and bank approval.|Aadhaar, address proof, business plan|https://www.mudra.org.in
pmegp|PM Employment Generation Programme|Ministry of MSME|Jobs and Business|adult|Subsidised loan to start a new enterprise.|New projects only; education rules may apply.|Aadhaar, project report, education certificate|https://www.kviconline.gov.in
svanidhi|PM SVANidhi|Ministry of Housing and Urban Affairs|Jobs and Business|adult|Working loan for street vendors.|Street vendors identified by the local body.|Aadhaar, vending certificate or recommendation letter|https://pmsvanidhi.mohua.gov.in
vishwakarma|PM Vishwakarma|Ministry of MSME|Jobs and Business|adult|Training, tool support and loan for artisans.|Traditional craft workers in listed trades.|Aadhaar, bank passbook, ration card|https://pmvishwakarma.gov.in
pmsym|PM Shram Yogi Maandhan|Ministry of Labour|Pension|worker|Pension of 3,000 rupees a month after age 60.|Unorganised workers earning up to 15,000 rupees a month.|Aadhaar, bank passbook|https://maandhan.in
eshram|e-Shram Card|Ministry of Labour|Jobs and Business|unorganised|National registration for unorganised workers.|Not a member of EPFO or ESIC.|Aadhaar, mobile number, bank passbook|https://eshram.gov.in
gramg|VB-G RAM G Rural Work|Ministry of Rural Development|Jobs and Business|adult|Up to 125 days of wage work a year per rural household.|Rural households willing to do unskilled work. Replaced MGNREGA.|Job card, Aadhaar, bank passbook|{M}
pmayg|PM Awas Yojana Gramin|Ministry of Rural Development|Housing and Basics|lowadult|Money to build a house in rural areas.|Homeless or kutcha house families on the approved list.|Aadhaar, job card, bank passbook|https://pmayg.nic.in
pmayu|PM Awas Yojana Urban 2.0|Ministry of Housing and Urban Affairs|Housing and Basics|adult|Help to build or buy a house in towns.|No pucca house anywhere, within income limits.|Aadhaar, income certificate, bank passbook|https://pmay-urban.gov.in
suryaghar|PM Surya Ghar|Ministry of New and Renewable Energy|Housing and Basics|adult|Subsidy for rooftop solar panels.|Own roof and an electricity connection.|Electricity bill, Aadhaar, bank passbook|https://pmsuryaghar.gov.in
pmgkay|Free Ration (PM Garib Kalyan Anna)|Department of Food and Public Distribution|Housing and Basics|low|Free food grains every month.|Families with eligible ration cards.|Ration card, Aadhaar|https://nfsa.gov.in
jandhan|PM Jan Dhan Yojana|Department of Financial Services|Housing and Basics|any|Bank account with no minimum balance.|People without a basic bank account.|Aadhaar or other identity proof, photo|https://pmjdy.gov.in
widow|National Widow Pension|Ministry of Rural Development|Pension|widow|Monthly pension for widows from poor households.|Widows aged 40 to 79 below the poverty line.|Aadhaar, husband's death certificate, BPL card|https://nsap.nic.in
disability|National Disability Pension|Ministry of Rural Development|Pension|disabled|Monthly pension for people with severe disability.|Disability of 80 percent or more and below the poverty line.|Disability certificate, BPL card, Aadhaar|https://nsap.nic.in
nfbs|National Family Benefit Scheme|Ministry of Rural Development|Pension|low|One time help when the main earner dies.|Poor households; the earner was aged 18 to 59.|Death certificate, BPL card, bank passbook|https://nsap.nic.in
"""

DEPARTMENTS, CATEGORY_OF = {}, {}
for line in ROWS.strip().splitlines():
    sid, name, dept, cat, rule, about, who, docs, link = line.split("|")
    SCHEMES.append(S(sid, name, about, docs, link, f"{name} {about} {cat}".lower().replace(".", ""),
                     RULES[rule], "Also needed: " + who))
    DEPARTMENTS[sid], CATEGORY_OF[sid] = dept, cat
