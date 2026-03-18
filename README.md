# Arxiv Daily Digest

Fetches the latest AI research papers from Arxiv daily and 
delivers a clean, readable email digest — title, 3-line 
summary, and direct link for each paper.

Built as part of a 3-month AI engineering sprint.

## What It Does
- Queries Arxiv API for a custom topic (default: Agentic AI)
- Parses XML response into readable paper summaries
- Sends formatted email digest via Gmail SMTP
- Handles network failures, missing credentials, and 
  malformed responses gracefully

## Stack
- Python 3.13
- Arxiv API
- Gmail SMTP
- python-dotenv

## Setup
1. Clone the repo
2. Create virtual environment: `python -m venv venv`
3. Activate it:
   - Windows: `venv\Scripts\Activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Create a `.env` file in the root folder:

EMAIL_ADDRESS=yourgmail@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
RECIPIENT_EMAIL=recipient@gmail.com

6. Run: `python main.py`

## Notes
- Gmail requires an App Password, not your regular password
- Generate one at: myaccount.google.com → Security → App Passwords
- Change the QUERY constant in main.py to any Arxiv topic

## Project Status
v1.0 — working. Planned: scheduling, topic filtering, web interface.