"""End-to-end API smoke test for Personal Finance Assistant."""

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime

BASE = "http://localhost:8000"
RESULTS = []


def req(method, path, data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(f"{BASE}{path}", data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = raw
        return e.code, detail


def check(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}" + (f" — {detail}" if detail and not ok else ""))


print("\n=== Personal Finance Assistant — Full System Check ===\n")

status, data = req("GET", "/api/health")
check("Health check", status == 200 and data.get("status") == "healthy", str(data))

email = f"smoke_{datetime.now().strftime('%H%M%S')}@test.com"
status, data = req("POST", "/api/auth/register", {
    "email": email, "full_name": "Smoke Test User", "password": "test123456"
})
check("User registration", status == 200 and "email" in data, str(data))

status, data = req("POST", "/api/auth/login", {"email": email, "password": "test123456"})
token = data.get("access_token") if status == 200 else None
check("User login (JWT)", status == 200 and token is not None, str(data))

status, data = req("GET", "/api/auth/me", token=token)
check("Get profile", status == 200 and data.get("email") == email, str(data))

tx_ids = []
for tx in [
    {"amount": 5000, "category": "Salary", "description": "Monthly salary", "transaction_type": "income"},
    {"amount": 45, "category": "Food", "description": "Groceries", "transaction_type": "expense"},
    {"amount": 120, "category": "Shopping", "description": "Clothes", "transaction_type": "expense"},
    {"amount": 80, "category": "Bills", "description": "Electricity", "transaction_type": "expense"},
]:
    status, data = req("POST", "/api/transactions/", tx, token=token)
    if status == 201:
        tx_ids.append(data["id"])
check("Create transactions", len(tx_ids) == 4, f"created {len(tx_ids)}/4")

status, data = req("GET", "/api/transactions/", token=token)
check("List transactions", status == 200 and len(data) >= 4, f"count={len(data) if isinstance(data, list) else 0}")

if tx_ids:
    status, data = req("PUT", f"/api/transactions/{tx_ids[0]}", {"amount": 5500}, token=token)
    check("Update transaction", status == 200 and data.get("amount") == 5500, str(data))
else:
    check("Update transaction", False, "no tx id")

status, data = req("GET", "/api/dashboard/", token=token)
check("Dashboard stats", status == 200 and "current_balance" in data,
      f"balance={data.get('current_balance')}, income={data.get('monthly_income')}")

status, data = req("POST", "/api/fraud/check", {
    "amount": 25, "merchant": "Starbucks", "location": "New York",
    "time": "14:30", "device": "Mobile", "transaction_type": "Purchase"
}, token=token)
check("Fraud check (safe)", status == 200 and data.get("prediction") == "Safe", str(data))

status, data = req("POST", "/api/fraud/check", {
    "amount": 8000, "merchant": "Unknown", "location": "Foreign",
    "time": "03:00 AM", "device": "Unknown Device", "transaction_type": "Transfer"
}, token=token)
check("Fraud check (suspicious)", status == 200 and data.get("prediction") == "Suspicious", str(data))

status, data = req("POST", "/api/credit/predict", {
    "income": 75000, "loan_amount": 200000, "existing_debt": 10000,
    "emi": 400, "credit_history": "good"
}, token=token)
check("Credit score prediction", status == 200 and 300 <= data.get("estimated_score", 0) <= 850,
      f"score={data.get('estimated_score')}")

status, data = req("POST", "/api/insights/analyze-expenses", {
    "expenses": "Spent $200 on dining out, $50 on coffee, $300 on shopping this week"
}, token=token)
check("Expense Analyzer", status == 200 and "health_score" in data and "log_id" in data,
      f"score={data.get('health_score')}")

status, data = req("POST", "/api/insights/budget-planner", {
    "income": 5000, "financial_goals": "Save for emergency fund",
    "fixed_expenses": "Rent $1500, Utilities $200"
}, token=token)
check("Budget Planner", status == 200 and "daily_spending_limit" in data and "log_id" in data,
      f"daily_limit={data.get('daily_spending_limit')}")

status, data = req("POST", "/api/insights/advisor", {"message": "Is my spending healthy?"}, token=token)
check("Financial Advisor", status == 200 and "reply" in data and "log_id" in data,
      f"reply_len={len(data.get('reply', ''))}")

now = datetime.now()
status, data = req("POST", "/api/reports/monthly", {"month": now.month, "year": now.year}, token=token)
check("Monthly report", status == 200 and "total_income" in data, str(data))

headers_only = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
body = json.dumps({"month": now.month, "year": now.year}).encode()
request = urllib.request.Request(f"{BASE}/api/reports/export-pdf", data=body, headers=headers_only, method="POST")
try:
    with urllib.request.urlopen(request, timeout=30) as resp:
        pdf_ok = resp.status == 200 and resp.headers.get("Content-Type", "").startswith("application/pdf")
        pdf_size = len(resp.read())
    check("PDF export", pdf_ok and pdf_size > 500, f"size={pdf_size} bytes")
except urllib.error.HTTPError as e:
    check("PDF export", False, str(e.read().decode()))

log_id = None
status, logs = req("GET", "/api/evaluation/logs", token=token)
if status == 200 and logs:
    log_id = logs[0]["id"]
if log_id:
    status, data = req("POST", "/api/evaluation/rate", {
        "log_id": log_id, "rating_accuracy": 4, "rating_helpfulness": 5,
        "rating_correctness": 4, "is_hallucination": False
    }, token=token)
    check("Evaluation rating", status == 200, str(data))
else:
    check("Evaluation rating", False, "no log_id")

status, data = req("GET", "/api/evaluation/stats", token=token)
check("Evaluation stats", status == 200 and "overall_score" in data, str(data))

if tx_ids:
    status, data = req("DELETE", f"/api/transactions/{tx_ids[-1]}", token=token)
    check("Delete transaction", status == 200, str(data))
else:
    check("Delete transaction", False, "no tx id")

status, data = req("POST", "/api/auth/login", {"email": "admin@finance.com", "password": "admin123"})
admin_token = data.get("access_token") if status == 200 else None
check("Admin login", status == 200 and admin_token is not None, str(data))

if admin_token:
    status, data = req("GET", "/api/admin/stats", token=admin_token)
    check("Admin stats", status == 200 and "total_users" in data, str(data))
    status, data = req("GET", "/api/admin/insight-logs", token=admin_token)
    check("Admin insight logs", status == 200 and isinstance(data, list), f"logs={len(data)}")
else:
    check("Admin stats", False, "no admin token")
    check("Admin insight logs", False, "no admin token")

status, data = req("GET", "/api/dashboard/")
check("Auth guard (401 without token)", status == 401, str(status))

passed = sum(1 for _, ok, _ in RESULTS if ok)
failed = sum(1 for _, ok, _ in RESULTS if not ok)
print(f"\n=== Results: {passed}/{len(RESULTS)} passed ===")
if failed:
    print("\nFailed tests:")
    for name, ok, detail in RESULTS:
        if not ok:
            print(f"  - {name}: {detail}")
    sys.exit(1)
else:
    print("\nAll systems operational!")
    sys.exit(0)
