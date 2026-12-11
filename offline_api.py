import json
import os
import sqlite3
from contextlib import closing
from decimal import Decimal, DecimalException
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from fees import calculate_fee


DB_PATH = Path(os.environ.get("WIREMIT_DB", "wiremit.db")).resolve()
STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")


def connect_db(mode):
    db = sqlite3.connect(DB_PATH.as_uri() + "?mode=" + mode, uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def valid_id(number):
    return type(number) is int and 1 <= number <= 2**63 - 1


def read_id(text):
    number = int(text)
    if not valid_id(number):
        raise ValueError("Invalid ID")
    return number


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        parts = url.path.split("/")

        try:
            if url.path == "/health":
                with closing(connect_db("ro")) as db:
                    db.execute("SELECT 1 FROM transfers LIMIT 1").fetchone()
                self.send_json(200, {"status": "ok"})

            elif len(parts) == 3 and parts[1] == "transfers":
                transfer_id = read_id(parts[2])
                with closing(connect_db("ro")) as db:
                    row = db.execute(
                        "SELECT * FROM transfers WHERE id = ?", (transfer_id,)
                    ).fetchone()

                if row is None:
                    self.send_json(404, {"error": "Transfer not found"})
                else:
                    self.send_json(200, dict(row))

            elif len(parts) == 4 and parts[1] == "customers" and parts[3] == "transfers":
                self.list_transfers(read_id(parts[2]), url.query)

            else:
                self.send_json(404, {"error": "Not found"})

        except ValueError:
            self.send_json(400, {"error": "Invalid ID"})
        except sqlite3.Error:
            self.send_json(503, {"error": "Database unavailable"})

    def list_transfers(self, customer_id, query):
        filters = parse_qs(query, keep_blank_values=True)
        sql = "SELECT * FROM transfers WHERE customer_id = ?"
        values = [customer_id]

        if "status" in filters:
            status = filters["status"][0].upper()
            if status not in STATUSES:
                self.send_json(400, {"error": "Invalid status filter"})
                return
            sql += " AND status = ?"
            values.append(status)

        sql += " ORDER BY created_at DESC, id DESC"

        with closing(connect_db("ro")) as db:
            rows = db.execute(sql, values).fetchall()

        self.send_json(200, [dict(row) for row in rows])

    def do_POST(self):
        if urlsplit(self.path).path != "/transfers":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 4096:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size), parse_float=Decimal)
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
        except (ValueError, TypeError):
            self.send_json(400, {"error": "Send a valid JSON object"})
            return

        customer_id = data.get("customerId", data.get("customer_id"))
        recipient_id = data.get("recipientId", data.get("recipient_id"))
        if not valid_id(customer_id) or not valid_id(recipient_id):
            self.send_json(400, {"error": "customerId and recipientId must be positive integers"})
            return

        try:
            amount = Decimal(str(data.get("amount")))
            fee, total = calculate_fee(amount)
            amount_cents = int(amount * 100)
            if amount * 100 != amount_cents:
                raise ValueError("Amount must be in whole cents")
        except (ValueError, DecimalException):
            self.send_json(400, {"error": "Amount must be between $10 and $1,000 in whole cents"})
            return

        try:
            with closing(connect_db("rw")) as db:
                customer = db.execute(
                    "SELECT id FROM customers WHERE id = ?", (customer_id,)
                ).fetchone()
                if customer is None:
                    self.send_json(400, {"error": "Customer does not exist"})
                    return

                recipient = db.execute(
                    "SELECT id FROM recipients WHERE id = ? AND customer_id = ?",
                    (recipient_id, customer_id),
                ).fetchone()
                if recipient is None:
                    self.send_json(400, {"error": "Recipient does not belong to this customer"})
                    return

                cursor = db.execute(
                    """INSERT INTO transfers
                       (customer_id, recipient_id, amount_cents, fee_cents)
                       VALUES (?, ?, ?, ?)""",
                    (customer_id, recipient_id, amount_cents, int(fee * 100)),
                )
                row = db.execute(
                    "SELECT * FROM transfers WHERE id = ?", (cursor.lastrowid,)
                ).fetchone()
                db.commit()
        except sqlite3.Error:
            self.send_json(500, {"error": "Could not save the transfer"})
            return

        result = dict(row)
        result["fee"] = f"{fee:.2f}"
        result["total"] = f"{total:.2f}"
        self.send_json(201, result)

    def do_PATCH(self):
        parts = urlsplit(self.path).path.split("/")
        if len(parts) != 4 or parts[1] != "transfers" or parts[3] != "cancel":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            transfer_id = read_id(parts[2])
        except ValueError:
            self.send_json(400, {"error": "Invalid transfer ID"})
            return

        try:
            with closing(connect_db("rw")) as db:
                updated = db.execute(
                    """UPDATE transfers SET status = 'CANCELLED'
                       WHERE id = ? AND status = 'PENDING'""",
                    (transfer_id,),
                )

                if updated.rowcount == 0:
                    row = db.execute(
                        "SELECT id FROM transfers WHERE id = ?", (transfer_id,)
                    ).fetchone()
                    if row is None:
                        self.send_json(404, {"error": "Transfer not found"})
                    else:
                        self.send_json(409, {"error": "Only pending transfers can be cancelled"})
                    return

                db.commit()
        except sqlite3.Error:
            self.send_json(500, {"error": "Could not cancel the transfer"})
            return

        self.send_json(200, {"id": transfer_id, "status": "CANCELLED"})


if __name__ == "__main__":
    host = os.environ.get("WIREMIT_HOST", "127.0.0.1")
    port = int(os.environ.get("WIREMIT_PORT", "8000"))
    with HTTPServer((host, port), Handler) as server:
        print(f"Using database: {DB_PATH}")
        print(f"Server running at http://{host}:{port}/health")
        server.serve_forever()



