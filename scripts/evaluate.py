from app.services.seed import seed_data
from app.services.agent import handle_message

def run():
    seed_data(reset=True)
    cases = [
        ("CUST-0001","eval-1","Where is ORD-0001?","completed"),
        ("CUST-0002","eval-2","Cancel ORD-0002","not_eligible"),
        ("CUST-0004","eval-3","Refund ORD-0004","pending_approval"),
        ("CUST-0001","eval-4","Track ORD-0002","failed"),
        ("CUST-0001","eval-5","I need a human agent","escalated"),
    ]
    passed = 0
    for customer,cid,msg,expected in cases:
        actual = handle_message(customer,cid,msg)["status"]
        ok = actual == expected
        passed += int(ok)
        print(f"{'PASS' if ok else 'FAIL'} | expected={expected} actual={actual} | {msg}")
    print(f"Task success: {passed}/{len(cases)} ({passed/len(cases):.0%})")
    print("Fixed synthetic smoke scenarios; not a production benchmark.")

if __name__ == "__main__":
    run()
