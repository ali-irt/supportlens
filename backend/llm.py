import anthropic
import os
from typing import Literal

CategoryEnum = Literal["Billing", "Refund", "Account Access", "Cancellation", "General Inquiry"]

VALID_CATEGORIES = {"Billing", "Refund", "Account Access", "Cancellation", "General Inquiry"}

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

CHATBOT_SYSTEM_PROMPT = """You are a helpful customer support agent for CloudBill, a SaaS billing and subscription management platform.

You help customers with:
- Billing questions (invoices, charges, payment methods, pricing)
- Refund requests and charge disputes
- Account access issues (login, passwords, MFA)
- Subscription cancellations and plan changes
- General product inquiries

Be concise, empathetic, and professional. Keep responses under 150 words. 
If you cannot resolve an issue directly, explain the next steps clearly.
Do not make up specific policy details — acknowledge the issue and offer to escalate when needed."""

CLASSIFICATION_SYSTEM_PROMPT = """You are a classification engine for a customer support system. Your only job is to classify customer support conversations into exactly one of these five categories:

1. Billing - Questions about invoices, charges, payment methods, pricing, or subscription fees
2. Refund - Requests to return a product, get money back, dispute a charge, or process a credit
3. Account Access - Issues logging in, resetting passwords, locked accounts, or MFA/2FA problems
4. Cancellation - Requests to cancel a subscription, downgrade a plan, or close an account
5. General Inquiry - Anything that doesn't fit the above: feature questions, product info, how-to questions, etc.

Classification rules:
- If the conversation touches multiple categories, choose the PRIMARY intent (e.g., "I want to cancel because I was overcharged" → Cancellation, not Billing)
- Anger or frustration does not change the category — focus on what the customer is actually requesting
- "Can I get a refund if I cancel?" → Refund (the refund is the primary ask)
- "Why was I charged?" → Billing (inquiry about charge, not requesting money back)
- Ambiguous account setup questions → General Inquiry

You MUST respond with ONLY one of these exact strings (no punctuation, no explanation):
Billing
Refund
Account Access
Cancellation
General Inquiry"""


async def generate_chat_response(user_message: str) -> str:
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=300,
        system=CHATBOT_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}]
    )
    return message.content[0].text


async def classify_trace(user_message: str, bot_response: str) -> CategoryEnum:
    prompt = f"""Classify this customer support conversation:

Customer message: {user_message}

Support agent response: {bot_response}

Respond with exactly one category name."""

    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=20,
        system=CLASSIFICATION_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    
    raw = message.content[0].text.strip()
    
    # Exact match first
    if raw in VALID_CATEGORIES:
        return raw
    
    # Fuzzy fallback — handle minor whitespace/casing issues
    for cat in VALID_CATEGORIES:
        if cat.lower() in raw.lower():
            return cat
    
    # Ultimate fallback
    return "General Inquiry"
