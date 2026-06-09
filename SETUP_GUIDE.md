# 🎬 Tamil YouTube Automation - Setup Guide
# Total Cost: ₹0 | Fully Free

---

## 📁 Project Files
```
tamil-yt-automation/
├── generate_and_upload.py   ← Main script
├── authenticate.py          ← One-time YouTube login
├── requirements.txt         ← Python packages
├── used_quotes.json         ← Auto-created (tracks used quotes)
├── quotes/
│   └── tamil_quotes.py      ← 30 Tamil quotes (add more here)
└── .github/
    └── workflows/
        └── daily_upload.yml ← GitHub Actions (runs 5 PM IST daily)
```

---

## ✅ STEP 1 — Install Python & packages (on your PC)
```bash
pip install -r requirements.txt
sudo apt install fonts-noto  # Linux
# Windows: Download Noto Sans Tamil from fonts.google.com
```

---

## ✅ STEP 2 — Set up YouTube API (one-time, takes 10 minutes)

1. Go to → https://console.cloud.google.com
2. Click "New Project" → Give any name → Create
3. Left menu: "APIs & Services" → "Enable APIs"
4. Search "YouTube Data API v3" → Enable it
5. Left menu: "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
6. Application type: **Desktop App** → Create
7. Download the JSON file → rename it to **client_secrets.json**
8. Put client_secrets.json in your project folder

---

## ✅ STEP 3 — Authenticate (one-time, on your PC)
```bash
python authenticate.py
```
- A browser opens → Login to your YouTube Google account → Click Allow
- `token.json` is created in your folder
- **Copy the full contents** of token.json (you'll need it in Step 5)

---

## ✅ STEP 4 — Push to GitHub

1. Create a free account at https://github.com
2. Create a new repository (can be private)
3. Upload all project files to the repo

```bash
git init
git add .
git commit -m "Tamil YT automation setup"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

---

## ✅ STEP 5 — Add YouTube Token as GitHub Secret

1. Go to your GitHub repo
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click "New repository secret"
4. Name: `YOUTUBE_TOKEN`
5. Value: Paste the **entire contents** of token.json
6. Click "Add secret"

---

## ✅ STEP 6 — Enable GitHub Actions

1. In your repo, click the **Actions** tab
2. Click "I understand my workflows, go ahead and enable them"
3. Done! ✅

---

## 🕔 When does it run?

Every day at **5:00 PM IST (11:30 AM UTC)** automatically.

To test manually:
1. Go to GitHub → Actions tab
2. Click "Tamil YouTube Daily Upload"
3. Click "Run workflow" → Run

---

## ➕ How to add more quotes

Open `quotes/tamil_quotes.py` and add entries like this:

```python
{
    "quote": "உங்கள் புதிய மேற்கோள் இங்கே.",
    "author": "ஆசிரியர் பெயர்",
    "meaning": "Your English meaning here."
},
```

---

## 📈 Tips to grow faster

- ✅ Post **every single day** without fail (algorithm loves consistency)
- ✅ Use **trending hashtags**: #TamilMotivation #தமிழ்ஊக்கமொழி
- ✅ Reply to every comment (boosts engagement)
- ✅ Make videos **3–8 minutes** for better watch time
- ✅ Add a **subscribe reminder** at the end of each video
- ✅ Share every video on WhatsApp groups, Instagram, Facebook

---

## 🎯 Monetization Requirements

| Requirement | Target |
|-------------|--------|
| Subscribers | 1,000 |
| Watch Hours  | 4,000 hours (last 12 months) |

With 1 video/day at 5 min each → ~82 days of content = ~136 watch hours/week if 100 viewers. Keep it consistent!

---

## ❓ Troubleshooting

**Font not found error?**
→ Install: `sudo apt-get install fonts-noto`

**Token expired?**
→ Re-run `python authenticate.py` on your PC and update the GitHub Secret

**Upload quota exceeded?**
→ YouTube API allows ~6 uploads/day on free tier. One per day is fine.

**Video not uploading?**
→ Check Actions logs in GitHub → look for error messages
