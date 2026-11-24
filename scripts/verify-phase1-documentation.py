"""Check delivered documentation against approved mappings and real PG/OpenAPI snapshots."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def check():
    required = [
        "docs/specifications/phase-1-srs-v1.1.md",
        "docs/architecture/phase-1-delivered-architecture.md",
        "docs/architecture/phase-1-use-cases.md",
        "docs/architecture/phase-1-activities.md",
        "docs/database/phase-1-physical-erd.md",
        "docs/database/phase-1-planned-conceptual-erd.md",
        "docs/database/phase-1-migrations.md",
        "docs/api/phase-1-contract.md",
        "docs/verification/cp1-01/cumulative/phone-schema.json",
    ]
    missing = [name for name in required if not (ROOT / name).is_file()]
    assert not missing, "Missing delivery artifacts: " + ", ".join(missing)
    baseline = json.loads((ROOT / "docs/verification/p1-015/final-acceptance-mapping-preservation.json").read_text())["approved_mappings"]
    checklist = (ROOT / "docs/specifications/phase-1-acceptance-checklist.md").read_text(encoding="utf-8")
    pairs = [list(p) for p in re.findall(r"^\| (P1-AC-\d{2}) \| (P1-(?:FR|NFR|DEL)-\d{2}) \|", checklist, re.M)]
    assert pairs == baseline and len(pairs) == 44, "Approved mapping changed"
    srs = (ROOT / required[0]).read_text(encoding="utf-8")
    for acceptance, requirement in pairs:
        assert requirement in srs and acceptance in srs, "Missing SRS trace: " + requirement
    specification = (ROOT / "docs/specifications/phase-1-specification.md").read_text(encoding="utf-8")
    approved_rows = [line for line in specification.splitlines() if re.match(r"^\| P1-(?:FR|NFR|DEL)-\d{2} \|", line)]
    assert len(approved_rows) == 44 and all(row in srs for row in approved_rows), "Current approved SRS wording differs"
    for name in required[:8]:
        text = (ROOT / name).read_text(encoding="utf-8")
        assert "EXT-01" in text and "EXT-02" in text, "Missing academic qualification: " + name
    schema = json.loads((ROOT / required[-1]).read_text())
    physical = (ROOT / "docs/database/phase-1-physical-erd.md").read_text(encoding="utf-8")
    # Parse the actual diagram rather than trusting its title or generated count.
    entities = {name: body for name, body in re.findall(r"^  (\w+) \{\n(.*?)^  \}", physical, re.M | re.S)}
    assert set(entities) == {table["table"] for table in schema["tables"]}, "Physical ERD table mismatch"
    for table in schema["tables"]:
        fields = re.findall(r"^    \S+ (\w+)(?: .*)?$", entities[table["table"]], re.M)
        assert fields == [c["name"] for c in table["columns"]], "Physical ERD columns mismatch: " + table["table"]
        annotations = {name: set((marks or "").split(",")) - {""} for name, marks in
                       re.findall(r"^    \S+ (\w+)(?: ([A-Z,]+))?$", entities[table["table"]], re.M)}
        for column in table["columns"]:
            expected = set()
            for constraint in table["constraints"]:
                if constraint["kind"] not in {"p", "f", "u"}:
                    continue
                local_columns = [part.strip() for part in constraint["definition"].split("(", 1)[1].split(")", 1)[0].split(",")]
                if local_columns == [column["name"]]:
                    expected.add({"p": "PK", "f": "FK", "u": "UK"}[constraint["kind"]])
            assert annotations[column["name"]] == expected, "Incorrect physical key annotation: " + table["table"] + "." + column["name"]
        for constraint in table["constraints"]:
            assert constraint["name"] in physical and constraint["definition"] in physical, "Missing actual constraint"
    relationships = set(re.findall(r"^  (\w+) ([|o{}]+)--([|o{}]+) (\w+) : (\w+)$", physical, re.M))
    expected_relationships = set()
    for table in schema["tables"]:
        for constraint in table["constraints"]:
            if constraint["kind"] != "f":
                continue
            field, parent = re.search(r"FOREIGN KEY \((\w+)\) REFERENCES (\w+)\(", constraint["definition"]).groups()
            nullable = next(c["nullable"] == "YES" for c in table["columns"] if c["name"] == field)
            unique = any(c["kind"] in {"p", "u"} and c["definition"].split("(", 1)[1].split(")", 1)[0] == field for c in table["constraints"])
            expected_relationships.add((parent, "|o" if nullable else "||", "o|" if unique else "o{", table["table"], field))
    assert relationships == expected_relationships, "Physical relationship/cardinality mismatch"
    api = json.loads((ROOT / "docs/api/phase-1-openapi.json").read_text())
    for name in ("RegistrationRequestRequest", "LoginRequestRequest"):
        fields = api["components"]["schemas"][name]["properties"]
        assert "phone" in fields and "email" not in fields, "Obsolete public identity contract"
    assert {"phone", "identity_kind", "verification_method", "phone_verified"} <= set(api["components"]["schemas"]["OwnAccount"]["properties"])
    contract = (ROOT / "docs/api/phase-1-contract.md").read_text(encoding="utf-8")
    documented = set(re.findall(r"^\| `(GET|POST|PATCH) (/[\w/]+)` \|", contract, re.M))
    actual = {(method.upper(), path) for path, methods in api["paths"].items() for method in methods if method in {"get", "post", "patch", "put", "delete"}}
    assert actual == documented, "Documented OpenAPI operation mismatch"
    rows = {(method, path): description for method, path, description in re.findall(
        r"^\| `(GET|POST|PATCH) (/[\w/]+)` \| [^|]+ \| ([^|]+) \|$", contract, re.M)}
    for method, path in actual:
        operation = api["paths"][path][method.lower()]
        bearer_required = any("PublicBearer" in alternative for alternative in operation.get("security", []))
        assert ("Bearer access; current PostgreSQL session/User" in rows[(method, path)]) == bearer_required, "Bearer requirement mismatch: " + path
    assert "/api/v1/auth/registration/verify/" not in api["paths"], "Obsolete pre-D18 route"
    assert api["paths"]["/api/v1/me/"]["get"]["security"] == [{"PublicBearer": []}]
    conceptual = (ROOT / "docs/database/phase-1-planned-conceptual-erd.md").read_text(encoding="utf-8")
    assert "Planned" in conceptual and "Unresolved" in conceptual
    diagrams = list((ROOT / "docs/architecture/diagrams").glob("*.svg"))
    assert len(diagrams) == 6
    for diagram in diagrams:
        svg = ET.parse(diagram).getroot()
        assert svg.get("viewBox") and svg.get("direction") == "ltr"
        assert svg.find("{http://www.w3.org/2000/svg}title") is not None
        assert all(element.tag.rsplit("}", 1)[-1] not in {"script", "image", "foreignObject"}
                   for element in svg.iter()), "External/active diagram dependency"
    activity = ET.parse(ROOT / "docs/architecture/diagrams/phase-1-public-activity.svg").getroot()
    branch = next(e for e in activity.iter() if e.get("data-from") == "session" and e.get("data-to") == "dashboard")
    avoided = next(e for e in activity.iter() if e.get("data-node") == "name")
    left, top, width, height = (float(avoided.get(a)) for a in ("x", "y", "width", "height"))
    point = None
    for command, coordinates in re.findall(r"([MHVL])([0-9.,-]+)", branch.get("d")):
        values = [float(value) for value in coordinates.split(",")]
        end = tuple(values) if command in {"M", "L"} else (values[0], point[1]) if command == "H" else (point[0], values[0])
        if point is not None:
            for step in range(101):
                x, y = (point[i] + (end[i] - point[i]) * step/100 for i in (0, 1))
                assert not (left < x < left+width and top < y < top+height), "Complete branch hidden by incomplete-profile node"
        point = end
    print(json.dumps({"delivery_artifacts": len(required), "approved_mappings": len(pairs),
        "physical_tables": len(entities), "openapi_operations": len(actual), "offline_svg_diagrams": len(diagrams),
        "status": "Structural consistency passed; semantic/manual review and cumulative acceptance remain separate"}))


if __name__ == "__main__":
    check()
