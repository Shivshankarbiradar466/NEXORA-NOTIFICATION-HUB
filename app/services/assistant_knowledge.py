"""Website Knowledge & Chatbot Assistant Service for NEXORA.

Provides comprehensive, conversational answers about how NEXORA works,
how to connect Google, how to connect and sync data, set up WhatsApp alerts,
manage 2-Step Verification, handle tasks and deadlines, and use all website features.
"""

import os
import re
from flask import url_for

# Structured knowledge base for all NEXORA website features
KNOWLEDGE_TOPICS = {
    "connect_google": {
        "keywords": [
            "connect google", "connecting google", "google connection", "link google",
            "oauth", "google login", "sign in with google", "google account",
            "disconnect google", "re-authenticate google", "how to connect google"
        ],
        "title": "How to Connect Your Google Account",
        "answer": (
            "### 🔗 How to Connect Google in NEXORA:\n\n"
            "Connecting your Google Account enables NEXORA to securely sync your Gmail inbox, analyze incoming messages, and extract tasks.\n\n"
            "**Step-by-step instructions:**\n"
            "1. **Go to Settings or Dashboard**:\n"
            "   - Navigate to **[Settings](/settings)** or check the **Gmail Connection** card on your **[Dashboard](/dashboard)**.\n"
            "2. **Click 'Connect Google'**:\n"
            "   - Click the blue **Connect Google** button.\n"
            "3. **Authorize with Google**:\n"
            "   - You will be redirected to Google's official OAuth consent screen.\n"
            "   - Select your Google account and grant the requested permissions (`gmail.readonly`, `gmail.send`, and `gmail.modify`).\n"
            "4. **Complete Connection**:\n"
            "   - Google will safely redirect you back to NEXORA.\n"
            "   - Your refresh tokens are encrypted using AES-256 before being stored in the database.\n\n"
            "**Managing Your Connection:**\n"
            "- To re-authenticate or refresh tokens, click **Re-authenticate Google** in [Settings](/settings).\n"
            "- To disconnect, click **Disconnect Google**. Note that disconnecting will pause background email monitoring."
        ),
        "suggestions": [
            "How to connect data & sync emails?",
            "How does Gmail auto-monitoring work?",
            "How to set up WhatsApp alerts?"
        ]
    },

    "connect_data": {
        "keywords": [
            "connect data", "connecting data", "data connect", "how to connect data",
            "sync data", "email sync", "import emails", "sync emails", "data source",
            "database connection", "sync inbox", "synchronize", "mailbox sync"
        ],
        "title": "How to Connect Data & Synchronize Emails",
        "answer": (
            "### 📊 How Data Connection & Synchronization Works in NEXORA:\n\n"
            "NEXORA connects directly to your Gmail data stream through Google's official REST APIs.\n\n"
            "**1. Connect Your Data Source:**\n"
            "- First, link your Google account via **[Settings](/settings)** or the **[Dashboard](/dashboard)** by clicking **Connect Google**.\n"
            "- Once authorized, NEXORA securely establishes an authenticated pipeline to your mailbox.\n\n"
            "**2. Continuous Automatic Data Ingestion:**\n"
            "- Turn **Gmail Monitoring ON** using the switch at the top of your **[Dashboard](/dashboard)**.\n"
            "- NEXORA runs an automated continuous background worker that monitors incoming unread emails every few seconds.\n"
            "- Newly arrived emails appear on your dashboard in real time with zero manual effort.\n\n"
            "**3. On-Demand Data Scanning:**\n"
            "- You can also manually trigger an instant sync anytime by clicking **Scan Gmail now →** on the dashboard.\n\n"
            "**4. Attachment Data Extraction:**\n"
            "- PDF, DOCX, TXT, CSV, and HTML attachments up to 2MB are automatically decoded and text-extracted so you can search them anytime in **Ask NEXORA**.\n\n"
            "**5. Single-Scan Deduplication:**\n"
            "- Each email and attachment is scanned and stored in NEXORA's encrypted database exactly once to prevent duplicate data or repeated notifications."
        ),
        "suggestions": [
            "How to connect Google?",
            "How does auto monitoring work?",
            "How to search attachments?"
        ]
    },

    "how_website_works": {
        "keywords": [
            "how website will work", "how does website work", "how does the website work",
            "how website works", "how nexora works", "how does nexora work", "what is nexora",
            "about nexora", "website overview", "guide", "tutorial", "features"
        ],
        "title": "How NEXORA Works: Complete Website Overview",
        "answer": (
            "### 🌐 Welcome to NEXORA Notification Hub!\n\n"
            "NEXORA is an AI-powered email intelligence and workflow automation platform. Here is how the website works:\n\n"
            "**Key Modules & How They Work:**\n"
            "1. **[Dashboard](/dashboard)**:\n"
            "   - **Mailbox Intelligence**: Real-time view of all incoming messages categorized by AI (Work, Urgent, Personal, Finance, etc.).\n"
            "   - **Controls**: One-click toggles for **Gmail Auto-Monitoring**, **Auto AI Reply**, and **2-Step Verification**.\n"
            "   - **Live Counters**: Live statistics for Total Emails, Important messages, Confidential records, and WhatsApp alerts.\n\n"
            "2. **Continuous Background Monitoring**:\n"
            "   - Scans your Gmail inbox automatically in the background without needing manual refreshes.\n"
            "   - Detects unread messages, extracts action items, and pushes live updates directly to your screen.\n\n"
            "3. **WhatsApp Instant Alerts**:\n"
            "   - Connect your WhatsApp via the Twilio Sandbox QR code on the dashboard.\n"
            "   - Receive immediate WhatsApp alerts for all incoming emails with extracted tasks and deadlines (excluding spam).\n\n"
            "4. **[Tasks & Deadlines](/tasks)**:\n"
            "   - Automatically extracts to-do items and due dates from email text and attachments.\n"
            "   - Sends proactive WhatsApp deadline reminders 24 hours before due date or when overdue.\n\n"
            "5. **Auto AI Reply System**:\n"
            "   - When enabled, monitors emails unanswered after 6 hours and automatically drafts/sends polite, context-aware responses.\n\n"
            "6. **Security & Quarantine**:\n"
            "   - Machine Learning models score spam and phishing risks.\n"
            "   - Offers custom sender blocklists, domain blocking, and trusted sender whitelists.\n\n"
            "7. **[Ask NEXORA](/assistant)**:\n"
            "   - Your interactive website chatbot (you are here!) that answers questions about how to use the website and searches your emails and attachments."
        ),
        "suggestions": [
            "How to connect Google?",
            "How to set up WhatsApp alerts?",
            "How does 2-Step Verification work?",
            "How does Auto AI Reply work?"
        ]
    },

    "whatsapp_setup": {
        "keywords": [
            "whatsapp", "twilio", "sandbox", "how to set up whatsapp", "whatsapp alert",
            "qr code", "join refused-sea", "twilio sandbox", "receive whatsapp", "whatsapp notification",
            "connect whatsapp", "how to connect whatsapp"
        ],
        "title": "How to Connect WhatsApp & Receive Alerts",
        "answer": (
            "### 📱 How to Set Up WhatsApp Alerts in NEXORA:\n\n"
            "NEXORA delivers real-time notifications for incoming emails and task deadline reminders directly to your WhatsApp.\n\n"
            "**Step-by-step Setup:**\n"
            "1. **Save Your WhatsApp Number**:\n"
            "   - On your **[Dashboard](/dashboard)**, locate the **WhatsApp Integration** section.\n"
            "   - Enter your phone number with your country code (e.g., `+919876543210` for India, or `+1...` for USA/Canada) and click **Save Destination**.\n\n"
            "2. **Activate the Twilio Sandbox**:\n"
            "   - Click **Scan Twilio Sandbox QR Code** on the dashboard.\n"
            "   - Scan the QR code with your mobile camera or WhatsApp.\n"
            "   - Alternatively, open WhatsApp and send the join command (e.g. `join refused-sea`) to the Twilio number: **+1 415 523 8886**.\n\n"
            "3. **Receive Instant Alerts**:\n"
            "   - Once connected, all legitimate incoming emails (except spam) will trigger an instant WhatsApp alert containing:\n"
            "     - Sender & Subject\n"
            "     - AI Summary & Category\n"
            "     - **Tasks & Deadlines** needing your attention\n"
            "     - Direct link to open a WhatsApp chat with the sender (if phone found)\n"
            "     - One-click Gmail compose link to reply directly."
        ),
        "suggestions": [
            "How does task reminder work?",
            "How does Gmail auto-monitoring work?",
            "How to connect Google?"
        ]
    },

    "two_factor_auth": {
        "keywords": [
            "two factor", "2fa", "mfa", "two-step", "two step", "2-step", "2 step verification",
            "authenticator", "otp", "security verification", "google 2 step", "google account 2 step"
        ],
        "title": "How 2-Step Verification (2FA) Works",
        "answer": (
            "### 🛡️ How 2-Step Verification Works in NEXORA:\n\n"
            "2-Step Verification adds an essential layer of security to prevent unauthorized access to your mailbox and account.\n\n"
            "**1. Toggle Directly from the Dashboard:**\n"
            "- You can turn 2-Step Verification **ON** or **OFF** with a single click using the **2-Step Verification switch** in the top banner on your **[Dashboard](/dashboard)**.\n"
            "- There is also a dedicated **2-Step Verification card** on the right side of the dashboard.\n\n"
            "**2. Manage Google Account 2-Step Verification:**\n"
            "- Click **Google 2-Step ↗** on your dashboard banner or visit **[Google 2-Step Settings](https://myaccount.google.com/signinoptions/two-step-verification)** to configure passkeys, Google Authenticator, or prompt verification on your Google Account.\n\n"
            "**3. Signing In With 2-Step Verification:**\n"
            "- When 2-Step Verification is active, logging in requires both your password and a verification code.\n"
            "- NEXORA accepts:\n"
            "  - Codes from **Google Authenticator** or any standard TOTP app\n"
            "  - One-time backup codes\n"
            "  - The 6-digit verification OTP sent directly to your verified Gmail address."
        ),
        "suggestions": [
            "How to connect Google?",
            "How does the website work?",
            "How to reset password?"
        ]
    },

    "auto_ai_reply": {
        "keywords": [
            "auto reply", "auto ai reply", "automatic reply", "6 hour", "6-hour buffer",
            "reply generator", "generate ai reply", "ai reply"
        ],
        "title": "How the Auto AI Reply System Works",
        "answer": (
            "### 🤖 How the Auto AI Reply System Works:\n\n"
            "NEXORA includes an intelligent auto-responder that ensures important communications never get neglected.\n\n"
            "**How It Works:**\n"
            "1. **Toggle ON / OFF on Dashboard**:\n"
            "   - Enable the **Auto AI Reply** switch on your **[Dashboard](/dashboard)** top banner or side card.\n\n"
            "2. **Smart 6-Hour Buffer**:\n"
            "   - NEXORA does not spam your contacts with immediate robot replies.\n"
            "   - It monitors incoming emails for **6 hours**. If you reply manually within 6 hours, no automated reply is sent.\n"
            "   - If an email remains unaddressed after 6 hours, NEXORA generates a context-aware, polite reply and sends it via Gmail.\n\n"
            "3. **Spam & Phishing Protection**:\n"
            "   - Auto AI Reply automatically skips spam, quarantined emails, newsletters, marketing blasts, and auto-generated notifications.\n\n"
            "4. **Manual AI Reply in Email Detail**:\n"
            "   - When reading any email on NEXORA, you can inspect the pre-drafted AI reply, click **Regenerate**, or edit the text and click **Send Reply** anytime."
        ),
        "suggestions": [
            "How does Gmail auto-monitoring work?",
            "How does spam quarantine work?",
            "How to set up WhatsApp alerts?"
        ]
    },

    "tasks_and_deadlines": {
        "keywords": [
            "task", "tasks", "deadline", "deadlines", "due date", "todo", "action item",
            "reminder", "task reminder", "overdue", "how to manage tasks"
        ],
        "title": "How Tasks & Deadline Reminders Work",
        "answer": (
            "### ⏰ How Tasks & Deadlines Work in NEXORA:\n\n"
            "NEXORA acts as your proactive executive assistant by automatically identifying commitments and tracking deadlines.\n\n"
            "**1. Automatic Task Extraction:**\n"
            "- As emails and attachments arrive, NLP intelligence scans for action items (e.g. *\"please submit by Friday\"*, *\"review contract before tomorrow\"*, *\"due Nov 15th\"*).\n"
            "- Tasks are saved with their parsed UTC deadlines.\n\n"
            "**2. Inclusion in Email WhatsApp Alerts:**\n"
            "- Whenever a new email arrives with tasks, the incoming WhatsApp alert prominently lists the tasks and their deadlines.\n\n"
            "**3. Proactive WhatsApp Deadline Reminders:**\n"
            "- NEXORA's background worker sweeps your tasks every 60 seconds.\n"
            "- When a task is **due within 24 hours** or is **overdue**, NEXORA dispatches an automated WhatsApp reminder so you never miss a deadline.\n\n"
            "**4. [Tasks Management Page](/tasks):**\n"
            "- View all your active tasks ordered chronologically by deadline.\n"
            "- Mark tasks as **Done** or **Dismissed** when completed."
        ),
        "suggestions": [
            "How to set up WhatsApp alerts?",
            "How does Gmail auto-monitoring work?",
            "How does the website work?"
        ]
    },

    "spam_and_security": {
        "keywords": [
            "spam", "phishing", "quarantine", "block sender", "trust sender", "blocklist",
            "whitelist", "suspicious", "suspicious email", "is spam"
        ],
        "title": "How Spam & Phishing Quarantine Works",
        "answer": (
            "### 🛡️ How Spam & Phishing Protection Works:\n\n"
            "NEXORA protects your workspace by analyzing email signals before triggering alerts or actions.\n\n"
            "**1. Machine Learning Classifier:**\n"
            "- Analyzes message body, keywords, and sender domains to calculate a Spam probability score.\n"
            "- Analyzes phishing heuristics including disguised URLs, credential traps, and urgency cues.\n\n"
            "**2. Spam Quarantine Folder:**\n"
            "- Flagged emails are moved to **Spam & Quarantine** (accessible from the dashboard view filter).\n"
            "- WhatsApp alerts and Auto AI replies are automatically suppressed for quarantined messages.\n\n"
            "**3. Sender Management:**\n"
            "- On any email row, click **Block Sender** (blocks specific email) or **Block Domain** (blocks `@domain.com`).\n"
            "- Click **Trust Sender** to whitelist trusted partners.\n"
            "- If a legitimate message was flagged by mistake, click **Not Spam / Restore** to un-quarantine it."
        ),
        "suggestions": [
            "How does the website work?",
            "How does 2-Step Verification work?",
            "How to connect Google?"
        ]
    },

    "auto_monitoring": {
        "keywords": [
            "auto monitor", "auto-monitoring", "monitoring", "scan gmail", "how to scan",
            "background sync", "continuous scan", "continuous monitoring"
        ],
        "title": "How Gmail Auto-Monitoring Works",
        "answer": (
            "### ⚡ How Continuous Auto-Monitoring Works:\n\n"
            "NEXORA features a continuous in-process background monitoring engine:\n\n"
            "1. **Continuous Background Poller**:\n"
            "   - When **Gmail Monitoring** is toggled ON, a dedicated background daemon runs continuously.\n"
            "   - Automatically synchronizes all unread and recent emails without requiring Celery Beat or manual clicking.\n\n"
            "2. **Real-time Live Dashboard Delivery**:\n"
            "   - If you have the **[Dashboard](/dashboard)** open, it polls for updates every 10 seconds.\n"
            "   - When an unread email arrives, a toast notification pops up and the message appears at the top of your list instantly.\n\n"
            "3. **Manual Scan Option**:\n"
            "   - Click **Scan Gmail now →** on the dashboard anytime you want to force an immediate synchronization pass."
        ),
        "suggestions": [
            "How to connect data & sync emails?",
            "How to set up WhatsApp alerts?",
            "How does the website work?"
        ]
    }
}


def find_website_help_topic(question: str):
    """Match user question against website documentation and help topics."""
    q = question.lower().strip()
    
    # Check for direct high-intent matches
    for topic_id, topic_data in KNOWLEDGE_TOPICS.items():
        for kw in topic_data["keywords"]:
            if kw in q:
                return topic_data

    # Check for general question keywords
    if any(k in q for k in ("how to connect", "how do i connect", "how can i connect")):
        if "google" in q or "gmail" in q:
            return KNOWLEDGE_TOPICS["connect_google"]
        if "data" in q or "email" in q or "inbox" in q:
            return KNOWLEDGE_TOPICS["connect_data"]
        if "whatsapp" in q or "twilio" in q or "phone" in q:
            return KNOWLEDGE_TOPICS["whatsapp_setup"]

    if any(k in q for k in ("how website", "how does website", "how this website", "what does this website", "website work", "how nexora")):
        return KNOWLEDGE_TOPICS["how_website_works"]

    return None


def ask_website_chatbot(question: str, user=None) -> dict:
    """Generate a comprehensive website chatbot answer for the user's question.

    Supports optional external LLM generation with fallback to rich curated knowledge.
    """
    topic = find_website_help_topic(question)

    # If question matched a specific feature topic, return curated response
    if topic:
        return {
            "is_website_help": True,
            "answer": topic["answer"],
            "suggestions": topic["suggestions"],
            "title": topic.get("title", "NEXORA Assistant"),
        }

    # If question mentions website, portal, app, or general assistance
    if any(k in question.lower() for k in ("website", "nexora", "how to", "what can you do", "help", "guide", "features", "how do i", "explain")):
        general = KNOWLEDGE_TOPICS["how_website_works"]
        return {
            "is_website_help": True,
            "answer": (
                "### 🤖 NEXORA Website Assistant\n\n"
                f"You asked: *\"{question}\"*\n\n"
                "Here is an overview of how NEXORA works and what you can do:\n\n"
                "- **Connect Google**: Securely link your Gmail in **[Settings](/settings)** or **[Dashboard](/dashboard)**.\n"
                "- **Connect Data & Sync**: Turn on **Gmail Monitoring** to continuously import unread emails and attachments.\n"
                "- **WhatsApp Alerts**: Receive real-time alerts with tasks and deadlines via the Twilio Sandbox.\n"
                "- **2-Step Verification**: Toggle extra login security on/off directly from your dashboard.\n"
                "- **Tasks & Deadlines**: Automatically extract actionable tasks and get WhatsApp reminders before deadlines in **[Tasks](/tasks)**.\n"
                "- **Auto AI Reply**: Automatically reply to unanswered emails after 6 hours.\n\n"
                "Click on any suggestion below or ask me a specific question about how a feature works!"
            ),
            "suggestions": [
                "How to connect Google?",
                "How to connect data & sync emails?",
                "How to set up WhatsApp alerts?",
                "How does 2-Step Verification work?"
            ],
            "title": "NEXORA Guide"
        }

    return {"is_website_help": False}
