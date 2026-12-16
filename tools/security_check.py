"""Black-box security check of the running app (Flask test client, no network needed).
    python tools/security_check.py     ->  prints a table and writes reports/security_assessment.json
Checks: protected pages need a login, source/data files are not served, hardening headers, CSRF,
login lock-out, error pages do not leak, script injection is not reflected."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as A
A.app.config["TESTING"] = False
rows = []
def add(area, test, expected, got, ok): rows.append({"area": area, "test": test, "expected": expected, "got": got, "pass": bool(ok)})

c = A.app.test_client()
for u in ["/staff", "/staff/evaluation", "/staff/try", "/staff/chart/types.png", "/staff/report/confusion_matrix.png"]:
    r = c.get(u); add("Access control", f"GET {u} without login", "302 to login", f"{r.status_code} -> {r.headers.get('Location','')}", r.status_code == 302 and "login" in r.headers.get("Location", ""))
for u in ["/app.py", "/config.py", "/.git/config", "/.env", "/instance/bookings.xlsx", "/models/intent_model.joblib",
          "/data/messages.csv", "/static/../app.py", "/core/crisis.py", "/requirements.txt", "/tests/test_app.py"]:
    r = c.get(u); add("Information disclosure", f"GET {u}", "404", str(r.status_code), r.status_code == 404)
r = c.get("/nope"); add("Information disclosure", "error page has no stack trace", "no 'Traceback'", "clean" if "Traceback" not in r.get_data(as_text=True) else "leak", "Traceback" not in r.get_data(as_text=True))
r = c.get("/")
for h in ["Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Permissions-Policy"]:
    add("Security headers", h, "present", r.headers.get(h, "missing")[:60], h in r.headers)
r = c.post("/api/chat", json={"message": "hi"}); add("CSRF", "POST /api/chat without token", "400", str(r.status_code), r.status_code == 400)
r = c.post("/api/book", json={}); add("CSRF", "POST /api/book without token", "400", str(r.status_code), r.status_code == 400)
r = c.post("/staff/login", data={"username": "staff", "password": "x"}); add("CSRF", "POST /staff/login without token", "400", str(r.status_code), r.status_code == 400)
# login lock-out
A._FAILS.clear(); l = A.app.test_client()
l.get("/staff/login")
with l.session_transaction() as s: s["csrf"] = "t"
codes = []
for i in range(7):
    codes.append(l.post("/staff/login", data={"username": "staff", "password": "wrong%d" % i, "csrf": "t"}).status_code)
add("Brute force", "7 wrong passwords in a row", "200 x5 then 429", " ".join(map(str, codes)), codes[:5] == [200] * 5 and codes[5:] == [429, 429])
A._FAILS.clear()
# reflected injection
x = c.get("/awareness/<script>alert(1)</script>"); add("Injection", "script in URL path", "404, not reflected", str(x.status_code), x.status_code == 404 and b"<script>alert(1)" not in x.data)
with c.session_transaction() as s: s["csrf"] = "t"
x = c.post("/api/book", json={"day": "2030-01-01", "time": "10:00", "method": "email", "contact": "<script>alert(1)</script>"}, headers={"X-CSRF-Token": "t"})
add("Injection", "script in booking contact field", "400, rejected", str(x.status_code), x.status_code == 400)
x = c.get("/staff/chart/..%2f..%2fapp.py"); add("Path traversal", "..%2f in chart name", "404/302", str(x.status_code), x.status_code in (404, 302))
out = {"passed": sum(r["pass"] for r in rows), "total": len(rows), "rows": rows}
os.makedirs("reports", exist_ok=True); json.dump(out, open("reports/security_assessment.json", "w"), indent=1)
for r in rows: print(("PASS " if r["pass"] else "FAIL "), r["area"], "|", r["test"], "|", r["got"])
print(out["passed"], "/", out["total"])
sys.exit(0 if out["passed"] == out["total"] else 1)
