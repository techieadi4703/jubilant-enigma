import os
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime

RECIPIENT = "techie.adi47@gmail.com"

STYLE_META = {
    "short_punchy":    ("⚡", "#818cf8", "Short & Punchy"),
    "long_engaging":   ("📖", "#38bdf8", "Long-form"),
    "hot_take":        ("🔥", "#f87171", "Hot Take"),
    "educational":     ("🧠", "#34d399", "Educational"),
    "startup_culture": ("🏢", "#fbbf24", "Startup Culture"),
}


def html_email(post_data: dict) -> str:
    post     = post_data.get("post", "")
    topic    = post_data.get("topic", "")
    style    = post_data.get("style", "")
    has_img  = bool(post_data.get("image_path"))

    emoji, color, label = STYLE_META.get(style, ("✍️", "#9ca3af", style))
    post_html = post.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
    date_str  = datetime.now().strftime("%b %d, %Y · %I:%M %p IST")

    img_block = """
    <tr><td style="padding:0 28px 24px;">
      <img src="cid:post_image" alt="Post image"
        style="width:100%;border-radius:10px;display:block;border:1px solid #2a2a2a;">
    </td></tr>""" if has_img else ""

    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#0d0d0d;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#0d0d0d;padding:32px 12px;">
<tr><td align="center">
<table width="580" cellpadding="0" cellspacing="0"
  style="background:#161616;border-radius:14px;border:1px solid #252525;overflow:hidden;">

  <!-- Header bar -->
  <tr><td style="background:#111;border-bottom:1px solid #252525;padding:24px 28px;">
    <table width="100%" cellpadding="0" cellspacing="0"><tr>
      <td>
        <p style="margin:0 0 2px;color:#555;font-size:11px;letter-spacing:1.2px;text-transform:uppercase;">LinkedIn Bot · Gemini</p>
        <h1 style="margin:0;color:#f3f4f6;font-size:20px;font-weight:600;line-height:1.3;">Post ready to copy 🚀</h1>
      </td>
      <td align="right" style="vertical-align:middle;">
        <span style="background:{color}18;color:{color};border:1px solid {color}35;
          padding:5px 13px;border-radius:20px;font-size:12px;font-weight:500;white-space:nowrap;">
          {emoji}&nbsp;{label}
        </span>
      </td>
    </tr></table>
  </td></tr>

  <!-- Topic chip -->
  <tr><td style="padding:20px 28px 4px;">
    <p style="margin:0;color:#555;font-size:10px;text-transform:uppercase;letter-spacing:1px;">Today's topic</p>
    <p style="margin:6px 0 0;color:#9ca3af;font-size:13px;font-style:italic;">"{topic}"</p>
  </td></tr>

  <!-- Post copy -->
  <tr><td style="padding:16px 28px 24px;">
    <div style="background:#0f0f0f;border:1px solid #252525;border-radius:10px;padding:22px;">
      <p style="margin:0 0 10px;color:#555;font-size:10px;text-transform:uppercase;letter-spacing:1px;">Copy this 👇</p>
      <p style="margin:0;color:#e5e7eb;font-size:15px;line-height:1.75;">{post_html}</p>
    </div>
  </td></tr>

  <!-- Image -->
  {img_block}

  <!-- Tip -->
  <tr><td style="padding:0 28px 28px;">
    <div style="background:#0c1929;border:1px solid #1e3a5f;border-radius:8px;padding:14px 18px;">
      <p style="margin:0;color:#60a5fa;font-size:13px;line-height:1.5;">
        <strong>How to post:</strong> Copy text above · open LinkedIn · paste · attach the image (saved below) · post.
      </p>
    </div>
  </td></tr>

  <!-- Footer -->
  <tr><td style="background:#0f0f0f;border-top:1px solid #1f1f1f;padding:16px 28px;">
    <table width="100%" cellpadding="0" cellspacing="0"><tr>
      <td><p style="margin:0;color:#3f3f3f;font-size:11px;">{date_str}</p></td>
      <td align="right"><p style="margin:0;color:#3f3f3f;font-size:11px;">Next post in ~3 days</p></td>
    </tr></table>
  </td></tr>

</table>
</td></tr></table>
</body></html>"""


def send_email(post_data: dict):
    gmail_user     = os.environ["GMAIL_USER"]
    gmail_password = os.environ["GMAIL_APP_PASSWORD"]
    subject        = post_data.get("subject_line", "Your LinkedIn post is ready")

    msg = MIMEMultipart("related")
    msg["From"]    = f"LinkedIn Bot <{gmail_user}>"
    msg["To"]      = RECIPIENT
    msg["Subject"] = f"[LinkedIn] {subject}"

    msg.attach(MIMEText(html_email(post_data), "html"))

    image_path = post_data.get("image_path")
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            raw = f.read()

        # Inline embed (shows in email body)
        inline = MIMEImage(raw)
        inline.add_header("Content-ID", "<post_image>")
        inline.add_header("Content-Disposition", "inline", filename="post_image.png")
        msg.attach(inline)

        # Also as downloadable attachment
        attach = MIMEImage(raw)
        attach.add_header("Content-Disposition", "attachment", filename="linkedin_post_image.png")
        msg.attach(attach)

    print(f"📧 Sending to {RECIPIENT}...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
        s.login(gmail_user, gmail_password)
        s.send_message(msg)
    print(f"✅ Email sent: {subject}")


def run():
    with open("/tmp/post_data.json") as f:
        post_data = json.load(f)
    send_email(post_data)


if __name__ == "__main__":
    run()
