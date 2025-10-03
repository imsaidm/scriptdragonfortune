#!/usr/bin/env python3
"""Test script for 5 main endpoints."""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000/api/v1"

# Define the 5 endpoints
ENDPOINTS = [
    {
        "name": "1. BTC Valuation",
        "url": "/valuation/btc/valuation",
        "params": {"days": 30},
    },
    {
        "name": "2. Holder Distribution",
        "url": "/holder/btc/holder-distribution",
        "params": {"include_trends": "false"},
    },
    {
        "name": "3. Holder Trends",
        "url": "/holder/btc/holder-trends",
        "params": {"days": 30, "timeframe": "24h"},
    },
    {
        "name": "4. Exchange Netflow",
        "url": "/netflow/exchange/netflow",
        "params": {"days": 7},
    },
    {
        "name": "5. Netflow Trends",
        "url": "/netflow/exchange/netflow-trends",
        "params": {"symbol": "BTC", "days": 30},
    },
]


def test_endpoint(endpoint):
    """Test a single endpoint."""
    url = BASE_URL + endpoint["url"]
    print(f"\n📍 Testing: {endpoint['name']}")
    print(f"URL: {url}")
    print(f"Params: {endpoint['params']}")

    try:
        response = requests.get(url, params=endpoint["params"], timeout=10)

        if response.status_code == 200:
            print(f"✅ Status: {response.status_code}")
            data = response.json()
            if data.get("success"):
                print("✅ Success: True")
                # Show data keys
                if data.get("data"):
                    if isinstance(data["data"], dict):
                        print(f"📊 Data keys: {list(data['data'].keys())[:5]}")
            return True
        else:
            print(f"❌ Status: {response.status_code}")
            print(f"Error: {response.text[:200]}")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 50)
    print("BTC Analytics API - Testing 5 Main Endpoints")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # Check if server is running
    try:
        response = requests.get(f"http://localhost:5000/health", timeout=2)
        print("✅ Server is running")
    except:
        print("❌ Server is not running. Start with: python main.py")
        return

    # Test each endpoint
    results = []
    for endpoint in ENDPOINTS:
        success = test_endpoint(endpoint)
        results.append(success)

    # Summary
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")

    if passed == total:
        print("🎉 All endpoints working!")
    else:
        print("⚠️  Some endpoints need attention")


if __name__ == "__main__":
    main()
