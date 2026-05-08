import os
import json
import base64
import requests

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
IMAGEN_URL = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-001:predict?key={GEMINI_API_KEY}"


def generate_image(prompt: str, output_path: str = "/tmp/post_image.png") -> str | None:
    full_prompt = (
        f"{prompt}. "
        "High quality, visually striking, suitable for LinkedIn. "
        "No text, no words, no letters anywhere in the image. "
        "Professional and modern aesthetic."
    )

    payload = {
        "instances": [{"prompt": full_prompt}],
        "parameters": {
            "sampleCount": 1,
            "aspectRatio": "1:1",
            "safetyFilterLevel": "block_few",
            "personGeneration": "dont_allow"
        }
    }

    print(f"🎨 Generating image with Gemini Imagen 3...")
    print(f"   Prompt: {prompt[:100]}...")

    try:
        resp = requests.post(IMAGEN_URL, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()

        image_b64 = data["predictions"][0]["bytesBase64Encoded"]
        image_bytes = base64.b64decode(image_b64)

        with open(output_path, "wb") as f:
            f.write(image_bytes)

        print(f"✅ Image saved → {output_path}")
        return output_path

    except requests.exceptions.HTTPError as e:
        print(f"❌ Imagen API error {resp.status_code}: {resp.text[:300]}")
        # Imagen may not be on free tier — fall back gracefully
        if resp.status_code in (403, 429):
            print("💡 Tip: Imagen 3 may require billing. Try enabling it in Google AI Studio.")
        return None
    except Exception as e:
        print(f"❌ Image generation failed: {e}")
        return None


def run():
    with open("/tmp/post_data.json") as f:
        post_data = json.load(f)

    image_prompt = post_data.get(
        "image_prompt",
        "Abstract tech developer aesthetic, dark background, modern software engineering vibe"
    )

    image_path = generate_image(image_prompt)
    post_data["image_path"] = image_path

    with open("/tmp/post_data.json", "w") as f:
        json.dump(post_data, f, indent=2)

    status = "✅ Image ready" if image_path else "⚠️  No image (will send text-only)"
    print(status)


if __name__ == "__main__":
    run()
