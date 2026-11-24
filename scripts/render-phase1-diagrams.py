"""Produce self-contained SVG delivery diagrams; no external renderer or network."""
from html import escape
import json
from pathlib import Path
import re
import textwrap

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/architecture/diagrams"


def diagram(filename, title, nodes, edges, width, height):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title" direction="ltr">',
        f'<title id="title">{escape(title)}</title>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#476378"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="30" y="32" font-family="sans-serif" font-size="20" fill="#172e40">{escape(title)}</text>']
    positions = {key: (x, y) for key, x, y, *_ in nodes}
    for start, end, label in edges:
        x, y = positions[start]; xx, yy = positions[end]
        rotate = False
        if x == xx and abs(yy-y) > 150:
            # Skip an intermediate state without drawing through its box.
            side = x+280 if x+300 < width else x-20
            route = f'M{x+260 if side>x else x},{y+32} H{side} V{yy+32} H{xx+260 if side>x else xx}'
            lx, ly, rotate = side-6, (y+yy)/2+32, True
        elif y == yy:
            if abs(xx-x) > 340:
                # Actor association crosses another use case in this row.
                lane = y-24
                route = f'M{x+130},{y} V{lane} H{xx+130} V{yy}'
                lx, ly = (x+xx)/2+130, lane-5
            else:
                route = f'M{x+260 if xx>x else x},{y+32} H{xx if xx>x else xx+260}'
                lx, ly = (x+xx)/2+130, y+24
        else:
            sy, ey = (y+65, yy) if yy>y else (y, yy+65)
            lane = (sy+ey)/2
            route = f'M{x+130},{sy} V{lane} H{xx+130} V{ey}'
            lx, ly = (x+xx)/2+135, lane-6
        parts.append(f'<path data-from="{start}" data-to="{end}" d="{route}" stroke="#476378" stroke-width="1.8" fill="none" marker-end="url(#arrow)"/>')
        if label:
            transform = f' transform="rotate(-90 {lx} {ly})"' if rotate else ''
            parts.append(f'<text data-edge-label="{start}:{end}" x="{lx}" y="{ly}"{transform} font-family="sans-serif" font-size="12" fill="#172e40">{escape(label)}</text>')
    for key, x, y, label, *options in nodes:
        fill = "#fff4d7" if options and options[0] == "planned" else "#edf5fa"
        if options and options[0] == "usecase":
            parts.append(f'<ellipse data-node="{key}" cx="{x+130}" cy="{y+32}" rx="130" ry="32" fill="{fill}" stroke="#476378"/>')
        else:
            parts.append(f'<rect data-node="{key}" x="{x}" y="{y}" width="260" height="65" rx="9" fill="{fill}" stroke="#476378"/>')
        for i, line in enumerate(textwrap.wrap(label, 34)):
            parts.append(f'<text x="{x+130}" y="{y+26+i*18}" text-anchor="middle" font-family="sans-serif" font-size="14" fill="#172e40">{escape(line)}</text>')
    parts.append('</svg>')
    (OUT / filename).write_text("\n".join(parts), encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    diagram("phase-1-architecture.svg", "Implemented Phase 1: shared origin and authority", [
        ("browser",340,70,"Persian RTL browser"), ("gateway",340,180,"Caddy: sole browser origin"),
        ("next",30,300,"Next.js pages and assets"), ("django",650,300,"Django /api and gated /admin"),
        ("accounts",30,450,"accounts: identity and profile"), ("public",340,450,"public_auth: OTP and sessions"),
        ("mfa",650,450,"admin_security and security_audit"), ("pg",340,610,"PostgreSQL: current authority"),
        ("redis",650,610,"Redis: abuse controls"), ("worker",30,610,"Historical EMAIL outbox only"),
        ("ops",650,760,"Operations-only operator store"),
    ], [("browser","gateway",""),("gateway","next","pages"),("gateway","django","API/Admin"),
        ("django","accounts",""),("django","public",""),("django","mfa",""),
        ("accounts","pg",""),("public","pg",""),("mfa","pg",""),("mfa","redis",""),
        ("public","redis",""),("worker","pg","leases"),("ops","mfa","controlled commands")],960,860)
    diagram("phase-1-use-cases.svg", "Phase 1 Use Cases: actors and delivered operations", [
        ("guest",20,80,"Guest"),("reg",370,80,"Register Athlete or Coach","usecase"),
        ("login",700,80,"Local synthetic phone OTP login","usecase"),
        ("public",20,230,"Authenticated Athlete / Coach"),("profile",370,230,"Read/update own basic profile","usecase"),
        ("dash",700,230,"Enter matching complete dashboard","usecase"),
        ("refresh",370,360,"Restore current session","usecase"),("logout",700,360,"Revoke current session and logout","usecase"),
        ("admin",20,520,"Dedicated Administrator"),("factor",370,520,"Password + TOTP / unused code","usecase"),
        ("view",700,520,"Read permitted account status","usecase"),
        ("operator",20,700,"Authorized Deployment Operator"),("provision",370,700,"Provision with controlled enrollment","usecase"),
        ("reset",700,700,"Audited password / MFA reset","usecase"),
    ],[("guest","reg",""),("guest","login",""),("public","profile",""),("public","dash",""),
       ("public","refresh",""),("public","logout",""),("admin","factor",""),("admin","view",""),
       ("operator","provision",""),("operator","reset","")],1010,820)
    diagram("phase-1-public-activity.svg", "Public account activity: transactional and failure paths", [
        ("csrf",340,70,"Local mode + CSRF; phone/purpose"),("request",340,180,"Common limits; generic202 challenge"),
        ("mail",340,290,"Allowlisted code; NOT ownership"),("verify",340,400,"Verify purpose/OTP under locks"),
        ("deny",20,510,"Invalid/expired/limited: deny"),("register",340,510,"Registration: create User + profile"),
        ("login",650,510,"Login: existing eligible User"),("session",340,640,"Consume; replace prior browser session atomically"),
        ("name",340,770,"Incomplete: own name completion"),("dashboard",340,880,"Complete: matching dashboard"),
        ("logout",340,990,"CSRF logout; revoke current session"),
    ],[("csrf","request",""),("request","mail",""),("mail","verify",""),("verify","deny","failure"),
       ("verify","register","register"),("verify","login","login"),("register","session",""),
       ("login","session",""),("session","name","incomplete"),("session","dashboard","complete"),
       ("name","dashboard","valid PATCH"),("dashboard","logout","")],960,1100)
    diagram("phase-1-admin-activity.svg", "Administrator recovery: no password-only bypass", [
        ("operator",340,70,"Operator verifies target/action authority"),("auth",340,180,"Hidden credential, permission, confirmation"),
        ("password",20,300,"Password reset: hash + session epoch"),("mfa",650,300,"MFA reset: both epochs + old-factor invalidation"),
        ("audit",340,430,"Atomic audit and commit; new private grant for MFA"),
        ("partial",340,550,"New valid password partial session"),("old",20,660,"Old sessions/factors deny after reset"),
        ("preserve",340,660,"Password reset: preserved current factor"),("enroll",650,660,"MFA reset: grant + new TOTP enrollment"),
        ("gate",340,790,"Current factor, epochs and permission gate"),("readonly",340,910,"Verified read-only administration"),
    ],[("operator","auth",""),("auth","password","password"),("auth","mfa","MFA"),
       ("password","audit",""),("mfa","audit",""),("audit","partial",""),("audit","old",""),
       ("partial","preserve",""),("partial","enroll",""),("preserve","gate",""),("enroll","gate",""),
       ("gate","readonly","valid only")],960,1020)
    schema=json.loads((ROOT/"docs/verification/cp1-01/cumulative/phone-schema.json").read_text())
    nodes=[];edges=[]
    for index,table in enumerate(schema["tables"]):
        name=table["table"]; key=name
        nodes.append((key,20+(index%3)*340,80+(index//3)*125,name))
        for constraint in table["constraints"]:
            match=re.search(r"FOREIGN KEY \((\w+)\) REFERENCES (\w+)\(",constraint["definition"])
            if match:edges.append((match[2],name,""))
    diagram("phase-1-physical-overview.svg", "Actual 18-table relationships (complete fields in physical catalog)",nodes,edges,1040,850)
    planned=[("user",340,70,"User / basic profiles: implemented"),
        ("credential",20,220,"Planned: CoachCredential" ,"planned"),("package",340,220,"Planned: ServicePackage","planned"),
        ("engagement",340,360,"Planned: Engagement","planned"),("intake",20,510,"Planned: IntakeForm / BodyFile","planned"),
        ("plan",340,510,"Planned: Plan / PlanItem","planned"),("chat",650,510,"Planned: Conversation / Message","planned"),
        ("finance",20,660,"Planned: Payment / Ledger / Payout","planned"),("review",340,660,"Planned: Review","planned"),
        ("notification",650,660,"Planned: Notification","planned")]
    diagram("phase-1-conceptual-planned.svg", "Semester conceptual relationships: Planned / Unresolved",planned,
        [("user","credential",""),("user","package",""),("package","engagement","Unresolved"),
         ("engagement","intake",""),("engagement","plan",""),("engagement","chat",""),
         ("engagement","finance","Unresolved"),("engagement","review",""),("user","notification","Unresolved")],960,780)
    print("Rendered six self-contained SVG diagrams; Markdown remains the detailed semantic source.")


if __name__ == "__main__":
    main()
