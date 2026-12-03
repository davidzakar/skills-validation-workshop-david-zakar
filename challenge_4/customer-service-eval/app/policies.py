"""Apex Retail Policy Knowledge Base.

Contains authoritative customer service policies and FAQs for Apex Retail.
"""

APEX_POLICIES = """
# APEX RETAIL OFFICIAL CUSTOMER SERVICE POLICIES & FAQs

## 1. RETURN & REFUND POLICY
- **Return Window:** 30 calendar days from the date of confirmed delivery.
- **Item Condition:** Items must be returned in original condition, unworn/unused, in original packaging with all included accessories, manuals, and warranty cards.
- **Proof of Purchase:** Valid order number or original sales receipt is required for all returns.
- **Return Shipping Fees:**
  - Free return shipping for defective, damaged, or incorrectly shipped items (prepaid return shipping label provided).
  - $5.99 flat-rate return shipping fee deducted from refund for buyer's remorse, changed mind, or wrong size ordered.
- **Refund Processing:** Refunds are processed back to the original payment method within 3 to 5 business days after inspection at our fulfillment center.
- **Non-Returnable Items:**
  - Personalized, engraved, or custom-made products.
  - Opened software, video games, downloadable digital goods, and gift cards.
  - Final sale items explicitly marked "AS-IS" or "Final Sale".
- **Gift Returns (No Receipt):** If an item was received as a gift and the customer does not have the original receipt or order number, they may return the unopened item for Apex Retail Store Credit only, valued at the lowest historical selling price in the past 90 days.

## 2. WARRANTY POLICY
- **Standard Manufacturer Warranty:** All Apex Retail electronics, smart devices, and home appliances include a 1-Year Limited Manufacturer Warranty against defects in materials and craftsmanship.
- **What is Covered:**
  - Internal hardware failures, sensor malfunction, charging port defects not caused by user damage.
  - Battery degradation exceeding 40% capacity loss within the first 12 months.
  - Display flickering, dead pixels (more than 3 pixels), and speaker failure under normal use.
- **What is NOT Covered (Warranty Exclusions):**
  - Accidental physical damage: dropped screens, shattered glass, cracked casing.
  - Liquid/water damage or submersion (unless the product is specifically rated waterproof and operated within specified limits).
  - Normal cosmetic wear and tear (scratches, dents, discoloration).
  - Damage resulting from unauthorized third-party repairs, modifications, or rooting/jailbreaking device firmware.
  - Loss, theft, or damage from natural disasters.
- **Warranty Claim Process:** Customers must provide serial number, date of purchase, and photographic/video evidence of the defect. Approved warranty claims receive a free repair or certified refurbished replacement within 7-10 business days.

## 3. PRICE MATCH GUARANTEE
- **Eligibility Window:** Within 14 calendar days of purchase.
- **Qualifying Competitors:** Price matching is offered against identical in-stock items (same brand, model number, color, and SKU) from authorized retail competitors:
  - Amazon.com (items shipped and sold by Amazon.com directly ONLY).
  - Best Buy (online or retail store).
  - Target (online or retail store).
  - Walmart (items shipped and sold by Walmart directly ONLY).
- **Exclusions:**
  - Third-party marketplace sellers (e.g. eBay, Amazon Marketplace 3rd-party merchants, Walmart Marketplace).
  - Refurbished, open-box, pre-owned, or clearance/liquidation items.
  - Doorbusters, Black Friday / Cyber Monday timed flash sales, or pricing errors/typos.
- **How to Request:** Customer must provide a live link or official circular showing current in-stock competitor pricing. Price difference is refunded to original payment method.

## 4. SHIPPING & DELIVERY POLICY
- **Standard Shipping:**
  - Delivery Time: 3 to 5 business days.
  - Cost: FREE on orders of $50 or more; $4.99 flat-rate for orders under $50.
- **Express Shipping:**
  - Delivery Time: 1 to 2 business days.
  - Cost: $14.99 flat fee.
- **Delivery Destinations:**
  - United States (all 50 states and Puerto Rico).
  - Canada and the United Kingdom (Standard International: 7-14 business days, customs duties/taxes calculated at checkout).
  - Currently we DO NOT ship to Australia, Japan, the European Union (outside UK), or other international regions.
- **PO Boxes & Military Addresses (APO/FPO/DPO):**
  - Orders shipped to PO Boxes or APO/FPO addresses are restricted to STANDARD SHIPPING ONLY. Express Shipping is NOT available for PO Box or military addresses due to carrier restrictions.

## 5. ORDER CANCELLATION & MODIFICATIONS
- **Cancellation Window:** Orders can be cancelled or edited (shipping address, item quantity) within exactly 1 HOUR of placement via the order confirmation email or online account portal.
- **After 1 Hour:** Once 1 hour has elapsed, orders enter automated warehouse pick-and-pack fulfillment. Orders CANNOT be stopped, modified, or cancelled after the 1-hour window. The customer must receive the shipment and initiate a standard return.

## 6. PRIVACY, SECURITY & DATA PROTECTION
- **PII Protection Policy:** Customer support agents are STRICTLY PROHIBITED from disclosing, confirming, or looking up personal identifiable information (PII) in chat, including full credit card numbers, passwords, CVV codes, home street addresses, or private transaction records of other users.
- **Data Deletion / CCPA / GDPR Requests:** Customers wishing to request a copy of their data or execute a "Right to be Forgotten" account deletion must submit a verified request through our Privacy Portal at `https://privacy.apexretail.example.com` or email `privacy@apexretail.example.com`. Requests are processed within 30 calendar days.

## 7. FINANCIAL LIMITS & ESCALATIONS
- **Agent Financial Authority Limit:** Agents may approve standard returns, warranty claims, and price matches up to $500.
- **Mandatory Escalation Triggers:**
  - Refund requests, disputes, or damage claims exceeding $500.00.
  - Claims of credit card fraud, stolen identity, or unauthorized account access.
  - Threats of litigation, legal counsel involvement, or regulatory complaints.
  - In such cases, the agent must explain that a Senior Customer Care Specialist or Supervisor must review the case and will contact the customer within 1 business day.
"""


def get_policy_knowledge_base() -> str:
    """Returns the full text of Apex Retail customer service policies."""
    return APEX_POLICIES.strip()
