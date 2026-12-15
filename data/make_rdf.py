"""CSV から第19章で読み込む RDF（N-Triples）を作る。

python data/make_rdf.py

- rdf/aml-ontology.nt：公式の金融犯罪調査のデモ（oracle-samples/oracle-graph、UPL）の
  04_create_rdf_graph.sql にある AML オントロジーから、顧客・口座・国に関わる部分を取り出し、
  rdfs:label に日本語のラベル（@ja）を足したもの
- rdf/bank-customers.nt：COUNTRIES・CUSTOMERS・ACCOUNT_OWNERS の表を写したトリプル
"""
import csv
import pathlib

D = pathlib.Path(__file__).parent
AML = "http://example.com/aml#"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
OWL = "http://www.w3.org/2002/07/owl#"


def iri(ns, name):
    return f"<{ns}{name}>"


def a(name):
    return iri(AML, name)


def ja(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"@ja'


TYPE, LABEL, SUB = iri(RDF, "type"), iri(RDFS, "label"), iri(RDFS, "subClassOf")

CLASSES = {
    "Customer": "顧客", "BusinessCustomer": "法人の顧客", "Account": "口座",
    "PersonalAccount": "個人の口座",
    "Jurisdiction": "国・地域", "HighRiskJurisdiction": "高リスク国",
    "SanctionedJurisdiction": "制裁対象国", "ElevatedJurisdiction": "リスクの高い国",
    "InvestigationFinding": "調査の所見", "RequiresEnhancedDueDiligence": "厳格な確認が要る",
    "HighRiskCustomer": "高リスクの顧客",
}
PROPS = {
    "hasResidenceCountry": "居住国",
    "ownedByPersonCustomer": "名義人（個人）",
    "ownedByBusinessCustomer": "名義人（法人）",  # 本書で足した。公式は個人の名義だけ
}
SUBCLASS = [
    ("SanctionedJurisdiction", "HighRiskJurisdiction"),
    ("ElevatedJurisdiction", "HighRiskJurisdiction"),
    ("HighRiskJurisdiction", "Jurisdiction"),
    ("BusinessCustomer", "Customer"),
    ("RequiresEnhancedDueDiligence", "InvestigationFinding"),
    ("HighRiskCustomer", "RequiresEnhancedDueDiligence"),
]
# owl:equivalentClass [ owl:Restriction ; owl:onProperty P ; owl:someValuesFrom C ]
RESTRICTIONS = [
    ("HighRiskCustomer", "hasResidenceCountry", "HighRiskJurisdiction"),
    ("PersonalAccount", "ownedByPersonCustomer", "Customer"),
]


def ontology():
    t = []
    for c, label in CLASSES.items():
        t += [(a(c), TYPE, iri(OWL, "Class")), (a(c), LABEL, ja(label))]
    for p, label in PROPS.items():
        t += [(a(p), TYPE, iri(OWL, "ObjectProperty")), (a(p), LABEL, ja(label))]
    t += [(a(s), SUB, a(o)) for s, o in SUBCLASS]
    for i, (c, p, v) in enumerate(RESTRICTIONS, 1):
        b = f"_:r{i}"
        t += [(a(c), iri(OWL, "equivalentClass"), b), (b, TYPE, iri(OWL, "Restriction")),
              (b, iri(OWL, "onProperty"), a(p)), (b, iri(OWL, "someValuesFrom"), a(v))]
    return t


def instances():
    t = []
    kind = {"STANDARD": "Jurisdiction", "ELEVATED": "ElevatedJurisdiction",
            "SANCTIONED": "SanctionedJurisdiction"}
    for r in csv.DictReader(open(D / "COUNTRIES.csv", encoding="utf-8")):
        c = a(r["COUNTRY_CODE"])
        t += [(c, TYPE, a(kind[r["RISK_CLASS"]])), (c, LABEL, ja(r["COUNTRY_NAME"]))]
    business = set()
    for r in csv.DictReader(open(D / "CUSTOMERS.csv", encoding="utf-8")):
        c = a(r["CUSTOMER_ID"])
        if r["CUSTOMER_TYPE"] == "BUSINESS":
            business.add(r["CUSTOMER_ID"])
        t += [(c, TYPE, a("BusinessCustomer" if r["CUSTOMER_ID"] in business else "Customer")),
              (c, a("hasResidenceCountry"), a(r["COUNTRY_CODE"])),
              (c, LABEL, ja(r["FULL_NAME"]))]
    for r in csv.DictReader(open(D / "ACCOUNT_OWNERS.csv", encoding="utf-8")):
        acct = a("A" + r["ACCOUNT_ID"])
        owner = "ownedByBusinessCustomer" if r["CUSTOMER_ID"] in business else "ownedByPersonCustomer"
        t += [(acct, TYPE, a("Account")), (acct, a(owner), a(r["CUSTOMER_ID"])),
              (acct, LABEL, ja("口座 " + r["ACCOUNT_ID"]))]
    return t


def write(name, triples):
    out = D / "rdf" / name
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(f"{s} {p} {o} .\n" for s, p, o in triples), encoding="utf-8", newline="\n")
    print(out.name, len(triples))


if __name__ == "__main__":
    write("aml-ontology.nt", ontology())
    write("bank-customers.nt", instances())
