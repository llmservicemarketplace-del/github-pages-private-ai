"""Replace the sitewide PAi Claims box with a 'Need a real person?' estimate box.

Usage (from repo root):  python .\\tools\\estimate_cta.py .
Idempotent: pages already converted are skipped.
"""
import re
import sys
from pathlib import Path

PHONE_SMS = "sms:+17273367430?body=Repair%20estimate%20request"
EMAIL = ("mailto:support@yprivateai.com?subject=Repair%20estimate%20request"
         "&amp;body=Address%2C%20type%20of%20damage%2C%20and%20photos%20if%20you%20have%20them.")

BOX = """<aside class="pai-estimate-cta" aria-label="Repair estimate from a contractor" style="background:#eff6ff;border:1px solid #bfdbfe;border-left:5px solid #1e3a8a;border-radius:8px;padding:1.25rem 1.5rem;margin:2rem 0;">
  <h2 style="margin:0 0 .5rem 0;border:none;padding:0;font-size:1.3rem;color:#1e3a8a;">Need a real person?</h2>
  <p style="margin-bottom:.75rem;">Get a written repair estimate from a former licensed general contractor with 12+ years in construction and renovation. Flat fee, quoted up front. The estimate is yours to submit to your insurer.</p>
  <p style="margin-bottom:.75rem;"><a href="{sms}" data-funnel-step="estimate-request" data-product="estimate" data-channel="text" style="display:inline-block;background:#1e3a8a;color:#fff;font-weight:700;padding:.6rem 1.1rem;border-radius:6px;text-decoration:none;margin:0 .5rem .5rem 0;">Text 727-336-7430</a><a href="{email}" data-funnel-step="estimate-request" data-product="estimate" data-channel="email" style="display:inline-block;background:#fff;color:#1e3a8a;border:2px solid #1e3a8a;font-weight:700;padding:.5rem 1rem;border-radius:6px;text-decoration:none;margin:0 .5rem .5rem 0;">Email us</a></p>
  <p style="margin:0;font-size:.85rem;color:#475569;">We don't adjust or negotiate claims. For negotiation help, contact a licensed public adjuster or attorney in your state.</p>
</aside>""".format(sms=PHONE_SMS, email=EMAIL)

OLD = re.compile(r'<aside class="pai-claims-cta".*?</aside>', re.S)


def main(root: str) -> None:
    changed = boxes = 0
    for path in Path(root).rglob("*.html"):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        new, n = OLD.subn(BOX, text)
        if n:
            path.write_text(new, encoding="utf-8", newline="")
            changed += 1
            boxes += n
    print(f"pages changed: {changed}, boxes replaced: {boxes}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
