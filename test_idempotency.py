import requests
import uuid

# ✅ Change this to your Render URL after deployment
BASE_URL = "https://idempotency-api.onrender.com"

def reset():
    requests.delete(f"{BASE_URL}/orders/reset")

def test_idempotency():
    reset()
    key = str(uuid.uuid4())  # Generated ONCE
    payload = {"item": "Laptop", "amount": 75000}

    print("\n🔁 Sending same POST 5 times with same Idempotency-Key...\n")
    responses = []
    for i in range(1, 6):
        res = requests.post(
            f"{BASE_URL}/orders",
            json=payload,
            headers={"Idempotency-Key": key}
        )
        r = res.json()
        responses.append(r)
        print(f"  Attempt {i}: status={res.status_code} order_id={r['order_id']} replay={r['idempotent_replay']}")

    order_ids = set(r["order_id"] for r in responses)
    all_orders = requests.get(f"{BASE_URL}/orders").json()

    print(f"\n📦 Total orders in DB: {all_orders['total_orders']}")
    print(f"🔑 Unique order IDs from 5 requests: {order_ids}")

    assert len(order_ids) == 1,            "❌ FAIL: Multiple orders created!"
    assert all_orders["total_orders"] == 1, "❌ FAIL: DB has more than 1 order!"
    for r in responses[1:]:
        assert r["idempotent_replay"] == True

    print("\n✅ PASSED: 5 retries → Only 1 order created!")

if __name__ == "__main__":
    test_idempotency()
