from typing import Dict

SAR_TEMPLATE = """
Suspicious Activity Report (Demo)

Transaction ID: {tx_id}
Account ID: {account_id}
Date/Time: {timestamp}
Amount: ${amount:.2f} {currency}
Merchant: {merchant} (MCC {mcc})
Country: {country}
Direction: {direction}

Why Flagged:
- Rule score: {rule_score:.2f}
- Anomaly score: {anomaly_score:.2f}
- Similarity score: {similarity_score:.2f}

Narrative:
{narrative}

This is a demo narrative for evaluation purposes only.
"""

def render_sar(tx: Dict, narrative: str = "This transaction shows indicators of structuring and elevated risk. Further review is recommended.") -> str:
    return SAR_TEMPLATE.format(
        tx_id=tx["id"],
        account_id=tx["account_id"],
        timestamp=tx["timestamp"],
        amount=tx["amount"],
        currency=tx["currency"],
        merchant=tx["merchant"],
        mcc=tx["merchant_category"],
        country=tx["country"],
        direction=tx["direction"],
        rule_score=tx["rule_score"],
        anomaly_score=tx["anomaly_score"],
        similarity_score=tx["similarity_score"],
        narrative=narrative,
    )
