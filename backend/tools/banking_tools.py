import json
import os
from langchain.tools import tool

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.json")

def _load_kb():
    with open(DATA_PATH) as f:
        return json.load(f)

@tool
def search_faq(query: str) -> str:
    """Search the banking FAQ knowledge base for answers to customer questions.
    Use this when the customer asks general banking questions about accounts,
    cards, loans, fees, transfers, security, or digital banking."""
    kb = _load_kb()
    query_lower = query.lower()
    scored = []
    for faq in kb["faqs"]:
        text = f"{faq['question']} {faq['answer']} {faq['category']}".lower()
        score = sum(1 for word in query_lower.split() if word in text)
        if score > 0:
            scored.append((score, faq))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return "No relevant FAQ found. Please rephrase your question or contact support at 1-800-555-BANK."
    top = scored[:3]
    results = []
    for _, faq in top:
        results.append(f"Q: {faq['question']}\nA: {faq['answer']}")
    return "\n\n".join(results)


@tool
def get_account_info(customer_id: str) -> str:
    """Retrieve account information for a customer including balances and recent transactions.
    Use this when the customer asks about their account balance, transactions, or account details."""
    kb = _load_kb()
    customer = kb["mock_customer"]
    lines = [f"Customer: {customer['name']}"]
    lines.append("\nAccounts:")
    for acc in customer["accounts"]:
        bal = f"${abs(acc['balance']):,.2f}"
        if acc["balance"] < 0:
            bal = f"-{bal} (owed)"
        line = f"  • {acc['type']} ({acc['number']}): {bal}"
        if "limit" in acc:
            line += f" | Credit Limit: ${acc['limit']:,}"
        lines.append(line)
    lines.append("\nRecent Transactions:")
    for tx in customer["recent_transactions"][:5]:
        sign = "+" if tx["amount"] > 0 else ""
        lines.append(f"  {tx['date']} | {tx['description']:30s} | {sign}${abs(tx['amount']):,.2f} ({tx['account']})")
    return "\n".join(lines)


@tool
def get_product_recommendations(need: str) -> str:
    """Recommend banking products based on a customer's stated needs or goals.
    Use this when the customer asks about product options, wants recommendations,
    or is looking for the best account/card/loan for their situation."""
    kb = _load_kb()
    need_lower = need.lower()
    results = []
    for prod in kb["products"]:
        text = f"{prod['name']} {prod['type']} {' '.join(prod['features'])}".lower()
        if any(w in text for w in need_lower.split()):
            features = "\n    ".join(f"✓ {f}" for f in prod["features"])
            entry = f"🏦 {prod['name']}\n  Type: {prod['type'].replace('_', ' ').title()}"
            if "apy" in prod:
                entry += f" | APY: {prod['apy']}"
            if "apr" in prod:
                entry += f" | APR: {prod['apr']}"
            if "annual_fee" in prod:
                entry += f" | Annual Fee: ${prod['annual_fee']}"
            entry += f"\n  Min Balance: ${prod.get('min_balance', 0):,}\n  Features:\n    {features}"
            results.append(entry)
    if not results:
        return "Based on your needs, I'd recommend speaking with a financial advisor. Call 1-800-555-INVEST for a free consultation."
    return "Here are some products that might suit you:\n\n" + "\n\n".join(results)
