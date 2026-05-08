import os
import json
import random
import time
import requests

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

# gemini-1.5-flash: 15 RPM, 1M tokens/day — more generous free tier than 2.0-flash
GEMINI_TEXT_URL   = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
GEMINI_SEARCH_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"

PERSONA = """
You are writing LinkedIn posts for Aditya — a Computer Science student, AI builder, and backend-focused developer who turns chaotic ideas into working products.

His writing style:
- Sharp, conversational, slightly sarcastic
- Talks about AI trends, startup culture, engineering struggles, productivity delusions, college-to-tech journeys
- Loves calling out overhyped tools, fake hustle culture, "10x AI guru" nonsense, and people using 17 frameworks for a simple CRUD app
- Currently exploring AI systems, fintech, automation, scalable backend architecture

Tone: intelligent but not corporate, confident but not arrogant, funny without trying too hard, human and internet-native. Founder/dev energy, NOT influencer energy.

He is NOT an AI-generated LinkedIn motivational speaker. He sounds like a sharp builder sharing real thoughts — not someone who uses "humbled", "excited to share", or "game changer".
"""

POST_STYLES = [
    {
        "name": "short_punchy",
        "description": "3-6 lines max. One sharp observation or take. No fluff, no bullet points. Can be sarcastic or darkly funny. Leave them thinking.",
        "image_style": "minimal flat design, bold typography aesthetic, dark background, tech meme vibe"
    },
    {
        "name": "long_engaging",
        "description": "150-250 words. Hook on line one, build a narrative or argument, land a memorable ending. Can be a story, lesson, or strong opinion. No corporate speak.",
        "image_style": "cinematic developer aesthetic, moody dark tech, code on screen vibe"
    },
    {
        "name": "hot_take",
        "description": "50-100 words. Bold, slightly controversial developer opinion. State it confidently, back it briefly, let it breathe. Not rage-bait — just honest.",
        "image_style": "high contrast bold graphic, abstract geometric, neon accent on dark"
    },
    {
        "name": "educational",
        "description": "100-180 words. Teach one real thing about AI, backend, or engineering. Skip the obvious. Write like you're explaining to a smart friend over coffee.",
        "image_style": "clean technical diagram aesthetic, modern dev tools, soft gradient on dark"
    },
    {
        "name": "startup_culture",
        "description": "80-150 words. Witty, slightly cynical commentary on startup or tech culture. Call out something real. End with a point, not just a complaint.",
        "image_style": "startup office parody, minimal line illustration, muted colors"
    }
]


def gemini_post(url: str, payload: dict, retries: int = 4) -> dict:
    """POST to Gemini API with automatic retry on 429 rate limit."""
    for attempt in range(retries):
        resp = requests.post(url, json=payload, timeout=60)
        if resp.status_code == 429:
            wait = 30 * (attempt + 1)  # 30s, 60s, 90s, 120s
            print(f"⏳ Rate limited — waiting {wait}s before retry {attempt + 1}/{retries}...")
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return resp.json()
    resp.raise_for_status()
    return {}


def fetch_trending_topics() -> list[str]:
    """Use Gemini with Google Search grounding to find trending tech topics."""
    payload = {
        "contents": [{
            "parts": [{
                "text": (
                    "Search the web and find 5 trending topics RIGHT NOW in tech — "
                    "covering AI, backend development, startups, or software engineering culture. "
                    "Focus on things developers and CS students would actually care about this week. "
                    "No mainstream consumer tech, no stock market stuff. "
                    "Return ONLY a JSON array of 5 short topic strings. Nothing else. No explanation."
                )
            }]
        }],
        "tools": [{"google_search": {}}],
        "generationConfig": {"temperature": 0.7}
    }

    try:
        data = gemini_post(GEMINI_SEARCH_URL, payload)
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        start = text.find("[")
        end = text.rfind("]") + 1
        if start != -1 and end > start:
            return json.loads(text[start:end])
    except Exception as e:
        print(f"⚠️  Search failed ({e}), using fallback topics")

    return [
        "AI agents replacing junior developers",
        "Vibe coding and the death of software craftsmanship",
        "LLMs writing production infrastructure code",
        "The return of monoliths over microservices",
        "Fake hustle culture in Indian startup ecosystem",
        "Open source models catching up to GPT-4",
        "Why most AI startups are just wrappers"
    ]


def generate_post(topic: str, style: dict) -> dict:
    """Use Gemini 1.5 Flash to write the LinkedIn post."""
    # Brief pause between search call and generate call to stay within RPM limits
    time.sleep(8)

    payload = {
        "system_instruction": {"parts": [{"text": PERSONA}]},
        "contents": [{
            "parts": [{
                "text": f"""Write a LinkedIn post about: "{topic}"

Style: {style['description']}

Hard rules:
- Do NOT start with "I" as the first word
- Do NOT use: "Excited to share", "Humbled", "This is huge", "Game changer", "Thrilled", "Delighted"
- Max 3 hashtags, only if they feel natural — skip them if not
- 1-2 emojis max, only if genuinely fitting — none is fine too
- First line must hook without being clickbait
- Sound like a real person, not a content creator

Return ONLY valid JSON, no markdown fences, no explanation:
{{
  "post": "the full post text",
  "image_prompt": "detailed image generation prompt matching the post, style: {style['image_style']}. No text or words in the image.",
  "subject_line": "short email subject under 8 words"
}}"""
            }]
        }],
        "generationConfig": {
            "temperature": 1.0,
            "responseMimeType": "application/json"
        }
    }

    data = gemini_post(GEMINI_TEXT_URL, payload)
    text = data["candidates"][0]["content"]["parts"][0]["text"].strip()

    # Strip fences just in case
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    return json.loads(text)


def run():
    print("🔍 Fetching trending topics...")
    topics = fetch_trending_topics()
    print(f"   Topics: {topics}")

    topic = random.choice(topics)
    style = random.choice(POST_STYLES)

    print(f"\n✍️  Generating post...")
    print(f"   Topic : {topic}")
    print(f"   Style : {style['name']}")

    result = generate_post(topic, style)
    result["topic"] = topic
    result["style"] = style["name"]

    print("\n--- Post Preview ---")
    preview = result["post"]
    print(preview[:300] + ("..." if len(preview) > 300 else ""))
    print("--------------------")

    with open("/tmp/post_data.json", "w") as f:
        json.dump(result, f, indent=2)

    print("💾 Saved to /tmp/post_data.json")
    return result


if __name__ == "__main__":
    run()
