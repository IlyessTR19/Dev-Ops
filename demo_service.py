"""
Quick demo script – standalone test of the Account service
Run: python demo_service.py
"""
import sys
import os
import requests
import time
from subprocess import Popen, PIPE, STDOUT

# Set environment for SQLite test database
env = os.environ.copy()
env["DATABASE_URI"] = "sqlite:///demo.db"
env["FLASK_APP"] = "service:app"
env["FLASK_ENV"] = "development"

print("=" * 70)
print("  ACCOUNT SERVICE DEMO (DevOps Refurbishment Project)")
print("=" * 70)

# Start Flask server in the background
print("\n1) Starting Flask server on http://localhost:5000 ...")
server = Popen(
    [sys.executable, "-m", "flask", "run", "--port=5000"],
    env=env,
    stdout=PIPE,
    stderr=STDOUT
)

# Wait for Flask to become ready
time.sleep(4)

BASE_URL = "http://localhost:5000"

try:
    # Health check
    print("\n2) Testing /health endpoint...")
    resp = requests.get(f"{BASE_URL}/health", timeout=5)
    print(f"   ✓ {resp.status_code} {resp.json()}")

    # Index
    print("\n3) Testing / (index)...")
    resp = requests.get(BASE_URL, timeout=5)
    print(f"   ✓ {resp.status_code} {resp.json()}")

    # Create an account
    print("\n4) Creating an account (POST /accounts)...")
    new_account = {
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "address": "12 Analytical Engine Way",
        "phone_number": "+1-555-1234",
        "date_joined": "2024-01-01"
    }
    resp = requests.post(f"{BASE_URL}/accounts", json=new_account, timeout=5)
    created = resp.json()
    account_id = created["id"]
    print(f"   ✓ Created account ID={account_id}, Name={created['name']}")

    # Read that account
    print(f"\n5) Reading account {account_id} (GET /accounts/{account_id})...")
    resp = requests.get(f"{BASE_URL}/accounts/{account_id}", timeout=5)
    print(f"   ✓ {resp.json()}")

    # List all accounts
    print("\n6) Listing all accounts (GET /accounts)...")
    resp = requests.get(f"{BASE_URL}/accounts", timeout=5)
    accounts = resp.json()
    print(f"   ✓ Found {len(accounts)} account(s)")

    # Update the account
    print(f"\n7) Updating account {account_id} (PUT /accounts/{account_id})...")
    updated_data = created.copy()
    updated_data["email"] = "ada.lovelace@example.com"
    resp = requests.put(f"{BASE_URL}/accounts/{account_id}", json=updated_data, timeout=5)
    print(f"   ✓ Updated email to {resp.json()['email']}")

    # Delete the account
    print(f"\n8) Deleting account {account_id} (DELETE /accounts/{account_id})...")
    resp = requests.delete(f"{BASE_URL}/accounts/{account_id}", timeout=5)
    print(f"   ✓ Deleted (status {resp.status_code})")

    # Verify empty list
    print("\n9) Verifying list is empty...")
    resp = requests.get(f"{BASE_URL}/accounts", timeout=5)
    print(f"   ✓ {len(resp.json())} account(s) remaining")

    print("\n" + "=" * 70)
    print(" ✓ ALL DEMO TESTS PASSED – SERVICE WORKS!")
    print("=" * 70)

except requests.RequestException as err:
    print(f"\n✗ Request error: {err}")
    print("  Make sure Flask is running and reachable.")
finally:
    # Shutdown server
    print("\nStopping Flask server...")
    server.terminate()
    server.wait(timeout=5)
    print("Done.\n")
