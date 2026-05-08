#!/usr/bin/env python3
"""
LinkedIn Content Bot — Gemini Edition
One API key. Completely free. Runs on GitHub Actions every 3 days.
"""
import sys
import traceback


def step(label: str, fn):
    print(f"\n{'─'*44}")
    print(f"  {label}")
    print(f"{'─'*44}")
    try:
        fn()
        return True
    except Exception as e:
        print(f"❌ Failed: {e}")
        traceback.print_exc()
        return False


def main():
    print("╔══════════════════════════════════════════╗")
    print("║      LinkedIn Content Bot  🤖  Gemini    ║")
    print("╚══════════════════════════════════════════╝")

    from src.generate_post  import run as gen_post
    from src.generate_image import run as gen_image
    from src.send_email     import run as send_mail

    if not step("1 / 3  →  Generate post (Gemini Flash)", gen_post):
        sys.exit(1)

    # Image is non-fatal — bot works fine as text-only
    step("2 / 3  →  Generate image (Gemini Imagen 3)", gen_image)

    if not step("3 / 3  →  Send email (Gmail)", send_mail):
        sys.exit(1)

    print("\n✅  Done! Check techie.adi47@gmail.com")


if __name__ == "__main__":
    main()
