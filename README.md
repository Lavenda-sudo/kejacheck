# 🏠 KejaCheck — Verified Rental Transparency Platform

KejaCheck is a full-stack Django web application that helps house hunters avoid bad apartments, chronic water shortages, hidden service fees, and unreturned security deposits before paying viewing fees or signing a lease.

## ✨ Key Features
- **Anonymous Tenant Reviews:** Past and current tenants rate buildings on **Water Reliability, Security, Quietness, and Deposit Refund Fairness** plus actual monthly cost—without exposing their usernames publicly.
- **Color-Coded Verdicts & Red Flags:** Automatic **Trusted (Green)**, **Mixed (Yellow)**, and **Caution (Red)** scores with reported red-flag warnings (*Water Shortage, Hidden Fees, Deposit Issues, Viewing Fee Traps, Poor Wi-Fi*).
- **Smart Search & Filtering:** Search by building, estate, or landmark; filter by house type; sort by rating or rent; and hide **Sold Out** buildings.
- **M-Pesa STK Push Integration:** Integrated with **Safaricom Daraja Sandbox API** so users can pay for a Verified Pre-Check / Viewing and verify payment status in real time.
- **Private Owner & Admin Dashboard:** Role-restricted `/owner-dashboard/` with unread notification badges for new rental posts, M-Pesa pre-checks, contact messages, and one-click **Sold Out** toggles.
- **Saved Shortlist & Community Q&A:** Users can bookmark apartments to compare later, ask locals questions, and upvote helpful reviews.

## 🛠️ Tech Stack
- **Backend:** Python, Django, SQLite
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons
- **Integrations:** Safaricom Daraja API (M-Pesa STK Push & Query), Pillow (Image Uploads), `python-dotenv`

## ⚙️ Local Setup
```bash
git clone https://github.com/Lavenda-sudo/kejacheck.git
cd kejacheck
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt