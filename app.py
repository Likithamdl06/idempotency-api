from flask import Flask, request, jsonify
import uuid, time, threading, os

app = Flask(__name__)
lock = threading.Lock()
store = {}
orders_db = {}

@app.route("/orders", methods=["POST"])
def create_order():
    key = request.headers.get("Idempotency-Key")
    if not key:
        return jsonify({"error": "Missing Idempotency-Key header"}), 400
    with lock:
        if key in store:
            return jsonify({**store[key], "idempotent_replay": True}), 200
        body = request.get_json()
        if not body or "item" not in body or "amount" not in body:
            return jsonify({"error": "Need item and amount"}), 422
        order = {
            "order_id": str(uuid.uuid4())[:8].upper(),
            "item": body["item"],
            "amount": body["amount"],
            "status": "CREATED",
            "idempotency_key": key,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "idempotent_replay": False
        }
        store[key] = order
        orders_db[order["order_id"]] = order
        return jsonify(order), 201

@app.route("/orders", methods=["GET"])
def list_orders():
    return jsonify({"total_orders": len(orders_db), "orders": list(orders_db.values())}), 200

@app.route("/orders/reset", methods=["DELETE"])
def reset():
    orders_db.clear()
    store.clear()
    return jsonify({"message": "Reset OK"}), 200

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "Idempotency API is running!"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
