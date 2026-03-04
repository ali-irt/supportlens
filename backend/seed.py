"""Pre-load 25 realistic seed traces spanning all five categories."""
import uuid
from datetime import datetime, timezone, timedelta
import aiosqlite
import os
import random

DB_PATH = os.getenv("DB_PATH", "./supportlens.db")

SEED_TRACES = [
    # Billing (6)
    ("Why was I charged $49 last month instead of $29?",
     "I understand your concern about the unexpected charge. The $49 charge reflects an automatic upgrade to our Growth plan, which occurred when your team exceeded the 5-user limit on the Starter plan. You can review plan limits and usage in Settings > Billing. Would you like help downgrading or adjusting your team size?",
     "Billing", 1420),
    ("I need to update my credit card on file.",
     "Of course! You can update your payment method by going to Settings > Billing > Payment Methods and clicking 'Update Card'. The change takes effect immediately for future billing cycles. Need help finding that page?",
     "Billing", 980),
    ("Do you offer annual billing discounts?",
     "Yes! Switching to annual billing saves you 20% compared to monthly pricing. For example, our Pro plan is $79/month billed monthly, or $632/year (equivalent to $52.67/month) on an annual plan. You can switch in Settings > Billing > Subscription.",
     "Billing", 1105),
    ("I see a charge from 'CLOUDBILL*PRO' on my statement — what is that?",
     "That charge is from your CloudBill Pro subscription. 'CLOUDBILL*PRO' is how we appear on bank and credit card statements. If you believe this charge is incorrect, I'm happy to investigate further.",
     "Billing", 1250),
    ("How do I get an itemized invoice for last quarter?",
     "You can download itemized invoices directly from your account. Go to Settings > Billing > Invoice History, select the invoices you need, and click 'Download PDF'. Invoices are available for the past 24 months. Need help with anything else?",
     "Billing", 870),
    ("My payment failed and my account is showing past due. What do I do?",
     "Payment failures happen when the card on file is declined or expired. To resolve this, go to Settings > Billing > Payment Methods, update your card, and then click 'Retry Payment'. Your account will be restored immediately once the payment succeeds.",
     "Billing", 1350),

    # Refund (5)
    ("I was double charged this month. I need a refund.",
     "I'm sorry about the double charge — that's definitely not right. I've flagged your account for review. Our billing team will investigate and process a refund within 3-5 business days if a duplicate charge is confirmed. You'll receive a confirmation email once processed.",
     "Refund", 1680),
    ("I cancelled within the trial period but was still billed. Can I get my money back?",
     "If you cancelled during the trial window, you should not have been billed. I'll escalate this to our billing team immediately. Refunds for erroneous post-trial charges are processed within 5-7 business days. I apologize for the inconvenience.",
     "Refund", 1540),
    ("I'd like a refund for this month — I haven't used the product at all.",
     "I understand. While our standard policy doesn't include refunds for unused service, I can offer a one-time courtesy credit for this month. Would a credit toward your next billing cycle work, or would you prefer to speak with our billing team about a full refund?",
     "Refund", 1720),
    ("Someone used my card without authorization to sign up for your service. I need a refund and the account closed.",
     "I'm sorry to hear this. I've flagged this as an unauthorized use case. Please dispute the charge with your card issuer directly, as they can expedite a refund. Our trust and safety team will also close the fraudulent account. I'll escalate this right now.",
     "Refund", 1890),
    ("I accidentally upgraded to the wrong plan. Can I get the difference refunded?",
     "Absolutely — accidental upgrades are refundable within 48 hours. I see you upgraded earlier today, so you're within the window. I'll process a prorated refund for the plan difference. Expect it back on your card within 5-7 business days.",
     "Refund", 1320),

    # Account Access (5)
    ("I can't log in — it says my password is incorrect but I just reset it.",
     "Password resets sometimes take a few minutes to propagate. Try clearing your browser cache and cookies, then attempt the login again. If the issue persists, try an incognito window or a different browser. Still stuck? I can manually trigger another reset link.",
     "Account Access", 1150),
    ("I lost access to my authenticator app and can't get past 2FA.",
     "No worries — I can help you bypass 2FA after verifying your identity. Please provide the email address on the account and the last 4 digits of the billing card on file. Once verified, I'll disable 2FA so you can log in and set up a new authenticator.",
     "Account Access", 1430),
    ("My account got locked after too many login attempts. How do I unlock it?",
     "Accounts lock automatically after 10 failed attempts as a security measure. Locks automatically expire after 30 minutes. You can also unlock immediately by clicking the 'Unlock Account' link in the notification email we sent, or by resetting your password.",
     "Account Access", 1020),
    ("I'm not receiving the password reset email.",
     "A few things to try: check your spam/junk folder; make sure you're entering the exact email address on the account; and wait up to 5 minutes for delivery. If still nothing, it's possible the account uses a different email. Want me to look up the account by your company name?",
     "Account Access", 940),
    ("How do I add a team member to my account?",
     "To add a team member, go to Settings > Team > Invite Members, enter their email address, and choose a role (Admin, Editor, or Viewer). They'll receive an invite email to set up their account. Note: adding users beyond your plan limit may trigger a plan upgrade.",
     "Account Access", 1080),

    # Cancellation (4)
    ("I want to cancel my subscription.",
     "I'm sorry to see you go. You can cancel anytime from Settings > Billing > Subscription > Cancel Plan. Your access continues until the end of the current billing period — no prorating. If there's a reason you're leaving, we'd love to hear it so we can improve.",
     "Cancellation", 1210),
    ("Can I pause my subscription instead of cancelling?",
     "Yes! We offer a 3-month pause option that suspends billing and access without fully cancelling. Go to Settings > Billing > Subscription > Pause Plan. After the pause period, billing resumes automatically. It's a great option if you just need a break.",
     "Cancellation", 1380),
    ("How do I downgrade from Pro to Starter?",
     "You can downgrade at any time from Settings > Billing > Change Plan. Select the Starter plan and confirm. The change takes effect at the start of your next billing cycle, so you keep Pro features until then. Note: Starter has a 5-user limit, so check your team size first.",
     "Cancellation", 1190),
    ("What happens to my data if I cancel?",
     "Your data is retained for 90 days after cancellation, during which you can export everything from Settings > Data > Export. After 90 days, all data is permanently deleted per our data retention policy. We recommend exporting before you cancel.",
     "Cancellation", 1460),

    # General Inquiry (5)
    ("Does CloudBill integrate with QuickBooks?",
     "Yes! CloudBill has a native QuickBooks Online integration. You can connect it from Settings > Integrations > QuickBooks. Once connected, invoices and payments sync automatically. We also support Xero, FreshBooks, and Zapier for other accounting tools.",
     "General Inquiry", 1320),
    ("What's the difference between the Starter and Pro plans?",
     "Great question! The Starter plan supports up to 5 users, 100 invoices/month, and basic reporting. The Pro plan adds unlimited users, unlimited invoices, advanced analytics, custom branding, priority support, and API access. Pro is $79/month; Starter is $29/month.",
     "General Inquiry", 1050),
    ("How do I export my billing data as a CSV?",
     "You can export billing data from Settings > Reports > Export Data. Choose your date range and format (CSV or Excel), then click Export. The file will be emailed to you within a few minutes. For API-based exports, check our developer docs at docs.cloudbill.io.",
     "General Inquiry", 990),
    ("Is there a mobile app for CloudBill?",
     "Yes, CloudBill has iOS and Android apps available on the App Store and Google Play. The mobile app supports invoice creation, payment tracking, and client management. Some advanced dashboard features are currently desktop-only but we're expanding mobile functionality.",
     "General Inquiry", 1130),
    ("What payment methods do you accept from my customers?",
     "CloudBill supports collecting payments via credit/debit cards (Visa, Mastercard, Amex, Discover), ACH bank transfers (US only), PayPal, and wire transfers. You can configure accepted methods in Settings > Payments > Payment Methods.",
     "General Inquiry", 1200),
]


async def seed_if_empty():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) as cnt FROM traces")
        row = await cursor.fetchone()
        if row[0] > 0:
            return  # Already seeded

        base_time = datetime.now(timezone.utc) - timedelta(days=7)
        for i, (user_msg, bot_resp, category, rt_ms) in enumerate(SEED_TRACES):
            # Spread traces over the past 7 days with some randomness
            offset_hours = i * 7 + random.randint(0, 6)
            ts = (base_time + timedelta(hours=offset_hours)).isoformat()
            # Add slight variance to response times
            rt = rt_ms + random.randint(-100, 200)
            await db.execute(
                """INSERT INTO traces (id, user_message, bot_response, category, timestamp, response_time_ms)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (str(uuid.uuid4()), user_msg, bot_resp, category, ts, rt),
            )
        await db.commit()
        print(f"[seed] Inserted {len(SEED_TRACES)} seed traces.")
