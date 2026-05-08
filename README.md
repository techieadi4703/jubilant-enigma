# LinkedIn Content Bot — Gemini Edition 🤖

Generates LinkedIn posts in your voice every 3 days and emails them to you.  
**One API key. Completely free. Zero maintenance.**

**Stack:** Gemini 2.0 Flash (text + web search) · Gemini Imagen 3 (image) · GitHub Actions (scheduler) · Gmail (delivery)

---

## Setup — 15 minutes, one time

### 1. Create a private GitHub repo & push this code

```bash
git init
git add .
git commit -m "init"
git remote add origin https://github.com/YOUR_USERNAME/linkedin-bot.git
git push -u origin main
```

---

### 2. Get your Gemini API key (free)

1. Go to [aistudio.google.com](https://aistudio.google.com)
2. Click **Get API key** → Create API key in new project
3. Copy the key

**Free tier limits:** 1,500 requests/day for Flash · 50 Imagen images/day  
You'll use maybe 3 requests per run — nowhere near the limit.

---

### 3. Get a Gmail App Password (not your real password)

1. Go to [myaccount.google.com/security](https://myaccount.google.com/security)
2. Enable **2-Step Verification** (required)
3. Search for **App passwords** → create one
4. Name it "LinkedIn Bot", select Mail
5. Copy the **16-character code** (e.g. `abcd efgh ijkl mnop`)

---

### 4. Add secrets to GitHub

In your repo → **Settings → Secrets and variables → Actions → New repository secret**

| Name | Value |
|---|---|
| `GEMINI_API_KEY` | Your Gemini API key |
| `GMAIL_USER` | `techie.adi47@gmail.com` |
| `GMAIL_APP_PASSWORD` | The 16-char app password |

---

### 5. Test it now

1. Go to **Actions** tab in your repo
2. Click **LinkedIn Content Bot** in the sidebar
3. Click **Run workflow → Run workflow**
4. Watch it complete (~60-90 seconds)
5. Check your inbox 📬

---

## Schedule

Fires on days **1, 4, 7, 10, 13, 16, 19, 22, 25, 28** of every month at **9:00 AM IST**.

To change: edit `.github/workflows/bot.yml`, update the cron line (times are in UTC, IST = UTC+5:30).

---

## What you get in your inbox

- The full post text — copy-paste ready
- A matching AI-generated image (attached + inline)
- Style badge so you know the format
- Zero fluff

---

## Post styles (random every run)

| Style | What it is |
|---|---|
| ⚡ Short & Punchy | 3-6 lines, one sharp take |
| 📖 Long-form | 150-250 words, story or argument |
| 🔥 Hot Take | Bold spicy opinion, 50-100 words |
| 🧠 Educational | Practical AI/backend insight |
| 🏢 Startup Culture | Witty commentary on tech culture |

---

## Cost

| | |
|---|---|
| Gemini Flash (text) | **Free** |
| Gemini Imagen 3 (image) | **Free** (50/day limit) |
| GitHub Actions | **Free** |
| Gmail | **Free** |
| **Total** | **₹0** |

---

## Files

```
linkedin-bot/
├── main.py                       # Orchestrator
├── requirements.txt              # Just: requests
├── src/
│   ├── generate_post.py          # Gemini Flash — topic search + post writing
│   ├── generate_image.py         # Gemini Imagen 3 — image generation
│   └── send_email.py             # Gmail SMTP — email delivery
└── .github/workflows/bot.yml     # GitHub Actions schedule
```

---

## Later: add direct LinkedIn posting

When you're ready to skip the copy-paste:
1. Create a LinkedIn Developer App → request `w_member_social` permission
2. Add `src/post_to_linkedin.py` using LinkedIn's `/ugcPosts` API
3. Add `LINKEDIN_ACCESS_TOKEN` to GitHub secrets

That's the only upgrade this bot needs.
# jubilant-enigma
