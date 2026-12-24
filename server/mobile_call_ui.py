"""Minimalist 3D Mobile Web Audio live phone call + mobile device control screen (/call)."""

from __future__ import annotations

import html
import json


def _safe_json_for_script(obj: object) -> str:
    """Serialize JSON safely for inline <script> blocks to prevent </script> XSS."""
    return (
        json.dumps(obj)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render_mobile_call_html(
    token: str = "",
    mode: str = "owner_command",
    owner_name: str = "Abdullah",
    contact_name: str = "",
    purpose: str = "",
    voice: str = "Achernar",
    backend_url: str = "",
    manifest_href: str = "/manifest.webmanifest",
    base_path: str = "",
    auth_required: bool = False,
    external_script_src: str = "",
) -> str:
    """Render minimalist standalone 3D mobile call UI connecting via WebSocket to /ws/mobile-call."""
    cfg_json = _safe_json_for_script(
        {
            "token": token,
            "mode": mode,
            "ownerName": "" if mode == "public_assistant" else owner_name,
            "contactName": contact_name,
            "purpose": purpose,
            "voice": voice,
            "backendUrl": backend_url,
            "authRequired": auth_required,
        }
    )
    safe_title = html.escape(contact_name) if contact_name else "Olirm"
    safe_status = html.escape(purpose) if purpose else "Tap Start Call to talk"
    safe_manifest = html.escape(manifest_href or "/manifest.webmanifest")
    if external_script_src:
        script_block = f'  <script src="{html.escape(external_script_src)}" defer></script>'
    else:
        script_block = "  <script>\n" + render_mobile_call_js() + "\n  </script>"
    icon_base = base_path.rstrip("/") if base_path else ""
    script_src_dir = "script-src 'self'; " if external_script_src else "script-src 'self' 'unsafe-inline'; "
    if auth_required:
        csp_content = (
            "default-src 'self'; "
            + script_src_dir
            + "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "img-src 'self' data:; "
            "connect-src 'self' https://olirm.pages.dev wss://generativelanguage.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests"
        )
    else:
        csp_content = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "img-src 'self' data:; "
            "connect-src 'self' ws: wss: http: https:; "
            "font-src 'self' https://fonts.gstatic.com; object-src 'none'; base-uri 'self'; form-action 'self'"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
  <meta name="referrer" content="no-referrer" />
  <meta http-equiv="Content-Security-Policy" content="{csp_content}" />
  <meta name="theme-color" content="#78c4f4" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <link rel="preconnect" href="https://generativelanguage.googleapis.com" crossorigin />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <meta name="apple-mobile-web-app-status-bar-style" content="default" />
  <meta name="apple-mobile-web-app-title" content="Olirm" />
  <meta name="application-name" content="Olirm" />
  <meta name="description" content="Olirm is an AI voice guide and past-papers exam tutor built for FAST-NUCES students — starting with Chiniot-Faisalabad (CFD) campus and supporting Islamabad, Lahore, Karachi, Peshawar, and Multan in Roman Urdu and English." />
  <meta name="google-site-verification" content="onrucWvuQEFOSKnWH4yiVoxwi9dhSm4-U3YOl2JhsNA" />
  <link rel="canonical" href="https://olirm.pages.dev/" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Olirm" />
  <meta property="og:title" content="Olirm" />
  <meta property="og:description" content="Voice AI guide for FAST-NUCES students (Chiniot-Faisalabad CFD &amp; all campuses): campus info, FLEX/GPA/attendance rules, and past-papers exam prep in Roman Urdu and English." />
  <meta property="og:url" content="https://olirm.pages.dev/" />
  <meta property="og:image" content="https://olirm.pages.dev/og-image.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Olirm" />
  <meta name="twitter:description" content="Voice AI guide for FAST-NUCES students (Chiniot-Faisalabad CFD &amp; all campuses): campus info, FLEX/GPA/attendance rules, and past-papers exam prep in Roman Urdu and English." />
  <meta name="twitter:image" content="https://olirm.pages.dev/og-image.png" />
  <link rel="apple-touch-icon" href="{icon_base}/apple-touch-icon.png?v=9" />
  <link rel="apple-touch-icon" sizes="180x180" href="{icon_base}/apple-touch-icon-180x180.png?v=9" />
  <link rel="apple-touch-icon" sizes="167x167" href="{icon_base}/apple-touch-icon.png?v=9" />
  <link rel="apple-touch-icon" sizes="152x152" href="{icon_base}/apple-touch-icon.png?v=9" />
  <link rel="apple-touch-icon-precomposed" sizes="180x180" href="{icon_base}/apple-touch-icon-precomposed.png?v=9" />
  <link rel="icon" type="image/svg+xml" href="{icon_base}/favicon.svg?v=9" />
  <link rel="icon" type="image/png" sizes="192x192" href="{icon_base}/icon-192.png?v=9" />
  <link rel="icon" type="image/png" sizes="64x64" href="{icon_base}/favicon.png?v=9" />
  <link rel="manifest" href="{safe_manifest}" />
  <title>Olirm</title>
  <script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"Olirm","alternateName":"Olirm Voice AI","url":"https://olirm.pages.dev/","applicationCategory":"EducationalApplication","operatingSystem":"Web, iOS, Android, Windows, macOS","inLanguage":["en","ur"],"description":"Olirm is an AI voice guide and past-papers exam tutor for FAST-NUCES students, prioritizing Chiniot-Faisalabad (CFD) campus while supporting Islamabad, Lahore, Karachi, Peshawar, and Multan in Roman Urdu and English.","offers":{{"@type":"Offer","price":"0","priceCurrency":"USD"}}}}</script>
  <style>
    :root,
    body[data-theme="light"] {{
      --bg: #ffffff;
      --bg-glow: radial-gradient(circle at 50% 0%, rgba(37, 99, 235, 0.05), transparent 54%);
      --surface: #f7f8fa;
      --card: #ffffff;
      --pill-bg: #f8fafc;
      --pill-text: #475569;
      --border: #e5e7eb;
      --border-strong: #d1d5db;
      --accent: #0f172a;
      --accent-hover: #1e293b;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(15, 23, 42, 0.16);
      --brand-blue: #2563eb;
      --brand-cyan: #0891b2;
      --cyan: #0891b2;
      --indigo: #6366f1;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #0f172a;
      --muted: #64748b;
      --orb-glow: radial-gradient(circle, rgba(37, 99, 235, 0.10), rgba(14, 165, 233, 0.03) 56%, transparent 72%);
      --hud-ring-color: rgba(37, 99, 235, 0.34);
      --wave-bg: #f8fafc;
      --wave-border: #e2e8f0;
      --input-bg: #ffffff;
      --card-shadow: 0 12px 36px rgba(15, 23, 42, 0.06), 0 1px 3px rgba(15, 23, 42, 0.04);
    }}
    body[data-theme="cosmic"] {{
      --bg: #070815;
      --bg-glow: radial-gradient(circle at 50% 18%, rgba(124, 58, 237, 0.24), transparent 52%),
                 radial-gradient(circle at 82% 82%, rgba(245, 158, 11, 0.10), transparent 46%),
                 radial-gradient(circle at 18% 72%, rgba(6, 182, 212, 0.10), transparent 48%);
      --surface: rgba(15, 20, 42, 0.78);
      --card: rgba(14, 18, 38, 0.86);
      --pill-bg: rgba(24, 30, 58, 0.76);
      --pill-text: #cbd5e1;
      --border: rgba(139, 92, 246, 0.28);
      --border-strong: rgba(167, 139, 250, 0.44);
      --accent: #a855f7;
      --accent-hover: #9333ea;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 28px rgba(139, 92, 246, 0.34);
      --brand-blue: #8b5cf6;
      --brand-cyan: #22d3ee;
      --cyan: #22d3ee;
      --indigo: #818cf8;
      --green: #34d399;
      --amber: #f59e0b;
      --red: #f87171;
      --text: #f8fafc;
      --muted: #a5b4fc;
      --orb-glow: radial-gradient(circle, rgba(139, 92, 246, 0.26), rgba(34, 211, 238, 0.08) 54%, transparent 74%);
      --hud-ring-color: rgba(167, 139, 250, 0.56);
      --wave-bg: rgba(15, 20, 42, 0.72);
      --wave-border: rgba(139, 92, 246, 0.34);
      --input-bg: rgba(15, 23, 42, 0.9);
      --card-shadow: 0 18px 46px rgba(3, 7, 18, 0.65), 0 0 0 1px rgba(139, 92, 246, 0.22);
    }}
    body[data-theme="aurora"] {{
      --bg: #faf7ff;
      --bg-glow: radial-gradient(circle at 18% 12%, rgba(236, 72, 153, 0.14), transparent 46%),
                 radial-gradient(circle at 82% 22%, rgba(56, 189, 248, 0.16), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(139, 92, 246, 0.12), transparent 52%);
      --surface: rgba(255, 255, 255, 0.78);
      --card: rgba(255, 255, 255, 0.88);
      --pill-bg: rgba(255, 255, 255, 0.82);
      --pill-text: #4c1d95;
      --border: rgba(168, 85, 247, 0.22);
      --border-strong: rgba(168, 85, 247, 0.38);
      --accent: #7c3aed;
      --accent-hover: #6d28d9;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(124, 58, 237, 0.24);
      --brand-blue: #ec4899;
      --brand-cyan: #8b5cf6;
      --cyan: #8b5cf6;
      --indigo: #ec4899;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #1e1b4b;
      --muted: #6b5f8a;
      --orb-glow: radial-gradient(circle, rgba(236, 72, 153, 0.16), rgba(139, 92, 246, 0.09) 56%, transparent 74%);
      --hud-ring-color: rgba(192, 38, 211, 0.38);
      --wave-bg: rgba(255, 255, 255, 0.78);
      --wave-border: rgba(168, 85, 247, 0.24);
      --input-bg: rgba(255, 255, 255, 0.94);
      --card-shadow: 0 14px 38px rgba(124, 58, 237, 0.10), 0 1px 3px rgba(124, 58, 237, 0.06);
    }}
    body[data-theme="midnight"] {{
      --bg: #060b14;
      --bg-glow: radial-gradient(circle at 50% 14%, rgba(16, 185, 129, 0.18), transparent 52%),
                 radial-gradient(circle at 80% 78%, rgba(6, 182, 212, 0.12), transparent 46%);
      --surface: rgba(13, 22, 38, 0.84);
      --card: rgba(12, 20, 34, 0.90);
      --pill-bg: rgba(16, 28, 46, 0.85);
      --pill-text: #a7f3d0;
      --border: rgba(16, 185, 129, 0.26);
      --border-strong: rgba(52, 211, 153, 0.44);
      --accent: #10b981;
      --accent-hover: #059669;
      --accent-text: #042f2e;
      --accent-shadow: 0 10px 28px rgba(16, 185, 129, 0.28);
      --brand-blue: #10b981;
      --brand-cyan: #06b6d4;
      --cyan: #06b6d4;
      --indigo: #38bdf8;
      --green: #34d399;
      --amber: #f59e0b;
      --red: #f87171;
      --text: #ecfdf5;
      --muted: #94a3b8;
      --orb-glow: radial-gradient(circle, rgba(16, 185, 129, 0.20), rgba(6, 182, 212, 0.08) 56%, transparent 74%);
      --hud-ring-color: rgba(52, 211, 153, 0.46);
      --wave-bg: rgba(12, 22, 36, 0.78);
      --wave-border: rgba(16, 185, 129, 0.28);
      --input-bg: rgba(15, 23, 42, 0.92);
      --card-shadow: 0 18px 46px rgba(2, 6, 23, 0.72), 0 0 0 1px rgba(16, 185, 129, 0.18);
    }}
    body[data-theme="pink"] {{
      --bg: #fff5f8;
      --bg-glow: radial-gradient(circle at 20% 14%, rgba(244, 114, 182, 0.20), transparent 48%),
                 radial-gradient(circle at 82% 24%, rgba(251, 113, 133, 0.14), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(249, 168, 212, 0.20), transparent 52%);
      --surface: rgba(255, 255, 255, 0.80);
      --card: rgba(255, 255, 255, 0.90);
      --pill-bg: rgba(255, 240, 246, 0.92);
      --pill-text: #9d174d;
      --border: rgba(244, 114, 182, 0.26);
      --border-strong: rgba(236, 72, 153, 0.44);
      --accent: #ec4899;
      --accent-hover: #db2777;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(236, 72, 153, 0.24);
      --brand-blue: #ec4899;
      --brand-cyan: #fb7185;
      --cyan: #f472b6;
      --indigo: #fb7185;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #4a1530;
      --muted: #8b5a73;
      --orb-glow: radial-gradient(circle, rgba(244, 114, 182, 0.22), rgba(251, 113, 133, 0.10) 56%, transparent 74%);
      --hud-ring-color: rgba(236, 72, 153, 0.36);
      --wave-bg: rgba(255, 245, 248, 0.86);
      --wave-border: rgba(244, 114, 182, 0.28);
      --input-bg: rgba(255, 255, 255, 0.96);
      --card-shadow: 0 14px 38px rgba(236, 72, 153, 0.10), 0 1px 3px rgba(236, 72, 153, 0.06);
    }}
    body[data-theme="ocean"] {{
      --bg: #f0f9ff;
      --bg-glow: radial-gradient(circle at 18% 12%, rgba(2, 132, 199, 0.18), transparent 48%),
                 radial-gradient(circle at 82% 24%, rgba(6, 182, 212, 0.16), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(56, 189, 248, 0.16), transparent 52%);
      --surface: rgba(255, 255, 255, 0.80);
      --card: rgba(255, 255, 255, 0.90);
      --pill-bg: rgba(224, 242, 254, 0.88);
      --pill-text: #075985;
      --border: rgba(2, 132, 199, 0.24);
      --border-strong: rgba(2, 132, 199, 0.42);
      --accent: #0284c7;
      --accent-hover: #0369a1;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(2, 132, 199, 0.24);
      --brand-blue: #0284c7;
      --brand-cyan: #06b6d4;
      --cyan: #06b6d4;
      --indigo: #0ea5e9;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #0c4a6e;
      --muted: #4b748f;
      --orb-glow: radial-gradient(circle, rgba(2, 132, 199, 0.20), rgba(6, 182, 212, 0.10) 56%, transparent 74%);
      --hud-ring-color: rgba(2, 132, 199, 0.34);
      --wave-bg: rgba(240, 249, 255, 0.88);
      --wave-border: rgba(2, 132, 199, 0.26);
      --input-bg: rgba(255, 255, 255, 0.96);
      --card-shadow: 0 14px 38px rgba(2, 132, 199, 0.10), 0 1px 3px rgba(2, 132, 199, 0.06);
    }}
    body[data-theme="sunset"] {{
      --bg: #fff7ed;
      --bg-glow: radial-gradient(circle at 20% 14%, rgba(249, 115, 22, 0.20), transparent 48%),
                 radial-gradient(circle at 80% 22%, rgba(251, 113, 133, 0.18), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(253, 186, 116, 0.22), transparent 52%);
      --surface: rgba(255, 255, 255, 0.82);
      --card: rgba(255, 255, 255, 0.92);
      --pill-bg: rgba(255, 237, 213, 0.92);
      --pill-text: #9a3412;
      --border: rgba(249, 115, 22, 0.24);
      --border-strong: rgba(234, 88, 12, 0.42);
      --accent: #f97316;
      --accent-hover: #ea580c;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(249, 115, 22, 0.24);
      --brand-blue: #f97316;
      --brand-cyan: #fb7185;
      --cyan: #fb7185;
      --indigo: #fb923c;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #7c2d12;
      --muted: #9a6347;
      --orb-glow: radial-gradient(circle, rgba(249, 115, 22, 0.22), rgba(251, 113, 133, 0.10) 56%, transparent 74%);
      --hud-ring-color: rgba(249, 115, 22, 0.34);
      --wave-bg: rgba(255, 247, 237, 0.88);
      --wave-border: rgba(249, 115, 22, 0.26);
      --input-bg: rgba(255, 255, 255, 0.96);
      --card-shadow: 0 14px 38px rgba(249, 115, 22, 0.10), 0 1px 3px rgba(249, 115, 22, 0.06);
    }}
    body[data-theme="mint"] {{
      --bg: #f0fdf4;
      --bg-glow: radial-gradient(circle at 20% 14%, rgba(16, 185, 129, 0.18), transparent 48%),
                 radial-gradient(circle at 82% 24%, rgba(20, 184, 166, 0.16), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(110, 231, 183, 0.18), transparent 52%);
      --surface: rgba(255, 255, 255, 0.82);
      --card: rgba(255, 255, 255, 0.92);
      --pill-bg: rgba(220, 252, 231, 0.90);
      --pill-text: #065f46;
      --border: rgba(16, 185, 129, 0.24);
      --border-strong: rgba(5, 150, 105, 0.42);
      --accent: #059669;
      --accent-hover: #047857;
      --accent-text: #ffffff;
      --accent-shadow: 0 10px 26px rgba(5, 150, 105, 0.24);
      --brand-blue: #059669;
      --brand-cyan: #14b8a6;
      --cyan: #14b8a6;
      --indigo: #10b981;
      --green: #059669;
      --amber: #d97706;
      --red: #dc2626;
      --text: #064e3b;
      --muted: #4b7d6c;
      --orb-glow: radial-gradient(circle, rgba(16, 185, 129, 0.20), rgba(20, 184, 166, 0.10) 56%, transparent 74%);
      --hud-ring-color: rgba(5, 150, 105, 0.34);
      --wave-bg: rgba(240, 253, 244, 0.88);
      --wave-border: rgba(16, 185, 129, 0.26);
      --input-bg: rgba(255, 255, 255, 0.96);
      --card-shadow: 0 14px 38px rgba(5, 150, 105, 0.10), 0 1px 3px rgba(5, 150, 105, 0.06);
    }}
    body[data-theme="gold"] {{
      --bg: #0b0a09;
      --bg-glow: radial-gradient(circle at 50% 14%, rgba(234, 179, 8, 0.20), transparent 50%),
                 radial-gradient(circle at 82% 80%, rgba(245, 158, 11, 0.14), transparent 46%);
      --surface: rgba(22, 19, 15, 0.86);
      --card: rgba(20, 17, 13, 0.92);
      --pill-bg: rgba(34, 28, 18, 0.88);
      --pill-text: #fde68a;
      --border: rgba(234, 179, 8, 0.28);
      --border-strong: rgba(250, 204, 21, 0.48);
      --accent: #eab308;
      --accent-hover: #ca8a04;
      --accent-text: #14110b;
      --accent-shadow: 0 10px 28px rgba(234, 179, 8, 0.26);
      --brand-blue: #eab308;
      --brand-cyan: #f59e0b;
      --cyan: #f59e0b;
      --indigo: #facc15;
      --green: #34d399;
      --amber: #f59e0b;
      --red: #f87171;
      --text: #fef9c3;
      --muted: #a89f8b;
      --orb-glow: radial-gradient(circle, rgba(234, 179, 8, 0.22), rgba(245, 158, 11, 0.10) 56%, transparent 74%);
      --hud-ring-color: rgba(250, 204, 21, 0.44);
      --wave-bg: rgba(22, 18, 13, 0.82);
      --wave-border: rgba(234, 179, 8, 0.28);
      --input-bg: rgba(26, 22, 16, 0.94);
      --card-shadow: 0 18px 46px rgba(0, 0, 0, 0.75), 0 0 0 1px rgba(234, 179, 8, 0.20);
    }}
    body[data-theme="wine"] {{
      --bg: #120509;
      --bg-glow: radial-gradient(circle at 20% 14%, rgba(190, 18, 60, 0.28), transparent 48%),
                 radial-gradient(circle at 82% 24%, rgba(159, 18, 57, 0.22), transparent 48%),
                 radial-gradient(circle at 50% 88%, rgba(225, 29, 72, 0.18), transparent 52%);
      --surface: rgba(32, 10, 17, 0.84);
      --card: rgba(28, 9, 15, 0.90);
      --pill-bg: rgba(46, 14, 24, 0.88);
      --pill-text: #fecdd3;
      --border: rgba(225, 29, 72, 0.30);
      --border-strong: rgba(244, 63, 94, 0.48);
      --accent: #be123c;
      --accent-hover: #9f1239;
      --accent-text: #fff1f2;
      --accent-shadow: 0 10px 28px rgba(190, 18, 60, 0.36);
      --brand-blue: #e11d48;
      --brand-cyan: #fb7185;
      --cyan: #fb7185;
      --indigo: #f43f5e;
      --green: #34d399;
      --amber: #f59e0b;
      --red: #fb7185;
      --text: #fff1f2;
      --muted: #d6a4b0;
      --orb-glow: radial-gradient(circle, rgba(225, 29, 72, 0.26), rgba(190, 18, 60, 0.12) 56%, transparent 74%);
      --hud-ring-color: rgba(251, 113, 133, 0.46);
      --wave-bg: rgba(30, 10, 16, 0.82);
      --wave-border: rgba(225, 29, 72, 0.32);
      --input-bg: rgba(34, 11, 18, 0.94);
      --card-shadow: 0 18px 46px rgba(10, 2, 5, 0.78), 0 0 0 1px rgba(225, 29, 72, 0.22);
    }}
    * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
    body.no-theme-transition,
    body.no-theme-transition * {{
      transition: none !important;
    }}
    body {{
      margin: 0;
      min-height: 100dvh;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg-glow), var(--bg);
      color: var(--text);
      display: flex;
      justify-content: center;
      padding: 18px 16px 24px;
      transition: background 0.28s ease, color 0.25s ease;
    }}
    #themeAmbientCanvas {{
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100dvh;
      pointer-events: none;
      z-index: 0;
      display: block;
    }}
    .auth-shell {{
      position: relative;
      z-index: 1;
    }}
    .phone-shell {{
      position: relative;
      z-index: 1;
      width: 100%;
      max-width: 480px;
      min-height: calc(100dvh - 36px);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      padding-left: 52px;
    }}
    .icon-rail {{
      position: fixed;
      top: 0;
      left: 0;
      width: 54px;
      height: 100dvh;
      background: var(--card);
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-between;
      padding: 14px 0 18px;
      z-index: 65;
      backdrop-filter: blur(18px);
    }}
    .rail-top-group,
    .rail-mid-group,
    .rail-bottom-group {{
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      width: 100%;
    }}
    .rail-mid-group {{
      flex: 1;
      justify-content: flex-start;
      padding-top: 20px;
      gap: 12px;
    }}
    .rail-btn {{
      width: 38px;
      height: 38px;
      border-radius: 12px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--muted);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      padding: 0;
      transition: background 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.12s ease;
    }}
    .rail-btn:hover {{
      color: var(--text);
      background: var(--pill-bg);
    }}
    .rail-btn:active {{
      transform: scale(0.94);
    }}
    .rail-btn.active {{
      color: var(--brand-blue);
      background: var(--pill-bg);
      border-color: var(--border-strong);
    }}
    .rail-brand-btn {{
      width: 40px;
      height: 40px;
      border-radius: 12px;
      border: none;
      background: transparent;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      padding: 0;
    }}
    .rail-brand-img {{
      width: 32px;
      height: 32px;
      object-fit: contain;
      display: block;
      background: transparent;
    }}
    .rail-btn.rail-logout {{
      color: var(--red);
    }}
    .drawer-backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.22);
      z-index: 55;
    }}
    .side-drawer {{
      position: fixed;
      top: 0;
      left: 54px;
      width: min(326px, calc(100vw - 54px));
      height: 100dvh;
      background: var(--card);
      border-right: 1px solid var(--border);
      box-shadow: 14px 0 42px rgba(15, 23, 42, 0.16);
      backdrop-filter: blur(20px);
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 16px 14px 24px;
      overflow-y: auto;
      z-index: 62;
    }}
    .chat-toolbar {{
      display: flex;
      gap: 6px;
      align-items: center;
    }}
    .chat-search-input {{
      flex: 1;
      min-width: 0;
      padding: 9px 11px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--input-bg);
      color: var(--text);
      font-size: 13px;
      outline: none;
    }}
    .chat-search-input:focus {{
      border-color: var(--brand-blue);
    }}
    .chat-list {{
      display: flex;
      flex-direction: column;
      gap: 7px;
      flex: 1;
      overflow-y: auto;
      contain: layout style paint;
      overscroll-behavior: contain;
      -webkit-overflow-scrolling: touch;
    }}
    .chat-row {{
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 3px;
      padding: 10px 11px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--pill-bg);
      color: var(--text);
      text-align: left;
      cursor: pointer;
      transition: border-color 0.15s ease;
    }}
    .chat-row-wrap {{
      display: flex;
      align-items: stretch;
      gap: 6px;
      width: 100%;
    }}
    .chat-row-wrap .chat-row {{
      flex: 1;
      min-width: 0;
    }}
    .chat-row-actions {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      flex: 0 0 36px;
    }}
    .chat-save-btn,
    .chat-del-btn {{
      flex: 1 1 0;
      min-height: 28px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--pill-bg);
      cursor: pointer;
      font-size: 13px;
      transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }}
    .chat-save-btn {{
      color: var(--brand-blue);
    }}
    .chat-save-btn:hover {{
      border-color: var(--brand-blue);
      background: rgba(26, 78, 216, 0.08);
    }}
    .chat-save-btn.is-saved {{
      border-color: #059669;
      background: rgba(5, 150, 105, 0.12);
      color: #059669;
    }}
    .chat-del-btn {{
      color: var(--red);
    }}
    .chat-del-btn:hover {{
      border-color: var(--red);
      background: rgba(220, 38, 38, 0.08);
    }}
    .chat-thread-actions {{
      display: flex;
      align-items: center;
      gap: 6px;
      flex-shrink: 0;
    }}
    .chat-thread-save-btn {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 5px 9px;
      background: var(--pill-bg);
      color: var(--brand-blue);
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }}
    .chat-thread-save-btn:hover {{
      border-color: var(--brand-blue);
      background: rgba(26, 78, 216, 0.08);
    }}
    .chat-thread-save-btn.is-saved {{
      border-color: #059669;
      background: rgba(5, 150, 105, 0.12);
      color: #059669;
    }}
    .chat-thread-del-btn {{
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 5px 9px;
      background: var(--pill-bg);
      color: var(--red);
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
    }}
    .chat-row:hover {{
      border-color: var(--brand-blue);
    }}
    .chat-row-title {{
      width: 100%;
      font-size: 12.5px;
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .chat-row-preview {{
      width: 100%;
      font-size: 11.5px;
      color: var(--muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .chat-row-meta {{
      font-size: 10px;
      color: var(--muted);
    }}
    .chat-empty {{
      font-size: 12.5px;
      color: var(--muted);
      text-align: center;
      padding: 24px 10px;
      line-height: 1.5;
    }}
    .chat-thread-head {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }}
    .chat-back-btn {{
      border: 1px solid var(--border);
      background: var(--pill-bg);
      color: var(--text);
      border-radius: 8px;
      padding: 5px 9px;
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      flex-shrink: 0;
    }}
    .chat-thread-title {{
      flex: 1;
      min-width: 0;
      font-size: 12.5px;
      font-weight: 700;
      color: var(--text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .chat-bubbles {{
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex: 1;
      overflow-y: auto;
      padding: 6px 0;
    }}
    .chat-bubble {{
      max-width: 90%;
      padding: 9px 11px;
      border-radius: 13px;
      font-size: 12.5px;
      line-height: 1.45;
      word-break: break-word;
    }}
    .chat-bubble.user {{
      align-self: flex-end;
      background: var(--accent);
      color: var(--accent-text);
      border-bottom-right-radius: 4px;
    }}
    .chat-bubble.assistant {{
      align-self: flex-start;
      background: var(--pill-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-bottom-left-radius: 4px;
    }}
    .chat-bubble-meta {{
      font-size: 9.5px;
      opacity: 0.72;
      margin-top: 3px;
    }}
    .drawer-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 2px 2px 10px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.72);
      position: static;
      top: auto;
      background: transparent;
      flex-shrink: 0;
      z-index: 2;
    }}
    .drawer-title {{
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 2px;
      color: var(--text);
    }}
    .drawer-close-btn {{
      width: 32px;
      height: 32px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--pill-bg);
      color: var(--text);
      font-size: 20px;
      line-height: 1;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }}
    .drawer-design-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px;
    }}
    .top-bar {{
      position: relative;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 2px 4px;
      z-index: 30;
    }}
    .brand {{
      font-weight: 800;
      letter-spacing: 2.4px;
      font-size: 13px;
      color: var(--text);
    }}
    .top-pills {{
      display: flex;
      gap: 6px;
      align-items: center;
      flex-wrap: nowrap;
      justify-content: flex-end;
    }}
    .timer-pill {{
      font-size: 10.5px;
      font-weight: 600;
      color: var(--pill-text);
      background: var(--pill-bg);
      border: 1px solid var(--border);
      padding: 4px 8px;
      border-radius: 999px;
      backdrop-filter: blur(10px);
      white-space: nowrap;
    }}
    .design-option {{
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 4px;
      padding: 9px 10px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--pill-bg);
      color: var(--text);
      cursor: pointer;
      text-align: left;
      transition: border-color 0.18s ease, transform 0.14s ease, box-shadow 0.18s ease;
    }}
    .design-option:hover {{
      border-color: var(--border-strong);
    }}
    .design-option.active {{
      border-color: var(--brand-blue);
      box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.22);
    }}
    .design-opt-head {{
      display: flex;
      align-items: center;
      gap: 6px;
      width: 100%;
    }}
    .design-opt-orb {{
      width: 14px;
      height: 14px;
      border-radius: 50%;
      flex-shrink: 0;
      border: 1px solid rgba(148, 163, 184, 0.4);
    }}
    .design-opt-name {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--text);
    }}
    .design-opt-sub {{
      font-size: 10px;
      color: var(--muted);
    }}
    .caller-stage {{
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      gap: 10px;
    }}
    .orb-3d-wrap {{
      position: relative;
      width: 218px;
      height: 218px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--orb-glow);
      cursor: grab;
      touch-action: none;
    }}
    .orb-hud-ring {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      color: var(--hud-ring-color);
      pointer-events: none;
      transform-origin: center;
      transition: transform 0.08s linear, opacity 0.25s ease;
    }}
    #nuvosCall3dCanvas {{
      position: relative;
      z-index: 2;
      width: 204px;
      height: 204px;
      display: block;
    }}
    .caller-title {{
      font-size: 24px;
      font-weight: 700;
      margin: 0;
      letter-spacing: 0.5px;
      color: var(--text);
    }}
    .status-sub {{
      font-size: 13px;
      color: var(--muted);
      margin: 0;
      max-width: 92%;
      line-height: 1.4;
      transition: color 0.18s ease;
    }}
    .status-sub[data-state="listening"],
    .status-sub[data-state="thinking"],
    .status-sub[data-state="speaking"],
    .status-sub[data-state="muted"] {{
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 0.4px;
    }}
    .status-sub[data-state="listening"] {{ color: var(--green); }}
    .status-sub[data-state="thinking"] {{ color: var(--amber); animation: nuvosThinkPulse 1.1s ease-in-out infinite; }}
    .status-sub[data-state="speaking"] {{ color: var(--brand-blue); }}
    .status-sub[data-state="muted"] {{ color: var(--amber); }}
    @keyframes nuvosThinkPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    .wave-wrap {{
      width: 100%;
      max-width: 312px;
      height: 46px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 4px 12px;
      border-radius: 999px;
      background: var(--wave-bg);
      border: 1px solid var(--wave-border);
      backdrop-filter: blur(10px);
    }}
    #voiceWaveCanvas {{
      width: 100%;
      height: 36px;
      display: block;
    }}
    .action-launch-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      margin-top: 4px;
      padding: 9px 14px;
      border-radius: 999px;
      background: var(--accent);
      color: var(--accent-text);
      font-size: 12.5px;
      font-weight: 700;
      text-decoration: none;
      border: none;
      cursor: pointer;
    }}
    .controls {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .btn-row {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
    }}
    .btn-row.has-cam {{
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 6px;
    }}
    button.ctrl {{
      border: none;
      border-radius: 999px;
      padding: 14px 8px;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
      color: #ffffff;
      white-space: nowrap;
    }}
    .btn-row.has-cam button.ctrl {{
      padding: 13px 4px;
      font-size: 12px;
    }}
    button.cam-btn {{
      background: var(--pill-bg);
      color: var(--text);
      border: 1px solid var(--border);
    }}
    button.cam-btn.on {{
      background: var(--brand-blue);
      color: #ffffff;
      border-color: var(--brand-blue);
    }}
    .cam-preview-wrap {{
      position: relative;
      align-self: center;
      width: 152px;
      height: 108px;
      border-radius: 16px;
      overflow: hidden;
      border: 1.5px solid var(--border-strong);
      background: #0f172a;
      box-shadow: var(--card-shadow);
      margin-bottom: 4px;
    }}
    #camPreviewVideo {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}
    .cam-flip-btn {{
      position: absolute;
      right: 6px;
      bottom: 6px;
      border: 1px solid rgba(255, 255, 255, 0.35);
      border-radius: 999px;
      background: rgba(15, 23, 42, 0.72);
      color: #ffffff;
      font-size: 10.5px;
      font-weight: 700;
      padding: 3px 8px;
      cursor: pointer;
    }}
    .account-popover {{
      position: absolute;
      top: 38px;
      right: 4px;
      width: min(326px, calc(100vw - 36px));
      max-height: 72dvh;
      overflow-y: auto;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 12px;
      box-shadow: var(--card-shadow);
      backdrop-filter: blur(18px);
      display: flex;
      flex-direction: column;
      gap: 12px;
      z-index: 52;
    }}
    .acc-sec {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      padding-top: 8px;
      border-top: 1px solid var(--border);
    }}
    .acc-sec:first-child {{
      padding-top: 0;
      border-top: none;
    }}
    .acc-label {{
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.6px;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .acc-chips {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px;
    }}
    .acc-chips.three {{
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }}
    .acc-chip {{
      border: 1px solid var(--border);
      background: var(--pill-bg);
      color: var(--text);
      border-radius: 10px;
      padding: 7px 6px;
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      white-space: nowrap;
    }}
    .acc-chip.active {{
      border-color: var(--brand-blue);
      background: var(--accent);
      color: var(--accent-text);
    }}
    .acc-input {{
      width: 100%;
      padding: 8px 10px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--input-bg);
      color: var(--text);
      font-size: 12.5px;
    }}
    .acc-action-btn {{
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 8px 10px;
      background: var(--accent);
      color: var(--accent-text);
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }}
    .acc-logout-btn {{
      border: 1px solid var(--border-strong);
      border-radius: 10px;
      padding: 9px 10px;
      background: var(--pill-bg);
      color: var(--text);
      font-size: 12.5px;
      font-weight: 700;
      cursor: pointer;
      width: 100%;
    }}
    .acc-logout-btn:hover {{
      border-color: var(--brand-blue);
    }}
    .acc-danger-btn {{
      border: 1px solid var(--red);
      border-radius: 10px;
      padding: 8px 10px;
      background: transparent;
      color: var(--red);
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }}
    .acc-msg {{
      font-size: 11.5px;
      color: var(--muted);
      line-height: 1.35;
    }}
    .acc-msg.ok {{ color: var(--green); }}
    .acc-msg.err {{ color: var(--red); }}
    button.answer {{
      background: var(--accent);
      color: var(--accent-text);
      box-shadow: var(--accent-shadow);
      width: 100%;
      font-size: 15.5px;
      transition: background 0.18s ease, transform 0.14s ease, box-shadow 0.2s ease;
    }}
    button.answer:hover {{
      background: var(--accent-hover);
    }}
    button.mute {{
      background: var(--pill-bg);
      border: 1px solid var(--border-strong);
      color: var(--text);
    }}
    button.mute.on {{
      background: #fef3c7;
      border-color: #f59e0b;
      color: #92400e;
    }}
    button.interrupt {{
      background: var(--pill-bg);
      border: 1px solid var(--border-strong);
      color: var(--text);
    }}
    button.hangup {{
      background: #dc2626;
      color: #ffffff;
      box-shadow: 0 6px 18px rgba(220, 38, 38, 0.22);
    }}
    .logout-pill {{
      cursor: pointer;
      background: var(--pill-bg);
      color: var(--red);
      border-color: rgba(248, 113, 113, 0.35);
      transition: all 0.2s ease;
    }}
    .logout-pill:hover {{
      border-color: #f87171;
      background: rgba(254, 226, 226, 0.16);
    }}
    /* ===== Olirm Playful 3D Studio Login Theme (scoped to .auth-shell) ===== */
    .auth-shell {{
      position: fixed;
      inset: 0;
      z-index: 50;
      width: 100%;
      min-height: 100dvh;
      overflow-y: auto;
      overflow-x: hidden;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      padding: 18px 20px 24px;
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #161412;
      background:
        radial-gradient(circle at 50% 34%, rgba(255, 255, 255, 0.24) 0%, rgba(255, 255, 255, 0) 56%),
        #78c4f4;
    }}
    .auth-shell::after {{
      content: "";
      position: fixed;
      inset: 0;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0) 38%, rgba(0, 0, 0, 0.04) 100%);
      pointer-events: none;
      z-index: 0;
    }}
    .auth-backdrop-word {{
      position: fixed;
      inset: 0;
      display: flex;
      align-items: flex-start;
      justify-content: center;
      padding-top: clamp(82px, 11.5vh, 128px);
      gap: 0.04em;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 700;
      font-size: clamp(3.2rem, 10.5vw, 8.6rem);
      letter-spacing: -0.025em;
      line-height: 0.95;
      white-space: nowrap;
      color: rgba(255, 255, 255, 0.42);
      pointer-events: none;
      user-select: none;
      z-index: 0;
    }}
    .auth-type-caret {{
      display: inline-block;
      width: 0.075em;
      height: 0.8em;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.62);
      animation: olirmCaretBlink 0.9s steps(1, end) infinite;
      flex-shrink: 0;
    }}
    .auth-type-caret.is-typing {{
      animation: none;
      opacity: 1;
    }}
    @keyframes olirmCaretBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .auth-topbar {{
      position: relative;
      z-index: 10;
      width: 100%;
      max-width: 760px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 7px 8px 7px 20px;
      gap: 12px;
      border-radius: 999px;
      background: rgba(253, 251, 247, 0.94);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(255, 255, 255, 0.9);
      box-shadow:
        0 12px 32px rgba(18, 22, 32, 0.12),
        0 2px 6px rgba(18, 22, 32, 0.06),
        inset 0 1px 0 rgba(255, 255, 255, 0.95);
    }}
    .auth-left-nav {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .brand-link {{
      display: inline-flex;
      align-items: center;
      gap: 9px;
      text-decoration: none;
      color: #181412;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 700;
      letter-spacing: -0.02em;
      font-size: 1.32rem;
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .brand-link:hover {{
      transform: scale(1.04);
    }}
    .auth-back-pill {{
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 9px 20px;
      border-radius: 999px;
      text-decoration: none;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 600;
      font-size: 0.92rem;
      color: #ffffff;
      white-space: nowrap;
      background: linear-gradient(180deg, #4b7cf5 0%, #1a4ed8 55%, #103299 100%);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.48),
        inset 0 -3px 5px rgba(0, 0, 0, 0.28),
        0 5px 14px rgba(26, 78, 216, 0.34);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .auth-back-pill::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 12%;
      right: 12%;
      height: 38%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.45) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
    }}
    .auth-back-pill:hover {{
      transform: translateY(-1px) scale(1.03);
    }}
    .auth-stage {{
      position: relative;
      z-index: 4;
      flex: 1;
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: clamp(84px, 12vh, 116px) 0 10px;
    }}
    .auth-mascot-wrap {{
      position: relative;
      z-index: 6;
      margin-bottom: -24px;
      filter: drop-shadow(0 12px 18px rgba(10, 32, 86, 0.22));
      animation: olirmFloat 3.4s ease-in-out infinite;
      transition: transform 0.32s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.2s ease;
      will-change: transform;
    }}
    .auth-mascot-wrap.is-swapping {{
      opacity: 0.72;
      scale: 0.84 1.12;
      translate: 0 -6px;
    }}
    #authMascotCanvas {{
      width: 112px;
      height: 96px;
      display: block;
    }}
    @keyframes olirmFloat {{
      0%, 100% {{ transform: translateY(0); }}
      50% {{ transform: translateY(-7px); }}
    }}
    .auth-card {{
      position: relative;
      z-index: 5;
      width: 100%;
      max-width: 440px;
      background: #fdfbf7;
      border: 2px solid rgba(255, 255, 255, 0.96);
      border-radius: 32px;
      padding: 36px 28px 26px;
      box-shadow:
        0 26px 60px rgba(14, 34, 72, 0.18),
        0 6px 16px rgba(14, 34, 72, 0.08),
        inset 0 1px 0 #ffffff;
    }}
    .auth-checking {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 12px;
      padding: 36px 12px;
      color: rgba(22, 20, 18, 0.68);
      font-size: 14px;
      font-weight: 600;
    }}
    .auth-spinner {{
      width: 32px;
      height: 32px;
      border-radius: 50%;
      border: 3px solid #dbeafe;
      border-top-color: #1a4ed8;
      animation: nuvosSpin 0.8s linear infinite;
    }}
    @keyframes nuvosSpin {{
      to {{ transform: rotate(360deg); }}
    }}
    .auth-title {{
      margin: 0 0 6px;
      text-align: center;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 1.85rem;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: #161412;
      line-height: 1.1;
    }}
    .auth-subtitle {{
      margin: 0 0 20px;
      text-align: center;
      font-size: 0.92rem;
      line-height: 1.48;
      color: rgba(22, 20, 18, 0.66);
      font-weight: 500;
    }}
    .social-stack {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .social-btn {{
      width: 100%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      padding: 12px 16px;
      border-radius: 999px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.96rem;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), background 0.18s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }}
    .social-btn:hover {{
      transform: translateY(-1px);
    }}
    .social-btn:active {{
      transform: scale(0.98);
    }}
    .social-btn.google {{
      background: #ffffff;
      color: #161412;
      border: 1.5px solid rgba(22, 20, 18, 0.14);
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
    }}
    .social-btn.google:hover {{
      border-color: #1a4ed8;
      box-shadow: 0 6px 16px rgba(26, 78, 216, 0.12);
    }}
    .social-btn.apple {{
      background: #18161b;
      color: #ffffff;
      border: 1.5px solid #18161b;
    }}
    .social-btn.apple:hover {{
      background: #27242c;
    }}
    .auth-divider {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 18px 0 16px;
      color: rgba(22, 20, 18, 0.48);
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    .auth-divider::before,
    .auth-divider::after {{
      content: "";
      flex: 1;
      height: 1px;
      background: rgba(22, 20, 18, 0.11);
    }}
    .auth-form {{
      display: flex;
      flex-direction: column;
      gap: 13px;
    }}
    .field-group {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      text-align: left;
    }}
    .field-label {{
      font-size: 0.8rem;
      font-weight: 700;
      color: rgba(22, 20, 18, 0.72);
      padding-left: 4px;
    }}
    .field-input {{
      width: 100%;
      padding: 12px 16px;
      border-radius: 16px;
      border: 1.5px solid rgba(22, 20, 18, 0.14);
      background: #ffffff;
      color: #161412;
      font-size: 0.96rem;
      font-weight: 500;
      outline: none;
      transition: border-color 0.18s ease, box-shadow 0.18s ease;
    }}
    .field-input:focus {{
      border-color: #1a4ed8;
      box-shadow: 0 0 0 4px rgba(26, 78, 216, 0.14);
    }}
    .pw-wrap {{
      position: relative;
      display: flex;
      align-items: center;
    }}
    .pw-wrap .field-input {{
      padding-right: 62px;
    }}
    .pw-toggle {{
      position: absolute;
      right: 10px;
      background: transparent;
      border: none;
      color: rgba(22, 20, 18, 0.56);
      font-size: 0.76rem;
      font-weight: 700;
      cursor: pointer;
      padding: 6px 8px;
      border-radius: 999px;
    }}
    .pw-toggle:hover {{
      background: rgba(22, 20, 18, 0.06);
      color: #161412;
    }}
    .field-hint {{
      font-size: 11.5px;
      color: rgba(22, 20, 18, 0.6);
    }}
    .pw-rules {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 4px 10px;
      margin-top: 2px;
      padding-left: 4px;
    }}
    .pw-rule {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 11.5px;
      color: rgba(22, 20, 18, 0.56);
      transition: color 0.16s ease;
    }}
    .pw-rule::before {{
      content: "";
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: rgba(22, 20, 18, 0.22);
      flex-shrink: 0;
      transition: background 0.16s ease;
    }}
    .pw-rule.met {{
      color: #047857;
      font-weight: 700;
    }}
    .pw-rule.met::before {{
      background: #059669;
    }}
    .auth-msg {{
      border-radius: 14px;
      padding: 10px 14px;
      font-size: 0.84rem;
      font-weight: 600;
      line-height: 1.4;
      text-align: left;
    }}
    .auth-msg.error {{
      background: #fef2f2;
      border: 1.5px solid #fecaca;
      color: #b91c1c;
    }}
    .auth-msg.info {{
      background: #e0f2fe;
      border: 1.5px solid #7dd3fc;
      color: #0369a1;
    }}
    .auth-submit {{
      position: relative;
      width: 100%;
      margin-top: 4px;
      border: none;
      border-radius: 999px;
      padding: 14px 20px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 1.04rem;
      font-weight: 600;
      letter-spacing: 0.01em;
      cursor: pointer;
      color: #ffffff;
      background: linear-gradient(180deg, #4b7cf5 0%, #1a4ed8 55%, #103299 100%);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.48),
        inset 0 -3px 6px rgba(0, 0, 0, 0.28),
        0 8px 20px rgba(26, 78, 216, 0.36);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.2s ease, box-shadow 0.2s ease;
    }}
    .auth-submit::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 8%;
      right: 8%;
      height: 36%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
    }}
    .auth-submit:hover {{
      transform: translateY(-1px) scale(1.015);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.52),
        inset 0 -3px 6px rgba(0, 0, 0, 0.28),
        0 10px 24px rgba(26, 78, 216, 0.44);
    }}
    .auth-submit:active {{
      transform: translateY(1px) scale(0.985);
    }}
    .auth-submit:disabled {{
      opacity: 0.6;
      cursor: not-allowed;
      transform: none;
    }}
    .auth-footer {{
      margin-top: 14px;
      text-align: center;
      font-size: 0.86rem;
      font-weight: 500;
      color: rgba(22, 20, 18, 0.64);
    }}
    .auth-link-btn {{
      background: none;
      border: none;
      padding: 0 2px;
      color: #161412;
      font-size: 0.86rem;
      font-weight: 700;
      cursor: pointer;
      text-decoration: underline;
      text-underline-offset: 3px;
    }}
    .auth-footnote {{
      position: relative;
      z-index: 4;
      text-align: center;
      font-size: 0.8rem;
      font-weight: 600;
      color: rgba(22, 20, 18, 0.7);
      padding-bottom: 4px;
    }}
    .auth-footnote a {{
      color: #161412;
      text-decoration: underline;
      text-underline-offset: 2px;
    }}
    @media (max-width: 520px) {{
      .auth-topbar {{ padding: 6px 6px 6px 16px; }}
      .auth-back-pill {{ padding: 8px 14px; font-size: 0.82rem; }}
      .auth-card {{ padding: 34px 20px 22px; border-radius: 26px; }}
    }}

    /* ===== Olirm Playful 3D Studio Voice Caller Theme (All 10 Themes + #appShell) ===== */
    :root,
    body[data-theme="light"] {{
      --bg: #78c4f4;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --surface: rgba(253, 251, 247, 0.90);
      --card: rgba(253, 251, 247, 0.96);
      --pill-bg: rgba(255, 255, 255, 0.92);
      --pill-text: #161412;
      --border: rgba(22, 20, 18, 0.10);
      --border-strong: rgba(22, 20, 18, 0.18);
      --accent: #1a4ed8;
      --accent-dark: #103299;
      --accent-hover: #1e40af;
      --accent-text: #ffffff;
      --accent-glow: rgba(26, 78, 216, 0.36);
      --accent-shadow: 0 10px 26px rgba(26, 78, 216, 0.34);
      --brand-blue: #1a4ed8;
      --brand-cyan: #0284c7;
      --text: #161412;
      --muted: rgba(22, 20, 18, 0.68);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.28), transparent 64%);
      --hud-ring-color: rgba(255, 255, 255, 0.58);
      --wave-bg: rgba(253, 251, 247, 0.92);
      --wave-border: rgba(255, 255, 255, 0.96);
      --input-bg: #ffffff;
      --card-shadow: 0 22px 54px rgba(14, 34, 72, 0.16), 0 4px 12px rgba(14, 34, 72, 0.08);
    }}
    body[data-theme="sunset"] {{
      --bg: #eba834; --accent: #a83b14; --accent-dark: #702409; --accent-hover: #9a3412;
      --accent-glow: rgba(168, 59, 20, 0.36); --accent-shadow: 0 10px 26px rgba(168, 59, 20, 0.34);
      --brand-blue: #d97706; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.20), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(84, 38, 6, 0.16), 0 4px 12px rgba(84, 38, 6, 0.08);
    }}
    body[data-theme="mint"] {{
      --bg: #88e224; --accent: #15803d; --accent-dark: #0c4f24; --accent-hover: #166534;
      --accent-glow: rgba(21, 128, 61, 0.34); --accent-shadow: 0 10px 26px rgba(21, 128, 61, 0.32);
      --brand-blue: #16a34a; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(18, 62, 12, 0.14), 0 4px 12px rgba(18, 62, 12, 0.08);
    }}
    body[data-theme="aurora"] {{
      --bg: #a37cf2; --accent: #4c1d95; --accent-dark: #2d0f5e; --accent-hover: #5b21b6;
      --accent-glow: rgba(76, 29, 149, 0.36); --accent-shadow: 0 10px 26px rgba(76, 29, 149, 0.34);
      --brand-blue: #6d28d9; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(42, 14, 92, 0.16), 0 4px 12px rgba(42, 14, 92, 0.08);
    }}
    body[data-theme="pink"],
    body[data-theme="wine"] {{
      --bg: #f48a9b; --accent: #be123c; --accent-dark: #7f0b27; --accent-hover: #9f1239;
      --accent-glow: rgba(190, 18, 60, 0.36); --accent-shadow: 0 10px 26px rgba(190, 18, 60, 0.34);
      --brand-blue: #e11d48; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --accent-text: #ffffff;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(112, 16, 42, 0.16), 0 4px 12px rgba(112, 16, 42, 0.08);
    }}
    body[data-theme="ocean"] {{
      --bg: #5dd6b8; --accent: #0f766e; --accent-dark: #084c47; --accent-hover: #115e59;
      --accent-glow: rgba(15, 118, 110, 0.34); --accent-shadow: 0 10px 26px rgba(15, 118, 110, 0.32);
      --brand-blue: #0d9488; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(8, 66, 60, 0.15), 0 4px 12px rgba(8, 66, 60, 0.08);
    }}
    body[data-theme="gold"] {{
      --bg: #f2be42; --accent: #9a3412; --accent-dark: #6b2108; --accent-hover: #7c2d12;
      --accent-glow: rgba(154, 52, 18, 0.34); --accent-shadow: 0 10px 26px rgba(154, 52, 18, 0.32);
      --accent-text: #ffffff; --brand-blue: #b45309; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(86, 46, 6, 0.15), 0 4px 12px rgba(86, 46, 6, 0.08);
    }}
    body[data-theme="cosmic"] {{
      --bg: #9f7aea; --accent: #5b21b6; --accent-dark: #3b0764; --accent-hover: #4c1d95;
      --accent-glow: rgba(91, 33, 182, 0.36); --accent-shadow: 0 10px 26px rgba(91, 33, 182, 0.34);
      --brand-blue: #6d28d9; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(48, 16, 98, 0.16), 0 4px 12px rgba(48, 16, 98, 0.08);
    }}
    body[data-theme="midnight"] {{
      --bg: #4fd1a5; --accent: #047857; --accent-dark: #064e3b; --accent-hover: #065f46;
      --accent-glow: rgba(4, 120, 87, 0.34); --accent-shadow: 0 10px 26px rgba(4, 120, 87, 0.32);
      --brand-blue: #059669; --text: #161412; --muted: rgba(22, 20, 18, 0.68); --pill-text: #161412;
      --bg-glow: radial-gradient(circle at 50% 38%, rgba(255, 255, 255, 0.22), transparent 56%);
      --card: rgba(253, 251, 247, 0.96); --surface: rgba(253, 251, 247, 0.90); --pill-bg: rgba(255, 255, 255, 0.92);
      --border: rgba(22, 20, 18, 0.10); --border-strong: rgba(22, 20, 18, 0.18); --input-bg: #ffffff;
      --wave-bg: rgba(253, 251, 247, 0.92); --wave-border: rgba(255, 255, 255, 0.96);
      --orb-glow: radial-gradient(circle, rgba(255, 255, 255, 0.26), transparent 64%);
      --card-shadow: 0 22px 54px rgba(6, 62, 48, 0.15), 0 4px 12px rgba(6, 62, 48, 0.08);
    }}

    body.no-theme-transition,
    body.no-theme-transition * {{
      transition: none !important;
    }}
    body {{
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg-glow), var(--bg);
      color: var(--text);
      padding: 18px 20px 28px;
      transition: background-color 0.5s cubic-bezier(0.22, 1, 0.36, 1), color 0.25s ease;
      overflow-x: hidden;
    }}
    #themeAmbientCanvas {{
      opacity: 0.64;
      pointer-events: none;
    }}
    .phone-shell {{
      max-width: 1120px;
      min-height: calc(100dvh - 46px);
      padding-left: 0;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
    }}

    /* Floating Cream Vertical Pill Rail */
    .icon-rail {{
      position: fixed;
      top: 50%;
      left: 16px;
      transform: translateY(-50%);
      width: auto;
      height: auto;
      border-radius: 999px;
      padding: 10px 8px;
      background: rgba(253, 251, 247, 0.95);
      border: 1.5px solid rgba(255, 255, 255, 0.96);
      box-shadow: 0 18px 42px rgba(14, 34, 72, 0.16), 0 3px 8px rgba(14, 34, 72, 0.08);
      gap: 6px;
      z-index: 65;
    }}
    .rail-mid-group {{
      padding-top: 4px;
      padding-bottom: 4px;
      gap: 6px;
    }}
    .rail-brand-btn {{
      width: 40px;
      height: 40px;
      border-radius: 50%;
      border: none;
      background: rgba(22, 20, 18, 0.05);
      display: grid;
      place-items: center;
      cursor: pointer;
      padding: 0;
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .rail-brand-btn:hover {{ transform: scale(1.08); }}
    .rail-brand-img {{ width: 24px; height: 24px; object-fit: contain; display: block; }}
    .rail-btn {{
      width: 40px;
      height: 40px;
      border-radius: 50%;
      color: #161412;
      background: transparent;
      border: none;
      cursor: pointer;
      display: grid;
      place-items: center;
      transition: background-color 0.18s ease, color 0.18s ease, transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .rail-btn:hover {{
      background: rgba(22, 20, 18, 0.08);
      transform: scale(1.08);
    }}
    .rail-btn.active {{
      background: var(--accent);
      color: #ffffff;
      box-shadow: 0 6px 14px var(--accent-glow);
    }}
    .rail-btn.rail-logout {{ color: #dc2626; }}
    .rail-btn.rail-logout:hover {{ background: rgba(220, 38, 38, 0.1); }}

    /* Floating Cream Pill Top Bar */
    .top-bar {{
      width: 100%;
      max-width: min(640px, calc(100vw - 160px));
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 8px 9px 8px 22px;
      border-radius: 999px;
      background: rgba(253, 251, 247, 0.95);
      border: 1.5px solid rgba(255, 255, 255, 0.96);
      box-shadow: 0 12px 32px rgba(18, 22, 32, 0.12), 0 2px 6px rgba(18, 22, 32, 0.06);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      position: relative;
      z-index: 20;
    }}
    .brand {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 700;
      font-size: 1.32rem;
      letter-spacing: -0.02em;
      color: #161412;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }}
    .top-pills {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .top-mode-chip {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.8rem;
      font-weight: 600;
      padding: 5px 12px;
      border-radius: 999px;
      background: rgba(22, 20, 18, 0.07);
      color: #161412;
    }}
    .timer-pill {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.82rem;
      font-weight: 700;
      padding: 5px 12px;
      border-radius: 999px;
      background: #18161b;
      color: #ffffff;
    }}
    .top-home-pill {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 8px 16px;
      border-radius: 999px;
      text-decoration: none;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 600;
      font-size: 0.86rem;
      color: #ffffff;
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 82%, #ffffff) 0%, var(--accent) 55%, var(--accent-dark) 100%);
      box-shadow: inset 0 2px 3px rgba(255, 255, 255, 0.45), inset 0 -2px 4px rgba(0, 0, 0, 0.24), 0 4px 12px var(--accent-glow);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
      white-space: nowrap;
    }}
    .top-home-pill:hover {{ transform: scale(1.04); }}

    /* Floating Cream Rounded Side Drawer */
    .side-drawer {{
      top: 16px;
      bottom: 16px;
      left: 84px;
      height: auto;
      width: min(336px, calc(100vw - 102px));
      border-radius: 28px;
      background: #fdfbf7;
      border: 2px solid rgba(255, 255, 255, 0.96);
      box-shadow: 0 28px 66px rgba(14, 34, 72, 0.22);
      padding: 20px 18px;
      color: #161412;
      z-index: 70;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .drawer-title {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 1rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      color: #161412;
    }}
    .drawer-close-btn {{
      width: 32px;
      height: 32px;
      border-radius: 50%;
      background: rgba(22, 20, 18, 0.07);
      border: none;
      color: #161412;
      font-size: 1.2rem;
      cursor: pointer;
    }}
    .acc-chip, .design-option {{
      border-radius: 16px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
    }}
    .design-option {{
      background: #ffffff;
      border: 1.5px solid rgba(22, 20, 18, 0.1);
      padding: 10px 12px;
    }}
    .design-option.active {{
      border-color: #161412;
      box-shadow: 0 8px 18px rgba(15, 23, 42, 0.12);
    }}
    .acc-chip.active {{
      background: var(--accent);
      color: #ffffff;
      border-color: var(--accent);
    }}
    /* Full-Height Scrollable Agent Showcase Cards (Theme / Voice / Call Mode) */
    .drawer-full-panel {{
      display: flex;
      flex-direction: column;
      flex: 1;
      min-height: 0;
      gap: 10px;
      overflow: hidden;
    }}
    .drawer-full-panel .acc-sec {{
      display: flex;
      flex-direction: column;
      flex: 1;
      min-height: 0;
      border-top: none;
      padding-top: 0;
      margin-top: 0;
    }}
    .drawer-card-scroll {{
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 14px;
      padding: 2px 6px 14px 2px;
      scrollbar-width: thin;
      scrollbar-color: rgba(22, 20, 18, 0.22) transparent;
      contain: layout style paint;
      overscroll-behavior: contain;
      -webkit-overflow-scrolling: touch;
    }}
    .drawer-card-scroll::-webkit-scrollbar {{
      width: 6px;
    }}
    .drawer-card-scroll::-webkit-scrollbar-thumb {{
      background: rgba(22, 20, 18, 0.2);
      border-radius: 999px;
    }}
    .drawer-card-scroll::-webkit-scrollbar-track {{
      background: transparent;
    }}
    .drawer-card-scroll > .acc-sec {{
      flex: 0 0 auto;
    }}
    .drawer-design-grid.drawer-card-scroll,
    .acc-chips.drawer-card-scroll,
    .acc-chips.three.drawer-card-scroll {{
      display: flex;
      flex-direction: column;
      grid-template-columns: none;
      gap: 14px;
    }}
    .design-option.showcase-card,
    .acc-chip.showcase-card {{
      width: 100%;
      flex-shrink: 0;
      display: flex;
      flex-direction: column;
      align-items: stretch;
      justify-content: flex-start;
      padding: 0;
      gap: 0;
      overflow: hidden;
      border-radius: 22px;
      border: 2px solid rgba(22, 20, 18, 0.10);
      background: #ffffff;
      color: #161412;
      text-align: left;
      cursor: pointer;
      box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.18s ease;
    }}
    .design-option.showcase-card:hover,
    .acc-chip.showcase-card:hover {{
      transform: translateY(-2px);
      border-color: rgba(22, 20, 18, 0.28);
      box-shadow: 0 14px 28px rgba(15, 23, 42, 0.12);
    }}
    .design-option.showcase-card.active,
    .acc-chip.showcase-card.active {{
      border-color: #161412;
      background: #ffffff;
      color: #161412;
      box-shadow: 0 14px 30px rgba(15, 23, 42, 0.18), 0 0 0 2px rgba(22, 20, 18, 0.10);
    }}
    .showcase-stage {{
      position: relative;
      width: 100%;
      height: 126px;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }}
    .showcase-stage[data-stage="light"],
    .showcase-stage[data-stage="assistant"] {{
      background: radial-gradient(circle at 50% 42%, #b5e3ff 0%, #60b8f5 62%, #3a9ce8 100%);
    }}
    .showcase-stage[data-stage="cute"] {{
      background: radial-gradient(circle at 50% 42%, #ddd6fe 0%, #818cf8 62%, #4f46e5 100%);
    }}
    .showcase-stage[data-stage="sunset"] {{
      background: radial-gradient(circle at 50% 42%, #ffe08a 0%, #f5a623 62%, #d97706 100%);
    }}
    .showcase-stage[data-stage="mint"] {{
      background: radial-gradient(circle at 50% 42%, #c9f87c 0%, #6ad427 62%, #29a32c 100%);
    }}
    .showcase-stage[data-stage="aurora"],
    .showcase-stage[data-stage="tutor"] {{
      background: radial-gradient(circle at 50% 42%, #d8c2ff 0%, #9b70f5 62%, #6e3be0 100%);
    }}
    .showcase-stage[data-stage="pink"],
    .showcase-stage[data-stage="translator"] {{
      background: radial-gradient(circle at 50% 42%, #ffc4ce 0%, #f47c92 62%, #de4160 100%);
    }}
    .showcase-stage[data-stage="ocean"] {{
      background: radial-gradient(circle at 50% 42%, #aaf5e2 0%, #44ccb0 62%, #119986 100%);
    }}
    .showcase-stage[data-stage="breezy"] {{
      background: radial-gradient(circle at 50% 42%, #bae6fd 0%, #38bdf8 62%, #0284c7 100%);
    }}
    .showcase-stage[data-stage="sweet"] {{
      background: radial-gradient(circle at 50% 42%, #ffd4e5 0%, #f68fb2 62%, #dc4d7d 100%);
    }}
    .showcase-stage[data-stage="bright"] {{
      background: radial-gradient(circle at 50% 42%, #ffeca8 0%, #f7bc38 62%, #dd8209 100%);
    }}
    .showcase-watermark {{
      position: absolute;
      left: 50%;
      top: 52%;
      transform: translate(-50%, -50%);
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 3.1rem;
      font-weight: 700;
      letter-spacing: -0.04em;
      color: rgba(255, 255, 255, 0.44);
      pointer-events: none;
      user-select: none;
      white-space: nowrap;
      z-index: 1;
    }}
    .showcase-art-canvas {{
      position: relative;
      z-index: 2;
      width: 152px;
      height: 118px;
      display: block;
      pointer-events: none;
    }}
    .showcase-active-pill {{
      position: absolute;
      top: 10px;
      right: 10px;
      z-index: 3;
      padding: 4px 10px;
      border-radius: 999px;
      background: rgba(22, 20, 18, 0.86);
      color: #ffffff;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 0.01em;
      opacity: 0;
      transform: scale(0.9);
      transition: opacity 0.18s ease, transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
      pointer-events: none;
    }}
    .showcase-card.active .showcase-active-pill {{
      opacity: 1;
      transform: scale(1);
    }}
    .showcase-body {{
      padding: 13px 15px 14px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      background: #ffffff;
      width: 100%;
    }}
    .showcase-title-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      width: 100%;
    }}
    .showcase-title {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 1.12rem;
      font-weight: 700;
      color: #161412;
      line-height: 1.15;
    }}
    .showcase-tag {{
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 10.5px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      background: rgba(22, 20, 18, 0.06);
      color: rgba(22, 20, 18, 0.74);
      white-space: nowrap;
      flex-shrink: 0;
    }}
    .showcase-sub {{
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 12px;
      font-weight: 500;
      color: rgba(22, 20, 18, 0.64);
      line-height: 1.4;
      white-space: normal;
    }}
    .voice-scroll-hint {{
      font-size: 11px;
      font-weight: 600;
      color: rgba(22, 20, 18, 0.56);
      line-height: 1.35;
    }}
    #panelVoice #changePwSection {{
      flex-shrink: 0;
      margin-top: 4px;
      padding: 14px;
      border-radius: 18px;
      background: #ffffff;
      border: 1.5px solid rgba(22, 20, 18, 0.09);
      gap: 8px;
    }}
    .acc-action-btn, .acc-logout-btn, .acc-danger-btn {{
      border-radius: 999px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
    }}

    /* Main Caller Stage with Giant Backdrop Word + Glossy 3D Jelly Mascot */
    .caller-stage {{
      position: relative;
      width: 100%;
      flex: 1;
      gap: 12px;
      padding: 6px 0;
    }}
    .caller-backdrop-word {{
      position: absolute;
      top: 40%;
      left: 50%;
      transform: translate(-50%, -50%);
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 700;
      font-size: clamp(4.8rem, 17vw, 13.8rem);
      letter-spacing: -0.04em;
      line-height: 0.9;
      color: rgba(255, 255, 255, 0.88);
      text-shadow: 0 18px 46px rgba(0, 0, 0, 0.045);
      pointer-events: none;
      user-select: none;
      white-space: nowrap;
      z-index: 0;
      transition: opacity 0.28s ease, transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .orb-3d-wrap {{
      position: relative;
      z-index: 2;
      width: 268px;
      height: 240px;
      border-radius: 36px;
      background: transparent;
      cursor: pointer;
      transition: transform 0.16s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .orb-3d-wrap:active {{ cursor: pointer; transform: scale(0.96); }}
    .orb-hud-ring {{ opacity: 0; pointer-events: none; }}
    #nuvosCall3dCanvas {{
      width: 268px;
      height: 240px;
    }}
    .caller-title {{
      position: relative;
      z-index: 2;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 2.15rem;
      font-weight: 700;
      letter-spacing: -0.025em;
      color: #161412;
      margin-top: -6px;
    }}
    .status-sub {{
      position: relative;
      z-index: 2;
      font-size: 0.96rem;
      font-weight: 600;
      color: rgba(22, 20, 18, 0.72);
    }}
    .status-sub[data-state="listening"] {{ color: #065f46; }}
    .status-sub[data-state="thinking"] {{ color: #78350f; }}
    .status-sub[data-state="speaking"] {{ color: #161412; }}
    .status-sub[data-state="muted"] {{ color: #9a3412; }}
    .wave-wrap {{
      position: relative;
      z-index: 2;
      max-width: 340px;
      height: 50px;
      padding: 6px 16px;
      background: rgba(253, 251, 247, 0.92);
      border: 2px solid rgba(255, 255, 255, 0.96);
      box-shadow: 0 12px 28px rgba(14, 34, 72, 0.12);
    }}

    /* Glossy 3D Start Call Button & Dark Pill In-Call Dock */
    .controls {{
      position: relative;
      z-index: 10;
      width: 100%;
      max-width: 440px;
      align-items: center;
      padding-bottom: 6px;
    }}
    button.answer {{
      position: relative;
      max-width: 340px;
      padding: 16px 28px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 1.12rem;
      font-weight: 600;
      letter-spacing: 0.01em;
      color: #ffffff;
      border-radius: 999px;
      overflow: hidden;
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 82%, #ffffff) 0%, var(--accent) 55%, var(--accent-dark) 100%);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.48),
        inset 0 -3px 6px rgba(0, 0, 0, 0.28),
        0 10px 26px var(--accent-glow);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease;
    }}
    button.answer::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 8%;
      right: 8%;
      height: 36%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.44) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
    }}
    button.answer:hover {{ transform: translateY(-2px) scale(1.03); }}
    button.answer:active {{ transform: translateY(1px) scale(0.97); }}
    .btn-row {{
      width: 100%;
      background: #18161b;
      border: 1px solid rgba(255, 255, 255, 0.14);
      border-radius: 999px;
      padding: 7px;
      box-shadow: 0 20px 44px rgba(10, 12, 18, 0.28);
      gap: 7px;
    }}
    button.ctrl {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-weight: 600;
      padding: 12px 10px;
    }}
    button.mute, button.interrupt, button.cam-btn {{
      background: rgba(255, 255, 255, 0.12);
      border: 1px solid rgba(255, 255, 255, 0.18);
      color: #ffffff;
    }}
    button.hangup {{
      background: linear-gradient(180deg, #f87171 0%, #dc2626 55%, #991b1b 100%);
      box-shadow: inset 0 2px 3px rgba(255, 255, 255, 0.4), inset 0 -2px 5px rgba(0, 0, 0, 0.25);
    }}

    /* Reusable Hold-to-Confirm Pill + Bottom-Left Circular Logout Control */
    .hold-pill-wrap {{
      position: relative;
      display: inline-flex;
      align-items: center;
      flex-shrink: 0;
    }}
    .hold-btn {{
      position: relative;
      overflow: hidden;
      border: none;
      cursor: pointer;
      touch-action: none;
      user-select: none;
      -webkit-user-select: none;
      -webkit-touch-callout: none;
    }}
    .hold-fill {{
      position: absolute;
      inset: 0;
      z-index: 1;
      transform-origin: left center;
      transform: scaleX(0);
      background: linear-gradient(90deg, rgba(255,255,255,0.28) 0%, rgba(255,255,255,0.58) 84%, rgba(255,255,255,0.88) 100%);
      box-shadow: inset -4px 0 12px rgba(255,255,255,0.65);
      pointer-events: none;
      will-change: transform;
    }}
    .hold-label {{
      position: relative;
      z-index: 2;
      pointer-events: none;
    }}
    .hold-btn.is-holding {{ transform: scale(0.955); }}
    .hold-btn.is-confirmed {{ transform: scale(1.06); }}
    .hold-toast {{
      position: absolute;
      top: calc(100% + 9px);
      right: 0;
      padding: 5px 12px;
      border-radius: 999px;
      background: #18161b;
      color: #ffffff;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.74rem;
      font-weight: 600;
      white-space: nowrap;
      box-shadow: 0 10px 24px rgba(10, 12, 18, 0.28);
      opacity: 0;
      pointer-events: none;
      transform: translateY(-4px) scale(0.94);
      transition: opacity 0.18s ease, transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
      z-index: 80;
    }}
    .hold-toast.is-visible {{
      opacity: 1;
      transform: translateY(0) scale(1);
    }}
    .hold-toast.toast-above {{
      top: auto;
      bottom: calc(100% + 10px);
      left: 50%;
      right: auto;
      transform: translateX(-50%) translateY(4px) scale(0.94);
    }}
    .hold-toast.toast-above.is-visible {{
      transform: translateX(-50%) translateY(0) scale(1);
    }}
    .corner-logout-wrap {{
      position: fixed;
      left: 16px;
      bottom: 18px;
      z-index: 68;
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .corner-logout-circle {{
      width: 48px;
      height: 48px;
      border-radius: 50%;
      border: 1.5px solid rgba(255, 255, 255, 0.96);
      background: rgba(253, 251, 247, 0.96);
      color: #dc2626;
      display: grid;
      place-items: center;
      cursor: pointer;
      box-shadow: 0 14px 32px rgba(14, 34, 72, 0.18), 0 3px 8px rgba(14, 34, 72, 0.08);
      transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.18s ease, color 0.18s ease;
    }}
    .corner-logout-circle:hover {{
      transform: scale(1.08);
      background: #fff5f5;
    }}
    .corner-logout-circle.is-active {{
      background: #dc2626;
      color: #ffffff;
      border-color: #ffffff;
    }}
    .corner-logout-pop {{
      position: relative;
      display: inline-flex;
      align-items: center;
      opacity: 0;
      pointer-events: none;
      transform: translateX(-10px) scale(0.92);
      transition: opacity 0.2s ease, transform 0.24s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .corner-logout-pop.is-open {{
      opacity: 1;
      pointer-events: auto;
      transform: translateX(0) scale(1);
    }}
    .corner-logout-confirm {{
      padding: 11px 20px;
      border-radius: 999px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.9rem;
      font-weight: 600;
      color: #ffffff;
      white-space: nowrap;
      min-width: 148px;
      background: linear-gradient(180deg, #f87171 0%, #dc2626 55%, #991b1b 100%);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.48),
        inset 0 -3px 5px rgba(0, 0, 0, 0.28),
        0 10px 24px rgba(185, 28, 28, 0.36);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .corner-logout-confirm::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 10%;
      right: 10%;
      height: 36%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.44) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
      z-index: 2;
    }}
    #railLogoutBtn {{ display: none !important; }}
    .res-folder-card, .res-file-card {{
      background: #ffffff;
      border: 1.5px solid rgba(22, 20, 18, 0.09);
      border-radius: 18px;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    }}
    .res-folder-name, .res-file-title, .res-btn {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
    }}
    .res-btn {{ border-radius: 999px; padding: 6px 12px; }}
    .res-folder-hint {{
      font-size: 11px;
      font-weight: 600;
      color: var(--muted);
      padding: 2px 4px;
      line-height: 1.4;
    }}
    .res-file-card {{
      cursor: pointer;
      user-select: none;
      transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
    }}
    .res-file-card:hover {{
      border-color: var(--accent);
      transform: translateY(-1px);
      box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
    }}
    .paper-ai-folder-bar {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      flex-shrink: 0;
    }}
    .paper-ai-open-btn {{
      flex: 1;
      height: 42px;
      border-radius: 999px;
      border: none;
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 82%, #ffffff) 0%, var(--accent) 55%, var(--accent-dark) 100%);
      color: #ffffff;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 13.5px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      cursor: pointer;
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.42),
        0 8px 20px var(--accent-glow);
      transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .paper-ai-open-btn:hover {{ transform: translateY(-1px) scale(1.015); }}
    .paper-ai-open-btn:active {{ transform: scale(0.97); }}
    .auth-back-pill {{
      border: 1px solid rgba(255, 255, 255, 0.42);
      background: linear-gradient(180deg, #3b82f6 0%, #1a4ed8 54%, #103299 100%);
      color: #ffffff;
      box-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.56),
        inset 0 -3.5px 6px rgba(0, 0, 0, 0.28),
        0 8px 20px rgba(26, 78, 216, 0.34);
    }}
    .paper-ai-mic-trigger {{
      flex: 0 0 42px;
      width: 42px;
      height: 42px;
      border-radius: 50%;
      border: 1.5px solid rgba(255, 255, 255, 0.92);
      background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
      color: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      box-shadow: 0 8px 18px rgba(37, 99, 235, 0.34);
      transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.18s ease;
    }}
    .paper-ai-mic-trigger:hover {{ transform: scale(1.08); }}
    .paper-ai-mic-trigger.is-listening {{
      background: linear-gradient(135deg, #dc2626 0%, #f43f5e 100%);
      box-shadow: 0 0 0 6px rgba(220, 38, 38, 0.22), 0 8px 18px rgba(220, 38, 38, 0.38);
      animation: olirmMicPulse 1.1s ease-in-out infinite;
    }}
    @keyframes olirmMicPulse {{
      0%, 100% {{ transform: scale(1); }}
      50% {{ transform: scale(1.08); }}
    }}

    /* Separate Double-Click Quick-Ask Prompt */
    .paper-quick-ask {{
      position: fixed;
      left: 50%;
      top: 50%;
      transform: translate(-50%, -50%);
      width: min(410px, calc(100vw - 28px));
      background: rgba(253, 251, 247, 0.98);
      border: 2px solid rgba(255, 255, 255, 0.98);
      border-radius: 24px;
      padding: 18px;
      box-shadow: 0 26px 64px rgba(14, 34, 72, 0.26), 0 4px 14px rgba(14, 34, 72, 0.10);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      z-index: 120;
      display: flex;
      flex-direction: column;
      gap: 11px;
    }}
    .paper-quick-head {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
    }}
    .paper-quick-badge {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 13px;
      font-weight: 700;
      color: var(--accent);
      margin-bottom: 2px;
    }}
    .paper-quick-title {{
      font-size: 13px;
      font-weight: 700;
      color: #161412;
      line-height: 1.35;
    }}
    .paper-quick-form {{
      display: flex;
      align-items: center;
      gap: 7px;
    }}
    .paper-quick-input {{
      flex: 1;
      min-width: 0;
      border: 1.5px solid rgba(22, 20, 18, 0.14);
      border-radius: 14px;
      padding: 10px 12px;
      font-size: 13px;
      font-family: inherit;
      background: #ffffff;
      color: #161412;
      outline: none;
    }}
    .paper-quick-input:focus {{
      border-color: var(--accent);
      box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 18%, transparent);
    }}
    .paper-quick-send {{
      height: 40px;
      padding: 0 15px;
      border-radius: 999px;
      border: none;
      background: var(--accent);
      color: #ffffff;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      flex-shrink: 0;
    }}
    .paper-quick-send:hover {{ background: var(--accent-hover); }}

    /* Separate Floating Paper AI Chat & Voice Window */
    .paper-ai-box {{
      position: fixed;
      right: 22px;
      top: 78px;
      bottom: 22px;
      width: min(440px, calc(100vw - 448px));
      min-width: 340px;
      background: rgba(253, 251, 247, 0.98);
      border: 2px solid rgba(255, 255, 255, 0.98);
      border-radius: 26px;
      box-shadow: 0 26px 64px rgba(14, 34, 72, 0.24), 0 4px 14px rgba(14, 34, 72, 0.08);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      z-index: 115;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .paper-ai-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 13px 14px;
      border-bottom: 1px solid rgba(22, 20, 18, 0.09);
      background: rgba(255, 255, 255, 0.72);
      flex-shrink: 0;
    }}
    .paper-ai-head-left {{
      display: flex;
      align-items: center;
      gap: 9px;
      min-width: 0;
      flex: 1;
    }}
    .paper-ai-head-meta {{
      min-width: 0;
      display: flex;
      flex-direction: column;
    }}
    .paper-ai-title {{
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 15px;
      font-weight: 700;
      color: #161412;
      line-height: 1.15;
    }}
    .paper-ai-ctx {{
      font-size: 11px;
      font-weight: 600;
      color: rgba(22, 20, 18, 0.62);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .paper-ai-head-btns {{
      display: flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
    }}
    .paper-ai-icon-btn {{
      height: 30px;
      min-width: 30px;
      padding: 0 8px;
      border-radius: 999px;
      border: 1px solid rgba(22, 20, 18, 0.12);
      background: #ffffff;
      color: #161412;
      font-size: 11.5px;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
    }}
    .paper-ai-icon-btn:hover {{ border-color: var(--accent); }}
    .paper-ai-icon-btn.is-active {{
      background: var(--accent);
      border-color: var(--accent);
      color: #ffffff;
    }}
    .paper-ai-icon-btn.is-saved {{
      border-color: #059669;
      background: rgba(5, 150, 105, 0.12);
      color: #059669;
    }}
    .paper-ai-messages {{
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      padding: 13px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      contain: layout style paint;
      overscroll-behavior: contain;
      -webkit-overflow-scrolling: touch;
    }}
    .paper-msg {{
      max-width: 92%;
      border-radius: 16px;
      padding: 10px 12px;
      font-size: 12.8px;
      line-height: 1.5;
      word-break: break-word;
    }}
    .paper-msg.user {{
      align-self: flex-end;
      background: var(--accent);
      color: #ffffff;
      border-bottom-right-radius: 5px;
    }}
    .paper-msg.assistant {{
      align-self: flex-start;
      background: #ffffff;
      color: #161412;
      border: 1px solid rgba(22, 20, 18, 0.1);
      border-bottom-left-radius: 5px;
      box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    }}
    .paper-msg.error {{
      border-color: rgba(220, 38, 38, 0.35);
      background: rgba(254, 242, 242, 0.96);
      color: #991b1b;
    }}
    .paper-msg-text {{
      white-space: pre-wrap;
    }}
    .paper-code-block {{
      margin: 8px 0;
      border-radius: 12px;
      overflow: hidden;
      background: #0f172a;
      border: 1px solid rgba(255, 255, 255, 0.08);
      text-align: left;
    }}
    .paper-code-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 6px 10px;
      background: #1e293b;
      color: #cbd5e1;
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .paper-code-copy {{
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(255, 255, 255, 0.08);
      color: #f8fafc;
      border-radius: 6px;
      padding: 2px 8px;
      font-size: 10.5px;
      font-weight: 700;
      cursor: pointer;
    }}
    .paper-code-copy.is-copied {{
      background: #059669;
      border-color: #059669;
      color: #ffffff;
    }}
    .paper-code-pre {{
      margin: 0;
      padding: 10px 12px;
      overflow-x: auto;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11.8px;
      line-height: 1.5;
      color: #e2e8f0;
      white-space: pre;
    }}
    .paper-inline-code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.9em;
      padding: 1px 5px;
      border-radius: 5px;
      background: rgba(15, 23, 42, 0.08);
    }}
    .paper-msg.user .paper-inline-code {{
      background: rgba(255, 255, 255, 0.22);
    }}
    .paper-ai-status {{
      min-height: 16px;
      padding: 0 14px 4px;
      font-size: 11px;
      font-weight: 600;
      color: rgba(22, 20, 18, 0.6);
      flex-shrink: 0;
    }}
    .paper-ai-composer {{
      display: flex;
      align-items: flex-end;
      gap: 7px;
      padding: 8px 12px 12px;
      border-top: 1px solid rgba(22, 20, 18, 0.08);
      background: rgba(255, 255, 255, 0.72);
      flex-shrink: 0;
    }}
    .paper-ai-input {{
      flex: 1;
      min-width: 0;
      min-height: 40px;
      max-height: 110px;
      resize: none;
      border: 1.5px solid rgba(22, 20, 18, 0.14);
      border-radius: 14px;
      padding: 9px 12px;
      font-family: inherit;
      font-size: 13px;
      line-height: 1.4;
      background: #ffffff;
      color: #161412;
      outline: none;
    }}
    .paper-ai-input:focus {{
      border-color: var(--accent);
      box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 18%, transparent);
    }}
    .paper-ai-send {{
      height: 40px;
      padding: 0 14px;
      border-radius: 999px;
      border: none;
      background: var(--accent);
      color: #ffffff;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      flex-shrink: 0;
    }}
    .paper-ai-send:disabled {{
      opacity: 0.55;
      cursor: not-allowed;
    }}
    @media (max-width: 860px) {{
      .paper-ai-box {{
        left: 12px;
        right: 12px;
        top: 68px;
        bottom: 14px;
        width: auto;
        min-width: 0;
      }}
    }}
    .top-home-pill {{
      min-width: 98px;
      border: none;
    }}
    .top-home-pill::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 12%;
      right: 12%;
      height: 38%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255,255,255,0.42) 0%, rgba(255,255,255,0) 100%);
      pointer-events: none;
      z-index: 2;
    }}
    .caller-backdrop-word.is-swapping {{
      transform: translate(-50%, -50%) scale(0.88);
      opacity: 0.14;
    }}

    @media (max-width: 680px) {{
      .top-bar {{
        width: calc(100% - 24px);
        max-width: 440px;
        padding: 7px 8px 7px 14px;
        gap: 8px;
        box-sizing: border-box;
      }}
      .brand {{
        font-size: 1.15rem;
        gap: 6px;
        flex-shrink: 0;
      }}
      .top-pills {{
        gap: 6px;
        flex-shrink: 0;
      }}
      .timer-pill {{
        padding: 4px 10px;
        font-size: 0.78rem;
      }}
      .top-home-pill {{
        min-width: auto;
        padding: 7px 13px;
        font-size: 0.82rem;
      }}
      .controls {{
        width: calc(100% - 24px);
        max-width: 400px;
        padding-bottom: 10px;
      }}
      .btn-row {{
        padding: 6px;
        gap: 5px;
      }}
      .btn-row button.ctrl,
      .btn-row.has-cam button.ctrl {{
        padding: 11px 6px;
        font-size: 0.8rem;
        min-width: 0;
      }}
      .corner-logout-wrap {{
        left: 12px;
        bottom: calc(14px + env(safe-area-inset-bottom, 0px));
        gap: 0;
      }}
      .corner-logout-circle {{
        width: 42px;
        height: 42px;
      }}
      .corner-logout-pop {{
        position: absolute;
        left: 0;
        bottom: calc(100% + 10px);
        transform: translateY(8px) scale(0.92);
      }}
      .corner-logout-pop.is-open {{
        transform: translateY(0) scale(1);
      }}
      .icon-rail {{
        left: 50%;
        top: auto;
        bottom: calc(12px + env(safe-area-inset-bottom, 0px));
        transform: translateX(-50%);
        flex-direction: row;
        padding: 5px 7px;
      }}
      .rail-btn {{
        width: 36px;
        height: 36px;
      }}
      .rail-top-group, .rail-mid-group, .rail-bottom-group {{
        flex-direction: row;
        padding: 0;
        width: auto;
        gap: 3px;
      }}
      .phone-shell {{
        padding-bottom: calc(88px + env(safe-area-inset-bottom, 0px));
      }}
      .side-drawer {{
        left: 12px;
        right: 12px;
        width: auto;
        bottom: calc(76px + env(safe-area-inset-bottom, 0px));
      }}
      .caller-backdrop-word {{ font-size: clamp(3.6rem, 20vw, 6.4rem); }}
      .top-mode-chip {{ display: none; }}
    }}
    .res-list {{ display: flex; flex-direction: column; gap: 8px; overflow-y: auto; flex: 1; min-height: 0; padding-right: 2px; contain: layout style paint; overscroll-behavior: contain; -webkit-overflow-scrolling: touch; }}
    .res-folder-card {{ display: flex; align-items: center; gap: 11px; width: 100%; padding: 11px 12px; border-radius: 13px; border: 1px solid var(--border); background: var(--card); color: var(--text); text-align: left; cursor: pointer; transition: border-color 0.16s ease, transform 0.14s ease, background 0.16s ease; }}
    .res-folder-card:hover {{ border-color: var(--border-strong); background: var(--surface); transform: translateY(-1px); }}
    .res-folder-icon {{ width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; background: var(--surface); border: 1px solid var(--border); color: var(--brand-blue); }}
    .res-folder-meta {{ display: flex; flex-direction: column; gap: 2px; flex: 1; min-width: 0; }}
    .res-folder-name {{ font-size: 13px; font-weight: 700; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .res-folder-sub {{ font-size: 11px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .res-count-pill {{ font-size: 11px; font-weight: 700; color: var(--pill-text); background: var(--pill-bg); border: 1px solid var(--border); border-radius: 999px; padding: 2px 8px; flex-shrink: 0; }}
    .res-chev {{ font-size: 16px; color: var(--muted); flex-shrink: 0; line-height: 1; }}
    .res-file-card {{ display: flex; flex-direction: column; gap: 7px; padding: 10px 11px; border-radius: 12px; border: 1px solid var(--border); background: var(--card); }}
    .res-file-title {{ font-size: 12.5px; font-weight: 600; line-height: 1.35; color: var(--text); }}
    .res-file-meta {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }}
    .res-file-info {{ font-size: 11px; color: var(--muted); }}
    .res-actions {{ display: flex; align-items: center; gap: 6px; }}
    .res-btn {{ display: inline-flex; align-items: center; justify-content: center; padding: 5px 10px; border-radius: 8px; border: 1px solid var(--border-strong); background: var(--surface); color: var(--text); font-size: 11.5px; font-weight: 600; text-decoration: none; cursor: pointer; }}
    .res-btn:hover {{ border-color: var(--brand-blue); }}
    .res-btn-primary {{ background: var(--accent); border-color: var(--accent); color: var(--accent-text); }}
    .res-btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); }}
    .hidden {{ display: none !important; }}

    /* ======================================================================
       Universal Translucent Glossy Jelly UI (Bars, Drawers, Boxes & Buttons)
       Calibrated to the Olirm Frosted-Jelly Glass Aesthetic
       ====================================================================== */
    :root {{
      --jelly-glass: linear-gradient(
        180deg,
        rgba(255, 255, 255, 0.78) 0%,
        rgba(255, 255, 255, 0.44) 48%,
        rgba(255, 255, 255, 0.60) 100%
      );
      --jelly-glass-panel: linear-gradient(
        180deg,
        rgba(255, 255, 255, 0.80) 0%,
        rgba(255, 255, 255, 0.58) 52%,
        rgba(255, 255, 255, 0.70) 100%
      );
      --jelly-rim: 1.5px solid rgba(255, 255, 255, 0.88);
      --jelly-shadow:
        inset 0 3px 4px rgba(255, 255, 255, 0.96),
        inset 0 12px 22px rgba(255, 255, 255, 0.34),
        inset 0 -4px 10px rgba(15, 23, 42, 0.08),
        0 14px 32px rgba(14, 34, 72, 0.16),
        0 2px 6px rgba(14, 34, 72, 0.07);
      --jelly-shadow-sm:
        inset 0 2px 3px rgba(255, 255, 255, 0.94),
        inset 0 -3px 6px rgba(15, 23, 42, 0.08),
        0 7px 18px rgba(14, 34, 72, 0.11);
      --jelly-accent-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.56),
        inset 0 -3.5px 6px rgba(0, 0, 0, 0.28),
        0 9px 22px var(--accent-glow),
        0 1px 0 rgba(255, 255, 255, 0.42);
    }}

    /* --- Bars (Login Top Bar, App Top Bar, Side Rail, Audio Wave Pill) --- */
    .auth-topbar,
    .top-bar,
    .icon-rail,
    .wave-wrap {{
      background: var(--jelly-glass);
      backdrop-filter: blur(16px) saturate(1.4);
      -webkit-backdrop-filter: blur(16px) saturate(1.4);
      border: var(--jelly-rim);
      box-shadow: var(--jelly-shadow);
    }}
    .auth-topbar,
    .top-bar {{
      overflow: visible;
    }}
    .top-bar::after,
    .auth-topbar::after {{
      content: "";
      position: absolute;
      top: 3px;
      left: 20px;
      right: 20px;
      height: 36%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.62) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
      z-index: 0;
    }}
    .top-bar > *,
    .auth-topbar > * {{
      position: relative;
      z-index: 1;
    }}

    .top-mode-chip,
    .timer-pill {{
      background: var(--jelly-glass);
      border: var(--jelly-rim);
      box-shadow: var(--jelly-shadow-sm);
      color: #161412;
    }}

    /* --- Dialogue Boxes, Drawers, Popovers & Paper AI Windows --- */
    .auth-card,
    .side-drawer,
    .paper-ai-box,
    .paper-quick-ask {{
      background: var(--jelly-glass-panel);
      backdrop-filter: blur(18px) saturate(1.42);
      -webkit-backdrop-filter: blur(18px) saturate(1.42);
      border: 2px solid rgba(255, 255, 255, 0.90);
      box-shadow:
        inset 0 3px 5px rgba(255, 255, 255, 0.96),
        inset 0 14px 26px rgba(255, 255, 255, 0.34),
        inset 0 -5px 12px rgba(15, 23, 42, 0.08),
        0 26px 62px rgba(14, 34, 72, 0.22);
    }}
    .paper-ai-head,
    .paper-ai-composer {{
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.62) 0%, rgba(255, 255, 255, 0.34) 100%);
      border-color: rgba(255, 255, 255, 0.68);
    }}
    .corner-logout-pop {{
      overflow: visible;
    }}

    /* --- Cards, Showcase Footers, Chat Bubbles & Inputs (No nested backdrop-filter for 60fps scroll) --- */
    .res-folder-card,
    .res-file-card,
    .chat-row,
    .chat-bubble.assistant,
    .paper-msg.assistant,
    .design-option.showcase-card,
    .acc-chip.showcase-card,
    #panelVoice #changePwSection {{
      background: var(--jelly-glass);
      border: var(--jelly-rim);
      box-shadow: var(--jelly-shadow-sm);
    }}
    .showcase-body {{
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.80) 0%, rgba(255, 255, 255, 0.56) 100%);
      box-shadow: inset 0 2px 3px rgba(255, 255, 255, 0.92);
    }}
    .design-option.showcase-card.active,
    .acc-chip.showcase-card.active {{
      border-color: #161412;
      background: var(--jelly-glass-panel);
      box-shadow:
        inset 0 2px 3px rgba(255, 255, 255, 0.96),
        0 14px 30px rgba(15, 23, 42, 0.20),
        0 0 0 2px rgba(22, 20, 18, 0.12);
    }}
    .res-folder-icon,
    .res-count-pill,
    .showcase-tag {{
      background: var(--jelly-glass);
      border: 1px solid rgba(255, 255, 255, 0.86);
      box-shadow: inset 0 1.5px 2px rgba(255, 255, 255, 0.9);
    }}
    .field-input,
    .acc-input,
    .chat-search-input,
    .paper-ai-input,
    .paper-quick-input {{
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.66) 100%);
      border: 1.5px solid rgba(255, 255, 255, 0.90);
      box-shadow:
        inset 0 2px 5px rgba(15, 23, 42, 0.08),
        inset 0 -1px 2px rgba(255, 255, 255, 0.85),
        0 4px 12px rgba(14, 34, 72, 0.06);
      color: #161412;
    }}
    .field-input:focus,
    .acc-input:focus,
    .chat-search-input:focus,
    .paper-ai-input:focus,
    .paper-quick-input:focus {{
      border-color: var(--accent);
      background: rgba(255, 255, 255, 0.94);
    }}
    .chat-bubble.user,
    .paper-msg.user {{
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 80%, #ffffff) 0%, var(--accent) 58%, var(--accent-dark) 100%);
      border: 1px solid rgba(255, 255, 255, 0.34);
      box-shadow: var(--jelly-accent-shadow);
      color: #ffffff;
    }}
    .paper-code-block {{
      border: 1.5px solid rgba(255, 255, 255, 0.20);
      box-shadow: inset 0 2px 4px rgba(255, 255, 255, 0.14), 0 10px 24px rgba(15, 23, 42, 0.28);
    }}

    /* --- Saturated / Accent Glossy Jelly Buttons --- */
    button.answer,
    .top-home-pill,
    .auth-back-pill,
    .auth-submit,
    .paper-ai-open-btn,
    .paper-ai-send,
    .paper-quick-send,
    .res-btn-primary,
    .acc-action-btn,
    .rail-btn.active {{
      border: 1px solid rgba(255, 255, 255, 0.36);
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 78%, #ffffff) 0%, var(--accent) 54%, var(--accent-dark) 100%);
      color: #ffffff;
      box-shadow: var(--jelly-accent-shadow);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease;
    }}
    .auth-back-pill {{
      border: 1px solid rgba(255, 255, 255, 0.42);
      background: linear-gradient(180deg, #3b82f6 0%, #1a4ed8 54%, #103299 100%);
      color: #ffffff;
      box-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.56),
        inset 0 -3.5px 6px rgba(0, 0, 0, 0.28),
        0 8px 20px rgba(26, 78, 216, 0.34);
    }}
    .paper-ai-mic-trigger {{
      border: 1.5px solid rgba(255, 255, 255, 0.56);
      background: linear-gradient(180deg, #60a5fa 0%, #2563eb 52%, #5b21b6 100%);
      box-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.58),
        inset 0 -3px 6px rgba(0, 0, 0, 0.28),
        0 8px 20px rgba(37, 99, 235, 0.38);
    }}
    .corner-logout-confirm,
    button.hangup {{
      border: 1px solid rgba(255, 255, 255, 0.34);
      background: linear-gradient(180deg, #f87171 0%, #dc2626 54%, #991b1b 100%);
      color: #ffffff;
      box-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.52),
        inset 0 -3.5px 6px rgba(0, 0, 0, 0.28),
        0 9px 22px rgba(220, 38, 38, 0.36);
    }}

    /* --- Light Translucent Jelly Buttons (no nested backdrop-filter inside drawers) --- */
    .corner-brand-btn,
    .corner-logout-circle {{
      background: var(--jelly-glass);
      backdrop-filter: blur(16px) saturate(1.42);
      -webkit-backdrop-filter: blur(16px) saturate(1.42);
      border: var(--jelly-rim);
      box-shadow: var(--jelly-shadow-sm);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, background 0.18s ease;
    }}
    .social-btn,
    .pw-toggle,
    .rail-brand-btn,
    .rail-btn:not(.active),
    .drawer-close-btn,
    .res-btn:not(.res-btn-primary),
    .chat-back-btn,
    .chat-save-btn,
    .chat-del-btn,
    .chat-thread-save-btn,
    .chat-thread-del-btn,
    .paper-ai-icon-btn:not(.is-active):not(.is-saved),
    .acc-logout-btn,
    .acc-danger-btn,
    .ctrl:not(.hangup) {{
      background: var(--jelly-glass);
      border: var(--jelly-rim);
      box-shadow: var(--jelly-shadow-sm);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, background 0.18s ease;
    }}
    /* --- Corner Contact Brand Button (Top-Left Desktop / Bottom-Right Mobile) --- */
    .corner-contact-wrap {{
      position: fixed;
      top: 16px;
      left: 16px;
      z-index: 68;
      display: flex;
      align-items: center;
      gap: 10px;
      overflow: visible;
    }}
    .corner-brand-btn {{
      position: relative;
      width: 46px;
      height: 46px;
      border-radius: 50%;
      padding: 0;
      display: grid;
      place-items: center;
      cursor: pointer;
      flex-shrink: 0;
    }}
    .corner-brand-btn:hover {{
      transform: translateY(-1.5px) scale(1.06);
    }}
    .corner-brand-btn:active {{
      transform: translateY(1px) scale(0.95, 0.92);
    }}
    .corner-brand-btn.is-active {{
      border-color: #22c55e;
      box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.28), var(--jelly-shadow-sm);
    }}
    .corner-brand-btn img {{
      width: 30px;
      height: 30px;
      object-fit: contain;
      display: block;
      pointer-events: none;
    }}
    .corner-contact-pop {{
      position: relative;
      display: inline-flex;
      align-items: center;
      overflow: visible;
      opacity: 0;
      pointer-events: none;
      transform: translateX(-10px) scale(0.92);
      transition: opacity 0.2s ease, transform 0.24s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .corner-contact-pop.is-open {{
      opacity: 1;
      pointer-events: auto;
      transform: translateX(0) scale(1);
    }}
    .corner-contact-confirm {{
      padding: 11px 20px;
      border-radius: 999px;
      font-family: "Fredoka", ui-rounded, "Segoe UI", sans-serif;
      font-size: 0.9rem;
      font-weight: 600;
      color: #ffffff;
      white-space: nowrap;
      min-width: 144px;
      border: 1px solid rgba(255, 255, 255, 0.36);
      background: linear-gradient(180deg, #4ade80 0%, #16a34a 54%, #15803d 100%);
      box-shadow:
        inset 0 2.5px 3.5px rgba(255, 255, 255, 0.54),
        inset 0 -3.5px 6px rgba(0, 0, 0, 0.26),
        0 9px 22px rgba(22, 163, 74, 0.38);
      transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    .corner-contact-confirm::before {{
      content: "";
      position: absolute;
      top: 2px;
      left: 10%;
      right: 10%;
      height: 36%;
      border-radius: 999px;
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.44) 0%, rgba(255, 255, 255, 0) 100%);
      pointer-events: none;
      z-index: 2;
    }}
    .corner-contact-pop .hold-toast {{
      left: 50%;
      right: auto;
      transform: translateX(-50%) translateY(-4px) scale(0.94);
    }}
    .corner-contact-pop .hold-toast.is-visible {{
      transform: translateX(-50%) translateY(0) scale(1);
    }}
    @media (max-width: 680px) {{
      .corner-contact-wrap {{
        top: auto;
        left: auto;
        right: 12px;
        bottom: calc(14px + env(safe-area-inset-bottom, 0px));
        gap: 0;
      }}
      .corner-brand-btn {{
        width: 42px;
        height: 42px;
      }}
      .corner-brand-btn img {{
        width: 26px;
        height: 26px;
      }}
      .corner-contact-pop {{
        position: absolute;
        right: 0;
        left: auto;
        bottom: calc(100% + 10px);
        transform: translateY(8px) scale(0.92);
      }}
      .corner-contact-pop.is-open {{
        transform: translateY(0) scale(1);
      }}
      .corner-contact-pop .hold-toast {{
        top: auto;
        bottom: calc(100% + 10px);
        right: 0;
        left: auto;
        transform: translateY(4px) scale(0.94);
      }}
      .corner-contact-pop .hold-toast.is-visible {{
        transform: translateY(0) scale(1);
      }}
    }}
    .paper-ai-icon-btn.is-active {{
      border: 1px solid rgba(255, 255, 255, 0.36);
      background: linear-gradient(180deg, color-mix(in srgb, var(--accent) 80%, #ffffff) 0%, var(--accent) 56%, var(--accent-dark) 100%);
      box-shadow: var(--jelly-accent-shadow);
      color: #ffffff;
    }}

    /* --- Universal Squishy Jelly Press Bounce --- */
    button:active,
    .res-btn:active,
    .auth-back-pill:active,
    .rail-btn:active,
    .corner-logout-circle:active {{
      transform: translateY(1px) scale(0.955, 0.925);
    }}
    .auth-submit:hover,
    .social-btn:hover,
    .auth-back-pill:hover,
    .res-btn:hover,
    .chat-back-btn:hover,
    .chat-save-btn:hover,
    .chat-del-btn:hover,
    .chat-thread-save-btn:hover,
    .chat-thread-del-btn:hover,
    .paper-ai-icon-btn:hover,
    .paper-ai-send:hover,
    .paper-quick-send:hover,
    .drawer-close-btn:hover,
    .acc-action-btn:hover {{
      transform: translateY(-1.5px) scale(1.03);
    }}
    /* Keep bottom-left circular logout anchored cleanly */
    .corner-logout-wrap {{
      overflow: visible;
    }}
    .corner-logout-circle {{
      color: #dc2626;
    }}
    .paper-ai-folder-bar {{
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.10) 0%, rgba(255, 255, 255, 0.38) 100%);
      border-top: 1px solid rgba(255, 255, 255, 0.72);
    }}
  </style>
</head>
<body data-theme="light">
  <canvas id="themeAmbientCanvas" aria-hidden="true"></canvas>
  <div class="auth-shell hidden" id="authShell">
    <div class="auth-backdrop-word" aria-hidden="true"><span id="authTypeText"></span><span class="auth-type-caret" id="authTypeCaret"></span></div>
    <header class="auth-topbar">
      <div class="auth-left-nav">
        <a href="./" class="brand-link">
          <img src="{icon_base}/favicon.svg?v=9" alt="" width="26" height="26" style="display:block;object-fit:contain;background:transparent;" />
          Olirm
        </a>
      </div>
      <a href="./" class="auth-back-pill">&larr; Back to Olirm</a>
    </header>

    <section class="auth-stage">
      <div class="auth-mascot-wrap" id="authMascotWrap" aria-hidden="true">
        <canvas id="authMascotCanvas" width="124" height="106"></canvas>
      </div>
      <div class="auth-card">
        <div class="auth-checking hidden" id="authChecking">
          <div class="auth-spinner"></div>
          <span>Restoring session...</span>
        </div>

        <div id="loginPane">
          <h1 class="auth-title">Sign in to Olirm</h1>
          <p class="auth-subtitle">Enter your credentials to access your voice assistant.</p>

          <div class="social-stack">
            <button class="social-btn google" id="googleLoginBtn" type="button">
              <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
                <path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.3h6.44a5.5 5.5 0 0 1-2.39 3.61v3h3.87c2.26-2.08 3.57-5.15 3.57-8.64Z"/>
                <path fill="#34A853" d="M12 24c3.24 0 5.95-1.07 7.93-2.91l-3.87-3c-1.07.72-2.44 1.15-4.06 1.15-3.12 0-5.77-2.11-6.72-4.96H1.28v3.1A12 12 0 0 0 12 24Z"/>
                <path fill="#FBBC05" d="M5.28 14.28A7.2 7.2 0 0 1 4.9 12c0-.79.14-1.56.38-2.28v-3.1H1.28A12 12 0 0 0 0 12c0 1.94.46 3.77 1.28 5.38l4-3.1Z"/>
                <path fill="#EA4335" d="M12 4.76c1.76 0 3.34.61 4.58 1.8l3.44-3.44C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.28 6.62l4 3.1C6.23 6.87 8.88 4.76 12 4.76Z"/>
              </svg>
              Continue with Google
            </button>
            <button class="social-btn apple hidden" id="appleLoginBtn" type="button">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M16.36 1.64c0 1.14-.42 2.2-1.15 2.98-.78.83-2.06 1.48-3.14 1.4-.14-1.1.38-2.25 1.11-3 .76-.79 2.08-1.39 3.18-1.38ZM20.5 17.08c-.48 1.1-.71 1.59-1.32 2.57-.86 1.38-2.07 3.1-3.57 3.12-1.34.02-1.69-.87-3.51-.86-1.82.01-2.2.88-3.54.86-1.5-.02-2.64-1.56-3.5-2.94-2.4-3.85-2.65-8.37-1.17-10.75 1.05-1.68 2.71-2.66 4.27-2.66 1.59 0 2.59.88 3.91.88 1.28 0 2.06-.88 3.9-.88 1.4 0 2.88.76 3.93 2.07-3.45 1.89-2.89 6.81.6 8.59Z"/>
              </svg>
              Continue with Apple
            </button>
          </div>

          <div class="auth-divider">or continue with Login ID</div>

          <form class="auth-form" id="loginForm" novalidate>
            <div class="field-group">
              <label class="field-label" for="loginIdInput">Email or Login ID</label>
              <input class="field-input" id="loginIdInput" name="username" type="text" autocomplete="username" autocapitalize="none" spellcheck="false" placeholder="you@example.com or username" required />
            </div>
            <div class="field-group">
              <label class="field-label" for="loginPasswordInput">Password</label>
              <div class="pw-wrap">
                <input class="field-input" id="loginPasswordInput" name="password" type="password" autocomplete="current-password" placeholder="Enter your password" required />
                <button class="pw-toggle" type="button" data-pw-target="loginPasswordInput">Show</button>
              </div>
            </div>
            <div class="auth-msg hidden" id="authMessage" role="alert"></div>
            <button class="auth-submit" id="loginSubmitBtn" type="submit">Log In</button>
          </form>

          <p class="auth-footer">
            <button class="auth-link-btn" id="forgotPwLink" type="button">Forgot password?</button>
          </p>

          <p class="auth-footer">
            Don't have an account?
            <button class="auth-link-btn" id="switchToSignupLink" type="button">Sign up</button>
          </p>
        </div>

        <div class="hidden" id="resetRequestPane">
          <h1 class="auth-title">Reset your password</h1>
          <p class="auth-subtitle">Enter your email or Login ID and we'll prepare a 15-minute reset link.</p>
          <form class="auth-form" id="resetRequestForm" novalidate>
            <div class="field-group">
              <label class="field-label" for="resetLoginIdInput">Email or Login ID</label>
              <input class="field-input" id="resetLoginIdInput" type="text" autocomplete="username" autocapitalize="none" spellcheck="false" placeholder="you@example.com or username" required />
            </div>
            <div class="auth-msg hidden" id="resetRequestMessage" role="alert"></div>
            <button class="auth-submit" id="resetRequestSubmitBtn" type="submit">Send Reset Link</button>
          </form>
          <p class="auth-footer">
            Remembered your password?
            <button class="auth-link-btn" id="backToLoginFromReqLink" type="button">Back to log in</button>
          </p>
        </div>

        <div class="hidden" id="resetConfirmPane">
          <h1 class="auth-title">Set a new password</h1>
          <p class="auth-subtitle">Choose a strong new password to secure your account.</p>
          <form class="auth-form" id="resetConfirmForm" novalidate>
            <div class="field-group">
              <label class="field-label" for="resetNewPwInput">New Password</label>
              <div class="pw-wrap">
                <input class="field-input" id="resetNewPwInput" type="password" minlength="8" autocomplete="new-password" placeholder="Create a strong password" required />
                <button class="pw-toggle" type="button" data-pw-target="resetNewPwInput">Show</button>
              </div>
              <div class="pw-rules" aria-live="polite">
                <span class="pw-rule" id="rpwReqLen">8+ characters</span>
                <span class="pw-rule" id="rpwReqUpper">1 uppercase (A-Z)</span>
                <span class="pw-rule" id="rpwReqLower">1 lowercase (a-z)</span>
                <span class="pw-rule" id="rpwReqSpecial">1 special (!@#$...)</span>
              </div>
            </div>
            <div class="field-group">
              <label class="field-label" for="resetConfirmPwInput">Confirm New Password</label>
              <div class="pw-wrap">
                <input class="field-input" id="resetConfirmPwInput" type="password" autocomplete="new-password" placeholder="Re-enter new password" required />
                <button class="pw-toggle" type="button" data-pw-target="resetConfirmPwInput">Show</button>
              </div>
            </div>
            <div class="auth-msg hidden" id="resetConfirmMessage" role="alert"></div>
            <button class="auth-submit" id="resetConfirmSubmitBtn" type="submit">Update Password</button>
          </form>
          <p class="auth-footer">
            <button class="auth-link-btn" id="backToLoginFromConfLink" type="button">Back to log in</button>
          </p>
        </div>

        <div class="hidden" id="signupPane">
          <h1 class="auth-title">Create your Olirm account</h1>
          <p class="auth-subtitle">Sign up once to access Olirm anywhere.</p>

          <div class="social-stack">
            <button class="social-btn google" id="googleSignupBtn" type="button">
              <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">
                <path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.3h6.44a5.5 5.5 0 0 1-2.39 3.61v3h3.87c2.26-2.08 3.57-5.15 3.57-8.64Z"/>
                <path fill="#34A853" d="M12 24c3.24 0 5.95-1.07 7.93-2.91l-3.87-3c-1.07.72-2.44 1.15-4.06 1.15-3.12 0-5.77-2.11-6.72-4.96H1.28v3.1A12 12 0 0 0 12 24Z"/>
                <path fill="#FBBC05" d="M5.28 14.28A7.2 7.2 0 0 1 4.9 12c0-.79.14-1.56.38-2.28v-3.1H1.28A12 12 0 0 0 0 12c0 1.94.46 3.77 1.28 5.38l4-3.1Z"/>
                <path fill="#EA4335" d="M12 4.76c1.76 0 3.34.61 4.58 1.8l3.44-3.44C17.95 1.19 15.24 0 12 0A12 12 0 0 0 1.28 6.62l4 3.1C6.23 6.87 8.88 4.76 12 4.76Z"/>
              </svg>
              Continue with Google
            </button>
            <button class="social-btn apple hidden" id="appleSignupBtn" type="button">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                <path d="M16.36 1.64c0 1.14-.42 2.2-1.15 2.98-.78.83-2.06 1.48-3.14 1.4-.14-1.1.38-2.25 1.11-3 .76-.79 2.08-1.39 3.18-1.38ZM20.5 17.08c-.48 1.1-.71 1.59-1.32 2.57-.86 1.38-2.07 3.1-3.57 3.12-1.34.02-1.69-.87-3.51-.86-1.82.01-2.2.88-3.54.86-1.5-.02-2.64-1.56-3.5-2.94-2.4-3.85-2.65-8.37-1.17-10.75 1.05-1.68 2.71-2.66 4.27-2.66 1.59 0 2.59.88 3.91.88 1.28 0 2.06-.88 3.9-.88 1.4 0 2.88.76 3.93 2.07-3.45 1.89-2.89 6.81.6 8.59Z"/>
              </svg>
              Continue with Apple
            </button>
          </div>

          <div class="auth-divider">or sign up with Login ID</div>

          <form class="auth-form" id="signupForm" novalidate>
            <div class="field-group">
              <label class="field-label" for="signupNameInput">Full Name</label>
              <input class="field-input" id="signupNameInput" type="text" autocomplete="name" placeholder="Your name" required />
            </div>
            <div class="field-group">
              <label class="field-label" for="signupIdInput">Email or Login ID</label>
              <input class="field-input" id="signupIdInput" type="text" autocomplete="username" autocapitalize="none" spellcheck="false" placeholder="you@example.com or username" required />
            </div>
            <div class="field-group">
              <label class="field-label" for="signupPasswordInput">Password</label>
              <div class="pw-wrap">
                <input class="field-input" id="signupPasswordInput" type="password" minlength="8" autocomplete="new-password" placeholder="Create a strong password" required />
                <button class="pw-toggle" type="button" data-pw-target="signupPasswordInput">Show</button>
              </div>
              <div class="pw-rules" id="pwRulesList" aria-live="polite">
                <span class="pw-rule" id="pwReqLen">8+ characters</span>
                <span class="pw-rule" id="pwReqUpper">1 uppercase (A-Z)</span>
                <span class="pw-rule" id="pwReqLower">1 lowercase (a-z)</span>
                <span class="pw-rule" id="pwReqSpecial">1 special (!@#$...)</span>
              </div>
            </div>
            <div class="field-group">
              <label class="field-label" for="signupConfirmInput">Confirm Password</label>
              <div class="pw-wrap">
                <input class="field-input" id="signupConfirmInput" type="password" autocomplete="new-password" placeholder="Re-enter password" required />
                <button class="pw-toggle" type="button" data-pw-target="signupConfirmInput">Show</button>
              </div>
            </div>
            <div class="auth-msg hidden" id="signupMessage" role="alert"></div>
            <button class="auth-submit" id="signupSubmitBtn" type="submit">Create Account</button>
          </form>

          <p class="auth-footer">
            Already have an account?
            <button class="auth-link-btn" id="switchToLoginLink" type="button">Log in</button>
          </p>
        </div>
      </div>
    </section>

    <footer class="auth-footnote">&copy; 2026 Olirm. All rights reserved. &middot; <a href="privacy.html">Privacy</a> &middot; <a href="terms.html">Terms</a></footer>
  </div>

  <main class="phone-shell hidden" id="appShell">
    <div class="corner-contact-wrap" id="cornerContactWrap">
      <button class="corner-brand-btn" id="railHomeBtn" type="button" title="Contact Olirm" aria-label="Contact Olirm" aria-expanded="false">
        <img class="rail-brand-img" src="{icon_base}/favicon.svg?v=9" alt="Olirm" />
      </button>
      <div class="corner-contact-pop" id="cornerContactPop">
        <button type="button" class="corner-contact-confirm hold-btn" id="cornerContactConfirmBtn" aria-label="Hold to contact Olirm via Gmail">
          <span class="hold-fill" id="cornerContactFill" aria-hidden="true"></span>
          <span class="hold-label" id="cornerContactLabel">Contact us</span>
        </button>
        <span class="hold-toast" id="cornerContactToast" role="status" aria-live="polite">Hold to confirm</span>
      </div>
    </div>

    <nav class="icon-rail" id="iconRail" aria-label="Sidebar navigation">
      <div class="rail-mid-group">
        <button class="rail-btn" id="railResourcesBtn" type="button" title="Past Papers &amp; PDFs" aria-label="Past Papers and PDFs">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/>
          </svg>
        </button>
        <button class="rail-btn" id="railDesignBtn" type="button" title="Design Themes" aria-label="Design Themes">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="4" y="4" width="6.5" height="6.5" rx="2"/>
            <rect x="13.5" y="4" width="6.5" height="6.5" rx="2"/>
            <rect x="4" y="13.5" width="6.5" height="6.5" rx="2"/>
            <rect x="13.5" y="13.5" width="6.5" height="6.5" rx="2"/>
          </svg>
        </button>
        <button class="rail-btn" id="railVoiceBtn" type="button" title="Voice & Settings" aria-label="Voice and Settings">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="9" y="3" width="6" height="11" rx="3"/>
            <path d="M5 11a7 7 0 0 0 14 0"/>
            <line x1="12" y1="18" x2="12" y2="21"/>
          </svg>
        </button>
        <button class="rail-btn" id="railHistoryBtn" type="button" title="Chat History" aria-label="Chat History">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="12" cy="12" r="8.5"/>
            <polyline points="12 7.5 12 12 15.2 13.8"/>
          </svg>
        </button>
        <button class="rail-btn" id="railModeBtn" type="button" title="Call Mode" aria-label="Call Mode">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M22 10 12 5 2 10l10 5 10-5Z"/>
            <path d="M6 12.5V16c0 1.4 2.7 3 6 3s6-1.6 6-3v-3.5"/>
          </svg>
        </button>
      </div>

      <div class="rail-bottom-group">
        <button class="rail-btn rail-logout hidden" id="railLogoutBtn" type="button" title="Account & Log Out" aria-label="Account and Log Out">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
        </button>
      </div>
    </nav>

    <div class="top-bar">
      <span class="brand">
        <img src="{icon_base}/favicon.svg?v=9" alt="" width="22" height="22" style="display:block;object-fit:contain;" />
        Olirm
      </span>
      <div class="top-pills">
        <span class="top-mode-chip" id="topModeChip">FAST Guide</span>
        <span class="timer-pill hidden" id="timerPill">00:00</span>
        <div class="hold-pill-wrap">
          <button type="button" class="top-home-pill hold-btn" id="topHomeHoldBtn" data-hold-href="./" aria-label="Hold to return to Olirm website">
            <span class="hold-fill" id="topHomeHoldFill" aria-hidden="true"></span>
            <span class="hold-label" id="topHomeHoldLabel">&larr; Home</span>
          </button>
          <span class="hold-toast" id="topHomeHoldToast" role="status" aria-live="polite">Hold to go home</span>
        </div>
      </div>
    </div>

    <div class="drawer-backdrop hidden" id="drawerBackdrop"></div>
    <aside class="side-drawer hidden" id="accountPopover" role="dialog" aria-label="Chats, design, voice, and account settings">
      <div class="drawer-header">
        <span class="drawer-title" id="drawerPanelTitle">CHATS</span>
        <button class="drawer-close-btn" id="drawerCloseBtn" type="button" aria-label="Close panel">&times;</button>
      </div>

      <div class="hidden" id="panelChats" style="display:flex;flex-direction:column;gap:10px;flex:1;min-height:0;">
        <div id="chatListView" style="display:flex;flex-direction:column;gap:10px;flex:1;min-height:0;">
          <div class="chat-toolbar">
            <input class="chat-search-input" id="chatSearchInput" type="search" placeholder="Search your chats..." aria-label="Search your chats" />
          </div>
          <div class="chat-list" id="chatListHost">
            <div class="chat-empty">Up to 10 recent call chats are saved here (oldest is removed on the 11th call). Open any chat or tap Save to download it to your computer.</div>
          </div>
        </div>
        <div class="hidden" id="chatThreadView" style="display:flex;flex-direction:column;gap:8px;flex:1;min-height:0;">
          <div class="chat-thread-head">
            <button class="chat-back-btn" id="chatBackBtn" type="button">&larr; Back</button>
            <span class="chat-thread-title" id="chatThreadTitle">Conversation</span>
            <div class="chat-thread-actions">
              <button class="chat-thread-save-btn" id="chatThreadSaveBtn" type="button" title="Save chat to computer" aria-label="Save this chat to computer">Save</button>
              <button class="chat-thread-del-btn" id="chatThreadDelBtn" type="button" aria-label="Delete this chat">Delete</button>
            </div>
          </div>
          <div class="chat-bubbles" id="chatBubblesHost"></div>
          <button class="acc-action-btn" id="chatContinueBtn" type="button">Continue Voice Call</button>
        </div>
      </div>

      <div class="hidden" id="panelResources" style="display:flex;flex-direction:column;gap:10px;flex:1;min-height:0;">
        <div class="chat-toolbar">
          <input class="chat-search-input" id="resSearchInput" type="search" placeholder="Filter folders &amp; PDFs..." aria-label="Filter folders and PDFs" />
        </div>
        <div id="resFolderView" class="res-list">
          <div class="chat-empty">Loading PDF folders...</div>
        </div>
        <div class="hidden" id="resFilesView" style="display:flex;flex-direction:column;gap:8px;flex:1;min-height:0;">
          <div class="chat-thread-head">
            <button class="chat-back-btn" id="resBackBtn" type="button">&larr; Folders</button>
            <span class="chat-thread-title" id="resFolderTitle">Folder</span>
          </div>
          <div class="res-folder-hint">Double-click any paper to ask about it, or use the AI assistant below.</div>
          <div class="res-list" id="resFilesHost"></div>
          <div class="paper-ai-folder-bar" id="resFolderAiBar">
            <button class="paper-ai-open-btn" id="resFolderAiChatBtn" type="button" aria-label="Chat with Olirm AI about this folder">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
              <span>Ask Olirm AI</span>
            </button>
            <button class="paper-ai-mic-trigger" id="resFolderAiMicBtn" type="button" title="Ask Olirm by Voice" aria-label="Ask Olirm AI by Voice">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>
            </button>
          </div>
        </div>
      </div>

      <div class="hidden drawer-full-panel" id="panelDesign">
        <div class="acc-sec">
          <div class="acc-label">Choose Theme</div>
          <div class="voice-scroll-hint">Scroll to explore all 6 Olirm worlds &amp; mascots.</div>
          <div class="drawer-design-grid drawer-card-scroll" id="designPicker">
            <button class="design-option showcase-card active" type="button" data-theme-choice="light">
              <span class="showcase-stage" data-stage="light">
                <span class="showcase-watermark" aria-hidden="true">Azure</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-light" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Azure</span>
                  <span class="showcase-tag">Headphones</span>
                </span>
                <span class="showcase-sub">Sky blue studio &middot; Floating bubbles</span>
              </span>
            </button>
            <button class="design-option showcase-card" type="button" data-theme-choice="sunset">
              <span class="showcase-stage" data-stage="sunset">
                <span class="showcase-watermark" aria-hidden="true">Solara</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-sunset" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Solara</span>
                  <span class="showcase-tag">Lens</span>
                </span>
                <span class="showcase-sub">Warm amber studio &middot; Golden embers</span>
              </span>
            </button>
            <button class="design-option showcase-card" type="button" data-theme-choice="mint">
              <span class="showcase-stage" data-stage="mint">
                <span class="showcase-watermark" aria-hidden="true">Matrix</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-mint" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Matrix</span>
                  <span class="showcase-tag">Brackets</span>
                </span>
                <span class="showcase-sub">Neon green studio &middot; Code glyphs</span>
              </span>
            </button>
            <button class="design-option showcase-card" type="button" data-theme-choice="aurora">
              <span class="showcase-stage" data-stage="aurora">
                <span class="showcase-watermark" aria-hidden="true">Prism</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-aurora" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Prism</span>
                  <span class="showcase-tag">Stylus</span>
                </span>
                <span class="showcase-sub">Royal violet studio &middot; Sparkles</span>
              </span>
            </button>
            <button class="design-option showcase-card" type="button" data-theme-choice="pink">
              <span class="showcase-stage" data-stage="pink">
                <span class="showcase-watermark" aria-hidden="true">Pulse</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-pink" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Pulse</span>
                  <span class="showcase-tag">Megaphone</span>
                </span>
                <span class="showcase-sub">Coral rose studio &middot; Sound ripples</span>
              </span>
            </button>
            <button class="design-option showcase-card" type="button" data-theme-choice="ocean">
              <span class="showcase-stage" data-stage="ocean">
                <span class="showcase-watermark" aria-hidden="true">Tide</span>
                <canvas class="showcase-art-canvas" data-mascot="theme-ocean" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Tide</span>
                  <span class="showcase-tag">Charts</span>
                </span>
                <span class="showcase-sub">Teal ocean studio &middot; Wave ribbons</span>
              </span>
            </button>
          </div>
        </div>
      </div>

      <div class="hidden drawer-full-panel" id="panelVoice">
        <div class="acc-sec">
          <div class="acc-label">Voice Style</div>
          <div class="voice-scroll-hint">Scroll to preview &amp; pick your favorite voice.</div>
          <div class="drawer-card-scroll">
            <div class="acc-chips drawer-card-scroll" id="voicePicker" style="flex:0 0 auto;overflow:visible;padding:0;">
              <button class="acc-chip showcase-card" type="button" data-voice-choice="Achernar">
                <span class="showcase-stage" data-stage="cute">
                  <span class="showcase-watermark" aria-hidden="true">Cute</span>
                  <canvas class="showcase-art-canvas" data-mascot="voice-cute" width="152" height="118" aria-hidden="true"></canvas>
                  <span class="showcase-active-pill">Selected</span>
                </span>
                <span class="showcase-body">
                  <span class="showcase-title-row">
                    <span class="showcase-title">Cute</span>
                    <span class="showcase-tag">FAST Guide</span>
                  </span>
                  <span class="showcase-sub">Soft, playful &amp; friendly voice &mdash; default for FAST Guide</span>
                </span>
              </button>
              <button class="acc-chip showcase-card" type="button" data-voice-choice="Vindemiatrix">
                <span class="showcase-stage" data-stage="sweet">
                  <span class="showcase-watermark" aria-hidden="true">Sweet</span>
                  <canvas class="showcase-art-canvas" data-mascot="voice-sweet" width="152" height="118" aria-hidden="true"></canvas>
                  <span class="showcase-active-pill">Selected</span>
                </span>
                <span class="showcase-body">
                  <span class="showcase-title-row">
                    <span class="showcase-title">Sweet</span>
                    <span class="showcase-tag">Warm</span>
                  </span>
                  <span class="showcase-sub">Gentle, calm &amp; comforting tone for relaxed study chats</span>
                </span>
              </button>
              <button class="acc-chip showcase-card" type="button" data-voice-choice="Zephyr">
                <span class="showcase-stage" data-stage="bright">
                  <span class="showcase-watermark" aria-hidden="true">Bright</span>
                  <canvas class="showcase-art-canvas" data-mascot="voice-bright" width="152" height="118" aria-hidden="true"></canvas>
                  <span class="showcase-active-pill">Selected</span>
                </span>
                <span class="showcase-body">
                  <span class="showcase-title-row">
                    <span class="showcase-title">Bright</span>
                    <span class="showcase-tag">Past Papers</span>
                  </span>
                  <span class="showcase-sub">Crisp, energetic &amp; clear &mdash; default for Past Papers</span>
                </span>
              </button>
              <button class="acc-chip showcase-card" type="button" data-voice-choice="Aoede">
                <span class="showcase-stage" data-stage="breezy">
                  <span class="showcase-watermark" aria-hidden="true">Breezy</span>
                  <canvas class="showcase-art-canvas" data-mascot="voice-breezy" width="152" height="118" aria-hidden="true"></canvas>
                  <span class="showcase-active-pill">Selected</span>
                </span>
                <span class="showcase-body">
                  <span class="showcase-title-row">
                    <span class="showcase-title">Breezy</span>
                    <span class="showcase-tag">Translator</span>
                  </span>
                  <span class="showcase-sub">Smooth, effortless &amp; natural &mdash; default for Translator</span>
                </span>
              </button>
            </div>
            <div class="acc-sec hidden" id="changePwSection">
              <div class="acc-label">Change Password</div>
              <input class="acc-input" id="curPwInput" type="password" autocomplete="current-password" placeholder="Current password" />
              <input class="acc-input" id="newPwInput" type="password" autocomplete="new-password" placeholder="New password (8+, Aa, symbol)" />
              <button class="acc-action-btn" id="changePwSubmitBtn" type="button">Update Password</button>
              <div class="acc-msg hidden" id="changePwMsg"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="hidden drawer-full-panel" id="panelMode">
        <div class="acc-sec">
          <div class="acc-label">Call Mode</div>
          <div class="voice-scroll-hint">Each mode switches to its own dedicated voice &amp; greeting.</div>
          <div class="acc-chips three drawer-card-scroll" id="modePicker">
            <button class="acc-chip showcase-card" type="button" data-mode-choice="assistant">
              <span class="showcase-stage" data-stage="assistant">
                <span class="showcase-watermark" aria-hidden="true">Guide</span>
                <canvas class="showcase-art-canvas" data-mascot="mode-assistant" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active Mode</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">FAST Guide</span>
                  <span class="showcase-tag">Voice: Cute</span>
                </span>
                <span class="showcase-sub">FAST-NUCES campuses, FLEX, GPA rules, admissions &amp; everyday help</span>
              </span>
            </button>
            <button class="acc-chip showcase-card" type="button" data-mode-choice="tutor">
              <span class="showcase-stage" data-stage="tutor">
                <span class="showcase-watermark" aria-hidden="true">Papers</span>
                <canvas class="showcase-art-canvas" data-mascot="mode-tutor" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active Mode</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Past Papers</span>
                  <span class="showcase-tag">Voice: Bright</span>
                </span>
                <span class="showcase-sub">Exam tutor for PF, Calculus, English dry runs, labs &amp; viva practice</span>
              </span>
            </button>
            <button class="acc-chip showcase-card" type="button" data-mode-choice="translator">
              <span class="showcase-stage" data-stage="translator">
                <span class="showcase-watermark" aria-hidden="true">Live</span>
                <canvas class="showcase-art-canvas" data-mascot="mode-translator" width="152" height="118" aria-hidden="true"></canvas>
                <span class="showcase-active-pill">Active Mode</span>
              </span>
              <span class="showcase-body">
                <span class="showcase-title-row">
                  <span class="showcase-title">Translator</span>
                  <span class="showcase-tag">Voice: Breezy</span>
                </span>
                <span class="showcase-sub">Instant spoken Urdu / Roman Urdu &harr; English live translation</span>
              </span>
            </button>
          </div>
        </div>
      </div>

      <div class="hidden" id="panelAccount">
        <div class="acc-sec" id="drawerAuthActions">
          <div class="acc-label">Account</div>
          <button class="acc-logout-btn" id="logoutBtn" type="button">Log Out</button>
          <button class="acc-danger-btn" id="logoutAllBtn" type="button">Log Out All Devices</button>
        </div>
      </div>
    </aside>

    <section class="caller-stage">
      <div class="caller-backdrop-word" id="callerBackdropWord" aria-hidden="true">Azure</div>
      <div class="orb-3d-wrap" id="orbWrap" title="Tap me!" aria-label="Tap Olirm to interact">
        <svg class="orb-hud-ring" id="orbHudRing" viewBox="0 0 240 240" aria-hidden="true">
          <circle cx="120" cy="120" r="112" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="3 7" stroke-opacity="0.55" />
          <circle cx="120" cy="120" r="98" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="14 8" stroke-opacity="0.4" />
          <g id="hudTicksGroup" stroke="currentColor" stroke-width="1.2" stroke-opacity="0.55"></g>
        </svg>
        <canvas id="nuvosCall3dCanvas"></canvas>
      </div>
      <h1 class="caller-title" id="callerTitle">Olirm</h1>
      <p class="status-sub" id="statusText">Tap Start Call to talk</p>
      <div class="wave-wrap" aria-hidden="true">
        <canvas id="voiceWaveCanvas" width="320" height="44"></canvas>
      </div>
      <div id="mobActionHost" class="hidden" style="text-align:center;"></div>
    </section>

    <section class="controls">
      <div class="cam-preview-wrap hidden" id="camPreviewWrap">
        <video id="camPreviewVideo" autoplay playsinline muted></video>
        <button class="cam-flip-btn" id="camFlipBtn" type="button">Flip</button>
      </div>
      <button class="ctrl answer" id="startBtn">Start Call</button>
      <div class="btn-row hidden" id="inCallRow">
        <button class="ctrl mute" id="muteBtn">Mute</button>
        <button class="ctrl cam-btn hidden" id="camBtn" type="button">Cam</button>
        <button class="ctrl interrupt" id="interruptBtn">Interrupt</button>
        <button class="ctrl hangup" id="hangupBtn">Hang Up</button>
      </div>
    </section>
    <audio id="nuvosPlaybackAudio" autoplay playsinline class="hidden"></audio>

    <!-- Bottom-left circular Logout trigger expanding Hold-to-Confirm Logout pill -->
    <div class="corner-logout-wrap" id="cornerLogoutWrap">
      <button type="button" class="corner-logout-circle" id="cornerLogoutBtn" title="Log Out" aria-label="Log Out" aria-expanded="false">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
          <polyline points="16 17 21 12 16 7"/>
          <line x1="21" y1="12" x2="9" y2="12"/>
        </svg>
      </button>
      <div class="corner-logout-pop" id="cornerLogoutPop">
        <button type="button" class="corner-logout-confirm hold-btn" id="cornerLogoutConfirmBtn" aria-label="Hold to confirm logout">
          <span class="hold-fill" id="cornerLogoutFill" aria-hidden="true"></span>
          <span class="hold-label" id="cornerLogoutLabel">Hold to logout</span>
        </button>
        <span class="hold-toast toast-above" id="cornerLogoutToast" role="status" aria-live="polite">Hold to confirm</span>
      </div>
    </div>
    <!-- Double-Click Paper Quick-Ask Prompt (separate small box) -->
    <div class="paper-quick-ask hidden" id="paperQuickAskBox" role="dialog" aria-label="Ask Olirm AI about selected paper">
      <div class="paper-quick-head">
        <div>
          <div class="paper-quick-badge">Ask Olirm AI</div>
          <div class="paper-quick-title" id="paperQuickAskTitle">Selected Paper</div>
        </div>
        <button class="drawer-close-btn" id="paperQuickAskCloseBtn" type="button" aria-label="Close prompt">&times;</button>
      </div>
      <form class="paper-quick-form" id="paperQuickAskForm">
        <input class="paper-quick-input" id="paperQuickAskInput" type="text" placeholder="Ask anything about this document..." autocomplete="off" />
        <button class="paper-ai-mic-trigger" id="paperQuickAskMicBtn" type="button" title="Speak your question" aria-label="Speak your question">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>
        </button>
        <button class="paper-quick-send" id="paperQuickAskSendBtn" type="submit">Ask</button>
      </form>
    </div>

    <!-- Separate Floating Paper AI Chat & Voice Box -->
    <aside class="paper-ai-box hidden" id="paperAiBox" role="dialog" aria-label="Olirm Paper AI Assistant">
      <div class="paper-ai-head">
        <div class="paper-ai-head-left">
          <img src="{icon_base}/favicon.svg?v=9" alt="" width="24" height="24" style="display:block;flex-shrink:0;" />
          <div class="paper-ai-head-meta">
            <span class="paper-ai-title">Olirm Paper AI</span>
            <span class="paper-ai-ctx" id="paperAiContextPill">Course Documents Assistant</span>
          </div>
        </div>
        <div class="paper-ai-head-btns">
          <button class="paper-ai-icon-btn" id="paperAiSpeakToggle" type="button" title="Toggle voice replies" aria-label="Toggle voice replies">Voice</button>
          <button class="paper-ai-icon-btn" id="paperAiSaveBtn" type="button" title="Save chat to computer" aria-label="Save Paper AI chat to computer">Save</button>
          <button class="drawer-close-btn" id="paperAiCloseBtn" type="button" aria-label="Close Paper AI">&times;</button>
        </div>
      </div>
      <div class="paper-ai-messages" id="paperAiMessages"></div>
      <div class="paper-ai-status" id="paperAiStatus" role="status" aria-live="polite"></div>
      <form class="paper-ai-composer" id="paperAiForm">
        <textarea class="paper-ai-input" id="paperAiInput" rows="1" placeholder="Ask anything..."></textarea>
        <button class="paper-ai-mic-trigger" id="paperAiMicBtn" type="button" title="Ask by Voice" aria-label="Ask by Voice">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>
        </button>
        <button class="paper-ai-send" id="paperAiSendBtn" type="submit">Send</button>
      </form>
    </aside>
  </main>

  <script type="application/json" id="olirm-config">{cfg_json}</script>
{script_block}
</body>
</html>
"""


def render_mobile_call_js() -> str:
    """Return the standalone JavaScript bundle for Olirm (used inline locally or as docs/app.js)."""
    return _MOBILE_CALL_JS


_MOBILE_CALL_JS = r"""    if (window.top !== window.self) {
      try { window.top.location = window.self.location; } catch (_) { document.documentElement.textContent = ""; }
    }
    const INITIAL_CFG = JSON.parse((document.getElementById("olirm-config") && document.getElementById("olirm-config").textContent) || "{}");
    function getDefaultEdgeOrigin() {
      if (location.protocol === "https:" && location.hostname.endsWith(".pages.dev")) {
        return location.origin;
      }
      return "https://olirm.pages.dev";
    }
    let selectedMode = INITIAL_CFG.mode || "owner_command";

    const _urlSecret = INITIAL_CFG.authRequired ? "" : (new URLSearchParams(location.search).get("secret") || "");
    if (_urlSecret) {
      try { localStorage.setItem("nuvos_mobile_secret", _urlSecret); } catch (_) {}
    }
    function getMobileSecret() {
      if (INITIAL_CFG.authRequired) return "";
      try {
        return _urlSecret || localStorage.getItem("nuvos_mobile_secret") || "";
      } catch (_) {
        return _urlSecret;
      }
    }

    const startBtn = document.getElementById("startBtn");
    const inCallRow = document.getElementById("inCallRow");
    const muteBtn = document.getElementById("muteBtn");
    const interruptBtn = document.getElementById("interruptBtn");
    const hangupBtn = document.getElementById("hangupBtn");
    const statusText = document.getElementById("statusText");
    const timerPill = document.getElementById("timerPill");
    const mobActionHost = document.getElementById("mobActionHost");
    const designPicker = document.getElementById("designPicker");
    const drawerBackdrop = document.getElementById("drawerBackdrop");
    const drawerCloseBtn = document.getElementById("drawerCloseBtn");
    const drawerAuthActions = document.getElementById("drawerAuthActions");
    const orbHudRing = document.getElementById("orbHudRing");
    const hudTicksGroup = document.getElementById("hudTicksGroup");

    const THEME_STORAGE_KEY = "nuvos_design_theme";
    const THEME_META_COLORS = {
      light: "#78c4f4",
      cosmic: "#9f7aea",
      aurora: "#a37cf2",
      midnight: "#4fd1a5",
      pink: "#f48a9b",
      ocean: "#5dd6b8",
      sunset: "#eba834",
      mint: "#88e224",
      gold: "#f2be42",
      wine: "#f48a9b",
    };
    const THEME_ORB_PALETTES = {
      light: {
        idleCore: 0x1a4ed8, liveCore: 0x059669,
        idleInner: 0x78c4f4, liveInner: 0x34d399,
        ring1: 0x1a4ed8, ring2: 0x7dd3fc,
        light1: 0x1a4ed8, light2: 0x0284c7,
        waveFrom: "#1a4ed8", waveTo: "#0284c7",
      },
      cosmic: {
        idleCore: 0x5b21b6, liveCore: 0x7c3aed,
        idleInner: 0x9f7aea, liveInner: 0xc4b5fd,
        ring1: 0x5b21b6, ring2: 0xd8b4fe,
        light1: 0x6d28d9, light2: 0x9f7aea,
        waveFrom: "#5b21b6", waveTo: "#8b5cf6",
      },
      aurora: {
        idleCore: 0x4c1d95, liveCore: 0x7c3aed,
        idleInner: 0xa37cf2, liveInner: 0xd8b4fe,
        ring1: 0x4c1d95, ring2: 0xc4b5fd,
        light1: 0x6d28d9, light2: 0xa37cf2,
        waveFrom: "#4c1d95", waveTo: "#7c3aed",
      },
      midnight: {
        idleCore: 0x047857, liveCore: 0x059669,
        idleInner: 0x4fd1a5, liveInner: 0x6ee7b7,
        ring1: 0x047857, ring2: 0x6ee7b7,
        light1: 0x059669, light2: 0x4fd1a5,
        waveFrom: "#047857", waveTo: "#10b981",
      },
      pink: {
        idleCore: 0xbe123c, liveCore: 0xe11d48,
        idleInner: 0xf48a9b, liveInner: 0xfda4af,
        ring1: 0xbe123c, ring2: 0xfda4af,
        light1: 0xe11d48, light2: 0xfb7185,
        waveFrom: "#be123c", waveTo: "#f43f5e",
      },
      ocean: {
        idleCore: 0x0f766e, liveCore: 0x0d9488,
        idleInner: 0x5dd6b8, liveInner: 0x99f6e4,
        ring1: 0x0f766e, ring2: 0x5eead4,
        light1: 0x0d9488, light2: 0x5dd6b8,
        waveFrom: "#0f766e", waveTo: "#14b8a6",
      },
      sunset: {
        idleCore: 0xa83b14, liveCore: 0xd97706,
        idleInner: 0xeba834, liveInner: 0xfde047,
        ring1: 0xa83b14, ring2: 0xfcd34d,
        light1: 0xd97706, light2: 0xf59e0b,
        waveFrom: "#a83b14", waveTo: "#f59e0b",
      },
      mint: {
        idleCore: 0x15803d, liveCore: 0x16a34a,
        idleInner: 0x88e224, liveInner: 0xbef264,
        ring1: 0x15803d, ring2: 0xbef264,
        light1: 0x16a34a, light2: 0x84cc16,
        waveFrom: "#15803d", waveTo: "#22c55e",
      },
      gold: {
        idleCore: 0x9a3412, liveCore: 0xd97706,
        idleInner: 0xf2be42, liveInner: 0xfef08a,
        ring1: 0x9a3412, ring2: 0xfde047,
        light1: 0xb45309, light2: 0xf59e0b,
        waveFrom: "#9a3412", waveTo: "#d97706",
      },
      wine: {
        idleCore: 0xbe123c, liveCore: 0xe11d48,
        idleInner: 0xf48a9b, liveInner: 0xfda4af,
        ring1: 0xbe123c, ring2: 0xfda4af,
        light1: 0xe11d48, light2: 0xfb7185,
        waveFrom: "#be123c", waveTo: "#e11d48",
      },
    };
    let activeTheme = "light";
    let knownMemoryCount = 0;

    const THEME_DISPLAY_NAMES = {
      light: "Azure",
      sunset: "Solara",
      mint: "Matrix",
      aurora: "Prism",
      pink: "Pulse",
      ocean: "Tide",
    };
    const LEGACY_THEME_MAP = {
      lavender: "pink",
      wine: "pink",
      gold: "sunset",
      cosmic: "aurora",
      midnight: "ocean",
    };
    let themeWordSwapTimer = null;

    function applyDesignTheme(themeName, persist = true, instant = false) {
      const mapped = LEGACY_THEME_MAP[themeName] || themeName;
      const chosen = THEME_DISPLAY_NAMES[mapped] ? mapped : "light";
      activeTheme = chosen;
      if (instant && document.body) {
        document.body.classList.add("no-theme-transition");
      }
      document.body.dataset.theme = chosen;
      const metaTheme = document.querySelector('meta[name="theme-color"]');
      if (metaTheme) metaTheme.setAttribute("content", THEME_META_COLORS[chosen] || "#78c4f4");
      document.querySelectorAll("[data-theme-choice]").forEach((btn) => {
        const isCurrent = btn.getAttribute("data-theme-choice") === chosen;
        btn.classList.toggle("active", isCurrent);
        btn.setAttribute("aria-pressed", isCurrent ? "true" : "false");
      });
      const wordEl = document.getElementById("callerBackdropWord");
      const nextWord = THEME_DISPLAY_NAMES[chosen];
      if (wordEl && wordEl.textContent !== nextWord) {
        clearTimeout(themeWordSwapTimer);
        if (instant) {
          wordEl.classList.remove("is-swapping");
          wordEl.textContent = nextWord;
        } else {
          wordEl.classList.add("is-swapping");
          themeWordSwapTimer = setTimeout(() => {
            wordEl.textContent = nextWord;
            wordEl.classList.remove("is-swapping");
          }, 120);
        }
      } else if (instant && wordEl) {
        clearTimeout(themeWordSwapTimer);
        wordEl.classList.remove("is-swapping");
      }
      if (instant && document.body) {
        void document.body.offsetHeight;
        requestAnimationFrame(() => {
          document.body.classList.remove("no-theme-transition");
        });
      }
      if (persist) {
        saveScopedPreferences();
        syncUserPreferencesToServer();
      }
    }

    applyDesignTheme("light", false, true);

    if (designPicker) {
      designPicker.addEventListener("click", (e) => {
        e.stopPropagation();
        const opt = e.target.closest("[data-theme-choice]");
        if (!opt) return;
        applyDesignTheme(opt.getAttribute("data-theme-choice") || "light", true);
      });
    }
    document.addEventListener("click", () => {
      if (typeof toggleAccountPopover === "function") toggleAccountPopover(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (typeof toggleAccountPopover === "function") toggleAccountPopover(false);
      }
    });

    // Voice & mode preferences + Account popover (DOM nodes only)
    const VOICE_STORAGE_KEY = "nuvos_voice_v2";
    const MODE_STORAGE_KEY = "nuvos_call_mode";
    const ALLOWED_VOICE_LIST = ["Achernar", "Vindemiatrix", "Zephyr", "Aoede", "Leda", "Puck"];
    const ALLOWED_MODE_LIST = ["assistant", "translator", "tutor"];
    const MODE_CONFIG = {
      assistant: {
        label: "FAST Guide",
        defaultVoice: "Achernar",
        greeting: "Hey, I am Olirm, your FAST AI Guide. How can I help you?",
      },
      tutor: {
        label: "Past Papers",
        defaultVoice: "Zephyr",
        greeting: "Hey, I am Olirm, your Past Papers Guide. Which subject or past paper would you like to practice?",
      },
      translator: {
        label: "Translator",
        defaultVoice: "Aoede",
        greeting: "Hey, I am Olirm, your Live Translator. Speak in any language and I will translate right away.",
      },
    };
    let modeVoices = {
      assistant: MODE_CONFIG.assistant.defaultVoice,
      tutor: MODE_CONFIG.tutor.defaultVoice,
      translator: MODE_CONFIG.translator.defaultVoice,
    };
    function getVoiceForMode(mode) {
      const cfg = MODE_CONFIG[mode] || MODE_CONFIG.assistant;
      const v = modeVoices[mode];
      return ALLOWED_VOICE_LIST.indexOf(v) !== -1 ? v : cfg.defaultVoice;
    }
    let selectedVoice = MODE_CONFIG.assistant.defaultVoice;
    let selectedCallMode = "assistant";

    const accountBtn = document.getElementById("railHistoryBtn");
    const accountPopover = document.getElementById("accountPopover");
    const drawerPanelTitle = document.getElementById("drawerPanelTitle");
    const panelChats = document.getElementById("panelChats");
    const panelResources = document.getElementById("panelResources");
    const panelDesign = document.getElementById("panelDesign");
    const panelVoice = document.getElementById("panelVoice");
    const panelMode = document.getElementById("panelMode");
    const panelAccount = document.getElementById("panelAccount");
    const railHomeBtn = document.getElementById("railHomeBtn");
    const railResourcesBtn = document.getElementById("railResourcesBtn");
    const resSearchInput = document.getElementById("resSearchInput");
    const resFolderView = document.getElementById("resFolderView");
    const resFilesView = document.getElementById("resFilesView");
    const resBackBtn = document.getElementById("resBackBtn");
    const resFolderTitle = document.getElementById("resFolderTitle");
    const resFilesHost = document.getElementById("resFilesHost");
    const railDesignBtn = document.getElementById("railDesignBtn");
    const railVoiceBtn = document.getElementById("railVoiceBtn");
    const railHistoryBtn = document.getElementById("railHistoryBtn");
    const railModeBtn = document.getElementById("railModeBtn");
    const railLogoutBtn = document.getElementById("railLogoutBtn");
    const chatListView = document.getElementById("chatListView");
    const chatThreadView = document.getElementById("chatThreadView");
    const chatSearchInput = document.getElementById("chatSearchInput");
    const chatListHost = document.getElementById("chatListHost");
    const chatBackBtn = document.getElementById("chatBackBtn");
    const chatThreadSaveBtn = document.getElementById("chatThreadSaveBtn");
    const chatThreadDelBtn = document.getElementById("chatThreadDelBtn");
    const chatThreadTitle = document.getElementById("chatThreadTitle");
    const chatBubblesHost = document.getElementById("chatBubblesHost");
    const chatContinueBtn = document.getElementById("chatContinueBtn");
    const voicePicker = document.getElementById("voicePicker");
    const modePicker = document.getElementById("modePicker");
    const changePwSection = document.getElementById("changePwSection");
    const curPwInput = document.getElementById("curPwInput");
    const newPwInput = document.getElementById("newPwInput");
    const changePwSubmitBtn = document.getElementById("changePwSubmitBtn");
    const changePwMsg = document.getElementById("changePwMsg");
    const logoutAllBtn = document.getElementById("logoutAllBtn");

    let activePanelName = "";
    let activeConversationId = "";
    let viewingConversationId = "";
    let viewingConversationData = null;
    let chatSearchTimer = null;
    let isConnectingCall = false;

    function getPrefsStorageKey(userId) {
      const uid = String(userId || (currentUser && currentUser.id) || "").trim();
      return uid ? "olirm_prefs_" + uid : "";
    }

    function saveScopedPreferences(userId) {
      const key = getPrefsStorageKey(userId);
      if (!key) return;
      try {
        localStorage.setItem(key, JSON.stringify({
          design_theme: activeTheme || "light",
          voice_style: selectedVoice || getVoiceForMode(selectedCallMode),
          call_mode: selectedCallMode || "assistant",
          mode_voices: {
            assistant: modeVoices.assistant || MODE_CONFIG.assistant.defaultVoice,
            tutor: modeVoices.tutor || MODE_CONFIG.tutor.defaultVoice,
            translator: modeVoices.translator || MODE_CONFIG.translator.defaultVoice,
          },
        }));
      } catch (_) {}
    }

    function loadScopedPreferences(userId) {
      const key = getPrefsStorageKey(userId);
      if (!key) return null;
      try {
        const raw = localStorage.getItem(key);
        if (!raw) return null;
        const parsed = JSON.parse(raw);
        return parsed && typeof parsed === "object" ? parsed : null;
      } catch (_) {
        return null;
      }
    }

    function applyUserPreferences(prefs, userId, instant = false) {
      const p = prefs && typeof prefs === "object" ? prefs : null;
      if (!p) return;
      if (p.mode_voices && typeof p.mode_voices === "object") {
        ALLOWED_MODE_LIST.forEach((m) => {
          if (p.mode_voices[m] && ALLOWED_VOICE_LIST.indexOf(p.mode_voices[m]) !== -1) {
            modeVoices[m] = p.mode_voices[m];
          }
        });
      }
      if (p.design_theme && (THEME_DISPLAY_NAMES[LEGACY_THEME_MAP[p.design_theme] || p.design_theme] || THEME_ORB_PALETTES[p.design_theme])) {
        applyDesignTheme(p.design_theme, false, instant);
      }
      if (p.call_mode && ALLOWED_MODE_LIST.indexOf(p.call_mode) !== -1) {
        selectedCallMode = p.call_mode;
      }
      if (p.voice_style && ALLOWED_VOICE_LIST.indexOf(p.voice_style) !== -1) {
        selectedVoice = p.voice_style;
        modeVoices[selectedCallMode] = p.voice_style;
      } else {
        selectedVoice = getVoiceForMode(selectedCallMode);
      }
      refreshPickerChips();
      saveScopedPreferences(userId);
    }

    function syncUserPreferencesToServer() {
      if (!AUTH_REQUIRED || !authToken) return;
      const tok = authToken;
      const edgeBase = authEdgeBase || getDefaultEdgeOrigin();
      fetchWithTimeout(`${edgeBase}/api/user/preferences`, {
        method: "POST",
        credentials: "include",
        headers: buildApiHeaders(true, tok),
        body: JSON.stringify({
          design_theme: activeTheme || "light",
          voice_style: selectedVoice || getVoiceForMode(selectedCallMode),
          call_mode: selectedCallMode || "assistant",
        }),
      }, 4500).catch(() => {});
    }

    function resetClientAccountState() {
      setStoredToken("");
      activeConversationId = "";
      viewingConversationId = "";
      viewingConversationData = null;
      currentUser = null;
      knownMemoryCount = 0;
      activeTheme = "light";
      modeVoices = {
        assistant: MODE_CONFIG.assistant.defaultVoice,
        tutor: MODE_CONFIG.tutor.defaultVoice,
        translator: MODE_CONFIG.translator.defaultVoice,
      };
      selectedCallMode = "assistant";
      selectedVoice = MODE_CONFIG.assistant.defaultVoice;
      try {
        localStorage.removeItem(THEME_STORAGE_KEY);
        localStorage.removeItem(VOICE_STORAGE_KEY);
        localStorage.removeItem(MODE_STORAGE_KEY);
      } catch (_) {}
      applyDesignTheme("light", false, true);
      refreshPickerChips();
      if (chatSearchInput) chatSearchInput.value = "";
      if (chatListHost) {
        chatListHost.textContent = "";
        const empty = document.createElement("div");
        empty.className = "chat-empty";
        empty.textContent = "Up to 10 recent call chats are saved here (oldest is removed on the 11th call). Open any chat or tap Save to download it to your computer.";
        chatListHost.appendChild(empty);
      }
      if (chatBubblesHost) chatBubblesHost.textContent = "";
      if (typeof resetPaperAiState === "function") resetPaperAiState();
      showChatListMode();
    }

    function refreshPickerChips() {
      if (voicePicker) {
        voicePicker.querySelectorAll("[data-voice-choice]").forEach((btn) => {
          btn.classList.toggle("active", btn.getAttribute("data-voice-choice") === selectedVoice);
        });
      }
      if (modePicker) {
        modePicker.querySelectorAll("[data-mode-choice]").forEach((btn) => {
          btn.classList.toggle("active", btn.getAttribute("data-mode-choice") === selectedCallMode);
        });
      }
      const modeChipEl = document.getElementById("topModeChip");
      const modeLabels = {
        assistant: "FAST Guide",
        tutor: "Past Papers",
        translator: "Translator",
      };
      const chipText = modeLabels[selectedCallMode] || modeLabels.assistant;
      if (modeChipEl && modeChipEl.textContent !== chipText) modeChipEl.textContent = chipText;
    }
    refreshPickerChips();

    function showAccountMsg(el, text, cls) {
      if (!el) return;
      el.textContent = text || "";
      el.classList.remove("hidden", "ok", "err");
      if (!text) { el.classList.add("hidden"); return; }
      if (cls) el.classList.add(cls);
    }

    function formatShortTime(ts) {
      const n = Number(ts || 0);
      if (!n) return "";
      try {
        const d = new Date(n);
        const sameDay = d.toDateString() === new Date().toDateString();
        return sameDay
          ? d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
          : d.toLocaleDateString([], { month: "short", day: "numeric" });
      } catch (_) {
        return "";
      }
    }

    function showChatListMode() {
      viewingConversationData = null;
      if (chatThreadView) chatThreadView.classList.add("hidden");
      if (chatListView) chatListView.classList.remove("hidden");
    }

    function showChatThreadMode() {
      if (chatListView) chatListView.classList.add("hidden");
      if (chatThreadView) chatThreadView.classList.remove("hidden");
    }

    function createDownloadSvgIcon() {
      const ns = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(ns, "svg");
      svg.setAttribute("width", "14");
      svg.setAttribute("height", "14");
      svg.setAttribute("viewBox", "0 0 24 24");
      svg.setAttribute("fill", "none");
      svg.setAttribute("stroke", "currentColor");
      svg.setAttribute("stroke-width", "2.1");
      svg.setAttribute("stroke-linecap", "round");
      svg.setAttribute("stroke-linejoin", "round");
      svg.setAttribute("aria-hidden", "true");
      const p1 = document.createElementNS(ns, "path");
      p1.setAttribute("d", "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4");
      const p2 = document.createElementNS(ns, "polyline");
      p2.setAttribute("points", "7 10 12 15 17 10");
      const p3 = document.createElementNS(ns, "line");
      p3.setAttribute("x1", "12");
      p3.setAttribute("y1", "15");
      p3.setAttribute("x2", "12");
      p3.setAttribute("y2", "3");
      svg.appendChild(p1);
      svg.appendChild(p2);
      svg.appendChild(p3);
      return svg;
    }

    function slugifyChatFilename(title) {
      return String(title || "chat")
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "")
        .slice(0, 48) || "chat";
    }

    function formatChatTranscriptText(conversation, messages) {
      const title = String((conversation && conversation.title) || "Olirm Voice Conversation");
      const savedAt = new Date().toLocaleString();
      const lines = [
        "Olirm Voice Chat Transcript",
        "===========================",
        `Title: ${title}`,
        `Saved: ${savedAt}`,
        `Messages: ${Array.isArray(messages) ? messages.length : 0}`,
        "",
      ];
      if (!Array.isArray(messages) || !messages.length) {
        lines.push("(No messages in this conversation.)");
      } else {
        messages.forEach((msg) => {
          const role = msg && msg.role === "user" ? "You" : "Olirm";
          const ts = msg && msg.created_at ? new Date(Number(msg.created_at)).toLocaleString() : "";
          const header = ts ? `[${ts}] ${role}:` : `${role}:`;
          lines.push(header);
          lines.push(String((msg && msg.content) || ""));
          lines.push("");
        });
      }
      return lines.join("\n");
    }

    function triggerTextFileDownload(filename, content) {
      const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      a.style.display = "none";
      a.addEventListener("click", (ev) => ev.stopPropagation());
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    function markSaveBtnFeedback(btnEl, isTextBtn) {
      if (!btnEl) return;
      btnEl.classList.add("is-saved");
      if (isTextBtn) {
        const prev = btnEl.dataset.origLabel || btnEl.textContent || "Save";
        btnEl.dataset.origLabel = prev;
        btnEl.textContent = "Saved ✓";
        setTimeout(() => {
          btnEl.classList.remove("is-saved");
          btnEl.textContent = prev;
        }, 1600);
      } else {
        setTimeout(() => {
          btnEl.classList.remove("is-saved");
        }, 1600);
      }
    }

    async function saveChatConversationToComputer(convId, fallbackTitle, preloadedData, btnEl) {
      if (!convId) return;
      const isTextBtn = Boolean(btnEl && btnEl.id === "chatThreadSaveBtn");
      try {
        let payload = preloadedData;
        if (!payload || !Array.isArray(payload.messages)) {
          if (!AUTH_REQUIRED || !authToken) return;
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) return;
          const resp = await fetchWithTimeout(`${edgeBase}/api/chats/messages?conversation_id=${encodeURIComponent(convId)}`, {
            credentials: "include",
            headers: buildApiHeaders(false, authToken),
            cache: "no-store",
          }, 5000);
          if (resp.status === 401) { handleExpiredSession(); return; }
          if (!resp.ok) return;
          const data = await resp.json();
          payload = {
            conversation: data.conversation || { id: convId, title: fallbackTitle || "Conversation" },
            messages: Array.isArray(data.messages) ? data.messages : [],
          };
        }
        const conv = payload.conversation || { id: convId, title: fallbackTitle || "Conversation" };
        const text = formatChatTranscriptText(conv, payload.messages);
        const dateStamp = new Date().toISOString().slice(0, 10);
        const filename = `olirm-chat-${slugifyChatFilename(conv.title || fallbackTitle)}-${dateStamp}.txt`;
        triggerTextFileDownload(filename, text);
        markSaveBtnFeedback(btnEl, isTextBtn);
      } catch (_) {}
    }

    function renderChatEmpty(msg) {
      if (!chatListHost) return;
      chatListHost.textContent = "";
      const empty = document.createElement("div");
      empty.className = "chat-empty";
      empty.textContent = msg;
      chatListHost.appendChild(empty);
    }

    const CHAT_SHORT_NAME_POOL = [
      "Nova Chat", "Echo Note", "Lumen Talk", "Pulse Log", "Orbit Chat",
      "Aria Note", "Vibe Talk", "Breeze Log", "Prism Chat", "Aura Note",
      "Solara Talk", "Tide Log", "Quill Note", "Kite Chat", "Spark Talk",
      "Drift Log", "Halo Chat", "Lyric Note", "Crest Talk", "Sora Log",
    ];
    const CHAT_STOP_WORDS = new Set([
      "hey", "hi", "hello", "yo", "hola", "salam", "assalam", "assalamualaikum", "alaikum",
      "olirm", "umm", "uh", "hmm", "ah", "oh", "well", "so", "like", "just", "actually",
      "please", "plz", "thanks", "thank", "you", "your", "yours", "are", "is", "am", "was",
      "were", "be", "been", "being", "what", "whats", "who", "whos", "how", "hows", "when",
      "where", "why", "which", "can", "cant", "cannot", "could", "would", "should", "will",
      "shall", "do", "does", "did", "dont", "have", "has", "had", "hear", "hearing", "say",
      "saying", "said", "talk", "talking", "speak", "speaking", "tell", "me", "my", "mine",
      "i", "im", "ive", "we", "our", "us", "it", "its", "this", "that", "these", "those",
      "there", "here", "the", "a", "an", "and", "or", "but", "if", "to", "for", "of", "in",
      "on", "at", "by", "with", "from", "about", "want", "need", "know", "help", "give",
      "show", "make", "good", "morning", "evening", "afternoon", "night", "today", "now",
      "right", "voice", "conversation", "new", "chat", "ok", "okay", "yeah", "yes", "no",
    ]);

    function hashChatSeed(str) {
      let h = 2166136261;
      const s = String(str || "olirm");
      for (let i = 0; i < s.length; i++) {
        h ^= s.charCodeAt(i);
        h = Math.imul(h, 16777619);
      }
      return Math.abs(h >>> 0);
    }

    function toTitleWord(w) {
      const lower = w.toLowerCase();
      if (["fast", "gpa", "pf", "oop", "dsa", "dbms", "os", "ai", "ml", "cn", "cfd", "pdf", "api", "sql", "cpp", "c++"].includes(lower)) {
        return lower.toUpperCase();
      }
      return lower.charAt(0).toUpperCase() + lower.slice(1);
    }

    function pickUniquePoolTitle(seed, usedSet) {
      const start = hashChatSeed(seed) % CHAT_SHORT_NAME_POOL.length;
      for (let i = 0; i < CHAT_SHORT_NAME_POOL.length; i++) {
        const cand = CHAT_SHORT_NAME_POOL[(start + i) % CHAT_SHORT_NAME_POOL.length];
        if (!usedSet || !usedSet.has(cand.toLowerCase())) {
          if (usedSet) usedSet.add(cand.toLowerCase());
          return cand;
        }
      }
      const base = CHAT_SHORT_NAME_POOL[start];
      let n = 2;
      while (usedSet && usedSet.has(`${base} ${n}`.toLowerCase())) n++;
      const out = `${base} ${n}`;
      if (usedSet) usedSet.add(out.toLowerCase());
      return out;
    }

    function buildShortUniqueChatTitle(rawTitle, convId, usedSet) {
      let raw = String(rawTitle || "").replace(/\s+/g, " ").trim();
      const isPaper = /^paper\s*ai\s*[:·-]/i.test(raw);
      raw = raw.replace(/^paper\s*ai\s*[:·-]\s*/i, "").replace(/\.{2,}$/g, "").replace(/^#\d+\s*[·-]\s*/, "");
      // Filter filler phrases before extracting topic keywords
      const cleaned = raw.replace(/['’]s\b/gi, "").replace(/[^a-zA-Z0-9+\s]/g, " ");
      const words = cleaned
        .split(/\s+/)
        .filter((w) => w.length >= 2 && !CHAT_STOP_WORDS.has(w.toLowerCase()));

      let candidate = "";
      if (words.length > 0) {
        const chosen = [];
        for (const w of words) {
          const tw = toTitleWord(w);
          const next = chosen.concat(tw).join(" ");
          if (next.length > (isPaper ? 16 : 21) || chosen.length >= (isPaper ? 2 : 3)) break;
          if (!chosen.some((x) => x.toLowerCase() === tw.toLowerCase())) chosen.push(tw);
        }
        if (chosen.length > 0) {
          candidate = isPaper ? `Paper · ${chosen.join(" ")}` : chosen.join(" ");
        }
      }
      if (!candidate) {
        return pickUniquePoolTitle(convId || raw || "chat", usedSet);
      }
      const key = candidate.toLowerCase();
      if (usedSet && usedSet.has(key)) {
        const fallback = pickUniquePoolTitle((convId || "") + ":" + candidate, usedSet);
        return fallback;
      }
      if (usedSet) usedSet.add(key);
      return candidate;
    }

    function renderChatRows(items) {
      if (!chatListHost) return;
      chatListHost.textContent = "";
      if (!Array.isArray(items) || !items.length) {
        renderChatEmpty("No conversations yet. Tap Start Call to create your first chat.");
        return;
      }
      const usedTitles = new Set();
      items.forEach((c) => {
        const convId = String(c.id || "");
        const shortTitle = buildShortUniqueChatTitle(c.title || "", convId, usedTitles);
        const wrap = document.createElement("div");
        wrap.className = "chat-row-wrap";
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chat-row";
        const t = document.createElement("span");
        t.className = "chat-row-title";
        t.textContent = shortTitle;
        const p = document.createElement("span");
        p.className = "chat-row-preview";
        p.textContent = String(c.preview || "Open to view messages");
        const m = document.createElement("span");
        m.className = "chat-row-meta";
        const cnt = Number(c.message_count || 0);
        const dt = formatShortTime(c.updated_at || c.created_at);
        m.textContent = `${cnt} msg${cnt === 1 ? "" : "s"}${dt ? " · " + dt : ""}`;
        btn.appendChild(t);
        btn.appendChild(p);
        btn.appendChild(m);
        btn.addEventListener("click", () => openChatThread(convId, shortTitle));

        const actionsWrap = document.createElement("div");
        actionsWrap.className = "chat-row-actions";

        const saveBtn = document.createElement("button");
        saveBtn.type = "button";
        saveBtn.className = "chat-save-btn";
        saveBtn.title = "Save chat to computer";
        saveBtn.setAttribute("aria-label", "Save chat to computer");
        saveBtn.appendChild(createDownloadSvgIcon());
        saveBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          saveChatConversationToComputer(convId, shortTitle, null, saveBtn);
        });

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "chat-del-btn";
        delBtn.title = "Delete chat";
        delBtn.setAttribute("aria-label", "Delete chat");
        delBtn.textContent = "🗑";
        delBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          deleteChatConversation(convId);
        });

        actionsWrap.appendChild(saveBtn);
        actionsWrap.appendChild(delBtn);
        wrap.appendChild(btn);
        wrap.appendChild(actionsWrap);
        chatListHost.appendChild(wrap);
      });
    }

    async function deleteChatConversation(convId) {
      if (!convId || !AUTH_REQUIRED || !authToken) return;
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase) return;
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats/delete`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({ conversation_id: convId }),
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) return;
        if (activeConversationId === convId) activeConversationId = "";
        if (viewingConversationId === convId) {
          viewingConversationId = "";
          showChatListMode();
        }
        const q = (chatSearchInput && chatSearchInput.value || "").trim();
        loadChatConversations(q);
      } catch (_) {}
    }

    async function loadChatConversations(query = "") {
      if (!chatListHost) return;
      if (!AUTH_REQUIRED || !authToken) {
        renderChatEmpty("Sign in to view your personal conversation history.");
        return;
      }
      renderChatEmpty("Loading chats...");
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase) { renderChatEmpty("Unable to load chats right now."); return; }
        const qs = query ? `?q=${encodeURIComponent(query)}` : "";
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats${qs}`, {
          credentials: "include",
          headers: buildApiHeaders(false, authToken),
          cache: "no-store",
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) { renderChatEmpty("Unable to load chats right now."); return; }
        const data = await resp.json();
        renderChatRows(data.conversations || []);
      } catch (_) {
        renderChatEmpty("Unable to load chats right now.");
      }
    }

    async function openChatThread(convId, fallbackTitle) {
      if (!convId || !chatBubblesHost) return;
      viewingConversationId = convId;
      viewingConversationData = null;
      if (chatThreadTitle) chatThreadTitle.textContent = fallbackTitle || "Conversation";
      chatBubblesHost.textContent = "";
      const loading = document.createElement("div");
      loading.className = "chat-empty";
      loading.textContent = "Loading messages...";
      chatBubblesHost.appendChild(loading);
      showChatThreadMode();
      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase || !authToken) return;
        const resp = await fetchWithTimeout(`${edgeBase}/api/chats/messages?conversation_id=${encodeURIComponent(convId)}`, {
          credentials: "include",
          headers: buildApiHeaders(false, authToken),
          cache: "no-store",
        }, 5000);
        if (resp.status === 401) { handleExpiredSession(); return; }
        if (!resp.ok) {
          chatBubblesHost.textContent = "";
          const errDiv = document.createElement("div");
          errDiv.className = "chat-empty";
          errDiv.textContent = "Could not load this conversation.";
          chatBubblesHost.appendChild(errDiv);
          return;
        }
        const data = await resp.json();
        if (data.conversation && data.conversation.title && chatThreadTitle) {
          chatThreadTitle.textContent = String(data.conversation.title);
        }
        const msgs = Array.isArray(data.messages) ? data.messages : [];
        viewingConversationData = {
          conversation: data.conversation || { id: convId, title: fallbackTitle || "Conversation" },
          messages: msgs,
        };
        chatBubblesHost.textContent = "";
        if (!msgs.length) {
          const empty = document.createElement("div");
          empty.className = "chat-empty";
          empty.textContent = "No messages in this conversation yet.";
          chatBubblesHost.appendChild(empty);
          return;
        }
        msgs.forEach((msg) => {
          const b = document.createElement("div");
          b.className = "chat-bubble " + (msg.role === "user" ? "user" : "assistant");
          const txt = document.createElement("div");
          renderRichTextInto(txt, String(msg.content || ""));
          const meta = document.createElement("div");
          meta.className = "chat-bubble-meta";
          meta.textContent = (msg.role === "user" ? "You" : "Olirm") + (msg.created_at ? " · " + formatShortTime(msg.created_at) : "");
          b.appendChild(txt);
          b.appendChild(meta);
          chatBubblesHost.appendChild(b);
        });
        chatBubblesHost.scrollTop = chatBubblesHost.scrollHeight;
      } catch (_) {
        chatBubblesHost.textContent = "";
        const errDiv = document.createElement("div");
        errDiv.className = "chat-empty";
        errDiv.textContent = "Could not load this conversation.";
        chatBubblesHost.appendChild(errDiv);
      }
    }

    let resourcesManifest = null;
    let resourcesLoading = false;
    let activeResourceFolder = null;

    function formatPdfSize(kb) {
      const n = Number(kb) || 0;
      if (n >= 1024) return (n / 1024).toFixed(1) + " MB";
      return n + " KB";
    }

    function createFolderSvgIcon() {
      const ns = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(ns, "svg");
      svg.setAttribute("width", "17"); svg.setAttribute("height", "17");
      svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("fill", "none");
      svg.setAttribute("stroke", "currentColor"); svg.setAttribute("stroke-width", "1.9");
      svg.setAttribute("stroke-linecap", "round"); svg.setAttribute("stroke-linejoin", "round");
      svg.setAttribute("aria-hidden", "true");
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d", "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z");
      svg.appendChild(path);
      return svg;
    }

    function appendInlineCodeRuns(targetEl, lineText) {
      const s = String(lineText || "");
      const inlineRe = /`([^`\n]+)`/g;
      let lastIdx = 0;
      let match;
      while ((match = inlineRe.exec(s)) !== null) {
        if (match.index > lastIdx) {
          targetEl.appendChild(document.createTextNode(s.slice(lastIdx, match.index)));
        }
        const codeEl = document.createElement("code");
        codeEl.className = "paper-inline-code";
        codeEl.textContent = match[1];
        targetEl.appendChild(codeEl);
        lastIdx = inlineRe.lastIndex;
      }
      if (lastIdx < s.length) {
        targetEl.appendChild(document.createTextNode(s.slice(lastIdx)));
      }
    }

    function copyTextSafe(text, btn) {
      const done = () => {
        if (!btn) return;
        btn.classList.add("is-copied");
        btn.textContent = "Copied ✓";
        setTimeout(() => {
          btn.classList.remove("is-copied");
          btn.textContent = "Copy";
        }, 1500);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(() => {
          try {
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            document.body.removeChild(ta);
            done();
          } catch (_) {}
        });
      } else {
        try {
          const ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          done();
        } catch (_) {}
      }
    }

    function renderRichTextInto(container, rawText) {
      container.textContent = "";
      const text = String(rawText || "").replace(/\r\n/g, "\n");
      const fenceRe = /```([a-zA-Z0-9_+#.-]*)\n?([\s\S]*?)```/g;
      let lastIdx = 0;
      let match;
      while ((match = fenceRe.exec(text)) !== null) {
        if (match.index > lastIdx) {
          const before = text.slice(lastIdx, match.index);
          if (before.trim()) {
            const p = document.createElement("div");
            p.className = "paper-msg-text";
            appendInlineCodeRuns(p, before.trim());
            container.appendChild(p);
          }
        }
        const lang = (match[1] || "code").trim();
        const codeBody = String(match[2] || "").replace(/\n$/, "");
        const block = document.createElement("div");
        block.className = "paper-code-block";
        const head = document.createElement("div");
        head.className = "paper-code-head";
        const langEl = document.createElement("span");
        langEl.className = "paper-code-lang";
        langEl.textContent = lang;
        const copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "paper-code-copy";
        copyBtn.textContent = "Copy";
        copyBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          copyTextSafe(codeBody, copyBtn);
        });
        head.appendChild(langEl);
        head.appendChild(copyBtn);
        const pre = document.createElement("pre");
        pre.className = "paper-code-pre";
        const codeEl = document.createElement("code");
        codeEl.textContent = codeBody;
        pre.appendChild(codeEl);
        block.appendChild(head);
        block.appendChild(pre);
        container.appendChild(block);
        lastIdx = fenceRe.lastIndex;
      }
      if (lastIdx < text.length) {
        const tail = text.slice(lastIdx).trim();
        if (tail) {
          const p = document.createElement("div");
          p.className = "paper-msg-text";
          appendInlineCodeRuns(p, tail);
          container.appendChild(p);
        }
      }
      if (!container.childNodes.length && text.trim()) {
        container.textContent = text;
      }
    }

    // Separate Floating Paper AI Assistant & Double-Click Quick-Ask Controller
    const resFolderAiBar = document.getElementById("resFolderAiBar");
    const resFolderAiChatBtn = document.getElementById("resFolderAiChatBtn");
    const resFolderAiMicBtn = document.getElementById("resFolderAiMicBtn");
    const paperQuickAskBox = document.getElementById("paperQuickAskBox");
    const paperQuickAskTitle = document.getElementById("paperQuickAskTitle");
    const paperQuickAskForm = document.getElementById("paperQuickAskForm");
    const paperQuickAskInput = document.getElementById("paperQuickAskInput");
    const paperQuickAskMicBtn = document.getElementById("paperQuickAskMicBtn");
    const paperQuickAskCloseBtn = document.getElementById("paperQuickAskCloseBtn");
    const paperAiBox = document.getElementById("paperAiBox");
    const paperAiContextPill = document.getElementById("paperAiContextPill");
    const paperAiSpeakToggle = document.getElementById("paperAiSpeakToggle");
    const paperAiSaveBtn = document.getElementById("paperAiSaveBtn");
    const paperAiCloseBtn = document.getElementById("paperAiCloseBtn");
    const paperAiMessages = document.getElementById("paperAiMessages");
    const paperAiStatus = document.getElementById("paperAiStatus");
    const paperAiForm = document.getElementById("paperAiForm");
    const paperAiInput = document.getElementById("paperAiInput");
    const paperAiMicBtn = document.getElementById("paperAiMicBtn");
    const paperAiSendBtn = document.getElementById("paperAiSendBtn");

    let paperQuickContext = { folderName: "", paperTitle: "", paperFile: "" };
    let paperAiContext = { folderName: "", paperTitle: "", paperFile: "" };
    let paperAiConversationId = "";
    let paperAiMessagesList = [];
    let paperAiBusy = false;
    let paperAiSpeakEnabled = false;
    let paperAiRecognition = null;
    let paperAiListening = false;
    let paperAiActiveMicBtn = null;

    function setPaperAiStatus(msg) {
      if (paperAiStatus) paperAiStatus.textContent = msg || "";
    }

    function stopPaperAiSpeechAndMic() {
      if (paperAiRecognition) {
        try { paperAiRecognition.stop(); } catch (_) {}
        paperAiRecognition = null;
      }
      paperAiListening = false;
      if (paperAiActiveMicBtn) {
        paperAiActiveMicBtn.classList.remove("is-listening");
        paperAiActiveMicBtn = null;
      }
      [resFolderAiMicBtn, paperQuickAskMicBtn, paperAiMicBtn].forEach((b) => {
        if (b) b.classList.remove("is-listening");
      });
      try {
        if (window.speechSynthesis) window.speechSynthesis.cancel();
      } catch (_) {}
    }

    function closePaperQuickAsk() {
      if (paperQuickAskBox) paperQuickAskBox.classList.add("hidden");
    }

    function closePaperAiBox() {
      stopPaperAiSpeechAndMic();
      if (paperAiBox) paperAiBox.classList.add("hidden");
    }

    function resetPaperAiState() {
      closePaperQuickAsk();
      closePaperAiBox();
      paperQuickContext = { folderName: "", paperTitle: "", paperFile: "" };
      paperAiContext = { folderName: "", paperTitle: "", paperFile: "" };
      paperAiConversationId = "";
      paperAiMessagesList = [];
      paperAiBusy = false;
      if (paperAiMessages) paperAiMessages.textContent = "";
      setPaperAiStatus("");
    }

    function appendPaperAiBubble(role, content, isError = false) {
      if (!paperAiMessages) return null;
      const b = document.createElement("div");
      b.className = "paper-msg " + (role === "user" ? "user" : "assistant") + (isError ? " error" : "");
      if (role === "assistant" && !isError) {
        renderRichTextInto(b, content);
      } else {
        b.textContent = String(content || "");
      }
      paperAiMessages.appendChild(b);
      paperAiMessages.scrollTop = paperAiMessages.scrollHeight;
      return b;
    }

    function speakPaperAiText(rawText) {
      if (!paperAiSpeakEnabled || !window.speechSynthesis) return;
      try {
        window.speechSynthesis.cancel();
        // Skip fenced code blocks so TTS reads the explanation cleanly
        const clean = String(rawText || "")
          .replace(/```[\s\S]*?```/g, " Code is shown in the chat box. ")
          .replace(/`([^`]+)`/g, "$1")
          .replace(/\s+/g, " ")
          .trim()
          .slice(0, 600);
        if (!clean) return;
        const utter = new SpeechSynthesisUtterance(clean);
        utter.rate = 1.03;
        utter.pitch = 1.04;
        window.speechSynthesis.speak(utter);
      } catch (_) {}
    }

    function openPaperQuickAsk(fileItem, folderName) {
      stopPaperAiSpeechAndMic();
      paperQuickContext = {
        folderName: String(folderName || (activeResourceFolder && activeResourceFolder.name) || ""),
        paperTitle: String((fileItem && (fileItem.title || fileItem.file)) || "Selected Paper"),
        paperFile: String((fileItem && fileItem.file) || ""),
      };
      if (paperQuickAskTitle) paperQuickAskTitle.textContent = paperQuickContext.paperTitle;
      if (paperQuickAskInput) paperQuickAskInput.value = "";
      if (paperQuickAskBox) paperQuickAskBox.classList.remove("hidden");
      setTimeout(() => {
        try { if (paperQuickAskInput) paperQuickAskInput.focus(); } catch (_) {}
      }, 40);
    }

    function openPaperAiBox(ctx, resetIfChanged = true) {
      const nextCtx = {
        folderName: String((ctx && ctx.folderName) || ""),
        paperTitle: String((ctx && ctx.paperTitle) || ""),
        paperFile: String((ctx && ctx.paperFile) || ""),
      };
      const changed =
        nextCtx.folderName !== paperAiContext.folderName ||
        nextCtx.paperTitle !== paperAiContext.paperTitle ||
        nextCtx.paperFile !== paperAiContext.paperFile;
      paperAiContext = nextCtx;

      if (paperAiContextPill) {
        paperAiContextPill.textContent =
          nextCtx.paperTitle || nextCtx.folderName || "Course Documents Assistant";
      }
      if (resetIfChanged && changed) {
        paperAiConversationId = "";
        paperAiMessagesList = [];
        if (paperAiMessages) paperAiMessages.textContent = "";
        setPaperAiStatus("");
      }
      if (paperAiMessages && !paperAiMessages.childNodes.length) {
        const label = nextCtx.paperTitle
          ? `"${nextCtx.paperTitle}"`
          : nextCtx.folderName
          ? `"${nextCtx.folderName}"`
          : "your course documents";
        appendPaperAiBubble(
          "assistant",
          `Hi! Ask me anything about ${label} — I can answer questions, explain concepts, and help with any course document you upload.`
        );
      }
      if (paperAiBox) paperAiBox.classList.remove("hidden");
      setTimeout(() => {
        try { if (paperAiInput) paperAiInput.focus(); } catch (_) {}
      }, 40);
    }

    async function sendPaperAiQuestion(rawQuestion) {
      const question = String(rawQuestion || "").trim();
      if (!question || paperAiBusy) return;
      if (!AUTH_REQUIRED || !authToken) {
        appendPaperAiBubble("assistant", "Please sign in to ask Olirm Paper AI.", true);
        return;
      }
      paperAiBusy = true;
      if (paperAiSendBtn) paperAiSendBtn.disabled = true;
      appendPaperAiBubble("user", question);
      const thinkingEl = appendPaperAiBubble("assistant", "Thinking...");
      setPaperAiStatus("Olirm is analyzing your question...");

      try {
        const edgeBase = await ensureAuthEdgeBase();
        if (!edgeBase) throw new Error("Server unreachable right now.");
        const resp = await fetchWithTimeout(`${edgeBase}/api/papers/ask`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({
            conversation_id: paperAiConversationId,
            folder_name: paperAiContext.folderName,
            paper_title: paperAiContext.paperTitle,
            paper_file: paperAiContext.paperFile,
            question,
            history: paperAiMessagesList.slice(-8),
          }),
        }, 20000);
        if (resp.status === 401) {
          if (thinkingEl && thinkingEl.parentNode) thinkingEl.parentNode.removeChild(thinkingEl);
          handleExpiredSession();
          return;
        }
        const data = await resp.json().catch(() => ({}));
        if (!resp.ok || !data.ok || !data.answer) {
          throw new Error(data.error || "Unable to get an answer right now.");
        }
        if (data.conversation_id) paperAiConversationId = String(data.conversation_id);
        paperAiMessagesList.push({ role: "user", content: question, created_at: Date.now() });
        paperAiMessagesList.push({ role: "assistant", content: String(data.answer), created_at: Date.now() + 1 });
        if (thinkingEl) {
          renderRichTextInto(thinkingEl, String(data.answer));
        } else {
          appendPaperAiBubble("assistant", String(data.answer));
        }
        if (paperAiMessages) paperAiMessages.scrollTop = paperAiMessages.scrollHeight;
        setPaperAiStatus(data.saved ? "Saved to Chat History ✓" : "");
        speakPaperAiText(data.answer);
      } catch (err) {
        if (thinkingEl) {
          thinkingEl.classList.add("error");
          thinkingEl.textContent = (err && err.message) || "Could not reach Olirm Paper AI.";
        }
        setPaperAiStatus("Please try again.");
      } finally {
        paperAiBusy = false;
        if (paperAiSendBtn) paperAiSendBtn.disabled = false;
      }
    }

    function togglePaperAiMic(targetInputEl, triggerBtn, onFinalText) {
      if (paperAiListening) {
        stopPaperAiSpeechAndMic();
        setPaperAiStatus("");
        return;
      }
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) {
        setPaperAiStatus("Voice dictation isn't supported in this browser — type your question below.");
        return;
      }
      try {
        const rec = new SR();
        rec.lang = "en-US";
        rec.interimResults = true;
        rec.maxAlternatives = 1;
        paperAiRecognition = rec;
        paperAiListening = true;
        paperAiActiveMicBtn = triggerBtn || null;
        if (paperAiActiveMicBtn) paperAiActiveMicBtn.classList.add("is-listening");
        setPaperAiStatus("Listening... speak your question");
        let finalTranscript = "";
        rec.onresult = (ev) => {
          let interim = "";
          for (let i = ev.resultIndex; i < ev.results.length; i++) {
            const t = ev.results[i][0] ? ev.results[i][0].transcript : "";
            if (ev.results[i].isFinal) finalTranscript += t;
            else interim += t;
          }
          const combined = (finalTranscript + interim).trim();
          if (targetInputEl && combined) targetInputEl.value = combined;
        };
        rec.onerror = () => {
          setPaperAiStatus("Could not hear microphone. Please try again.");
        };
        rec.onend = () => {
          const textOut = (finalTranscript || (targetInputEl && targetInputEl.value) || "").trim();
          stopPaperAiSpeechAndMic();
          if (textOut && typeof onFinalText === "function") {
            setPaperAiStatus("");
            onFinalText(textOut);
          } else {
            setPaperAiStatus("");
          }
        };
        rec.start();
      } catch (_) {
        stopPaperAiSpeechAndMic();
        setPaperAiStatus("Unable to start voice mic right now.");
      }
    }

    if (resFolderAiBar) resFolderAiBar.addEventListener("click", (e) => e.stopPropagation());
    if (paperQuickAskBox) paperQuickAskBox.addEventListener("click", (e) => e.stopPropagation());
    if (paperAiBox) paperAiBox.addEventListener("click", (e) => e.stopPropagation());

    if (resFolderAiChatBtn) {
      resFolderAiChatBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closePaperQuickAsk();
        openPaperAiBox({
          folderName: (activeResourceFolder && activeResourceFolder.name) || "Past Papers",
          paperTitle: "",
          paperFile: "",
        }, true);
      });
    }
    if (resFolderAiMicBtn) {
      resFolderAiMicBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closePaperQuickAsk();
        openPaperAiBox({
          folderName: (activeResourceFolder && activeResourceFolder.name) || "Past Papers",
          paperTitle: "",
          paperFile: "",
        }, true);
        togglePaperAiMic(paperAiInput, paperAiMicBtn, (spoken) => {
          if (paperAiInput) paperAiInput.value = "";
          sendPaperAiQuestion(spoken);
        });
      });
    }
    if (paperQuickAskCloseBtn) {
      paperQuickAskCloseBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        stopPaperAiSpeechAndMic();
        closePaperQuickAsk();
      });
    }
    if (paperQuickAskMicBtn) {
      paperQuickAskMicBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        togglePaperAiMic(paperQuickAskInput, paperQuickAskMicBtn, (spoken) => {
          const ctx = { ...paperQuickContext };
          closePaperQuickAsk();
          openPaperAiBox(ctx, true);
          sendPaperAiQuestion(spoken);
        });
      });
    }
    if (paperQuickAskForm) {
      paperQuickAskForm.addEventListener("submit", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const q = (paperQuickAskInput && paperQuickAskInput.value || "").trim();
        if (!q) return;
        const ctx = { ...paperQuickContext };
        closePaperQuickAsk();
        openPaperAiBox(ctx, true);
        sendPaperAiQuestion(q);
      });
    }
    if (paperAiCloseBtn) {
      paperAiCloseBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closePaperAiBox();
      });
    }
    if (paperAiSpeakToggle) {
      paperAiSpeakToggle.addEventListener("click", (e) => {
        e.stopPropagation();
        paperAiSpeakEnabled = !paperAiSpeakEnabled;
        paperAiSpeakToggle.classList.toggle("is-active", paperAiSpeakEnabled);
        paperAiSpeakToggle.textContent = paperAiSpeakEnabled ? "Voice On" : "Voice";
        if (!paperAiSpeakEnabled) {
          try { if (window.speechSynthesis) window.speechSynthesis.cancel(); } catch (_) {}
        }
      });
    }
    if (paperAiSaveBtn) {
      paperAiSaveBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (!paperAiMessagesList.length) {
          setPaperAiStatus("Ask a question first before saving.");
          return;
        }
        const conv = {
          title: "Paper AI - " + (paperAiContext.paperTitle || paperAiContext.folderName || "Session"),
        };
        const text = formatChatTranscriptText(conv, paperAiMessagesList);
        const dateStamp = new Date().toISOString().slice(0, 10);
        triggerTextFileDownload(`olirm-paper-ai-${slugifyChatFilename(conv.title)}-${dateStamp}.txt`, text);
        paperAiSaveBtn.classList.add("is-saved");
        paperAiSaveBtn.textContent = "Saved ✓";
        setTimeout(() => {
          paperAiSaveBtn.classList.remove("is-saved");
          paperAiSaveBtn.textContent = "Save";
        }, 1600);
      });
    }
    if (paperAiMicBtn) {
      paperAiMicBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        togglePaperAiMic(paperAiInput, paperAiMicBtn, (spoken) => {
          if (paperAiInput) paperAiInput.value = "";
          sendPaperAiQuestion(spoken);
        });
      });
    }
    if (paperAiInput) {
      paperAiInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          const q = (paperAiInput.value || "").trim();
          if (!q) return;
          paperAiInput.value = "";
          sendPaperAiQuestion(q);
        }
      });
    }
    if (paperAiForm) {
      paperAiForm.addEventListener("submit", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const q = (paperAiInput && paperAiInput.value || "").trim();
        if (!q) return;
        if (paperAiInput) paperAiInput.value = "";
        sendPaperAiQuestion(q);
      });
    }

    function buildPdfCard(fileItem, folderLabel) {
      const card = document.createElement("div"); card.className = "res-file-card";
      card.title = "Double-click to ask Olirm AI about this paper";
      const title = document.createElement("div"); title.className = "res-file-title";
      title.textContent = String(fileItem.title || fileItem.file || "PDF"); card.appendChild(title);
      const meta = document.createElement("div"); meta.className = "res-file-meta";
      const info = document.createElement("span"); info.className = "res-file-info";
      info.textContent = (folderLabel ? folderLabel + " · " : "") + formatPdfSize(fileItem.size_kb); meta.appendChild(info);
      const actions = document.createElement("div"); actions.className = "res-actions";
      const href = String(fileItem.path || "");
      const openLink = document.createElement("a"); openLink.className = "res-btn res-btn-primary";
      openLink.href = href; openLink.target = "_blank"; openLink.rel = "noopener"; openLink.textContent = "Open";
      const dlLink = document.createElement("a"); dlLink.className = "res-btn";
      dlLink.href = href; dlLink.setAttribute("download", String(fileItem.file || "document.pdf")); dlLink.textContent = "Save";
      actions.appendChild(openLink); actions.appendChild(dlLink); meta.appendChild(actions); card.appendChild(meta);
      card.addEventListener("dblclick", (e) => {
        if (e.target && e.target.closest("a")) return;
        e.stopPropagation();
        openPaperQuickAsk(fileItem, folderLabel || (activeResourceFolder && activeResourceFolder.name) || "");
      });
      return card;
    }

    function showResourceFolders() { activeResourceFolder = null; renderResources(); }
    function openResourceFolder(folder) {
      activeResourceFolder = folder;
      if (resFolderTitle) resFolderTitle.textContent = String(folder.name || "Folder");
      renderResources();
    }

    function renderResources() {
      if (!resFolderView || !resFilesHost) return;
      if (!resourcesManifest || !Array.isArray(resourcesManifest.folders)) {
        resFolderView.textContent = "";
        const empty = document.createElement("div"); empty.className = "chat-empty";
        empty.textContent = resourcesLoading ? "Loading PDF folders..." : "No PDF library available yet.";
        resFolderView.appendChild(empty); return;
      }
      const q = (resSearchInput && resSearchInput.value || "").trim().toLowerCase();
      if (q) {
        resFolderView.classList.remove("hidden"); resFilesView.classList.add("hidden"); resFolderView.textContent = "";
        let matches = 0;
        for (const folder of resourcesManifest.folders) {
          const fname = String(folder.name || "");
          for (const f of (folder.files || [])) {
            const hay = (fname + " " + String(f.title || "") + " " + String(f.file || "")).toLowerCase();
            if (hay.includes(q)) { resFolderView.appendChild(buildPdfCard(f, fname)); matches += 1; }
          }
        }
        if (!matches) {
          const empty = document.createElement("div"); empty.className = "chat-empty";
          empty.textContent = "No PDFs match that filter."; resFolderView.appendChild(empty);
        }
        return;
      }
      if (activeResourceFolder) {
        resFolderView.classList.add("hidden"); resFilesView.classList.remove("hidden"); resFilesHost.textContent = "";
        for (const f of (activeResourceFolder.files || [])) resFilesHost.appendChild(buildPdfCard(f, ""));
        return;
      }
      resFilesView.classList.add("hidden"); resFolderView.classList.remove("hidden"); resFolderView.textContent = "";
      for (const folder of resourcesManifest.folders) {
        const card = document.createElement("button"); card.type = "button"; card.className = "res-folder-card";
        const iconWrap = document.createElement("span"); iconWrap.className = "res-folder-icon"; iconWrap.appendChild(createFolderSvgIcon()); card.appendChild(iconWrap);
        const meta = document.createElement("span"); meta.className = "res-folder-meta";
        const nm = document.createElement("span"); nm.className = "res-folder-name"; nm.textContent = String(folder.name || "Folder");
        const sub = document.createElement("span"); sub.className = "res-folder-sub"; sub.textContent = String(folder.subtitle || "");
        meta.appendChild(nm); meta.appendChild(sub); card.appendChild(meta);
        const pill = document.createElement("span"); pill.className = "res-count-pill"; pill.textContent = String((folder.files || []).length); card.appendChild(pill);
        const chev = document.createElement("span"); chev.className = "res-chev"; chev.setAttribute("aria-hidden", "true"); chev.textContent = "\u203A"; card.appendChild(chev);
        card.addEventListener("click", () => openResourceFolder(folder));
        resFolderView.appendChild(card);
      }
    }

    async function loadResourcesManifest() {
      if (resourcesManifest || resourcesLoading) { renderResources(); return; }
      resourcesLoading = true; renderResources();
      try {
        const resp = await fetch("./resources/manifest.json", { cache: "no-store" });
        if (!resp.ok) throw new Error("manifest " + resp.status);
        resourcesManifest = await resp.json();
      } catch (_) { resourcesManifest = null; }
      finally { resourcesLoading = false; renderResources(); }
    }

    function setRailActive(panelName) {
      const map = {
        chats: railHistoryBtn,
        resources: railResourcesBtn,
        design: railDesignBtn,
        voice: railVoiceBtn,
        mode: railModeBtn,
        account: railLogoutBtn,
      };
      [railResourcesBtn, railDesignBtn, railVoiceBtn, railHistoryBtn, railModeBtn, railLogoutBtn].forEach((b) => {
        if (b) b.classList.remove("active");
      });
      const activeBtn = map[panelName];
      if (activeBtn) activeBtn.classList.add("active");
    }

    function openRailPanel(panelName, focusSearch = false) {
      if (!accountPopover) return;
      if (activePanelName === panelName && !accountPopover.classList.contains("hidden") && !focusSearch) {
        toggleAccountPopover(false);
        return;
      }
      activePanelName = panelName;
      const titles = {
        chats: "CHAT HISTORY",
        resources: "PAST PAPERS & PDFS",
        design: "DESIGN",
        voice: "VOICE & SETTINGS",
        mode: "CALL MODE",
        account: "ACCOUNT",
      };
      if (drawerPanelTitle) drawerPanelTitle.textContent = titles[panelName] || "MENU";
      const isChat = panelName === "chats";
      if (panelChats) panelChats.classList.toggle("hidden", !isChat);
      if (panelResources) panelResources.classList.toggle("hidden", panelName !== "resources");
      if (panelDesign) panelDesign.classList.toggle("hidden", panelName !== "design");
      if (panelVoice) panelVoice.classList.toggle("hidden", panelName !== "voice");
      if (panelMode) panelMode.classList.toggle("hidden", panelName !== "mode");
      if (panelAccount) panelAccount.classList.toggle("hidden", panelName !== "account");

      accountPopover.classList.remove("hidden");
      if (drawerBackdrop) drawerBackdrop.classList.remove("hidden");
      setRailActive(panelName);

      if (panelName === "voice") {
        refreshPickerChips();
        if (changePwSection) {
          const isLocalPw = Boolean(currentUser && currentUser.provider === "password");
          changePwSection.classList.toggle("hidden", !isLocalPw);
        }
      } else if (panelName === "mode") {
        refreshPickerChips();
      } else if (panelName === "account") {
        if (drawerAuthActions) drawerAuthActions.classList.toggle("hidden", !AUTH_REQUIRED);
      } else if (panelName === "resources") {
        loadResourcesManifest();
      } else if (isChat) {
        showChatListMode();
        const q = (chatSearchInput && chatSearchInput.value || "").trim();
        loadChatConversations(q);
        if (focusSearch && chatSearchInput) {
          setTimeout(() => { try { chatSearchInput.focus(); } catch (_) {} }, 60);
        }
      }
    }

    function toggleAccountPopover(forceOpen) {
      if (!accountPopover) return;
      const open = typeof forceOpen === "boolean"
        ? forceOpen
        : accountPopover.classList.contains("hidden");
      if (!open) {
        accountPopover.classList.add("hidden");
        if (drawerBackdrop) drawerBackdrop.classList.add("hidden");
        activePanelName = "";
        setRailActive("");
        return;
      }
      openRailPanel(activePanelName || "chats", false);
    }

    if (railResourcesBtn) railResourcesBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("resources", false); });
    if (resBackBtn) resBackBtn.addEventListener("click", () => showResourceFolders());
    if (resSearchInput) resSearchInput.addEventListener("input", () => renderResources());
    if (railDesignBtn) railDesignBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("design", false); });
    if (railVoiceBtn) railVoiceBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("voice", false); });
    if (railHistoryBtn) railHistoryBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("chats", false); });
    if (railModeBtn) railModeBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("mode", false); });
    if (railLogoutBtn) railLogoutBtn.addEventListener("click", (e) => { e.stopPropagation(); openRailPanel("account", false); });
    if (chatBackBtn) chatBackBtn.addEventListener("click", () => showChatListMode());
    if (chatThreadSaveBtn) {
      chatThreadSaveBtn.addEventListener("click", () => {
        if (!viewingConversationId) return;
        const fallbackTitle = chatThreadTitle ? chatThreadTitle.textContent : "Conversation";
        saveChatConversationToComputer(viewingConversationId, fallbackTitle, viewingConversationData, chatThreadSaveBtn);
      });
    }
    if (chatThreadDelBtn) chatThreadDelBtn.addEventListener("click", () => { if (viewingConversationId) deleteChatConversation(viewingConversationId); });
    if (chatContinueBtn) {
      chatContinueBtn.addEventListener("click", () => {
        if (viewingConversationId) activeConversationId = viewingConversationId;
        toggleAccountPopover(false);
        if (!callLive) startCall();
      });
    }
    if (chatSearchInput) {
      chatSearchInput.addEventListener("input", () => {
        if (chatSearchTimer) clearTimeout(chatSearchTimer);
        chatSearchTimer = setTimeout(() => {
          loadChatConversations((chatSearchInput.value || "").trim());
        }, 220);
      });
    }
    if (drawerBackdrop) {
      drawerBackdrop.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleAccountPopover(false);
      });
    }
    if (drawerCloseBtn) {
      drawerCloseBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleAccountPopover(false);
      });
    }
    if (accountPopover) {
      accountPopover.addEventListener("click", (e) => e.stopPropagation());
    }
    if (voicePicker) {
      voicePicker.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-voice-choice]");
        if (!btn) return;
        const v = btn.getAttribute("data-voice-choice") || getVoiceForMode(selectedCallMode);
        if (ALLOWED_VOICE_LIST.indexOf(v) === -1) return;
        selectedVoice = v;
        modeVoices[selectedCallMode] = v;
        refreshPickerChips();
        saveScopedPreferences();
        syncUserPreferencesToServer();
      });
    }
    if (modePicker) {
      modePicker.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-mode-choice]");
        if (!btn) return;
        const m = btn.getAttribute("data-mode-choice") || "assistant";
        if (ALLOWED_MODE_LIST.indexOf(m) === -1) return;
        selectedCallMode = m;
        selectedVoice = getVoiceForMode(m);
        refreshPickerChips();
        saveScopedPreferences();
        syncUserPreferencesToServer();
      });
    }
    if (changePwSubmitBtn) {
      changePwSubmitBtn.addEventListener("click", async () => {
        const curPw = curPwInput ? curPwInput.value : "";
        const newPw = newPwInput ? newPwInput.value : "";
        if (!curPw || !newPw) {
          showAccountMsg(changePwMsg, "Enter both current and new password.", "err");
          return;
        }
        changePwSubmitBtn.disabled = true;
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase || !authToken) return;
          const resp = await fetch(`${edgeBase}/api/auth/change-password`, {
            method: "POST",
            credentials: "include",
            headers: buildApiHeaders(true, authToken),
            body: JSON.stringify({ current_password: curPw, new_password: newPw }),
          });
          const data = await resp.json().catch(() => ({}));
          if (!resp.ok || !data.ok) {
            showAccountMsg(changePwMsg, data.error || "Unable to update password.", "err");
          } else {
            if (data.token) setStoredToken(data.token);
            if (data.csrf_token) setStoredCsrf(data.csrf_token);
            if (curPwInput) curPwInput.value = "";
            if (newPwInput) newPwInput.value = "";
            showAccountMsg(changePwMsg, data.message || "Password updated.", "ok");
          }
        } catch (_) {
          showAccountMsg(changePwMsg, "Network error updating password.", "err");
        } finally {
          changePwSubmitBtn.disabled = false;
        }
      });
    }
    if (logoutAllBtn) {
      logoutAllBtn.addEventListener("click", () => {
        performLogoutFlow("login", "Signed out from all devices.", "info", "logout_all", "/api/auth/logout-all");
      });
    }

    // Live camera vision streaming (1 FPS 512x288 JPEG over edge WS, foreground-only)
    const camBtn = document.getElementById("camBtn");
    const camPreviewWrap = document.getElementById("camPreviewWrap");
    const camPreviewVideo = document.getElementById("camPreviewVideo");
    const camFlipBtn = document.getElementById("camFlipBtn");
    let camStream = null;
    let camInterval = null;
    let camFacing = "environment";
    const camCanvas = document.createElement("canvas");
    camCanvas.width = 512;
    camCanvas.height = 288;

    function stopCallCamera() {
      if (camInterval) { clearInterval(camInterval); camInterval = null; }
      if (camStream) {
        try { camStream.getTracks().forEach((t) => { try { t.stop(); } catch (_) {} }); } catch (_) {}
        camStream = null;
      }
      if (camPreviewVideo) camPreviewVideo.srcObject = null;
      if (camPreviewWrap) camPreviewWrap.classList.add("hidden");
      if (camBtn) {
        camBtn.classList.remove("on");
        camBtn.textContent = "Cam";
      }
    }

    function sendCameraFrame() {
      if (!camStream || !camPreviewVideo || !ws || ws.readyState !== WebSocket.OPEN) return;
      if (activeTransport !== "edge" || !callLive || document.hidden) return;
      if (camPreviewVideo.readyState < 2) return;
      try {
        const cctx = camCanvas.getContext("2d");
        if (!cctx) return;
        cctx.drawImage(camPreviewVideo, 0, 0, 512, 288);
        const dataUrl = camCanvas.toDataURL("image/jpeg", 0.62);
        const b64 = dataUrl.slice(dataUrl.indexOf(",") + 1);
        if (!b64) return;
        ws.send(JSON.stringify({
          realtimeInput: {
            video: { mimeType: "image/jpeg", data: b64 },
          },
        }));
      } catch (_) {}
    }

    async function startCallCamera() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return;
      stopCallCamera();
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: camFacing, width: { ideal: 640 }, height: { ideal: 360 } },
          audio: false,
        });
        if (!callLive || document.hidden || document.visibilityState !== "visible") {
          stream.getTracks().forEach((t) => { try { t.stop(); } catch (_) {} });
          return;
        }
        camStream = stream;
        if (camPreviewVideo) camPreviewVideo.srcObject = stream;
        if (camPreviewWrap) camPreviewWrap.classList.remove("hidden");
        if (camBtn) {
          camBtn.classList.add("on");
          camBtn.textContent = "Cam On";
        }
        camInterval = setInterval(sendCameraFrame, 1000);
        setTimeout(sendCameraFrame, 250);
      } catch (_) {
        if (statusText) statusText.textContent = "Camera permission unavailable.";
      }
    }

    if (camBtn) {
      camBtn.addEventListener("click", () => {
        if (camStream) stopCallCamera();
        else startCallCamera();
      });
    }
    if (camFlipBtn) {
      camFlipBtn.addEventListener("click", () => {
        camFacing = camFacing === "environment" ? "user" : "environment";
        if (camStream) startCallCamera();
      });
    }

    // Live conversation state: Listening -> Thinking -> Speaking
    const VOICE_STATE_LABELS = {
      listening: "Listening...",
      thinking: "Thinking...",
      speaking: "Speaking...",
      muted: "Muted",
    };
    let voiceState = "idle";
    let lastUserSpeechAt = 0;
    let userSpokeSinceTurn = false;
    let serverTurnDone = false;
    let thinkingSince = 0;
    let turnMonitorTimer = null;

    function setVoiceState(state) {
      if (state === voiceState) return;
      voiceState = state;
      if (state === "thinking") thinkingSince = Date.now();
      if (VOICE_STATE_LABELS[state]) {
        statusText.textContent = VOICE_STATE_LABELS[state];
        statusText.dataset.state = state;
      } else {
        delete statusText.dataset.state;
      }
    }

    function noteUserSpeech() {
      if (!callLive || isMuted) return;
      lastUserSpeechAt = Date.now();
      userSpokeSinceTurn = true;
      serverTurnDone = false;
      if (voiceState !== "speaking") setVoiceState("listening");
    }

    function isAgentPlaying() {
      return playbackWorkletActive || activeSources.length > 0;
    }

    function noteMicLevel(rms) {
      if (!isMuted && rms > 0.022 && !isAgentPlaying()) noteUserSpeech();
    }

    function checkSpeakingDone() {
      if (!callLive || voiceState !== "speaking") return;
      if (!isAgentPlaying() && (serverTurnDone || activeTransport === "ws")) {
        serverTurnDone = false;
        userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : "listening");
      }
    }

    function startTurnMonitor() {
      stopTurnMonitor();
      turnMonitorTimer = setInterval(() => {
        if (!callLive || isMuted) return;
        const now = Date.now();
        if (voiceState === "listening" && userSpokeSinceTurn && !isAgentPlaying() && now - lastUserSpeechAt > 360) {
          setVoiceState("thinking");
        } else if (voiceState === "thinking" && now - thinkingSince > 15000) {
          userSpokeSinceTurn = false;
          setVoiceState("listening");
        }
      }, 90);
    }

    function stopTurnMonitor() {
      if (turnMonitorTimer) { clearInterval(turnMonitorTimer); turnMonitorTimer = null; }
      voiceState = "idle";
      userSpokeSinceTurn = false;
      serverTurnDone = false;
      delete statusText.dataset.state;
    }

    if (hudTicksGroup) {
      const svgNs = "http://www.w3.org/2000/svg";
      hudTicksGroup.textContent = "";
      for (let i = 0; i < 36; i++) {
        const a = (i * 10) * Math.PI / 180;
        const r1 = i % 3 === 0 ? 102 : 106;
        const r2 = 110;
        const line = document.createElementNS(svgNs, "line");
        line.setAttribute("x1", (120 + Math.cos(a) * r1).toFixed(1));
        line.setAttribute("y1", (120 + Math.sin(a) * r1).toFixed(1));
        line.setAttribute("x2", (120 + Math.cos(a) * r2).toFixed(1));
        line.setAttribute("y2", (120 + Math.sin(a) * r2).toFixed(1));
        hudTicksGroup.appendChild(line);
      }
    }

    let ws = null;
    let micAudioCtx = null;
    let playbackAudioCtx = null;
    let analyserNode = null;
    let micStream = null;
    let micSourceNode = null;
    let workletNode = null;
    let processorNode = null;
    let playbackWorkletNode = null;
    let playbackGainNode = null;
    let playbackMediaDest = null;
    let playbackPc1 = null;
    let playbackPc2 = null;
    let playbackWorkletActive = false;
    let agentPlaybackRms = 0;
    let agentPlaybackPeakRms = 0;
    let agentPlaybackStartedAt = 0;
    let lastAgentPlaybackEndAt = 0;
    let usingMediaAudioSink = false;
    let ambientMicRms = 0.006;
    let bargeInHotFrames = 0;
    let bargeInPreRoll = [];
    const BARGE_IN_PREROLL_MAX = 8;
    let bargeInAwaitingServerInterrupt = false;
    let bargeInIgnoreUntil = 0;
    let cancelledToolCallIds = new Set();
    const playbackAudioEl = document.getElementById("nuvosPlaybackAudio");
    let silentGain = null;
    let torchTrack = null;
    let torchOn = false;
    let isMuted = false;
    let sessionReady = false;
    let manualEnd = false;
    let reconnectAttempts = 0;
    let reconnectTimer = null;
    let isReconnecting = false;
    const MAX_RECONNECTS = 2;
    let nextPlayTime = 0;
    let activeSources = [];
    let callTimer = null;
    let telemetryTimer = null;
    let startEpoch = 0;
    let audioEnergy = 0.0;
    let callLive = false;
    let callGeneration = 0;
    let activeSessionAbort = null;
    const MIC_PERM_STORAGE_KEY = "nuvos_mic_permission";
    let micPermissionState = "unknown";
    try { micPermissionState = localStorage.getItem(MIC_PERM_STORAGE_KEY) || "unknown"; } catch (_) { micPermissionState = "unknown"; }

    function setMicPermissionState(state) {
      micPermissionState = state || "unknown";
      try {
        if (micPermissionState && micPermissionState !== "unknown") {
          localStorage.setItem(MIC_PERM_STORAGE_KEY, micPermissionState);
        }
      } catch (_) {}
    }

    async function checkMicPermissionState() {
      if (navigator.permissions && navigator.permissions.query) {
        try {
          const status = await navigator.permissions.query({ name: "microphone" });
          setMicPermissionState(status.state);
          if (!status._nuvosBound) {
            status._nuvosBound = true;
            status.onchange = () => {
              setMicPermissionState(status.state);
              if (status.state === "denied") {
                teardownAudioAndMic("permission-revoked");
              }
            };
          }
          return status.state;
        } catch (_) {
          // Fallback to persisted permission state when browser omits microphone query support
        }
      }
      return micPermissionState;
    }

    function hasLiveMicStream() {
      return Boolean(
        micStream && micStream.getAudioTracks().some((t) => t.readyState === "live")
      );
    }

    function stopStreamTracks(stream) {
      if (!stream) return;
      try {
        stream.getTracks().forEach((t) => {
          try { t.enabled = false; } catch (_) {}
          try { t.stop(); } catch (_) {}
        });
      } catch (_) {}
    }

    async function acquireMicStream(gen) {
      if (hasLiveMicStream()) {
        micStream.getAudioTracks().forEach((t) => { t.enabled = !isMuted; });
        setMicPermissionState("granted");
        return micStream;
      }
      const perm = await checkMicPermissionState();
      if (perm === "denied") {
        throw new Error("Microphone permission is blocked in browser settings.");
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
          channelCount: 1,
        },
      });
      if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
        stopStreamTracks(stream);
        return null;
      }
      stream.getAudioTracks().forEach((t) => {
        t.addEventListener("ended", () => {
          if (micStream === stream && !hasLiveMicStream()) {
            micStream = null;
          }
        });
      });
      micStream = stream;
      setMicPermissionState("granted");
      return stream;
    }

    checkMicPermissionState();

    function isSafeLaunchUri(rawUri) {
      const s = String(rawUri || "").trim();
      if (!s) return false;
      try {
        const u = new URL(s);
        return ["https:", "http:", "tel:", "mailto:", "sms:", "whatsapp:", "geo:"].includes(u.protocol);
      } catch (_) {
        return false;
      }
    }

    function showLaunchPill(label, uri) {
      mobActionHost.textContent = "";
      if (!uri || !isSafeLaunchUri(uri)) {
        mobActionHost.classList.add("hidden");
        return;
      }
      const a = document.createElement("a");
      a.className = "action-launch-btn";
      a.href = uri;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Tap to Open: " + (label || uri);
      mobActionHost.appendChild(a);
      mobActionHost.classList.remove("hidden");
    }

    async function toggleMobileTorch(desiredState) {
      try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) return false;
        const targetOn = desiredState === "on" ? true : (desiredState === "off" ? false : !torchOn);
        if (!targetOn && torchTrack) {
          torchTrack.stop();
          torchTrack = null;
          torchOn = false;
          return true;
        }
        if (!torchTrack) {
          const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
          torchTrack = stream.getVideoTracks()[0];
        }
        await torchTrack.applyConstraints({ advanced: [{ torch: targetOn }] });
        torchOn = targetOn;
        return true;
      } catch (_) {
        return false;
      }
    }

    async function handleMobileCommand(cmd) {
      const action = cmd.action || "";
      const label = cmd.label || action;
      const uri = cmd.uri || "";
      statusText.textContent = label || "Action executed";

      if (action === "hardware") {
        const feat = (cmd.feature || "").toLowerCase();
        if (feat === "vibrate" && navigator.vibrate) {
          navigator.vibrate([180, 90, 220]);
        } else if (feat === "flashlight" || feat === "torch") {
          await toggleMobileTorch(cmd.state || "toggle");
        }
      } else if (action === "touch" && cmd.payload && cmd.payload.text && navigator.clipboard) {
        try { await navigator.clipboard.writeText(cmd.payload.text); } catch (_) {}
      }

      if (uri && isSafeLaunchUri(uri)) {
        showLaunchPill(label, uri);
        try {
          if (uri.startsWith("http")) {
            window.open(uri, "_blank", "noopener,noreferrer");
          } else {
            window.location.href = uri;
          }
        } catch (_) {}
      }

      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "mobile_action_ack", command_id: cmd.command_id || "", ok: true }));
      }
    }

    async function pushBatteryTelemetry() {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      const payload = {
        type: "mobile_telemetry",
        platform: navigator.platform || "mobile",
        torch_on: torchOn,
      };
      try {
        if (navigator.getBattery) {
          const bat = await navigator.getBattery();
          payload.battery_pct = Math.round((bat.level || 0) * 100);
          payload.charging = !!bat.charging;
        }
      } catch (_) {}
      try { ws.send(JSON.stringify(payload)); } catch (_) {}
    }

    function clearPlayback(immediate = false, preserveSpeech = false) {
      if (playbackWorkletNode) {
        try { playbackWorkletNode.port.postMessage({ type: "clear" }); } catch (_) {}
      }
      if (immediate && playbackGainNode && playbackAudioCtx) {
        try {
          const now = playbackAudioCtx.currentTime;
          playbackGainNode.gain.cancelScheduledValues(now);
          playbackGainNode.gain.setValueAtTime(playbackGainNode.gain.value, now);
          playbackGainNode.gain.linearRampToValueAtTime(0, now + 0.012);
        } catch (_) {}
      }
      playbackWorkletActive = false;
      agentPlaybackRms = 0;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      lastAgentPlaybackEndAt = (immediate && preserveSpeech) ? 0 : Date.now();
      for (const src of activeSources) {
        try { src.stop(); } catch (_) {}
      }
      activeSources = [];
      if (playbackAudioCtx) nextPlayTime = playbackAudioCtx.currentTime + 0.015;
      if (callLive) {
        serverTurnDone = false;
        if (!preserveSpeech) userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : "listening");
      }
    }

    function disconnectPlaybackNodes() {
      playbackWorkletActive = false;
      agentPlaybackRms = 0;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      usingMediaAudioSink = false;
      if (playbackWorkletNode) {
        try { playbackWorkletNode.port.postMessage({ type: "clear" }); } catch (_) {}
        try { playbackWorkletNode.port.onmessage = null; } catch (_) {}
        try { playbackWorkletNode.disconnect(); } catch (_) {}
        playbackWorkletNode = null;
      }
      if (playbackGainNode) {
        try { playbackGainNode.disconnect(); } catch (_) {}
        playbackGainNode = null;
      }
      if (playbackPc1) {
        try { playbackPc1.onicecandidate = null; } catch (_) {}
        try { playbackPc1.close(); } catch (_) {}
        playbackPc1 = null;
      }
      if (playbackPc2) {
        try { playbackPc2.onicecandidate = null; } catch (_) {}
        try { playbackPc2.ontrack = null; } catch (_) {}
        try { playbackPc2.close(); } catch (_) {}
        playbackPc2 = null;
      }
      if (playbackMediaDest) {
        playbackMediaDest = null;
      }
      if (playbackAudioEl) {
        try { playbackAudioEl.pause(); } catch (_) {}
        try { playbackAudioEl.srcObject = null; } catch (_) {}
      }
    }

    async function ensurePlaybackPipeline() {
      if (!playbackAudioCtx) return;
      if (!playbackGainNode) {
        playbackGainNode = playbackAudioCtx.createGain();
        playbackGainNode.gain.setValueAtTime(1.0, playbackAudioCtx.currentTime);
        const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) ||
          (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
        let routedToAecSink = false;
        if (
          !isIOS &&
          playbackAudioEl &&
          typeof playbackAudioCtx.createMediaStreamDestination === "function" &&
          typeof window.RTCPeerConnection === "function"
        ) {
          try {
            playbackMediaDest = playbackAudioCtx.createMediaStreamDestination();
            playbackGainNode.connect(playbackMediaDest);
            playbackPc1 = new RTCPeerConnection({ iceServers: [] });
            playbackPc2 = new RTCPeerConnection({ iceServers: [] });
            const localPc1 = playbackPc1;
            const localPc2 = playbackPc2;
            localPc1.onicecandidate = (e) => {
              if (e && e.candidate && localPc2.signalingState !== "closed") {
                localPc2.addIceCandidate(e.candidate).catch(() => {});
              }
            };
            localPc2.onicecandidate = (e) => {
              if (e && e.candidate && localPc1.signalingState !== "closed") {
                localPc1.addIceCandidate(e.candidate).catch(() => {});
              }
            };
            const trackPromise = new Promise((resolve, reject) => {
              const tmr = setTimeout(() => reject(new Error("AEC loopback timeout")), 1500);
              localPc2.ontrack = (ev) => {
                clearTimeout(tmr);
                const stream = (ev && ev.streams && ev.streams[0]) || new MediaStream([ev.track]);
                playbackAudioEl.srcObject = stream;
                playbackAudioEl.muted = false;
                playbackAudioEl.volume = 1.0;
                playbackAudioEl.play().then(() => resolve()).catch(reject);
              };
            });
            playbackMediaDest.stream.getAudioTracks().forEach((track) => {
              localPc1.addTrack(track, playbackMediaDest.stream);
            });
            const offer = await localPc1.createOffer();
            await localPc1.setLocalDescription(offer);
            await localPc2.setRemoteDescription(offer);
            const answer = await localPc2.createAnswer();
            await localPc2.setLocalDescription(answer);
            await localPc1.setRemoteDescription(answer);
            await trackPromise;
            routedToAecSink = true;
            usingMediaAudioSink = true;
          } catch (_) {
            if (playbackPc1) { try { playbackPc1.close(); } catch (__) {} playbackPc1 = null; }
            if (playbackPc2) { try { playbackPc2.close(); } catch (__) {} playbackPc2 = null; }
            try { playbackGainNode.disconnect(); } catch (__) {}
            playbackMediaDest = null;
            if (playbackAudioEl) { try { playbackAudioEl.srcObject = null; } catch (__) {} }
            routedToAecSink = false;
            usingMediaAudioSink = false;
          }
        }
        if (!routedToAecSink) {
          playbackGainNode.connect(playbackAudioCtx.destination);
        }
      }

      if (
        !playbackWorkletNode &&
        playbackAudioCtx.audioWorklet &&
        typeof window.AudioWorkletNode === "function" &&
        INITIAL_CFG.authRequired
      ) {
        try {
          if (!playbackAudioCtx._nuvosPbWorkletLoaded) {
            await playbackAudioCtx.audioWorklet.addModule("./audio-worklet.js?v=5");
            playbackAudioCtx._nuvosPbWorkletLoaded = true;
          }
          if (!playbackAudioCtx || !playbackGainNode || document.hidden || document.visibilityState !== "visible") return;
          playbackWorkletNode = new AudioWorkletNode(playbackAudioCtx, "nuvos-playback-processor", {
            numberOfInputs: 0,
            numberOfOutputs: 1,
            outputChannelCount: [1],
          });
          playbackWorkletNode.port.onmessage = (ev) => {
            const data = ev && ev.data;
            if (!data || data.type !== "state") return;
            if (data.playing) {
              if (!playbackWorkletActive) {
                agentPlaybackStartedAt = Date.now();
              }
              playbackWorkletActive = true;
              const r = Number(data.rms);
              if (r >= 0) {
                agentPlaybackRms = r;
                if (r > 0) {
                  agentPlaybackPeakRms = Math.max(r, agentPlaybackPeakRms * 0.90);
                  audioEnergy = Math.max(audioEnergy * 0.8, Math.min(1.0, r * 4.5));
                }
              }
              if (callLive) setVoiceState("speaking");
            } else {
              playbackWorkletActive = false;
              agentPlaybackRms = 0;
              agentPlaybackStartedAt = 0;
              lastAgentPlaybackEndAt = Date.now();
              checkSpeakingDone();
            }
          };
          playbackWorkletNode.connect(playbackGainNode);
        } catch (_) {
          if (playbackWorkletNode) {
            try { playbackWorkletNode.port.onmessage = null; } catch (__) {}
            try { playbackWorkletNode.disconnect(); } catch (__) {}
            playbackWorkletNode = null;
          }
        }
      }
    }

    function resampleTo16kInt16(float32Input, inputRate) {
      const targetRate = 16000;
      const ratio = inputRate / targetRate;
      const outLen = Math.max(1, Math.floor(float32Input.length / ratio));
      const pcm16 = new Int16Array(outLen);
      for (let i = 0; i < outLen; i++) {
        const pos = i * ratio;
        const idx = Math.floor(pos);
        const frac = pos - idx;
        const s0 = float32Input[idx] || 0;
        const s1 = float32Input[Math.min(idx + 1, float32Input.length - 1)] || s0;
        const sample = Math.max(-1, Math.min(1, s0 + (s1 - s0) * frac));
        pcm16[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
      }
      return pcm16.buffer;
    }

    function playPcm24kChunk(arrayBuffer) {
      if (bargeInAwaitingServerInterrupt) {
        if (Date.now() < bargeInIgnoreUntil) return;
        bargeInAwaitingServerInterrupt = false;
        bargeInIgnoreUntil = 0;
      }
      if (!playbackAudioCtx) return;
      const view = new Int16Array(arrayBuffer);
      if (!view.length) return;
      const f32 = new Float32Array(view.length);
      let sumSq = 0;
      for (let i = 0; i < view.length; i++) {
        const v = view[i] / 32768.0;
        f32[i] = v;
        sumSq += v * v;
      }
      const chunkRms = Math.sqrt(sumSq / view.length);
      audioEnergy = Math.max(audioEnergy * 0.8, Math.min(1.0, chunkRms * 4.5));
      if (playbackGainNode && playbackAudioCtx) {
        try {
          playbackGainNode.gain.cancelScheduledValues(playbackAudioCtx.currentTime);
          playbackGainNode.gain.setValueAtTime(1.0, playbackAudioCtx.currentTime);
        } catch (_) {}
      }
      if (!isAgentPlaying()) {
        agentPlaybackStartedAt = Date.now();
      }
      agentPlaybackPeakRms = Math.max(chunkRms, agentPlaybackPeakRms * 0.92);

      if (playbackWorkletNode) {
        playbackWorkletActive = true;
        agentPlaybackRms = Math.max(agentPlaybackRms * 0.7, chunkRms);
        if (callLive) setVoiceState("speaking");
        playbackWorkletNode.port.postMessage({ type: "chunk", samples: f32.buffer }, [f32.buffer]);
        return;
      }

      // Fallback path when AudioWorklet isn't available: apply 3 ms edge fades and avoid gap injection.
      const fadeLen = Math.min(72, Math.floor(f32.length / 4));
      for (let i = 0; i < fadeLen; i++) {
        const g = i / fadeLen;
        f32[i] *= g;
        f32[f32.length - 1 - i] *= g;
      }
      const floatBuf = playbackAudioCtx.createBuffer(1, f32.length, 24000);
      floatBuf.getChannelData(0).set(f32);
      const src = playbackAudioCtx.createBufferSource();
      src.buffer = floatBuf;
      src.connect(playbackGainNode || playbackAudioCtx.destination);
      const now = playbackAudioCtx.currentTime;
      if (nextPlayTime < now) nextPlayTime = now + 0.015;
      src.start(nextPlayTime);
      nextPlayTime += floatBuf.duration;
      activeSources.push(src);
      if (callLive) setVoiceState("speaking");
      src.onended = () => {
        activeSources = activeSources.filter(s => s !== src);
        if (activeSources.length === 0) {
          agentPlaybackStartedAt = 0;
          lastAgentPlaybackEndAt = Date.now();
        }
        checkSpeakingDone();
      };
    }

    function updateTimer() {
      const sec = Math.floor((Date.now() - startEpoch) / 1000);
      const mm = String(Math.floor(sec / 60)).padStart(2, "0");
      const ss = String(sec % 60).padStart(2, "0");
      timerPill.textContent = mm + ":" + ss;
    }

    let cachedLocation = {
      timezone: (Intl.DateTimeFormat().resolvedOptions().timeZone || ""),
      local_time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    function sendUserLocationOverWs() {
      if (ws && ws.readyState === WebSocket.OPEN) {
        try { ws.send(JSON.stringify({ type: "user_location", ...cachedLocation })); } catch (_) {}
      }
    }

    function collectUserLocation(interactive = false) {
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      if (!navigator.geolocation) {
        if (interactive) sendUserLocationOverWs();
        return;
      }
      const runGeo = () => navigator.geolocation.getCurrentPosition(
        (pos) => {
          cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
          cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
          cachedLocation.denied = false;
          sendUserLocationOverWs();
        },
        () => {
          cachedLocation.denied = true;
          sendUserLocationOverWs();
        },
        { enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }
      );
      if (interactive) {
        runGeo();
      } else if (navigator.permissions && navigator.permissions.query) {
        navigator.permissions.query({ name: "geolocation" }).then((p) => {
          if (p.state === "granted") runGeo();
        }).catch(() => {});
      }
    }
    collectUserLocation(false);

    let activeTransport = "ws";
    let activeEdgeUrl = "";
    let turnUserTranscript = "";
    let turnAssistantTranscript = "";

    function saveTurnToChatHistory(uTxt, aTxt) {
      if (activeTransport !== "edge" || !activeEdgeUrl || !authToken) return;
      if (!uTxt && !aTxt) return;
      try {
        fetch(`${activeEdgeUrl}/api/chats/messages`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({
            conversation_id: activeConversationId || "",
            user_text: uTxt,
            assistant_text: aTxt,
          }),
          keepalive: true,
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && d.conversation_id) {
              activeConversationId = String(d.conversation_id);
            }
          })
          .catch(() => {});
      } catch (_) {}
    }

    function flushTurnMemoryExtraction() {
      const uTxt = turnUserTranscript.trim();
      const aTxt = turnAssistantTranscript.trim();
      turnUserTranscript = "";
      turnAssistantTranscript = "";
      saveTurnToChatHistory(uTxt, aTxt);
      if (activeTransport !== "edge" || !activeEdgeUrl || !authToken || uTxt.length < 6) return;
      try {
        fetch(`${activeEdgeUrl}/api/memory/extract`, {
          method: "POST",
          credentials: "include",
          headers: buildApiHeaders(true, authToken),
          body: JSON.stringify({ user_text: uTxt, assistant_text: aTxt }),
          keepalive: true,
        })
          .then((r) => (r.ok ? r.json() : null))
          .then((d) => {
            if (d && d.ok && Number(d.saved_count) > 0) {
              knownMemoryCount += Number(d.saved_count);
            }
          })
          .catch(() => {});
      } catch (_) {}
    }

    function arrayBufferToBase64(buf) {
      const bytes = new Uint8Array(buf);
      let bin = "";
      const chunk = 0x8000;
      for (let i = 0; i < bytes.length; i += chunk) {
        bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
      }
      return btoa(bin);
    }

    function base64ToArrayBuffer(b64) {
      const bin = atob(b64);
      const out = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
      return out.buffer;
    }

    function collectUserLocationPromise(interactive = false) {
      cachedLocation.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
      cachedLocation.local_time = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
      if (!navigator.geolocation) {
        return Promise.resolve({ ...cachedLocation });
      }
      return new Promise((resolve) => {
        const runGeo = () => navigator.geolocation.getCurrentPosition(
          (pos) => {
            cachedLocation.lat = Number(pos.coords.latitude.toFixed(5));
            cachedLocation.lon = Number(pos.coords.longitude.toFixed(5));
            cachedLocation.denied = false;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({ ...cachedLocation });
          },
          () => {
            cachedLocation.denied = true;
            if (activeTransport === "ws") sendUserLocationOverWs();
            resolve({ ...cachedLocation });
          },
          { enableHighAccuracy: false, timeout: 4000, maximumAge: 300000 }
        );
        if (interactive) {
          runGeo();
        } else if (navigator.permissions && navigator.permissions.query) {
          navigator.permissions.query({ name: "geolocation" }).then((p) => {
            if (p.state === "granted") runGeo();
            else resolve({ ...cachedLocation });
          }).catch(() => resolve({ ...cachedLocation }));
        } else {
          resolve({ ...cachedLocation });
        }
      });
    }

    async function callEdgeTool(sessionUrl, tool, args) {
      const r = await fetch(`${sessionUrl}/api/tool`, {
        method: "POST",
        credentials: "include",
        headers: buildApiHeaders(true, authToken),
        body: JSON.stringify({ tool, args: args || {}, location: cachedLocation }),
      });
      if (r.status === 401 && AUTH_REQUIRED) {
        handleExpiredSession();
        return { ok: false, error: "Please log in to continue." };
      }
      return r.json();
    }

    async function handleEdgeFunctionCalls(sessionUrl, functionCalls, targetWs) {
      const responses = [];
      for (const fc of functionCalls) {
        if (fc.id && cancelledToolCallIds.has(fc.id)) {
          cancelledToolCallIds.delete(fc.id);
          continue;
        }
        const name = fc.name || "";
        const args = fc.args || {};
        let result = { ok: false, error: "Tool unavailable" };
        try {
          if (name === "get_user_location") {
            if (!Number.isFinite(cachedLocation.lat)) {
              await collectUserLocationPromise(true);
            }
            if (Number.isFinite(cachedLocation.lat) && !cachedLocation.city) {
              const geo = await callEdgeTool(sessionUrl, "reverse_geocode", cachedLocation);
              if (geo.ok && geo.location) Object.assign(cachedLocation, geo.location);
            }
            result = { ok: Boolean(cachedLocation.lat || cachedLocation.city), location: cachedLocation };
          } else if (name === "get_live_weather") {
            if (!(args.city || "").trim() && !Number.isFinite(cachedLocation.lat)) {
              await collectUserLocationPromise(true);
            }
            result = await callEdgeTool(sessionUrl, "get_live_weather", args);
          } else if (name === "lookup_fast_nuces_guide") {
            result = await callEdgeTool(sessionUrl, "lookup_fast_nuces_guide", args);
          } else if (name === "lookup_live_info") {
            result = await callEdgeTool(sessionUrl, "lookup_live_info", args);
          } else if (name === "save_user_memory" || name === "get_user_memories" || name === "forget_user_memory") {
            result = await callEdgeTool(sessionUrl, name, args);
            if (name === "save_user_memory" && result && result.ok) {
              knownMemoryCount += 1;
            }
          }
        } catch (err) {
          result = { ok: false, error: err ? err.message : "Tool failed" };
        }
        if (fc.id && cancelledToolCallIds.has(fc.id)) {
          cancelledToolCallIds.delete(fc.id);
          continue;
        }
        responses.push({ id: fc.id, name, response: result });
      }
      if (targetWs === ws && ws && ws.readyState === WebSocket.OPEN && responses.length) {
        ws.send(JSON.stringify({ toolResponse: { functionResponses: responses } }));
      }
    }

    async function resolveEndpoint() {
      if (INITIAL_CFG.authRequired && location.protocol === "https:" && location.hostname.endsWith(".pages.dev")) {
        return { type: "edge", sessionUrl: location.origin };
      }
      const qBackend = INITIAL_CFG.authRequired ? "" : (new URLSearchParams(location.search).get("backend") || "");
      let wsBase = (qBackend || INITIAL_CFG.backendUrl || "").trim();
      let sessionUrl = "";
      if (wsBase === "auto" || (!wsBase && location.hostname.endsWith("github.io"))) {
        try {
          const r = await fetch(`./backend.json?t=${Date.now()}`, { cache: "no-store" });
          if (r.ok) {
            const cfg = await r.json();
            const rawSessionUrl = String(cfg.session_url || "").trim().replace(new RegExp("/+$"), "");
            if (rawSessionUrl) {
              try {
                const parsedEp = new URL(rawSessionUrl);
                if (!INITIAL_CFG.authRequired || (parsedEp.protocol === "https:" && parsedEp.hostname === "olirm.pages.dev")) {
                  sessionUrl = parsedEp.origin;
                }
              } catch (_) {}
            }
            wsBase = INITIAL_CFG.authRequired ? "" : String(cfg.backend_url || "").trim();
          }
        } catch (_) {
          wsBase = "";
        }
      }
      if (INITIAL_CFG.authRequired) {
        return { type: "edge", sessionUrl: sessionUrl || getDefaultEdgeOrigin() };
      }
      if (sessionUrl) {
        return { type: "edge", sessionUrl };
      }
      if (wsBase && wsBase !== "auto") {
        const clean = wsBase.replace(new RegExp("/+$"), "");
        if (clean.startsWith("https://")) return { type: "ws", wsUrl: "wss://" + clean.slice(8) + "/ws/mobile-call" };
        if (clean.startsWith("http://")) return { type: "ws", wsUrl: "ws://" + clean.slice(7) + "/ws/mobile-call" };
        if (clean.startsWith("wss://") || clean.startsWith("ws://")) return { type: "ws", wsUrl: clean + "/ws/mobile-call" };
      }
      if (location.hostname.endsWith("github.io")) {
        return null;
      }
      const proto = location.protocol === "https:" ? "wss:" : "ws:";
      return { type: "ws", wsUrl: `${proto}//${location.host}/ws/mobile-call` };
    }

    function transmitMicPcm(pcmBuf) {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      if (activeTransport === "edge") {
        ws.send(JSON.stringify({
          realtimeInput: {
            audio: { mimeType: "audio/pcm;rate=16000", data: arrayBufferToBase64(pcmBuf) },
          },
        }));
      } else {
        ws.send(pcmBuf);
      }
    }

    function triggerLocalBargeIn(fromVoice = true) {
      const wasTurnActive = !serverTurnDone && (isAgentPlaying() || voiceState === "speaking");
      clearPlayback(true, fromVoice);
      bargeInHotFrames = 0;
      if (wasTurnActive) {
        bargeInAwaitingServerInterrupt = true;
        bargeInIgnoreUntil = Date.now() + 800;
      }
      if (fromVoice) {
        if (bargeInPreRoll.length) {
          const frames = bargeInPreRoll;
          bargeInPreRoll = [];
          for (let i = 0; i < frames.length; i++) {
            transmitMicPcm(frames[i]);
          }
        }
        noteUserSpeech();
      }
    }

    function sendMicPcmFrame(pcmBuf, micRms) {
      if (isMuted || document.hidden) return;
      if (!sessionReady) return;
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      agentPlaybackPeakRms *= 0.94;
      if (agentPlaybackPeakRms < 0.001) agentPlaybackPeakRms = 0;
      const now = Date.now();
      const agentSpeaking = isAgentPlaying() || voiceState === "speaking";
      const inEchoTail = !agentSpeaking && lastAgentPlaybackEndAt > 0 && (now - lastAgentPlaybackEndAt < 240);
      if (agentSpeaking || inEchoTail) {
        const inAecWarmup = agentSpeaking && agentPlaybackStartedAt > 0 && (now - agentPlaybackStartedAt < 450);
        if (inAecWarmup) {
          bargeInHotFrames = 0;
          if (bargeInPreRoll.length) bargeInPreRoll = [];
          return;
        }
        const refPlayback = Math.max(agentPlaybackRms, agentPlaybackPeakRms);
        const thresh = usingMediaAudioSink
          ? Math.max(0.065, ambientMicRms * 3.8, refPlayback * 0.42)
          : Math.max(0.11, ambientMicRms * 4.5, refPlayback * 0.72);
        const neededFrames = usingMediaAudioSink ? 7 : 9;
        if (micRms >= thresh) {
          bargeInHotFrames += 1;
          bargeInPreRoll.push(pcmBuf);
          if (bargeInPreRoll.length > BARGE_IN_PREROLL_MAX) bargeInPreRoll.shift();
          if (bargeInHotFrames >= neededFrames) {
            triggerLocalBargeIn(true);
            audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, micRms * 5));
            return;
          }
          return;
        }
        bargeInHotFrames = 0;
        if (bargeInPreRoll.length) bargeInPreRoll = [];
        return;
      }
      bargeInHotFrames = 0;
      if (bargeInPreRoll.length) bargeInPreRoll = [];
      if (micRms < 0.03) {
        ambientMicRms = Math.max(0.002, Math.min(0.025, ambientMicRms * 0.96 + micRms * 0.04));
      }
      audioEnergy = Math.max(audioEnergy * 0.85, Math.min(1.0, micRms * 5));
      noteMicLevel(micRms);
      transmitMicPcm(pcmBuf);
    }

    function processMicSamples(input) {
      if (isMuted || document.hidden) return;
      if (!sessionReady) return;
      let sum = 0;
      for (let i = 0; i < input.length; i += 8) sum += input[i] * input[i];
      const micRms = Math.sqrt(sum / Math.max(1, input.length / 8));
      const pcmBuf = resampleTo16kInt16(input, micAudioCtx.sampleRate);
      sendMicPcmFrame(pcmBuf, micRms);
    }

    function disconnectMicNodes() {
      if (workletNode) {
        try { workletNode.port.onmessage = null; } catch (_) {}
        try { workletNode.disconnect(); } catch (_) {}
        workletNode = null;
      }
      if (processorNode) {
        try { processorNode.onaudioprocess = null; } catch (_) {}
        try { processorNode.disconnect(); } catch (_) {}
        processorNode = null;
      }
      if (micSourceNode) { try { micSourceNode.disconnect(); } catch (_) {} micSourceNode = null; }
      if (silentGain) { try { silentGain.disconnect(); } catch (_) {} silentGain = null; }
    }

    async function attachMicCapture() {
      disconnectMicNodes();
      if (!micAudioCtx || !micStream) return;
      micSourceNode = micAudioCtx.createMediaStreamSource(micStream);
      silentGain = micAudioCtx.createGain();
      silentGain.gain.setValueAtTime(0, micAudioCtx.currentTime);
      if (micAudioCtx.audioWorklet && typeof window.AudioWorkletNode === "function" && INITIAL_CFG.authRequired) {
        try {
          if (!micAudioCtx._nuvosMicWorkletLoaded) {
            await micAudioCtx.audioWorklet.addModule("./audio-worklet.js?v=5");
            micAudioCtx._nuvosMicWorkletLoaded = true;
          }
          if (!micAudioCtx || !micStream || document.hidden || document.visibilityState !== "visible") return;
          workletNode = new AudioWorkletNode(micAudioCtx, "nuvos-mic-processor");
          workletNode.port.onmessage = (ev) => {
            const data = ev && ev.data;
            if (!data) return;
            if (data.pcm) {
              sendMicPcmFrame(data.pcm, Number(data.rms || 0));
            } else {
              processMicSamples(new Float32Array(data));
            }
          };
          micSourceNode.connect(workletNode);
          workletNode.connect(silentGain);
          silentGain.connect(micAudioCtx.destination);
          return;
        } catch (_) {
          if (workletNode) {
            try { workletNode.port.onmessage = null; } catch (__) {}
            try { workletNode.disconnect(); } catch (__) {}
            workletNode = null;
          }
        }
      }
      processorNode = micAudioCtx.createScriptProcessor(1024, 1, 1);
      processorNode.onaudioprocess = (ev) => {
        processMicSamples(ev.inputBuffer.getChannelData(0));
      };
      micSourceNode.connect(processorNode);
      processorNode.connect(silentGain);
      silentGain.connect(micAudioCtx.destination);
    }

    async function fetchEdgeSession() {
      if (activeSessionAbort) {
        try { activeSessionAbort.abort(); } catch (_) {}
      }
      activeSessionAbort = window.AbortController ? new AbortController() : null;
      let sResp = null;
      let lastFetchErr = null;
      const sessionHeaders = buildApiHeaders(true, authToken);
      for (let attempt = 0; attempt < 2; attempt++) {
        try {
          const fetchOpts = {
            method: "POST",
            credentials: "include",
            headers: sessionHeaders,
            body: JSON.stringify({
              location: cachedLocation,
              voice: selectedVoice,
              mode: selectedCallMode,
            }),
          };
          if (activeSessionAbort) fetchOpts.signal = activeSessionAbort.signal;
          sResp = await fetch(`${activeEdgeUrl}/api/session`, fetchOpts);
          if (sResp.status === 401) break;
          if (sResp.ok) break;
        } catch (fetchErr) {
          if (fetchErr && fetchErr.name === "AbortError") {
            return { aborted: true };
          }
          lastFetchErr = fetchErr;
          sResp = null;
        }
        if (attempt === 0) await new Promise((r) => setTimeout(r, 250));
      }
      return { sResp, lastFetchErr };
    }

    function attemptEdgeReconnect(gen) {
      if (
        manualEnd ||
        isReconnecting ||
        reconnectAttempts >= MAX_RECONNECTS ||
        gen !== callGeneration ||
        document.hidden ||
        document.visibilityState !== "visible" ||
        !hasLiveMicStream()
      ) {
        endCall(false, "Tap Start Call to talk");
        return;
      }
      reconnectAttempts++;
      isReconnecting = true;
      sessionReady = false;
      statusText.textContent = "Reconnecting...";
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      reconnectTimer = setTimeout(async () => {
        reconnectTimer = null;
        if (
          manualEnd ||
          gen !== callGeneration ||
          document.hidden ||
          document.visibilityState !== "visible" ||
          !hasLiveMicStream()
        ) {
          return;
        }
        try {
          const sessionResult = await fetchEdgeSession();
          activeSessionAbort = null;
          if (
            manualEnd ||
            gen !== callGeneration ||
            document.hidden ||
            document.visibilityState !== "visible" ||
            (sessionResult && sessionResult.aborted)
          ) {
            return;
          }
          const sResp = sessionResult ? sessionResult.sResp : null;
          if (!sResp) throw (sessionResult && sessionResult.lastFetchErr) || new Error("Reconnect failed");
          if (sResp.status === 401 && AUTH_REQUIRED) {
            handleExpiredSession();
            return;
          }
          if (!sResp.ok) throw new Error("Reconnect failed");
          const sData = await sResp.json();
          if (!sData.ok || !sData.ws_url) throw new Error(sData.error || "Reconnect failed");
          if (typeof sData.memory_count === "number") knownMemoryCount = sData.memory_count;
          if (sData.location) Object.assign(cachedLocation, sData.location);
          openVoiceWebSocket(sData.ws_url, sData.model || "", gen, true);
        } catch (_) {
          isReconnecting = false;
          if (reconnectAttempts < MAX_RECONNECTS && !manualEnd && gen === callGeneration && !document.hidden) {
            attemptEdgeReconnect(gen);
          } else {
            endCall(false, "Connection lost. Tap Start Call to talk");
          }
        }
      }, 600);
    }

    function openVoiceWebSocket(wsUrl, edgeModel, gen, isReconnect) {
      if (ws) {
        const oldWs = ws;
        ws = null;
        oldWs.onclose = null;
        oldWs.onerror = null;
        oldWs.onmessage = null;
        try { oldWs.close(); } catch (_) {}
      }
      ws = new WebSocket(wsUrl);
      const thisWs = ws;
      cancelledToolCallIds.clear();
      thisWs.binaryType = "arraybuffer";

      thisWs.onopen = () => {
        if (ws !== thisWs) return;
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible" || !hasLiveMicStream()) {
          endCall(true, "Tap Start Call to talk", { releaseHardware: true });
          return;
        }
        if (activeTransport === "edge") {
          thisWs.send(JSON.stringify({ setup: { model: edgeModel } }));
        } else {
          thisWs.send(JSON.stringify({
            type: "start",
            token: INITIAL_CFG.token || "",
            mode: selectedMode,
            contact_name: INITIAL_CFG.contactName || "",
            purpose: INITIAL_CFG.purpose || "",
            secret: getMobileSecret(),
            location: cachedLocation,
          }));
        }

        if (!isReconnect) {
          attachMicCapture().catch(() => {});
          callLive = true;
          startBtn.classList.add("hidden");
          inCallRow.classList.remove("hidden");
          if (camBtn) {
            const showCam = activeTransport === "edge";
            camBtn.classList.toggle("hidden", !showCam);
            inCallRow.classList.toggle("has-cam", showCam);
          }
          startEpoch = Date.now();
          timerPill.textContent = "00:00";
          timerPill.classList.remove("hidden");
          if (callTimer) clearInterval(callTimer);
          callTimer = setInterval(updateTimer, 1000);
          if (activeTransport === "ws") {
            pushBatteryTelemetry();
            telemetryTimer = setInterval(pushBatteryTelemetry, 15000);
          }
        }
      };

      thisWs.onmessage = (ev) => {
        if (ws !== thisWs) return;
        if (activeTransport === "edge") {
          let msg;
          try {
            const rawText = typeof ev.data === "string"
              ? ev.data
              : new TextDecoder().decode(ev.data);
            msg = JSON.parse(rawText);
          } catch (_) {
            return;
          }
          if (msg.setupComplete) {
            sessionReady = true;
            isConnectingCall = false;
            isReconnecting = false;
            reconnectAttempts = 0;
            setVoiceState("listening");
            startTurnMonitor();
            if (!isReconnect) {
              const activeModeCfg = MODE_CONFIG[selectedCallMode] || MODE_CONFIG.assistant;
              thisWs.send(JSON.stringify({
                clientContent: {
                  turns: [{
                    role: "user",
                    parts: [{ text: `A user just connected to Olirm in ${activeModeCfg.label} mode. Pronounce Olirm cleanly as 'Oh-lirm'. Say this exact greeting warmly and nothing else: '${activeModeCfg.greeting}' Do NOT say the user's name or any other name.` }],
                  }],
                  turnComplete: true,
                },
              }));
            }
            return;
          }
          if (msg.toolCallCancellation && Array.isArray(msg.toolCallCancellation.ids)) {
            for (const cid of msg.toolCallCancellation.ids) {
              if (cid) cancelledToolCallIds.add(cid);
            }
          }
          const sc = msg.serverContent;
          if (sc) {
            if (sc.interrupted) {
              bargeInAwaitingServerInterrupt = false;
              bargeInIgnoreUntil = 0;
              clearPlayback(true, Date.now() - lastUserSpeechAt < 1000);
              setVoiceState(isMuted ? "muted" : "listening");
            }
            if (sc.inputTranscription && sc.inputTranscription.text) {
              turnUserTranscript += sc.inputTranscription.text;
              noteUserSpeech();
            }
            if (sc.outputTranscription && sc.outputTranscription.text) {
              turnAssistantTranscript += sc.outputTranscription.text;
            }
            const parts = (sc.modelTurn && sc.modelTurn.parts) || [];
            for (const p of parts) {
              if (p.inlineData && p.inlineData.data) {
                playPcm24kChunk(base64ToArrayBuffer(p.inlineData.data));
              }
            }
            if (sc.turnComplete) {
              if (bargeInAwaitingServerInterrupt) {
                bargeInAwaitingServerInterrupt = false;
                bargeInIgnoreUntil = 0;
              }
              serverTurnDone = true;
              if (playbackWorkletNode) {
                try { playbackWorkletNode.port.postMessage({ type: "turnEnd" }); } catch (_) {}
              }
              checkSpeakingDone();
              flushTurnMemoryExtraction();
            }
          }
          if (msg.toolCall && Array.isArray(msg.toolCall.functionCalls)) {
            if (voiceState !== "speaking") setVoiceState("thinking");
            handleEdgeFunctionCalls(activeEdgeUrl, msg.toolCall.functionCalls, thisWs);
          }
          return;
        }

        if (typeof ev.data === "string") {
          let msg;
          try {
            msg = JSON.parse(ev.data);
          } catch (_) {
            return;
          }
          if (msg.type === "ready") {
            sessionReady = true;
            isReconnecting = false;
            reconnectAttempts = 0;
            setVoiceState("listening");
            startTurnMonitor();
          } else if (msg.type === "clear") {
            bargeInAwaitingServerInterrupt = false;
            bargeInIgnoreUntil = 0;
            clearPlayback(true, Date.now() - lastUserSpeechAt < 1000);
          } else if (msg.type === "request_location") {
            collectUserLocation(true);
          } else if (msg.type === "mobile_command") {
            handleMobileCommand(msg);
          } else if (msg.type === "mobile_confirm_prompt") {
            statusText.textContent = "Say 'Confirm' to continue";
          } else if (msg.type === "error") {
            statusText.textContent = msg.message || "Call error";
          }
        } else if (ev.data instanceof ArrayBuffer) {
          playPcm24kChunk(ev.data);
        }
      };

      let disconnected = false;
      const handleDisconnect = () => {
        if (disconnected || ws !== thisWs) return;
        disconnected = true;
        ws = null;
        thisWs.onclose = null;
        thisWs.onerror = null;
        thisWs.onmessage = null;
        if (
          activeTransport === "edge" &&
          callLive &&
          !manualEnd &&
          !isReconnecting &&
          reconnectAttempts < MAX_RECONNECTS &&
          gen === callGeneration &&
          !document.hidden &&
          document.visibilityState === "visible" &&
          hasLiveMicStream()
        ) {
          attemptEdgeReconnect(gen);
          return;
        }
        if (isReconnecting) return;
        endCall(false, sessionReady ? "Tap Start Call to talk" : "Connection issue. Tap Start Call to retry.");
      };
      thisWs.onclose = handleDisconnect;
      thisWs.onerror = () => {
        try { thisWs.close(); } catch (_) {}
        handleDisconnect();
      };
    }

    async function startCall() {
      if (callLive || isConnectingCall || document.hidden || document.visibilityState !== "visible") return;
      isConnectingCall = true;
      const gen = ++callGeneration;
      manualEnd = false;
      reconnectAttempts = 0;
      isReconnecting = false;
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      startBtn.disabled = true;
      isMuted = false;
      ambientMicRms = 0.006;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      bargeInHotFrames = 0;
      bargeInPreRoll = [];
      bargeInAwaitingServerInterrupt = false;
      bargeInIgnoreUntil = 0;
      cancelledToolCallIds.clear();
      muteBtn.classList.remove("on");
      muteBtn.textContent = "Mute";
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        statusText.textContent = "Microphone requires HTTPS on mobile browsers.";
        isConnectingCall = false;
        startBtn.disabled = false;
        return;
      }
      statusText.textContent = "Connecting...";
      sessionReady = false;
      try {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!micAudioCtx || micAudioCtx.state === "closed") micAudioCtx = new AudioCtx();
        if (!playbackAudioCtx || playbackAudioCtx.state === "closed") {
          try {
            playbackAudioCtx = new AudioCtx({ sampleRate: 24000 });
          } catch (_) {
            playbackAudioCtx = new AudioCtx();
          }
        }
        await Promise.all([
          micAudioCtx.state === "suspended" ? micAudioCtx.resume() : Promise.resolve(),
          playbackAudioCtx.state === "suspended" ? playbackAudioCtx.resume() : Promise.resolve(),
        ]);
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        await ensurePlaybackPipeline();
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        analyserNode = micAudioCtx.createAnalyser();
        analyserNode.fftSize = 64;

        // Kick off microphone acquisition immediately inside the tap gesture,
        // in parallel with endpoint resolution and a capped location check.
        const micPromise = acquireMicStream(gen).catch((err) => ({ __micErr: err }));
        const endpointPromise = resolveEndpoint();
        const locPromise = Promise.race([
          collectUserLocationPromise(false),
          new Promise((r) => setTimeout(() => r(cachedLocation), 350)),
        ]);

        const [endpoint, _loc] = await Promise.all([endpointPromise, locPromise]);
        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          const m = await micPromise;
          if (m && !m.__micErr) stopStreamTracks(m);
          startBtn.disabled = false;
          return;
        }
        if (!endpoint) {
          const m = await micPromise;
          if (m && !m.__micErr) stopStreamTracks(m);
          statusText.textContent = "Olirm server is offline right now. Try again shortly.";
          startBtn.disabled = false;
          return;
        }
        activeTransport = endpoint.type;
        activeEdgeUrl = endpoint.sessionUrl || "";

        let wsUrl = endpoint.wsUrl || "";
        let edgeModel = "";
        let stream = null;
        if (activeTransport === "edge") {
          if (AUTH_REQUIRED && !authToken) {
            const m = await micPromise;
            if (m && !m.__micErr) stopStreamTracks(m);
            showAuthScreen("login", "Please log in to continue.", "info");
            throw new Error("Please log in to continue.");
          }
          const [micResult, sessionResult] = await Promise.all([micPromise, fetchEdgeSession()]);
          activeSessionAbort = null;
          if (micResult && micResult.__micErr) {
            throw micResult.__micErr;
          }
          stream = micResult;
          if (!stream || gen !== callGeneration || document.hidden || document.visibilityState !== "visible" || (sessionResult && sessionResult.aborted)) {
            if (stream && (document.hidden || document.visibilityState !== "visible")) {
              stopStreamTracks(stream);
            }
            startBtn.disabled = false;
            return;
          }
          const sResp = sessionResult ? sessionResult.sResp : null;
          const lastFetchErr = sessionResult ? sessionResult.lastFetchErr : null;
          if (!sResp) throw lastFetchErr || new Error("Unable to reach voice server");
          if (sResp.status === 401 && AUTH_REQUIRED) {
            handleExpiredSession();
            throw new Error("Please log in to continue.");
          }
          if (!sResp.ok) throw new Error("Unable to initialize voice session");
          const sData = await sResp.json();
          if (!sData.ok || !sData.ws_url) throw new Error(sData.error || "Unable to initialize voice session");
          wsUrl = sData.ws_url;
          edgeModel = sData.model || "";
          if (typeof sData.memory_count === "number") knownMemoryCount = sData.memory_count;
          if (sData.location) Object.assign(cachedLocation, sData.location);
        } else {
          const micResult = await micPromise;
          if (micResult && micResult.__micErr) {
            throw micResult.__micErr;
          }
          stream = micResult;
          if (!stream || gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
            if (stream && (document.hidden || document.visibilityState !== "visible")) {
              stopStreamTracks(stream);
            }
            startBtn.disabled = false;
            return;
          }
        }

        if (gen !== callGeneration || document.hidden || document.visibilityState !== "visible") {
          startBtn.disabled = false;
          return;
        }
        openVoiceWebSocket(wsUrl, edgeModel, gen, false);
      } catch (err) {
        isConnectingCall = false;
        const errMsg = (err && err.message) ? err.message : "Unable to connect right now. Tap Start Call to retry.";
        const isMicErr = err && (err.name === "NotAllowedError" || err.name === "NotFoundError" || /microphone/i.test(errMsg));
        statusText.textContent = isMicErr ? ("Microphone blocked: " + errMsg) : errMsg;
        startBtn.disabled = false;
      }
    }

    function endCall(sendStop = true, endStatus = "Tap Start Call to talk", opts = {}) {
      const releaseHardware = Boolean(opts && opts.releaseHardware);
      manualEnd = true;
      isConnectingCall = false;
      isReconnecting = false;
      reconnectAttempts = 0;
      if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
      callLive = false;
      sessionReady = false;
      isMuted = false;
      ambientMicRms = 0.006;
      agentPlaybackPeakRms = 0;
      agentPlaybackStartedAt = 0;
      bargeInHotFrames = 0;
      bargeInPreRoll = [];
      bargeInAwaitingServerInterrupt = false;
      bargeInIgnoreUntil = 0;
      cancelledToolCallIds.clear();
      flushTurnMemoryExtraction();
      activeConversationId = "";
      if (activeSessionAbort) {
        try { activeSessionAbort.abort(); } catch (_) {}
        activeSessionAbort = null;
      }
      clearPlayback();
      stopCallCamera();
      if (callTimer) { clearInterval(callTimer); callTimer = null; }
      stopTurnMonitor();
      if (telemetryTimer) { clearInterval(telemetryTimer); telemetryTimer = null; }
      if (torchTrack) { try { torchTrack.stop(); } catch (_) {} torchTrack = null; torchOn = false; }
      disconnectMicNodes();
      disconnectPlaybackNodes();
      if (analyserNode) { try { analyserNode.disconnect(); } catch (_) {} analyserNode = null; }
      if (ws) {
        const closingWs = ws;
        ws = null;
        closingWs.onclose = null;
        closingWs.onerror = null;
        closingWs.onmessage = null;
        if (sendStop && activeTransport === "ws" && closingWs.readyState === WebSocket.OPEN) {
          try { closingWs.send(JSON.stringify({ type: "stop" })); } catch (_) {}
        }
        try { closingWs.close(); } catch (_) {}
      }
      if (releaseHardware) {
        stopStreamTracks(micStream);
        micStream = null;
        if (micAudioCtx) {
          const ctxToClose = micAudioCtx;
          micAudioCtx = null;
          try {
            ctxToClose.suspend().catch(() => {});
            ctxToClose.close().catch(() => {});
          } catch (_) {}
        }
        if (playbackAudioCtx) {
          const ctxToClose = playbackAudioCtx;
          playbackAudioCtx = null;
          try {
            ctxToClose.suspend().catch(() => {});
            ctxToClose.close().catch(() => {});
          } catch (_) {}
        }
      } else {
        if (micStream) {
          try { micStream.getAudioTracks().forEach((t) => { t.enabled = false; }); } catch (_) {}
        }
        if (micAudioCtx && micAudioCtx.state === "running") {
          try { micAudioCtx.suspend().catch(() => {}); } catch (_) {}
        }
        if (playbackAudioCtx && playbackAudioCtx.state === "running") {
          try { playbackAudioCtx.suspend().catch(() => {}); } catch (_) {}
        }
      }
      try {
        if (window.speechSynthesis && window.speechSynthesis.speaking) {
          window.speechSynthesis.cancel();
        }
      } catch (_) {}
      inCallRow.classList.add("hidden");
      startBtn.classList.remove("hidden");
      startBtn.disabled = false;
      muteBtn.classList.remove("on");
      muteBtn.textContent = "Mute";
      timerPill.classList.add("hidden");
      statusText.textContent = endStatus || "Tap Start Call to talk";
    }

    function teardownAudioAndMic(_reason) {
      callGeneration++;
      endCall(true, "Tap Start Call to talk", { releaseHardware: true });
    }

    document.addEventListener("visibilitychange", () => {
      if (document.hidden || document.visibilityState !== "visible") {
        teardownAudioAndMic("visibilitychange");
      }
      // Strictly never auto-resume when returning to foreground.
    });
    window.addEventListener("pagehide", () => teardownAudioAndMic("pagehide"));
    window.addEventListener("beforeunload", () => teardownAudioAndMic("beforeunload"));
    window.addEventListener("freeze", () => teardownAudioAndMic("freeze"));

    startBtn.addEventListener("click", startCall);
    hangupBtn.addEventListener("click", () => endCall(true));
    muteBtn.addEventListener("click", () => {
      isMuted = !isMuted;
      muteBtn.classList.toggle("on", isMuted);
      muteBtn.textContent = isMuted ? "Unmute" : "Mute";
      if (callLive) {
        userSpokeSinceTurn = false;
        setVoiceState(isMuted ? "muted" : (isAgentPlaying() ? "speaking" : "listening"));
      }
    });
    interruptBtn.addEventListener("click", () => triggerLocalBargeIn(false));

    const AUTH_REQUIRED = Boolean(INITIAL_CFG.authRequired);
    const TOKEN_STORAGE_KEY = "nuvos_auth_token";
    const USER_STORAGE_KEY = "nuvos_auth_user";
    const CSRF_STORAGE_KEY = "olirm_csrf_token";
    const authShell = document.getElementById("authShell");
    const appShell = document.getElementById("appShell");
    const authChecking = document.getElementById("authChecking");
    const loginPane = document.getElementById("loginPane");
    const signupPane = document.getElementById("signupPane");
    const resetRequestPane = document.getElementById("resetRequestPane");
    const resetConfirmPane = document.getElementById("resetConfirmPane");
    const switchToSignupLink = document.getElementById("switchToSignupLink");
    const switchToLoginLink = document.getElementById("switchToLoginLink");
    const forgotPwLink = document.getElementById("forgotPwLink");
    const backToLoginFromReqLink = document.getElementById("backToLoginFromReqLink");
    const backToLoginFromConfLink = document.getElementById("backToLoginFromConfLink");
    const loginForm = document.getElementById("loginForm");
    const signupForm = document.getElementById("signupForm");
    const resetRequestForm = document.getElementById("resetRequestForm");
    const resetConfirmForm = document.getElementById("resetConfirmForm");
    const loginIdInput = document.getElementById("loginIdInput");
    const loginPasswordInput = document.getElementById("loginPasswordInput");
    const signupNameInput = document.getElementById("signupNameInput");
    const signupIdInput = document.getElementById("signupIdInput");
    const signupPasswordInput = document.getElementById("signupPasswordInput");
    const signupConfirmInput = document.getElementById("signupConfirmInput");
    const resetLoginIdInput = document.getElementById("resetLoginIdInput");
    const resetNewPwInput = document.getElementById("resetNewPwInput");
    const resetConfirmPwInput = document.getElementById("resetConfirmPwInput");
    const loginSubmitBtn = document.getElementById("loginSubmitBtn");
    const signupSubmitBtn = document.getElementById("signupSubmitBtn");
    const resetRequestSubmitBtn = document.getElementById("resetRequestSubmitBtn");
    const resetConfirmSubmitBtn = document.getElementById("resetConfirmSubmitBtn");
    const authMessage = document.getElementById("authMessage");
    const signupMessage = document.getElementById("signupMessage");
    const resetRequestMessage = document.getElementById("resetRequestMessage");
    const resetConfirmMessage = document.getElementById("resetConfirmMessage");
    const logoutBtn = document.getElementById("logoutBtn");
    const googleLoginBtn = document.getElementById("googleLoginBtn");
    const googleSignupBtn = document.getElementById("googleSignupBtn");
    const appleLoginBtn = document.getElementById("appleLoginBtn");
    const appleSignupBtn = document.getElementById("appleSignupBtn");

    let authToken = "";
    try { authToken = localStorage.getItem(TOKEN_STORAGE_KEY) || ""; } catch (_) { authToken = ""; }
    let csrfToken = "";
    try { csrfToken = localStorage.getItem(CSRF_STORAGE_KEY) || ""; } catch (_) { csrfToken = ""; }
    let pendingResetToken = "";
    let currentUser = null;
    let currentAuthPane = "login";
    let authEdgeBase = "";
    let oauthProviders = { google: { enabled: false, client_id: "" }, apple: { enabled: false, client_id: "" } };

    function setStoredCsrf(val) {
      csrfToken = String(val || "").trim();
      try {
        if (csrfToken) localStorage.setItem(CSRF_STORAGE_KEY, csrfToken);
        else localStorage.removeItem(CSRF_STORAGE_KEY);
      } catch (_) {}
    }

    function buildApiHeaders(withJson = false, tokOverride = null) {
      const headers = {};
      if (withJson) headers["Content-Type"] = "application/json";
      const tok = tokOverride === null ? authToken : tokOverride;
      if (tok) headers["Authorization"] = "Bearer " + tok;
      if (csrfToken) headers["X-CSRF-Token"] = csrfToken;
      return headers;
    }

    function setStoredToken(token) {
      authToken = token || "";
      try {
        if (authToken) localStorage.setItem(TOKEN_STORAGE_KEY, authToken);
        else {
          localStorage.removeItem(TOKEN_STORAGE_KEY);
          localStorage.removeItem(USER_STORAGE_KEY);
          localStorage.removeItem(CSRF_STORAGE_KEY);
          csrfToken = "";
        }
      } catch (_) {}
    }

    function setStoredUser(user) {
      try {
        if (user) localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
        else localStorage.removeItem(USER_STORAGE_KEY);
      } catch (_) {}
    }

    function getStoredUser() {
      try {
        const raw = localStorage.getItem(USER_STORAGE_KEY) || "";
        return raw ? JSON.parse(raw) : null;
      } catch (_) {
        return null;
      }
    }

    function showAuthBanner(el, text, kind = "error") {
      if (!el) return;
      if (!text) {
        el.textContent = "";
        el.classList.add("hidden");
        el.classList.remove("error", "info");
        return;
      }
      el.textContent = text;
      el.classList.remove("hidden", "error", "info");
      el.classList.add(kind === "info" ? "info" : "error");
    }

    function switchAuthPane(pane) {
      const allowed = ["login", "signup", "reset_request", "reset_confirm"];
      currentAuthPane = allowed.includes(pane) ? pane : "login";
      if (authChecking) authChecking.classList.add("hidden");
      if (loginPane) loginPane.classList.toggle("hidden", currentAuthPane !== "login");
      if (signupPane) signupPane.classList.toggle("hidden", currentAuthPane !== "signup");
      if (resetRequestPane) resetRequestPane.classList.toggle("hidden", currentAuthPane !== "reset_request");
      if (resetConfirmPane) resetConfirmPane.classList.toggle("hidden", currentAuthPane !== "reset_confirm");
      showAuthBanner(authMessage, "");
      showAuthBanner(signupMessage, "");
      showAuthBanner(resetRequestMessage, "");
      showAuthBanner(resetConfirmMessage, "");
    }

    function showAuthScreen(pane = "login", bannerMsg = "", bannerKind = "info") {
      if (appShell) appShell.classList.add("hidden");
      if (authShell) authShell.classList.remove("hidden");
      switchAuthPane(pane);
      const targetEl =
        pane === "signup"
          ? signupMessage
          : pane === "reset_request"
          ? resetRequestMessage
          : pane === "reset_confirm"
          ? resetConfirmMessage
          : authMessage;
      if (bannerMsg) showAuthBanner(targetEl, bannerMsg, bannerKind);
    }

    function performLogoutFlow(pane = "login", bannerMsg = "", bannerKind = "info", reason = "logout", apiPath = "") {
      const tok = authToken;
      if (typeof toggleAccountPopover === "function") toggleAccountPopover(false);
      // Immediately hide #appShell and reveal #authShell BEFORE resetting theme/state (zero flash)
      showAuthScreen(pane, bannerMsg, bannerKind);
      teardownAudioAndMic(reason);
      resetClientAccountState();
      if (apiPath && tok) {
        ensureAuthEdgeBase()
          .then((edgeBase) => {
            if (!edgeBase) return;
            fetchWithTimeout(`${edgeBase}${apiPath}`, {
              method: "POST",
              credentials: "include",
              keepalive: true,
              headers: buildApiHeaders(false, tok),
            }, 4000).catch(() => {});
          })
          .catch(() => {});
      }
    }

    function handleExpiredSession() {
      performLogoutFlow("login", "Please log in to continue.", "info", "session-expired", "");
    }

    function enterApp(user, serverPrefs) {
      const enteringFromHidden = Boolean(appShell && appShell.classList.contains("hidden"));
      currentUser = user || null;
      if (user) setStoredUser(user);
      if (serverPrefs) {
        applyUserPreferences(serverPrefs, user && user.id, enteringFromHidden);
      } else if (user && user.id) {
        const cachedPrefs = loadScopedPreferences(user.id);
        if (cachedPrefs) {
          applyUserPreferences(cachedPrefs, user.id, enteringFromHidden);
        } else {
          modeVoices = {
            assistant: MODE_CONFIG.assistant.defaultVoice,
            tutor: MODE_CONFIG.tutor.defaultVoice,
            translator: MODE_CONFIG.translator.defaultVoice,
          };
          selectedCallMode = "assistant";
          selectedVoice = MODE_CONFIG.assistant.defaultVoice;
          applyDesignTheme("light", false, enteringFromHidden);
          refreshPickerChips();
        }
      }
      if (authChecking) authChecking.classList.add("hidden");
      if (authShell) authShell.classList.add("hidden");
      if (appShell) appShell.classList.remove("hidden");
      if (drawerAuthActions) {
        drawerAuthActions.classList.toggle("hidden", !AUTH_REQUIRED);
      }
      if (railLogoutBtn) {
        railLogoutBtn.classList.toggle("hidden", !AUTH_REQUIRED);
      }
      if (!callLive && !isConnectingCall && statusText) {
        statusText.textContent = "Tap Start Call to talk";
      }
    }

    function fetchWithTimeout(url, opts = {}, timeoutMs = 4500) {
      if (!window.AbortController) return fetch(url, opts);
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), timeoutMs);
      return fetch(url, { ...opts, signal: ctrl.signal }).finally(() => clearTimeout(timer));
    }

    let edgeBaseRefreshStarted = false;
    async function ensureAuthEdgeBase() {
      if (authEdgeBase) return authEdgeBase;
      if (AUTH_REQUIRED) {
        if (location.protocol === "https:" && location.hostname.endsWith(".pages.dev")) {
          authEdgeBase = location.origin;
          return authEdgeBase;
        }
        authEdgeBase = getDefaultEdgeOrigin();
        if (!edgeBaseRefreshStarted) {
          edgeBaseRefreshStarted = true;
          fetchWithTimeout(`./backend.json?t=${Date.now()}`, { cache: "no-store" }, 2000)
            .then((r) => (r.ok ? r.json() : null))
            .then((cfg) => {
              if (cfg && cfg.session_url) {
                try {
                  const parsed = new URL(String(cfg.session_url).trim());
                  if (parsed.protocol === "https:" && parsed.hostname === "olirm.pages.dev") {
                    authEdgeBase = parsed.origin;
                  }
                } catch (_) {}
              }
            })
            .catch(() => {});
        }
        return authEdgeBase;
      }
      const ep = await resolveEndpoint();
      if (ep && ep.type === "edge" && ep.sessionUrl) {
        authEdgeBase = ep.sessionUrl;
        return authEdgeBase;
      }
      return "";
    }

    async function loadOAuthProviders(edgeBase) {
      if (!edgeBase) return;
      for (let attempt = 0; attempt < 2; attempt++) {
        try {
          const r = await fetchWithTimeout(`${edgeBase}/api/auth/providers`, { cache: "no-store" }, 4000);
          if (r.ok) {
            const data = await r.json();
            if (data.google) oauthProviders.google = data.google;
            if (data.apple) oauthProviders.apple = data.apple;
            const showApple = Boolean(data.apple && data.apple.enabled);
            if (appleLoginBtn) appleLoginBtn.classList.toggle("hidden", !showApple);
            if (appleSignupBtn) appleSignupBtn.classList.toggle("hidden", !showApple);
            return;
          }
        } catch (_) {}
        if (attempt === 0) await new Promise((res) => setTimeout(res, 300));
      }
    }

    let socialAuthInFlight = false;
    function resetSocialButtons() {
      socialAuthInFlight = false;
      [googleLoginBtn, googleSignupBtn, appleLoginBtn, appleSignupBtn].forEach((b) => {
        if (!b) return;
        b.disabled = false;
        b.style.opacity = "";
      });
    }

    async function handleSocialAuthClick(providerName) {
      if (socialAuthInFlight) return;
      const bannerEl = currentAuthPane === "signup" ? signupMessage : authMessage;
      showAuthBanner(bannerEl, "");
      const edgeBase = await ensureAuthEdgeBase();
      if (!edgeBase) {
        showAuthBanner(bannerEl, "Authentication server is unreachable right now.", "error");
        return;
      }
      if (providerName === "apple") {
        if (!oauthProviders.apple || !oauthProviders.apple.enabled) {
          await loadOAuthProviders(edgeBase);
        }
        if (!oauthProviders.apple || !oauthProviders.apple.enabled) {
          showAuthBanner(
            bannerEl,
            "Apple Sign-In is not connected yet. Please use your Login ID and password.",
            "info"
          );
          return;
        }
      }
      socialAuthInFlight = true;
      [googleLoginBtn, googleSignupBtn, appleLoginBtn, appleSignupBtn].forEach((b) => {
        if (!b) return;
        b.disabled = true;
        b.style.opacity = "0.7";
      });
      teardownAudioAndMic("oauth-redirect");
      const returnTo = location.origin + location.pathname;
      const prov = oauthProviders[providerName] || {};
      const startPath = prov.start_url || `/api/auth/${providerName}/start`;
      const dest = `${edgeBase}${startPath}?return_to=${encodeURIComponent(returnTo)}`;
      window.location.assign(dest);
    }

    document.querySelectorAll("[data-pw-target]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = document.getElementById(btn.getAttribute("data-pw-target") || "");
        if (!target) return;
        const hidden = target.type === "password";
        target.type = hidden ? "text" : "password";
        btn.textContent = hidden ? "Hide" : "Show";
      });
    });

    if (switchToSignupLink) {
      switchToSignupLink.addEventListener("click", () => switchAuthPane("signup"));
    }
    if (switchToLoginLink) {
      switchToLoginLink.addEventListener("click", () => switchAuthPane("login"));
    }
    if (forgotPwLink) {
      forgotPwLink.addEventListener("click", () => switchAuthPane("reset_request"));
    }
    if (backToLoginFromReqLink) {
      backToLoginFromReqLink.addEventListener("click", () => switchAuthPane("login"));
    }
    if (backToLoginFromConfLink) {
      backToLoginFromConfLink.addEventListener("click", () => {
        pendingResetToken = "";
        switchAuthPane("login");
      });
    }
    if (googleLoginBtn) googleLoginBtn.addEventListener("click", () => handleSocialAuthClick("google"));
    if (googleSignupBtn) googleSignupBtn.addEventListener("click", () => handleSocialAuthClick("google"));
    if (appleLoginBtn) appleLoginBtn.addEventListener("click", () => handleSocialAuthClick("apple"));
    if (appleSignupBtn) appleSignupBtn.addEventListener("click", () => handleSocialAuthClick("apple"));

    if (loginForm) {
      loginForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(authMessage, "");
        const loginId = (loginIdInput.value || "").trim();
        const password = loginPasswordInput.value || "";
        if (!loginId || !password) {
          showAuthBanner(authMessage, "Please enter your login ID and password.", "error");
          return;
        }
        loginSubmitBtn.disabled = true;
        loginSubmitBtn.textContent = "Logging in...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach login server.");
          const res = await fetch(`${edgeBase}/api/auth/login`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ login_id: loginId, password }),
          });
          const data = await res.json();
          if (!res.ok || !data.ok || !data.token) {
            showAuthBanner(authMessage, data.error || "Incorrect login ID or password. Please try again.", "error");
            return;
          }
          setStoredToken(data.token);
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          loginPasswordInput.value = "";
          enterApp(data.user, data.preferences);
        } catch (err) {
          showAuthBanner(authMessage, err.message || "Unable to log in right now.", "error");
        } finally {
          loginSubmitBtn.disabled = false;
          loginSubmitBtn.textContent = "Log In";
        }
      });
    }

    const rpwReqLen = document.getElementById("rpwReqLen");
    const rpwReqUpper = document.getElementById("rpwReqUpper");
    const rpwReqLower = document.getElementById("rpwReqLower");
    const rpwReqSpecial = document.getElementById("rpwReqSpecial");

    function updateResetPasswordChecklist() {
      const val = resetNewPwInput ? resetNewPwInput.value || "" : "";
      const c = checkStrongPassword(val);
      if (rpwReqLen) rpwReqLen.classList.toggle("met", c.len);
      if (rpwReqUpper) rpwReqUpper.classList.toggle("met", c.upper);
      if (rpwReqLower) rpwReqLower.classList.toggle("met", c.lower);
      if (rpwReqSpecial) rpwReqSpecial.classList.toggle("met", c.special);
      return c.len && c.upper && c.lower && c.special;
    }
    if (resetNewPwInput) {
      resetNewPwInput.addEventListener("input", updateResetPasswordChecklist);
    }

    if (resetRequestForm) {
      resetRequestForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(resetRequestMessage, "");
        const loginId = (resetLoginIdInput && resetLoginIdInput.value || "").trim();
        if (!loginId || loginId.length < 3) {
          showAuthBanner(resetRequestMessage, "Please enter your email or Login ID.", "error");
          return;
        }
        resetRequestSubmitBtn.disabled = true;
        resetRequestSubmitBtn.textContent = "Sending...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach server.");
          const res = await fetch(`${edgeBase}/api/auth/password-reset/request`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ login_id: loginId }),
          });
          const data = await res.json().catch(() => ({}));
          showAuthBanner(
            resetRequestMessage,
            data.message || "If an account exists for that email or login ID, a password reset link has been prepared.",
            res.ok ? "info" : "error"
          );
        } catch (err) {
          showAuthBanner(resetRequestMessage, err.message || "Unable to send reset request right now.", "error");
        } finally {
          resetRequestSubmitBtn.disabled = false;
          resetRequestSubmitBtn.textContent = "Send Reset Link";
        }
      });
    }

    if (resetConfirmForm) {
      resetConfirmForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(resetConfirmMessage, "");
        const newPw = resetNewPwInput ? resetNewPwInput.value || "" : "";
        const confirmPw = resetConfirmPwInput ? resetConfirmPwInput.value || "" : "";
        if (!pendingResetToken) {
          showAuthBanner(resetConfirmMessage, "Reset link is missing or expired.", "error");
          return;
        }
        if (!updateResetPasswordChecklist()) {
          showAuthBanner(
            resetConfirmMessage,
            "Password must be at least 8 characters with 1 uppercase letter, 1 lowercase letter, and 1 special character.",
            "error"
          );
          return;
        }
        if (newPw !== confirmPw) {
          showAuthBanner(resetConfirmMessage, "Passwords do not match.", "error");
          return;
        }
        resetConfirmSubmitBtn.disabled = true;
        resetConfirmSubmitBtn.textContent = "Updating...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach server.");
          const res = await fetch(`${edgeBase}/api/auth/password-reset/confirm`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ token: pendingResetToken, new_password: newPw }),
          });
          const data = await res.json().catch(() => ({}));
          if (!res.ok || !data.ok) {
            showAuthBanner(resetConfirmMessage, data.error || "Reset link is invalid or expired.", "error");
            return;
          }
          pendingResetToken = "";
          if (resetNewPwInput) resetNewPwInput.value = "";
          if (resetConfirmPwInput) resetConfirmPwInput.value = "";
          updateResetPasswordChecklist();
          setStoredToken("");
          showAuthScreen("login", data.message || "Password updated. Please log in.", "info");
        } catch (err) {
          showAuthBanner(resetConfirmMessage, err.message || "Unable to update password right now.", "error");
        } finally {
          resetConfirmSubmitBtn.disabled = false;
          resetConfirmSubmitBtn.textContent = "Update Password";
        }
      });
    }

    const pwReqLen = document.getElementById("pwReqLen");
    const pwReqUpper = document.getElementById("pwReqUpper");
    const pwReqLower = document.getElementById("pwReqLower");
    const pwReqSpecial = document.getElementById("pwReqSpecial");

    function checkStrongPassword(pw) {
      const s = String(pw || "");
      return {
        len: s.length >= 8 && s.length <= 128,
        upper: /[A-Z]/.test(s),
        lower: /[a-z]/.test(s),
        special: /[^A-Za-z0-9]/.test(s),
      };
    }

    function updatePasswordChecklist() {
      const val = signupPasswordInput ? signupPasswordInput.value || "" : "";
      const c = checkStrongPassword(val);
      if (pwReqLen) pwReqLen.classList.toggle("met", c.len);
      if (pwReqUpper) pwReqUpper.classList.toggle("met", c.upper);
      if (pwReqLower) pwReqLower.classList.toggle("met", c.lower);
      if (pwReqSpecial) pwReqSpecial.classList.toggle("met", c.special);
      return c.len && c.upper && c.lower && c.special;
    }

    if (signupPasswordInput) {
      signupPasswordInput.addEventListener("input", updatePasswordChecklist);
    }

    if (signupForm) {
      signupForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        showAuthBanner(signupMessage, "");
        const fullName = (signupNameInput.value || "").trim();
        const loginId = (signupIdInput.value || "").trim();
        const password = signupPasswordInput.value || "";
        const confirmPw = signupConfirmInput.value || "";
        if (!fullName) {
          showAuthBanner(signupMessage, "Please enter your full name.", "error");
          return;
        }
        if (!loginId || loginId.length < 3) {
          showAuthBanner(signupMessage, "Please enter a valid email or Login ID (at least 3 characters).", "error");
          return;
        }
        if (!updatePasswordChecklist()) {
          showAuthBanner(
            signupMessage,
            "Password must be at least 8 characters with 1 uppercase letter, 1 lowercase letter, and 1 special character.",
            "error"
          );
          return;
        }
        if (password !== confirmPw) {
          showAuthBanner(signupMessage, "Passwords do not match.", "error");
          return;
        }
        signupSubmitBtn.disabled = true;
        signupSubmitBtn.textContent = "Creating account...";
        try {
          const edgeBase = await ensureAuthEdgeBase();
          if (!edgeBase) throw new Error("Unable to reach signup server.");
          const res = await fetch(`${edgeBase}/api/auth/signup`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ full_name: fullName, login_id: loginId, password }),
          });
          const data = await res.json();
          if (!res.ok || !data.ok || !data.token) {
            showAuthBanner(signupMessage, data.error || "Unable to create account.", "error");
            return;
          }
          setStoredToken(data.token);
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          signupPasswordInput.value = "";
          signupConfirmInput.value = "";
          updatePasswordChecklist();
          enterApp(data.user, data.preferences);
        } catch (err) {
          showAuthBanner(signupMessage, err.message || "Unable to sign up right now.", "error");
        } finally {
          signupSubmitBtn.disabled = false;
          signupSubmitBtn.textContent = "Create Account";
        }
      });
    }

    if (logoutBtn) {
      logoutBtn.addEventListener("click", () => {
        performLogoutFlow("login", "You have logged out.", "info", "logout", "/api/auth/logout");
      });
    }

    function consumeAuthHashParams() {
      const rawHash = String(location.hash || "").replace(/^#/, "");
      if (!rawHash) return { error: "", resetToken: "", hadFreshToken: false, hashPrefs: null };
      const params = new URLSearchParams(rawHash);
      const hashToken = params.get("auth_token") || "";
      const hashError = params.get("auth_error") || "";
      const hashReset = params.get("reset_token") || "";
      const hashTheme = params.get("auth_theme") || "";
      const hashVoice = params.get("auth_voice") || "";
      const hashMode = params.get("auth_mode") || "";
      if (hashToken || hashError || hashReset || hashTheme || hashVoice || hashMode) {
        try {
          history.replaceState(null, "", location.pathname + location.search);
        } catch (_) {
          location.hash = "";
        }
      }
      if (hashToken) {
        setStoredToken(hashToken);
      }
      const hashPrefs = (hashTheme || hashVoice || hashMode)
        ? {
            design_theme: hashTheme || undefined,
            voice_style: hashVoice || undefined,
            call_mode: hashMode || undefined,
          }
        : null;
      return { error: hashError, resetToken: hashReset, hadFreshToken: Boolean(hashToken), hashPrefs };
    }

    function showAuthCheckingScreen() {
      if (appShell) appShell.classList.add("hidden");
      if (authShell) authShell.classList.remove("hidden");
      if (loginPane) loginPane.classList.add("hidden");
      if (signupPane) signupPane.classList.add("hidden");
      if (resetRequestPane) resetRequestPane.classList.add("hidden");
      if (resetConfirmPane) resetConfirmPane.classList.add("hidden");
      if (authChecking) authChecking.classList.remove("hidden");
    }

    function enterWithTokenAndPrefs(edgeBase, expectedToken, hashPrefs) {
      const storedUser = getStoredUser();
      const cachedPrefs = (storedUser && storedUser.id) ? loadScopedPreferences(storedUser.id) : null;
      if (hashPrefs || cachedPrefs) {
        enterApp(storedUser, hashPrefs || cachedPrefs);
        hydrateSessionInBackground(edgeBase, expectedToken);
        return;
      }
      // No local cached theme or OAuth hash prefs yet: fetch user prefs BEFORE revealing #appShell (zero flash)
      showAuthCheckingScreen();
      fetchWithTimeout(`${edgeBase}/api/auth/me`, {
        credentials: "include",
        headers: { "Authorization": "Bearer " + expectedToken },
        cache: "no-store",
      }, 4500)
        .then(async (res) => {
          if (authToken !== expectedToken) return;
          if (res.status === 401) {
            handleExpiredSession();
            return;
          }
          if (res.ok) {
            const data = await res.json();
            if (authToken !== expectedToken) return;
            if (data.csrf_token) setStoredCsrf(data.csrf_token);
            if (data.ok && data.user) {
              enterApp(data.user, data.preferences);
              return;
            }
          }
          enterApp(storedUser);
        })
        .catch(() => {
          if (authToken === expectedToken) enterApp(storedUser);
        });
    }

    function hydrateSessionInBackground(edgeBase, expectedToken) {
      if (!edgeBase || !expectedToken) return;
      fetchWithTimeout(`${edgeBase}/api/auth/me`, {
        credentials: "include",
        headers: { "Authorization": "Bearer " + expectedToken },
        cache: "no-store",
      }, 4500)
        .then(async (res) => {
          if (authToken !== expectedToken) return;
          if (res.status === 401) {
            handleExpiredSession();
            return;
          }
          if (res.ok) {
            const data = await res.json();
            if (authToken !== expectedToken) return;
            if (data.csrf_token) setStoredCsrf(data.csrf_token);
            if (data.ok && data.user) {
              currentUser = data.user;
              setStoredUser(data.user);
              if (data.preferences) applyUserPreferences(data.preferences, data.user.id, true);
            }
          }
        })
        .catch(() => {});
    }

    function checkCookieSessionInBackground(edgeBase) {
      if (!edgeBase || !AUTH_REQUIRED || authToken) return;
      fetchWithTimeout(`${edgeBase}/api/auth/me`, {
        credentials: "include",
        cache: "no-store",
      }, 3500)
        .then(async (res) => {
          if (authToken || !res.ok) return;
          const data = await res.json();
          if (authToken) return;
          if (data.csrf_token) setStoredCsrf(data.csrf_token);
          if (data.ok && data.user) {
            enterApp(data.user, data.preferences);
          }
        })
        .catch(() => {});
    }

    function runAuthGate() {
      resetSocialButtons();
      if (!AUTH_REQUIRED) {
        enterApp(null);
        return;
      }
      const hashResult = consumeAuthHashParams();
      if (hashResult.resetToken) {
        pendingResetToken = hashResult.resetToken;
        showAuthScreen("reset_confirm");
        return;
      }
      const edgeBase = authEdgeBase || getDefaultEdgeOrigin();
      ensureAuthEdgeBase().then((eb) => loadOAuthProviders(eb || edgeBase)).catch(() => {});

      if (authToken) {
        enterWithTokenAndPrefs(edgeBase, authToken, hashResult.hashPrefs);
        return;
      }

      if (hashResult.error) {
        showAuthScreen("login", hashResult.error, "error");
      } else {
        showAuthScreen("login");
      }
      checkCookieSessionInBackground(edgeBase);
    }

    window.addEventListener("pageshow", (ev) => {
      resetSocialButtons();
      const hr = consumeAuthHashParams();
      if (hr.hadFreshToken || hr.error || hr.resetToken) {
        if (hr.hadFreshToken && authToken) {
          ensureAuthEdgeBase().then((eb) => {
            enterWithTokenAndPrefs(eb || getDefaultEdgeOrigin(), authToken, hr.hashPrefs);
          });
          return;
        }
        if (hr.resetToken) {
          pendingResetToken = hr.resetToken;
          showAuthScreen("reset_confirm");
          return;
        }
        if (hr.error) {
          showAuthScreen("login", hr.error, "error");
          return;
        }
      }
      const bothHidden =
        authShell &&
        appShell &&
        authShell.classList.contains("hidden") &&
        appShell.classList.contains("hidden");
      if (ev.persisted || bothHidden) {
        runAuthGate();
      }
    });

    window.addEventListener("hashchange", () => {
      const hr = consumeAuthHashParams();
      if (hr.hadFreshToken && authToken) {
        ensureAuthEdgeBase().then((eb) => {
          enterWithTokenAndPrefs(eb || getDefaultEdgeOrigin(), authToken, hr.hashPrefs);
        });
        return;
      }
      if (hr.resetToken) {
        pendingResetToken = hr.resetToken;
        showAuthScreen("reset_confirm");
        return;
      }
      if (hr.error) {
        showAuthScreen("login", hr.error, "error");
      }
    });

    runAuthGate();

    // Mascot tap reactions are handled inside the 3D orb renderer (never starts a call on click).

    // Reactive Live Audio Waveform Renderer
    (function initVoiceWaveform() {
      const waveCanvas = document.getElementById("voiceWaveCanvas");
      if (!waveCanvas) return;
      const ctx = waveCanvas.getContext("2d");
      if (!ctx) return;
      const bars = 36;
      let phase = 0;
      let lastWaveTs = 0;

      function drawWave(now) {
        requestAnimationFrame(drawWave);
        if (document.hidden || (appShell && appShell.classList.contains("hidden"))) return;
        if (!callLive && now && now - lastWaveTs < 33) return;
        lastWaveTs = now || performance.now();
        const w = waveCanvas.width;
        const h = waveCanvas.height;
        ctx.clearRect(0, 0, w, h);

        const pal = THEME_ORB_PALETTES[activeTheme] || THEME_ORB_PALETTES.light;
        const grad = ctx.createLinearGradient(0, 0, w, 0);
        grad.addColorStop(0, pal.waveFrom);
        grad.addColorStop(0.5, pal.waveTo);
        grad.addColorStop(1, pal.waveFrom);
        ctx.fillStyle = grad;

        phase += callLive ? (0.09 + audioEnergy * 0.16) : 0.032;
        const gap = w / bars;
        const barW = Math.max(2.6, gap * 0.48);
        const midY = h * 0.5;
        const amp = callLive ? (0.18 + Math.min(1, audioEnergy * 1.15) * 0.82) : 0.16;

        for (let i = 0; i < bars; i++) {
          const norm = (i / (bars - 1)) * 2 - 1;
          const envelope = Math.max(0.22, 1 - norm * norm * 0.78);
          const wave = Math.sin(phase + i * 0.46) * 0.5 + Math.cos(phase * 0.65 - i * 0.28) * 0.5;
          const barH = Math.max(4, (4 + (h - 10) * amp * envelope * (0.45 + 0.55 * Math.abs(wave))));
          const x = i * gap + (gap - barW) * 0.5;
          const y = midY - barH * 0.5;
          ctx.beginPath();
          if (ctx.roundRect) {
            ctx.roundRect(x, y, barW, barH, barW * 0.5);
          } else {
            ctx.rect(x, y, barW, barH);
          }
          ctx.fill();
        }
      }
      drawWave();
    })();

    // Studio-Shaded Audio-Reactive Glossy 3D Olirm Jelly Mascot (synced to Theme & Call Mode)
    (function initCall3DCore() {
      const canvas = document.getElementById("nuvosCall3dCanvas");
      if (!canvas) return;
      const ctx2d = canvas.getContext("2d");
      if (!ctx2d) return;

      const W = 268, H = 240;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
      ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);

      const JELLY_PALS = {
        light:    { hi: "#bce8ff", mid: "#1b76ff", deep: "#0b3ab8", rim: "#7dd3fc", pHi: "#76b9ff", pMid: "#1256e8", pDark: "#08298c" },
        sunset:   { hi: "#fff4b0", mid: "#f7a40a", deep: "#b84404", rim: "#fde047", pHi: "#ffd66b", pMid: "#dc6e04", pDark: "#8c3303" },
        mint:     { hi: "#e8ff9c", mid: "#28d422", deep: "#0d741c", rim: "#bef264", pHi: "#9ef86a", pMid: "#19a628", pDark: "#0a5719" },
        aurora:   { hi: "#efe0ff", mid: "#8245f8", deep: "#4214a4", rim: "#d8b4fe", pHi: "#c39bff", pMid: "#6529dc", pDark: "#311075" },
        cosmic:   { hi: "#efe0ff", mid: "#7c3aed", deep: "#3b0764", rim: "#d8b4fe", pHi: "#c39bff", pMid: "#6d28d9", pDark: "#2e1065" },
        pink:     { hi: "#ffd6dd", mid: "#f3274d", deep: "#9c092d", rim: "#fda4af", pHi: "#ff889d", pMid: "#d9163c", pDark: "#7b0722" },
        wine:     { hi: "#ffd6dd", mid: "#e11d48", deep: "#881337", rim: "#fda4af", pHi: "#ff889d", pMid: "#be123c", pDark: "#6b0a26" },
        ocean:    { hi: "#cbfff2", mid: "#0bb5a0", deep: "#06625c", rim: "#99f6e4", pHi: "#72f0dc", pMid: "#088f82", pDark: "#044a46" },
        midnight: { hi: "#d1fae5", mid: "#10b981", deep: "#065f46", rim: "#6ee7b7", pHi: "#6ee7b7", pMid: "#059669", pDark: "#064e3b" },
        gold:     { hi: "#fef9c3", mid: "#f59e0b", deep: "#9a3412", rim: "#fde047", pHi: "#fde68a", pMid: "#d97706", pDark: "#7c2d12" },
      };

      function jellySphere(x, y, r, pal, alpha) {
        ctx2d.save();
        ctx2d.globalAlpha = alpha === undefined ? 0.94 : alpha;
        const g = ctx2d.createRadialGradient(x - r * 0.28, y - r * 0.30, r * 0.08, x + r * 0.08, y + r * 0.12, r * 1.06);
        g.addColorStop(0, pal.hi);
        g.addColorStop(0.32, pal.mid);
        g.addColorStop(0.82, pal.deep);
        g.addColorStop(1, pal.rim);
        ctx2d.fillStyle = g;
        ctx2d.beginPath();
        ctx2d.arc(x, y, r, 0, Math.PI * 2);
        ctx2d.fill();

        ctx2d.strokeStyle = "rgba(255,255,255,0.58)";
        ctx2d.lineWidth = Math.max(1.8, r * 0.032);
        ctx2d.beginPath();
        ctx2d.arc(x, y, r * 0.985, 0, Math.PI * 2);
        ctx2d.stroke();

        ctx2d.save();
        ctx2d.translate(x - r * 0.40, y - r * 0.42);
        ctx2d.rotate(-0.6);
        ctx2d.fillStyle = "rgba(255,255,255,0.82)";
        ctx2d.beginPath();
        ctx2d.ellipse(0, 0, r * 0.24, r * 0.10, 0, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();

        ctx2d.fillStyle = "rgba(255,255,255,0.86)";
        ctx2d.beginPath();
        ctx2d.arc(x - r * 0.60, y - r * 0.14, r * 0.055, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();
      }

      function glossRoundRect(x, y, w, h, rad, pal) {
        ctx2d.save();
        ctx2d.beginPath();
        ctx2d.moveTo(x + rad, y);
        ctx2d.arcTo(x + w, y, x + w, y + h, rad);
        ctx2d.arcTo(x + w, y + h, x, y + h, rad);
        ctx2d.arcTo(x, y + h, x, y, rad);
        ctx2d.arcTo(x, y, x + w, y, rad);
        ctx2d.closePath();
        const g = ctx2d.createLinearGradient(x, y, x + w, y + h);
        g.addColorStop(0, pal.pHi);
        g.addColorStop(0.45, pal.pMid);
        g.addColorStop(1, pal.pDark);
        ctx2d.fillStyle = g;
        ctx2d.fill();
        ctx2d.strokeStyle = "rgba(255,255,255,0.58)";
        ctx2d.lineWidth = 2;
        ctx2d.stroke();
        ctx2d.fillStyle = "rgba(255,255,255,0.68)";
        ctx2d.beginPath();
        ctx2d.ellipse(x + w * 0.36, y + h * 0.20, Math.max(2, w * 0.22), Math.max(1.5, h * 0.08), -0.15, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();
      }

      // --- Mascot Emotion Engine & Synthesized Web Audio SFX (all 6 agents) ---
      let sfxCtx = null;
      const EMOTIONS = ["happy", "love", "wink", "surprised", "excited", "shy"];
      const THEME_SFX_CFG = {
        light:  { base: 523.25, wave: "sine",     part: "note" },
        sunset: { base: 587.33, wave: "triangle", part: "sparkle" },
        mint:   { base: 493.88, wave: "triangle", part: "star" },
        aurora: { base: 659.25, wave: "sine",     part: "sparkle" },
        pink:   { base: 554.37, wave: "triangle", part: "heart" },
        ocean:  { base: 440.00, wave: "sine",     part: "bubble" },
      };

      function toneNote(ctx, freqStart, freqEnd, start, dur, wave, peak) {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = wave || "sine";
        osc.frequency.setValueAtTime(Math.max(80, freqStart), start);
        if (freqEnd && freqEnd !== freqStart) {
          osc.frequency.exponentialRampToValueAtTime(Math.max(80, freqEnd), start + dur);
        }
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.linearRampToValueAtTime(peak, start + 0.014);
        gain.gain.exponentialRampToValueAtTime(0.0001, start + dur);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(start);
        osc.stop(start + dur + 0.025);
      }

      function playMascotSfx(themeKey, emotion) {
        if (callLive) return;
        try {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (!AC) return;
          if (!sfxCtx) sfxCtx = new AC();
          if (sfxCtx.state === "suspended") sfxCtx.resume().catch(() => {});
          const cfg = THEME_SFX_CFG[themeKey] || THEME_SFX_CFG.light;
          const b = cfg.base;
          const w = cfg.wave;
          const t0 = sfxCtx.currentTime + 0.005;
          if (emotion === "happy") {
            toneNote(sfxCtx, b * 0.9, b * 1.15, t0, 0.11, w, 0.085);
            toneNote(sfxCtx, b * 1.2, b * 1.5, t0 + 0.085, 0.13, w, 0.09);
            toneNote(sfxCtx, b * 1.5, b * 1.85, t0 + 0.175, 0.18, "sine", 0.075);
          } else if (emotion === "love") {
            toneNote(sfxCtx, b, b * 1.02, t0, 0.34, "sine", 0.065);
            toneNote(sfxCtx, b * 1.25, b * 1.27, t0 + 0.04, 0.34, "sine", 0.06);
            toneNote(sfxCtx, b * 1.5, b * 1.52, t0 + 0.08, 0.38, "sine", 0.055);
          } else if (emotion === "wink") {
            toneNote(sfxCtx, b * 1.05, b * 1.48, t0, 0.08, w, 0.085);
            toneNote(sfxCtx, b * 1.65, b * 1.72, t0 + 0.09, 0.19, "sine", 0.08);
          } else if (emotion === "surprised") {
            toneNote(sfxCtx, b * 0.72, b * 1.85, t0, 0.18, "sine", 0.095);
            toneNote(sfxCtx, b * 1.85, b * 1.45, t0 + 0.17, 0.12, "sine", 0.06);
          } else if (emotion === "excited") {
            [1, 1.25, 1.5, 2].forEach((m, idx) => {
              toneNote(sfxCtx, b * m, b * m * 1.06, t0 + idx * 0.055, 0.14, w, 0.075);
            });
          } else if (emotion === "shy") {
            toneNote(sfxCtx, b * 1.15, b * 0.92, t0, 0.14, "sine", 0.075);
            toneNote(sfxCtx, b * 1.02, b * 1.22, t0 + 0.12, 0.2, "sine", 0.065);
          } else if (emotion === "dizzy") {
            const osc = sfxCtx.createOscillator();
            const lfo = sfxCtx.createOscillator();
            const lfoGain = sfxCtx.createGain();
            const gain = sfxCtx.createGain();
            osc.type = "sine";
            osc.frequency.setValueAtTime(b * 1.1, t0);
            osc.frequency.exponentialRampToValueAtTime(b * 0.65, t0 + 0.42);
            lfo.frequency.setValueAtTime(14, t0);
            lfoGain.gain.setValueAtTime(52, t0);
            lfo.connect(lfoGain);
            lfoGain.connect(osc.frequency);
            gain.gain.setValueAtTime(0.0001, t0);
            gain.gain.linearRampToValueAtTime(0.08, t0 + 0.03);
            gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.44);
            osc.connect(gain);
            gain.connect(sfxCtx.destination);
            osc.start(t0); lfo.start(t0);
            osc.stop(t0 + 0.46); lfo.stop(t0 + 0.46);
          }
          // Signature aqua plop for Tide (ocean)
          if (themeKey === "ocean") {
            toneNote(sfxCtx, 280, 740, t0 + 0.01, 0.095, "sine", 0.06);
          }
        } catch (_) {}
      }

      const react = {
        emotion: "",
        timer: 0,
        dur: 1.55,
        tapCount: 0,
        lastTap: 0,
        lastIdx: -1,
        particles: [],
      };

      function spawnEmoParticles(emotion, themeKey) {
        const cfg = THEME_SFX_CFG[themeKey] || THEME_SFX_CFG.light;
        const kindsByEmo = {
          happy: ["sparkle", "note", cfg.part],
          love: ["heart", "heart", "sparkle"],
          wink: ["star", "sparkle", cfg.part],
          surprised: ["bang", "sparkle", "bubble"],
          excited: ["star", "sparkle", "heart"],
          shy: ["heart", "bubble", "sparkle"],
          dizzy: ["star", "bubble", "sparkle"],
        };
        const kinds = kindsByEmo[emotion] || ["sparkle", "star"];
        const count = emotion === "excited" || emotion === "love" ? 9 : 7;
        for (let i = 0; i < count; i++) {
          const ang = -Math.PI * 0.92 + (Math.PI * 0.84) * (i / Math.max(1, count - 1)) + (Math.random() - 0.5) * 0.35;
          const spd = 55 + Math.random() * 55;
          react.particles.push({
            kind: kinds[i % kinds.length],
            x: Math.cos(ang) * 42,
            y: Math.sin(ang) * 32 - 22,
            vx: Math.cos(ang) * spd,
            vy: Math.sin(ang) * spd - 24,
            size: 8 + Math.random() * 7,
            life: 1,
            decay: 0.78 + Math.random() * 0.35,
            rot: (Math.random() - 0.5) * 0.8,
            sway: Math.random() * Math.PI * 2,
          });
        }
        if (react.particles.length > 36) react.particles.splice(0, react.particles.length - 36);
      }

      function drawHeartShape(c, s, fill) {
        c.fillStyle = fill;
        c.beginPath();
        c.moveTo(0, s * 0.38);
        c.bezierCurveTo(-s * 0.95, -s * 0.25, -s * 0.55, -s * 0.98, 0, -s * 0.32);
        c.bezierCurveTo(s * 0.55, -s * 0.98, s * 0.95, -s * 0.25, 0, s * 0.38);
        c.closePath();
        c.fill();
      }

      function drawSparkStar(c, s, fill) {
        c.fillStyle = fill;
        c.beginPath();
        for (let i = 0; i < 8; i++) {
          const rad = i % 2 === 0 ? s : s * 0.34;
          const a = (Math.PI / 4) * i - Math.PI / 2;
          if (i === 0) c.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
          else c.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
        }
        c.closePath();
        c.fill();
      }

      function drawReactionParticles(cx, cy, dt, pal) {
        for (let i = react.particles.length - 1; i >= 0; i--) {
          const p = react.particles[i];
          p.life -= dt * p.decay;
          if (p.life <= 0) { react.particles.splice(i, 1); continue; }
          p.x += (p.vx + Math.sin(elapsed * 5 + p.sway) * 18) * dt;
          p.y += p.vy * dt;
          p.vy += 45 * dt;
          p.vx *= 0.96;
          const sc = Math.min(1, p.life * 2.2) * (0.65 + (1 - p.life) * 0.45);
          ctx2d.save();
          ctx2d.translate(cx + p.x, cy + p.y);
          ctx2d.rotate(p.rot + Math.sin(elapsed * 4 + p.sway) * 0.18);
          ctx2d.scale(sc, sc);
          ctx2d.globalAlpha = Math.max(0, Math.min(1, p.life * 1.15));
          if (p.kind === "heart") {
            drawHeartShape(ctx2d, p.size * 1.05, "#ff4d8d");
            drawHeartShape(ctx2d, p.size * 0.52, "rgba(255,255,255,0.55)");
          } else if (p.kind === "star") {
            drawSparkStar(ctx2d, p.size * 1.05, "#ffe45e");
            ctx2d.strokeStyle = "rgba(255,255,255,0.85)";
            ctx2d.lineWidth = 1.4;
            ctx2d.stroke();
          } else if (p.kind === "sparkle") {
            drawSparkStar(ctx2d, p.size * 0.95, "#ffffff");
          } else if (p.kind === "note") {
            ctx2d.fillStyle = "#ffffff";
            ctx2d.strokeStyle = pal.pDark;
            ctx2d.lineWidth = 2;
            ctx2d.beginPath();
            ctx2d.ellipse(-2, 3, p.size * 0.45, p.size * 0.34, -0.35, 0, Math.PI * 2);
            ctx2d.fill(); ctx2d.stroke();
            ctx2d.beginPath();
            ctx2d.moveTo(p.size * 0.32, 2);
            ctx2d.lineTo(p.size * 0.32, -p.size * 0.95);
            ctx2d.lineTo(p.size * 0.92, -p.size * 0.7);
            ctx2d.strokeStyle = "#ffffff";
            ctx2d.lineWidth = 2.6;
            ctx2d.lineCap = "round";
            ctx2d.stroke();
          } else if (p.kind === "bang") {
            ctx2d.fillStyle = "#fff8dc";
            ctx2d.strokeStyle = pal.pDark;
            ctx2d.lineWidth = 2;
            ctx2d.font = "900 " + Math.round(p.size * 1.85) + "px 'Fredoka', sans-serif";
            ctx2d.textAlign = "center";
            ctx2d.textBaseline = "middle";
            ctx2d.strokeText("!", 0, 0);
            ctx2d.fillText("!", 0, 0);
          } else {
            ctx2d.strokeStyle = "rgba(255,255,255,0.92)";
            ctx2d.fillStyle = "rgba(255,255,255,0.28)";
            ctx2d.lineWidth = 1.8;
            ctx2d.beginPath();
            ctx2d.arc(0, 0, p.size * 0.65, 0, Math.PI * 2);
            ctx2d.fill(); ctx2d.stroke();
            ctx2d.fillStyle = "rgba(255,255,255,0.88)";
            ctx2d.beginPath();
            ctx2d.arc(-p.size * 0.22, -p.size * 0.22, p.size * 0.18, 0, Math.PI * 2);
            ctx2d.fill();
          }
          ctx2d.restore();
        }
      }

      function drawCheeks(r, ly, alpha) {
        const cy = r * 0.18 + ly * r * 0.08;
        [-1, 1].forEach((side) => {
          ctx2d.save();
          ctx2d.fillStyle = "rgba(255, 110, 155, " + alpha.toFixed(2) + ")";
          ctx2d.beginPath();
          ctx2d.ellipse(side * r * 0.44, cy, r * 0.15, r * 0.085, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.restore();
        });
      }

      function drawEyes(r, lx, ly, blink, emotion, emoP) {
        const sep = r * 0.30;
        const ey = -r * 0.05 + ly * r * 0.12;
        const ex = lx * r * 0.16;
        const rx = r * 0.125;
        const ry = Math.max(r * 0.025, r * 0.185 * (1 - blink * 0.92));

        if (emotion === "happy") {
          drawCheeks(r, ly, 0.56);
          ctx2d.save();
          ctx2d.strokeStyle = "#06080d";
          ctx2d.lineWidth = Math.max(3, r * 0.085);
          ctx2d.lineCap = "round";
          [-1, 1].forEach((side) => {
            ctx2d.beginPath();
            ctx2d.arc(ex + side * sep, ey + r * 0.05, r * 0.14, Math.PI * 1.12, Math.PI * 1.88);
            ctx2d.stroke();
          });
          // Cute smile
          ctx2d.lineWidth = Math.max(2.5, r * 0.065);
          ctx2d.beginPath();
          ctx2d.arc(ex * 0.7, ey + r * 0.24, r * 0.16, Math.PI * 0.14, Math.PI * 0.86);
          ctx2d.stroke();
          ctx2d.restore();
          return;
        }
        if (emotion === "love") {
          drawCheeks(r, ly, 0.68);
          const beat = 1 + Math.sin(elapsed * 16) * 0.13;
          [-1, 1].forEach((side) => {
            ctx2d.save();
            ctx2d.translate(ex + side * sep, ey + r * 0.02);
            ctx2d.scale(beat, beat);
            drawHeartShape(ctx2d, r * 0.21, "#ff2e7a");
            ctx2d.translate(-r * 0.05, -r * 0.05);
            drawHeartShape(ctx2d, r * 0.075, "rgba(255,255,255,0.78)");
            ctx2d.restore();
          });
          ctx2d.save();
          ctx2d.strokeStyle = "#06080d";
          ctx2d.lineWidth = Math.max(2.4, r * 0.058);
          ctx2d.lineCap = "round";
          ctx2d.beginPath();
          ctx2d.arc(ex * 0.7, ey + r * 0.25, r * 0.14, Math.PI * 0.15, Math.PI * 0.85);
          ctx2d.stroke();
          ctx2d.restore();
          return;
        }
        if (emotion === "wink") {
          drawCheeks(r, ly, 0.44);
          // Left eye wide & sparkly
          ctx2d.save();
          ctx2d.translate(ex - sep, ey);
          ctx2d.fillStyle = "#06080d";
          ctx2d.beginPath(); ctx2d.ellipse(0, 0, rx * 1.12, r * 0.20, 0, 0, Math.PI * 2); ctx2d.fill();
          ctx2d.fillStyle = "#ffffff";
          ctx2d.beginPath(); ctx2d.ellipse(-rx * 0.28, -r * 0.07, rx * 0.36, r * 0.055, -0.35, 0, Math.PI * 2); ctx2d.fill();
          ctx2d.restore();
          // Right eye cheeky wink chevron
          ctx2d.save();
          ctx2d.strokeStyle = "#06080d";
          ctx2d.lineWidth = Math.max(3, r * 0.082);
          ctx2d.lineCap = "round";
          ctx2d.lineJoin = "round";
          ctx2d.beginPath();
          ctx2d.moveTo(ex + sep - r * 0.12, ey - r * 0.08);
          ctx2d.lineTo(ex + sep + r * 0.12, ey + r * 0.01);
          ctx2d.lineTo(ex + sep - r * 0.12, ey + r * 0.10);
          ctx2d.stroke();
          // Cheeky smirk
          ctx2d.lineWidth = Math.max(2.4, r * 0.058);
          ctx2d.beginPath();
          ctx2d.moveTo(ex * 0.7 - r * 0.10, ey + r * 0.32);
          ctx2d.quadraticCurveTo(ex * 0.7 + r * 0.06, ey + r * 0.39, ex * 0.7 + r * 0.19, ey + r * 0.25);
          ctx2d.stroke();
          ctx2d.restore();
          return;
        }
        if (emotion === "surprised") {
          [-1, 1].forEach((side) => {
            ctx2d.save();
            ctx2d.translate(ex + side * sep, ey - r * 0.02);
            ctx2d.fillStyle = "#06080d";
            ctx2d.beginPath(); ctx2d.ellipse(0, 0, rx * 1.24, r * 0.24, 0, 0, Math.PI * 2); ctx2d.fill();
            ctx2d.fillStyle = "#ffffff";
            ctx2d.beginPath(); ctx2d.arc(-rx * 0.30, -r * 0.09, rx * 0.38, 0, Math.PI * 2); ctx2d.fill();
            ctx2d.fillStyle = "rgba(255,255,255,0.82)";
            ctx2d.beginPath(); ctx2d.arc(rx * 0.28, r * 0.09, rx * 0.17, 0, Math.PI * 2); ctx2d.fill();
            ctx2d.restore();
          });
          // Cute round "o" mouth
          ctx2d.save();
          ctx2d.fillStyle = "#06080d";
          ctx2d.beginPath();
          ctx2d.ellipse(ex * 0.6, ey + r * 0.34, r * 0.095, r * 0.12, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.fillStyle = "rgba(255,140,170,0.8)";
          ctx2d.beginPath();
          ctx2d.ellipse(ex * 0.6, ey + r * 0.38, r * 0.055, r * 0.045, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.restore();
          return;
        }
        if (emotion === "excited") {
          drawCheeks(r, ly, 0.58);
          const spin = elapsed * 2.6;
          [-1, 1].forEach((side) => {
            ctx2d.save();
            ctx2d.translate(ex + side * sep, ey);
            ctx2d.fillStyle = "#06080d";
            ctx2d.beginPath(); ctx2d.ellipse(0, 0, rx * 1.18, r * 0.21, 0, 0, Math.PI * 2); ctx2d.fill();
            ctx2d.rotate(spin * side);
            drawSparkStar(ctx2d, r * 0.135, "#ffe45e");
            ctx2d.restore();
          });
          // Joyful open "D" grin
          ctx2d.save();
          ctx2d.fillStyle = "#06080d";
          ctx2d.beginPath();
          ctx2d.arc(ex * 0.7, ey + r * 0.24, r * 0.16, 0, Math.PI, false);
          ctx2d.closePath();
          ctx2d.fill();
          ctx2d.fillStyle = "#ff7aa2";
          ctx2d.beginPath();
          ctx2d.ellipse(ex * 0.7, ey + r * 0.34, r * 0.09, r * 0.05, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.restore();
          return;
        }
        if (emotion === "shy") {
          drawCheeks(r, ly, 0.80);
          ctx2d.save();
          ctx2d.strokeStyle = "#06080d";
          ctx2d.lineWidth = Math.max(2.6, r * 0.072);
          ctx2d.lineCap = "round";
          [-1, 1].forEach((side) => {
            ctx2d.beginPath();
            ctx2d.arc(ex + side * sep, ey + r * 0.01, r * 0.11, Math.PI * 0.18, Math.PI * 0.82);
            ctx2d.stroke();
          });
          // Tiny cute "w" smile
          ctx2d.lineWidth = Math.max(2.2, r * 0.052);
          ctx2d.beginPath();
          ctx2d.moveTo(ex * 0.6 - r * 0.11, ey + r * 0.29);
          ctx2d.quadraticCurveTo(ex * 0.6 - r * 0.05, ey + r * 0.36, ex * 0.6, ey + r * 0.29);
          ctx2d.quadraticCurveTo(ex * 0.6 + r * 0.05, ey + r * 0.36, ex * 0.6 + r * 0.11, ey + r * 0.29);
          ctx2d.stroke();
          ctx2d.restore();
          return;
        }
        if (emotion === "dizzy") {
          drawCheeks(r, ly, 0.42);
          ctx2d.save();
          ctx2d.strokeStyle = "#06080d";
          ctx2d.lineWidth = Math.max(2.4, r * 0.062);
          ctx2d.lineCap = "round";
          [-1, 1].forEach((side) => {
            ctx2d.save();
            ctx2d.translate(ex + side * sep, ey);
            ctx2d.rotate(elapsed * 9 * side);
            ctx2d.beginPath();
            for (let a = 0; a < Math.PI * 3.8; a += 0.28) {
              const sr = (a / (Math.PI * 3.8)) * r * 0.16;
              const px = Math.cos(a) * sr;
              const py = Math.sin(a) * sr;
              if (a === 0) ctx2d.moveTo(px, py);
              else ctx2d.lineTo(px, py);
            }
            ctx2d.stroke();
            ctx2d.restore();
          });
          // Wavy mouth
          ctx2d.beginPath();
          ctx2d.moveTo(ex * 0.6 - r * 0.16, ey + r * 0.31);
          ctx2d.bezierCurveTo(ex * 0.6 - r * 0.06, ey + r * 0.22, ex * 0.6 + r * 0.06, ey + r * 0.40, ex * 0.6 + r * 0.16, ey + r * 0.31);
          ctx2d.stroke();
          ctx2d.restore();
          return;
        }

        [-1, 1].forEach((side) => {
          const cx = ex + side * sep;
          ctx2d.save();
          ctx2d.translate(cx, ey);
          ctx2d.fillStyle = "rgba(0,0,0,0.14)";
          ctx2d.beginPath();
          ctx2d.ellipse(0, ry * 0.08, rx * 1.16, ry * 1.12, 0, 0, Math.PI * 2);
          ctx2d.fill();
          ctx2d.fillStyle = "#06080d";
          ctx2d.beginPath();
          ctx2d.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
          ctx2d.fill();
          if (blink < 0.72) {
            ctx2d.fillStyle = "#ffffff";
            ctx2d.beginPath();
            ctx2d.ellipse(-rx * 0.28, -ry * 0.32, rx * 0.33, Math.max(1.2, ry * 0.25), -0.35, 0, Math.PI * 2);
            ctx2d.fill();
            ctx2d.fillStyle = "rgba(255,255,255,0.75)";
            ctx2d.beginPath();
            ctx2d.arc(rx * 0.28, ry * 0.32, Math.max(0.8, rx * 0.14), 0, Math.PI * 2);
            ctx2d.fill();
          }
          ctx2d.restore();
        });
      }

      let pointerX = W / 2, pointerY = H / 2, tilt = 0, squish = 0, phase = 0, elapsed = 0, blink = 0, nextBlink = 2.5;
      let lastFrameTs = 0;
      const wrap = document.getElementById("orbWrap");
      if (wrap) {
        let downX = 0, downY = 0;
        wrap.addEventListener("pointerdown", (e) => {
          downX = e.clientX;
          downY = e.clientY;
          squish = 1.15;
        });
        wrap.addEventListener("pointerup", (e) => {
          if (Math.hypot(e.clientX - downX, e.clientY - downY) >= 14) return;
          const nowMs = performance.now();
          if (nowMs - react.lastTap < 1800) react.tapCount += 1;
          else react.tapCount = 1;
          react.lastTap = nowMs;

          let nextEmo;
          if (react.tapCount >= 4) {
            nextEmo = "dizzy";
            react.tapCount = 0;
          } else {
            let idx = (react.lastIdx + 1 + Math.floor(Math.random() * 2)) % EMOTIONS.length;
            if (idx === react.lastIdx) idx = (idx + 1) % EMOTIONS.length;
            react.lastIdx = idx;
            nextEmo = EMOTIONS[idx];
          }
          react.emotion = nextEmo;
          react.dur = nextEmo === "dizzy" ? 1.85 : 1.55;
          react.timer = react.dur;
          squish = 1.38;
          wrap.dataset.emotion = nextEmo;
          wrap.dataset.reactCount = String((Number(wrap.dataset.reactCount || 0) + 1));
          spawnEmoParticles(nextEmo, activeTheme || "light");
          playMascotSfx(activeTheme || "light", nextEmo);
        });
      }
      window.addEventListener("pointermove", (e) => {
        if (!wrap) return;
        const rect = wrap.getBoundingClientRect();
        pointerX = e.clientX - rect.left;
        pointerY = e.clientY - rect.top;
        tilt = Math.max(-0.16, Math.min(0.16, ((e.clientX - (rect.left + rect.width / 2)) / 360) * 0.18));
      });

      function renderFrame(now) {
        requestAnimationFrame(renderFrame);
        if (document.hidden || (appShell && appShell.classList.contains("hidden"))) return;
        const dt = lastFrameTs ? Math.min(0.05, Math.max(0.008, ((now || performance.now()) - lastFrameTs) / 1000)) : 0.016;
        lastFrameTs = now || performance.now();
        elapsed += dt;
        phase += 0.24;
        squish *= 0.90;
        audioEnergy *= 0.90;
        if (react.timer > 0) {
          react.timer = Math.max(0, react.timer - dt);
          if (react.timer === 0) {
            react.emotion = "";
            if (wrap) wrap.dataset.emotion = "";
          }
        }
        const emoActive = react.timer > 0 ? react.emotion : "";
        const emoP = emoActive ? 1 - react.timer / react.dur : 0;
        const emoBoost = emoActive ? Math.sin(Math.min(1, emoP * 1.4) * Math.PI) : 0;
        const hopY = emoActive ? Math.sin(Math.min(1, emoP * 2.2) * Math.PI) * 18 : 0;
        const emoTilt = emoActive === "dizzy"
          ? Math.sin(elapsed * 18) * 0.22 * (1 - emoP)
          : emoActive === "excited"
            ? Math.sin(elapsed * 22) * 0.11 * (1 - emoP)
            : emoActive === "wink"
              ? 0.09 * Math.sin(emoP * Math.PI)
              : emoActive === "shy"
                ? -0.07 * Math.sin(emoP * Math.PI)
                : 0;

        if (elapsed > nextBlink) {
          const bp = (elapsed - nextBlink) / 0.16;
          if (bp < 1) blink = Math.sin(bp * Math.PI);
          else { blink = 0; nextBlink = elapsed + 2.4 + Math.random() * 2.8; }
        }

        const pal = JELLY_PALS[activeTheme] || JELLY_PALS.light;
        const r = 68 * (1 + (callLive ? audioEnergy * 0.14 : 0));
        const cx = W / 2;
        const cy = H / 2 - 4 + Math.sin(elapsed * 2.2) * 5 - hopY;
        const lx = Math.max(-1, Math.min(1, (pointerX - cx) / 180));
        const ly = Math.max(-1, Math.min(1, (pointerY - cy) / 180));
        const wob = Math.sin(phase) * squish * 0.11 + (callLive ? Math.sin(elapsed * 10) * audioEnergy * 0.08 : 0);

        ctx2d.clearRect(0, 0, W, H);

        // Soft grounded shadow ellipse (shrinks slightly during hop)
        const shadowScale = Math.max(0.68, 1 - hopY * 0.015);
        ctx2d.save();
        ctx2d.translate(cx, H / 2 + 82);
        ctx2d.scale(shadowScale, 0.24 * shadowScale);
        const sg = ctx2d.createRadialGradient(0, 0, 8, 0, 0, 74);
        sg.addColorStop(0, "rgba(10, 22, 42, 0.22)");
        sg.addColorStop(1, "rgba(10, 22, 42, 0)");
        ctx2d.fillStyle = sg;
        ctx2d.beginPath();
        ctx2d.arc(0, 0, 74, 0, Math.PI * 2);
        ctx2d.fill();
        ctx2d.restore();

        // Voice-reactive or tap-reaction expanding halo pulse
        if (callLive || audioEnergy > 0.05 || emoBoost > 0.08) {
          const pulse = (elapsed * (emoBoost > 0.08 ? 2.4 : 1.4)) % 1;
          ctx2d.save();
          ctx2d.strokeStyle = "rgba(255,255,255," + ((1 - pulse) * Math.max(0.45 + audioEnergy * 0.45, emoBoost * 0.72)).toFixed(2) + ")";
          ctx2d.lineWidth = 4;
          ctx2d.beginPath();
          ctx2d.arc(cx, cy, r * (1.05 + pulse * (0.55 + Math.max(audioEnergy, emoBoost * 0.5) * 0.35)), 0, Math.PI * 2);
          ctx2d.stroke();
          ctx2d.restore();
        }

        ctx2d.save();
        ctx2d.translate(cx, cy);
        ctx2d.rotate(tilt * 0.65 + emoTilt);
        ctx2d.scale(1 + wob, 1 - wob);

        // Distinct glossy 3D mascot shape synced to each of the 6 unique themes
        if (activeTheme === "sunset") {
          // SOLARA — Magnifying Glass + Orbiting Droplets
          ctx2d.save();
          ctx2d.rotate(-0.56);
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.34;
          ctx2d.beginPath(); ctx2d.moveTo(0, r * 0.96); ctx2d.lineTo(0, r * 1.72); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.25;
          ctx2d.beginPath(); ctx2d.moveTo(0, r * 0.96); ctx2d.lineTo(0, r * 1.72); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255,0.62)"; ctx2d.lineWidth = 3.5;
          ctx2d.beginPath(); ctx2d.moveTo(-r * 0.05, r * 1.08); ctx2d.lineTo(-r * 0.05, r * 1.62); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(0, 0, r * 0.94, pal, 0.90);
          drawEyes(r * 0.93, lx, ly, blink, emoActive, emoP);
          ctx2d.save();
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.24;
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.07, 0, Math.PI * 2); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.17;
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.07, 0, Math.PI * 2); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255," + (0.82 + emoBoost * 0.16).toFixed(2) + ")"; ctx2d.lineWidth = 3.6 + emoBoost * 1.4; ctx2d.lineCap = "round";
          ctx2d.beginPath(); ctx2d.arc(0, 0, r * 1.09, Math.PI * 1.1, Math.PI * 1.52); ctx2d.stroke();
          ctx2d.restore();
          const orbitSpeed = 1.5 + emoBoost * 2.8;
          jellySphere(Math.cos(elapsed * orbitSpeed) * r * (1.34 + emoBoost * 0.14), -r * 0.80 + Math.sin(elapsed * (2.1 + emoBoost * 3)) * (6 + emoBoost * 5), r * (0.12 + emoBoost * 0.03), pal, 0.94);
          jellySphere(-r * (1.24 + emoBoost * 0.12), r * 0.64 + Math.cos(elapsed * (1.8 + emoBoost * 2.6)) * (5 + emoBoost * 5), r * 0.09, pal, 0.90);
        } else if (activeTheme === "mint") {
          // MATRIX — Chunky Glossy < > Code Brackets + / Slash
          const bob = Math.sin(elapsed * (2.3 + emoBoost * 3.8)) * (4 + emoBoost * 5);
          const flare = emoBoost * r * 0.22;
          const drawCap = (x1, y1, x2, y2, w) => {
            ctx2d.save();
            ctx2d.lineCap = "round";
            ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = w;
            ctx2d.beginPath(); ctx2d.moveTo(x1, y1); ctx2d.lineTo(x2, y2); ctx2d.stroke();
            ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = w * 0.82;
            ctx2d.beginPath(); ctx2d.moveTo(x1, y1); ctx2d.lineTo(x2, y2); ctx2d.stroke();
            ctx2d.strokeStyle = "rgba(255,255,255,0.70)"; ctx2d.lineWidth = Math.max(2, w * 0.18);
            ctx2d.beginPath(); ctx2d.moveTo(x1, y1 - w * 0.12); ctx2d.lineTo(x2, y2 - w * 0.12); ctx2d.stroke();
            ctx2d.restore();
          };
          drawCap(-r * 0.92 - flare, -r * 0.56 + bob, -r * 1.44 - flare, 0 + bob, r * 0.25);
          drawCap(-r * 1.44 - flare, 0 + bob, -r * 0.92 - flare, r * 0.56 + bob, r * 0.25);
          drawCap(r * 0.92 + flare, -r * 0.56 - bob, r * 1.44 + flare, 0 - bob, r * 0.25);
          drawCap(r * 1.44 + flare, 0 - bob, r * 0.92 + flare, r * 0.56 - bob, r * 0.25);
          drawCap(r * 0.16, -r * 1.24 + bob * 0.5 - flare * 0.5, -r * 0.10, -r * 0.92 + bob * 0.5 - flare * 0.5, r * 0.15);
          jellySphere(0, 0, r * 0.96, pal, 0.94);
          drawEyes(r * 0.95, lx, ly, blink, emoActive, emoP);
        } else if (activeTheme === "aurora") {
          // PRISM — Tilted Beret Cap + Studio Glasses + Floating Stylus
          ctx2d.save();
          ctx2d.translate(r * 1.18, -r * 0.06 + Math.sin(elapsed * 2.4) * 5 - emoBoost * 10);
          ctx2d.rotate(0.55 + emoBoost * Math.sin(elapsed * 14) * 0.45);
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.24;
          ctx2d.beginPath(); ctx2d.moveTo(0, -r * 0.64); ctx2d.lineTo(0, r * 0.48); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.18;
          ctx2d.beginPath(); ctx2d.moveTo(0, -r * 0.64); ctx2d.lineTo(0, r * 0.48); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255,0.68)"; ctx2d.lineWidth = 2.5;
          ctx2d.beginPath(); ctx2d.moveTo(-r * 0.05, -r * 0.55); ctx2d.lineTo(-r * 0.05, r * 0.38); ctx2d.stroke();
          ctx2d.fillStyle = pal.hi;
          ctx2d.beginPath(); ctx2d.moveTo(-r * 0.11, r * 0.50); ctx2d.lineTo(r * 0.11, r * 0.50); ctx2d.lineTo(0, r * 0.78); ctx2d.closePath(); ctx2d.fill();
          ctx2d.restore();
          jellySphere(0, 0, r * 0.96, pal, 0.94);
          ctx2d.save();
          ctx2d.translate(-r * 0.12, -r * 0.80 - emoBoost * 8);
          ctx2d.rotate(-0.18 - emoBoost * 0.14);
          ctx2d.fillStyle = pal.pDark;
          ctx2d.beginPath(); ctx2d.ellipse(0, 0, r * 0.68, r * 0.24, 0, 0, Math.PI * 2); ctx2d.fill();
          const cg = ctx2d.createRadialGradient(-r * 0.18, -r * 0.08, 4, 0, 0, r * 0.66);
          cg.addColorStop(0, pal.hi); cg.addColorStop(0.5, pal.pMid); cg.addColorStop(1, pal.pDark);
          ctx2d.fillStyle = cg;
          ctx2d.beginPath(); ctx2d.ellipse(0, -r * 0.04, r * 0.66, r * 0.21, 0, 0, Math.PI * 2); ctx2d.fill();
          jellySphere(0, -r * 0.24, r * 0.10, pal, 0.96);
          ctx2d.restore();
          drawEyes(r * 0.94, lx, ly, blink, emoActive, emoP);
          ctx2d.save();
          ctx2d.strokeStyle = "rgba(255,255,255,0.68)"; ctx2d.lineWidth = 3.2; ctx2d.fillStyle = "rgba(255,255,255,0.14)";
          const gy = -r * 0.06 + ly * r * 0.10;
          [-1, 1].forEach((side) => {
            const gx = lx * r * 0.14 + side * r * 0.29 - r * 0.23;
            ctx2d.beginPath();
            if (ctx2d.roundRect) ctx2d.roundRect(gx, gy - r * 0.22, r * 0.46, r * 0.42, r * 0.14);
            else ctx2d.rect(gx, gy - r * 0.22, r * 0.46, r * 0.42);
            ctx2d.fill(); ctx2d.stroke();
          });
          ctx2d.restore();
        } else if (activeTheme === "pink") {
          // PULSE — Flared Megaphone + Animated Soundwave Arcs
          ctx2d.save();
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.24;
          ctx2d.beginPath(); ctx2d.moveTo(r * 0.30, r * 0.36); ctx2d.lineTo(r * 0.12, r * 1.14); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.18;
          ctx2d.beginPath(); ctx2d.moveTo(r * 0.30, r * 0.36); ctx2d.lineTo(r * 0.12, r * 1.14); ctx2d.stroke();
          const wp = (elapsed * (callLive ? 2.6 : 1.45 + emoBoost * 2.2)) % 1;
          const arcCount = emoBoost > 0.1 ? 3 : 2;
          for (let i = 0; i < arcCount; i++) {
            const p = (wp + i / arcCount) % 1;
            ctx2d.strokeStyle = "rgba(255,255,255," + ((1 - p) * (0.80 + emoBoost * 0.18)).toFixed(2) + ")";
            ctx2d.lineWidth = 4 + emoBoost * 1.4;
            ctx2d.beginPath();
            ctx2d.arc(r * 1.24, -r * 0.24, r * (0.28 + p * (0.55 + emoBoost * 0.25)), -0.78, 0.58);
            ctx2d.stroke();
          }
          ctx2d.restore();
          ctx2d.save();
          ctx2d.rotate(-0.22 - emoBoost * Math.sin(elapsed * 16) * 0.08);
          ctx2d.beginPath();
          ctx2d.moveTo(r * 0.08, -r * 0.34);
          ctx2d.lineTo(r * 1.18, -r * 0.72);
          ctx2d.quadraticCurveTo(r * 1.40, 0, r * 1.18, r * 0.68);
          ctx2d.lineTo(r * 0.08, r * 0.32);
          ctx2d.closePath();
          const mg = ctx2d.createLinearGradient(0, -r * 0.6, r * 0.4, r * 0.6);
          mg.addColorStop(0, pal.hi); mg.addColorStop(0.38, pal.mid); mg.addColorStop(1, pal.deep);
          ctx2d.fillStyle = mg; ctx2d.fill();
          ctx2d.strokeStyle = "rgba(255,255,255,0.6)"; ctx2d.lineWidth = 2.5; ctx2d.stroke();
          ctx2d.fillStyle = pal.pDark;
          ctx2d.beginPath(); ctx2d.ellipse(r * 1.18, -r * 0.02, r * 0.22, r * 0.69, 0, 0, Math.PI * 2); ctx2d.fill();
          ctx2d.strokeStyle = "rgba(255,255,255,0.75)"; ctx2d.lineWidth = 2.5; ctx2d.stroke();
          ctx2d.restore();
          jellySphere(-r * 0.10, r * 0.04, r * 0.92, pal, 0.95);
          ctx2d.save(); ctx2d.translate(-r * 0.10, r * 0.04); drawEyes(r * 0.90, lx, ly, blink, emoActive, emoP); ctx2d.restore();
        } else if (activeTheme === "ocean") {
          // TIDE — 3 Bobbing Glossy 3D Bar-Chart Pillars (jump like an EQ wave on tap!)
          const eqSpd = 1 + emoBoost * 4.5;
          const eqAmp = 0.15 + emoBoost * 0.28;
          const h1 = r * (0.58 + eqAmp * Math.sin(elapsed * 2.2 * eqSpd));
          const h2 = r * (0.86 + eqAmp * Math.sin(elapsed * 2.6 * eqSpd + 1.1));
          const h3 = r * (1.14 + eqAmp * Math.sin(elapsed * 2.0 * eqSpd + 2.2));
          glossRoundRect(-r * 1.34, r * 0.54 - h1, r * 0.34, Math.max(r * 0.32, h1), r * 0.17, pal);
          glossRoundRect(r * 0.92, r * 0.54 - h2, r * 0.34, Math.max(r * 0.32, h2), r * 0.17, pal);
          glossRoundRect(r * 1.34, r * 0.54 - h3, r * 0.34, Math.max(r * 0.32, h3), r * 0.17, pal);
          jellySphere(0, 0, r * 0.96, pal, 0.94);
          drawEyes(r * 0.95, lx, ly, blink, emoActive, emoP);
        } else {
          // AZURE — Support Headphones + Curved Boom Mic
          const hpBob = -emoBoost * 6;
          ctx2d.save();
          ctx2d.translate(0, hpBob * 0.6);
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.28;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.04, Math.PI * 1.96); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pMid; ctx2d.lineWidth = r * 0.21;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.02, r * 1.18, Math.PI * 1.05, Math.PI * 1.95); ctx2d.stroke();
          ctx2d.strokeStyle = "rgba(255,255,255,0.78)"; ctx2d.lineWidth = 4;
          ctx2d.beginPath(); ctx2d.arc(0, -r * 0.06, r * 1.21, Math.PI * 1.22, Math.PI * 1.72); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(0, 0, r, pal, 0.94);
          drawEyes(r, lx, ly, blink, emoActive, emoP);
          glossRoundRect(-r * 1.30, -r * 0.34 + hpBob, r * 0.42, r * 0.72, r * 0.20, pal);
          glossRoundRect(r * 0.88, -r * 0.34 + hpBob, r * 0.42, r * 0.72, r * 0.20, pal);
          ctx2d.save();
          ctx2d.lineCap = "round";
          ctx2d.strokeStyle = pal.pDark; ctx2d.lineWidth = r * 0.14;
          ctx2d.beginPath(); ctx2d.moveTo(r * 1.04, r * 0.24 + hpBob); ctx2d.quadraticCurveTo(r * 0.94, r * 0.68, r * 0.30, r * 0.62); ctx2d.stroke();
          ctx2d.strokeStyle = pal.pHi; ctx2d.lineWidth = r * 0.08;
          ctx2d.beginPath(); ctx2d.moveTo(r * 1.04, r * 0.22 + hpBob); ctx2d.quadraticCurveTo(r * 0.94, r * 0.65, r * 0.30, r * 0.59); ctx2d.stroke();
          ctx2d.restore();
          jellySphere(r * 0.24, r * 0.60, r * 0.145, pal, 0.98);
        }

        ctx2d.restore();

        // Floating reaction particles (hearts, stars, sparkles, music notes, bubbles, !)
        if (react.particles.length > 0) {
          drawReactionParticles(cx, cy, dt, pal);
        }
      }
      renderFrame();
    })();

    // Shared HiDPI 3D glossy Olirm mascot renderer (used by Drawer Showcase Cards & Login Typewriter)
    function drawOlirmMascot(canvas, kind, cssW, cssH) {
      if (!canvas) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const W = cssW || Number(canvas.getAttribute("width")) || 152;
      const H = cssH || Number(canvas.getAttribute("height")) || 118;
      const tw = Math.round(W * dpr);
      const th = Math.round(H * dpr);
      if (canvas.width !== tw || canvas.height !== th) {
        canvas.width = tw;
        canvas.height = th;
        canvas.style.width = W + "px";
        canvas.style.height = H + "px";
      }
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const CARD_PALS = {
        blue:   { hi: "#bce8ff", mid: "#1b76ff", deep: "#0b3ab8", rim: "#7dd3fc", pHi: "#76b9ff", pMid: "#1256e8", pDark: "#08298c" },
        amber:  { hi: "#fff4b0", mid: "#f7a40a", deep: "#b84404", rim: "#fde047", pHi: "#ffd66b", pMid: "#dc6e04", pDark: "#8c3303" },
        green:  { hi: "#e8ff9c", mid: "#28d422", deep: "#0d741c", rim: "#bef264", pHi: "#9ef86a", pMid: "#19a628", pDark: "#0a5719" },
        violet: { hi: "#efe0ff", mid: "#8245f8", deep: "#4214a4", rim: "#d8b4fe", pHi: "#c39bff", pMid: "#6529dc", pDark: "#311075" },
        rose:   { hi: "#ffd6dd", mid: "#f3274d", deep: "#9c092d", rim: "#fda4af", pHi: "#ff889d", pMid: "#d9163c", pDark: "#7b0722" },
        teal:   { hi: "#cbfff2", mid: "#0bb5a0", deep: "#06625c", rim: "#99f6e4", pHi: "#72f0dc", pMid: "#088f82", pDark: "#044a46" },
        peach:  { hi: "#ffe3ec", mid: "#f05487", deep: "#9b1749", rim: "#fbcfe8", pHi: "#ffb0ca", pMid: "#d6336c", pDark: "#781038" },
      };

      function sphere(ctx, x, y, r, pal, alpha) {
        ctx.save();
        ctx.globalAlpha = alpha === undefined ? 0.96 : alpha;
        const g = ctx.createRadialGradient(x - r * 0.28, y - r * 0.30, r * 0.08, x + r * 0.08, y + r * 0.12, r * 1.06);
        g.addColorStop(0, pal.hi);
        g.addColorStop(0.32, pal.mid);
        g.addColorStop(0.82, pal.deep);
        g.addColorStop(1, pal.rim);
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = "rgba(255,255,255,0.62)";
        ctx.lineWidth = Math.max(1.4, r * 0.036);
        ctx.beginPath();
        ctx.arc(x, y, r * 0.985, 0, Math.PI * 2);
        ctx.stroke();
        ctx.save();
        ctx.translate(x - r * 0.36, y - r * 0.40);
        ctx.rotate(-0.6);
        ctx.fillStyle = "rgba(255,255,255,0.72)";
        ctx.beginPath();
        ctx.ellipse(0, 0, r * 0.32, r * 0.15, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
        ctx.restore();
      }

      function eyes(ctx, r) {
        [-1, 1].forEach((side) => {
          const ex = side * r * 0.30;
          const ey = -r * 0.05;
          ctx.save();
          ctx.fillStyle = "#0b0d14";
          ctx.beginPath();
          ctx.ellipse(ex, ey, r * 0.12, r * 0.20, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "rgba(255,255,255,0.92)";
          ctx.beginPath();
          ctx.arc(ex - r * 0.035, ey - r * 0.07, r * 0.05, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        });
      }

      function headphones(ctx, r, pal) {
        ctx.save();
        ctx.lineCap = "round";
        ctx.strokeStyle = pal.pDark; ctx.lineWidth = r * 0.24;
        ctx.beginPath(); ctx.arc(0, -r * 0.10, r * 1.07, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
        ctx.strokeStyle = pal.pMid; ctx.lineWidth = r * 0.17;
        ctx.beginPath(); ctx.arc(0, -r * 0.10, r * 1.07, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
        ctx.strokeStyle = "rgba(255,255,255,0.68)"; ctx.lineWidth = 2.4;
        ctx.beginPath(); ctx.arc(0, -r * 0.10, r * 1.11, Math.PI * 1.2, Math.PI * 1.6); ctx.stroke();
        [-1, 1].forEach((side) => {
          ctx.save();
          ctx.translate(side * r * 1.02, r * 0.04);
          ctx.fillStyle = pal.pDark;
          ctx.beginPath(); ctx.ellipse(0, 0, r * 0.20, r * 0.44, 0, 0, Math.PI * 2); ctx.fill();
          const cg = ctx.createRadialGradient(-r * 0.05, -r * 0.12, 2, 0, 0, r * 0.42);
          cg.addColorStop(0, pal.hi); cg.addColorStop(0.55, pal.pMid); cg.addColorStop(1, pal.pDark);
          ctx.fillStyle = cg;
          ctx.beginPath(); ctx.ellipse(side * r * 0.02, 0, r * 0.16, r * 0.36, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
        });
        ctx.strokeStyle = pal.pDark; ctx.lineWidth = 4.6;
        ctx.beginPath(); ctx.moveTo(r * 0.96, r * 0.26); ctx.quadraticCurveTo(r * 0.65, r * 0.72, r * 0.18, r * 0.54); ctx.stroke();
        ctx.strokeStyle = pal.pMid; ctx.lineWidth = 2.8;
        ctx.beginPath(); ctx.moveTo(r * 0.96, r * 0.26); ctx.quadraticCurveTo(r * 0.65, r * 0.72, r * 0.18, r * 0.54); ctx.stroke();
        sphere(ctx, r * 0.18, r * 0.54, r * 0.12, pal, 1);
        ctx.restore();
      }

      function drawMascot(ctx, kind, W, H) {
        ctx.clearRect(0, 0, W, H);
        const cx = W / 2;
        const cy = H / 2 + 2;
        const r = 34;

        // Ground shadow
        ctx.save();
        ctx.translate(cx, cy + 42);
        ctx.scale(1, 0.26);
        const sg = ctx.createRadialGradient(0, 0, 4, 0, 0, 38);
        sg.addColorStop(0, "rgba(10, 22, 42, 0.26)");
        sg.addColorStop(1, "rgba(10, 22, 42, 0)");
        ctx.fillStyle = sg;
        ctx.beginPath(); ctx.arc(0, 0, 38, 0, Math.PI * 2); ctx.fill();
        ctx.restore();

        ctx.save();
        ctx.translate(cx, cy);

        if (kind === "theme-light" || kind === "mode-assistant") {
          const pal = CARD_PALS.blue;
          sphere(ctx, 0, 0, r * 0.95, pal, 0.96);
          eyes(ctx, r * 0.95);
          headphones(ctx, r * 0.95, pal);
          if (kind === "mode-assistant") {
            ctx.fillStyle = "#fde047";
            ctx.beginPath();
            const sx = r * 1.25, sy = -r * 0.78, sr = 8.5;
            for (let i = 0; i < 4; i++) {
              const a = (i * Math.PI) / 2;
              ctx.lineTo(sx + Math.cos(a) * sr, sy + Math.sin(a) * sr);
              const a2 = a + Math.PI / 4;
              ctx.lineTo(sx + Math.cos(a2) * sr * 0.32, sy + Math.sin(a2) * sr * 0.32);
            }
            ctx.closePath(); ctx.fill();
          }
        } else if (kind === "theme-sunset") {
          const pal = CARD_PALS.amber;
          ctx.save();
          ctx.rotate(-0.56);
          ctx.lineCap = "round";
          ctx.strokeStyle = pal.pDark; ctx.lineWidth = r * 0.32;
          ctx.beginPath(); ctx.moveTo(0, r * 0.92); ctx.lineTo(0, r * 1.56); ctx.stroke();
          ctx.strokeStyle = pal.pMid; ctx.lineWidth = r * 0.24;
          ctx.beginPath(); ctx.moveTo(0, r * 0.92); ctx.lineTo(0, r * 1.56); ctx.stroke();
          ctx.restore();
          sphere(ctx, 0, 0, r * 0.90, pal, 0.92);
          eyes(ctx, r * 0.90);
          ctx.strokeStyle = pal.pDark; ctx.lineWidth = r * 0.22;
          ctx.beginPath(); ctx.arc(0, 0, r * 1.03, 0, Math.PI * 2); ctx.stroke();
          ctx.strokeStyle = pal.pMid; ctx.lineWidth = r * 0.15;
          ctx.beginPath(); ctx.arc(0, 0, r * 1.03, 0, Math.PI * 2); ctx.stroke();
          ctx.strokeStyle = "rgba(255,255,255,0.85)"; ctx.lineWidth = 2.6;
          ctx.beginPath(); ctx.arc(0, 0, r * 1.05, Math.PI * 1.1, Math.PI * 1.5); ctx.stroke();
          sphere(ctx, r * 1.32, -r * 0.78, r * 0.13, pal, 0.95);
        } else if (kind === "theme-mint") {
          const pal = CARD_PALS.green;
          const cap = (x1, y1, x2, y2, w) => {
            ctx.save(); ctx.lineCap = "round";
            ctx.strokeStyle = pal.pDark; ctx.lineWidth = w;
            ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
            ctx.strokeStyle = pal.pMid; ctx.lineWidth = w * 0.78;
            ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
            ctx.restore();
          };
          cap(-r * 0.92, -r * 0.54, -r * 1.44, 0, r * 0.25);
          cap(-r * 1.44, 0, -r * 0.92, r * 0.54, r * 0.25);
          cap(r * 0.92, -r * 0.54, r * 1.44, 0, r * 0.25);
          cap(r * 1.44, 0, r * 0.92, r * 0.54, r * 0.25);
          cap(r * 0.16, -r * 1.24, -r * 0.10, -r * 0.92, r * 0.14);
          sphere(ctx, 0, 0, r * 0.94, pal, 0.96);
          eyes(ctx, r * 0.94);
        } else if (kind === "theme-aurora" || kind === "mode-tutor") {
          const pal = CARD_PALS.violet;
          ctx.save();
          ctx.translate(r * 1.18, -r * 0.04);
          ctx.rotate(0.55);
          ctx.lineCap = "round";
          ctx.strokeStyle = pal.pDark; ctx.lineWidth = r * 0.24;
          ctx.beginPath(); ctx.moveTo(0, -r * 0.62); ctx.lineTo(0, r * 0.45); ctx.stroke();
          ctx.strokeStyle = pal.pMid; ctx.lineWidth = r * 0.17;
          ctx.beginPath(); ctx.moveTo(0, -r * 0.62); ctx.lineTo(0, r * 0.45); ctx.stroke();
          ctx.fillStyle = pal.hi;
          ctx.beginPath(); ctx.moveTo(-r * 0.11, r * 0.46); ctx.lineTo(r * 0.11, r * 0.46); ctx.lineTo(0, r * 0.72); ctx.closePath(); ctx.fill();
          ctx.restore();
          sphere(ctx, 0, 0, r * 0.94, pal, 0.96);
          ctx.save();
          ctx.translate(-r * 0.10, -r * 0.80);
          ctx.rotate(-0.18);
          ctx.fillStyle = pal.pDark;
          ctx.beginPath(); ctx.ellipse(0, 0, r * 0.66, r * 0.23, 0, 0, Math.PI * 2); ctx.fill();
          const cg = ctx.createRadialGradient(-r * 0.16, -r * 0.06, 2, 0, 0, r * 0.64);
          cg.addColorStop(0, pal.hi); cg.addColorStop(0.55, pal.pMid); cg.addColorStop(1, pal.pDark);
          ctx.fillStyle = cg;
          ctx.beginPath(); ctx.ellipse(0, -r * 0.04, r * 0.64, r * 0.20, 0, 0, Math.PI * 2); ctx.fill();
          sphere(ctx, 0, -r * 0.22, r * 0.10, pal, 1);
          ctx.restore();
          eyes(ctx, r * 0.94);
          ctx.strokeStyle = "rgba(255,255,255,0.72)"; ctx.lineWidth = 2.2;
          [-1, 1].forEach((side) => {
            const gx = side * r * 0.29 - r * 0.22;
            ctx.beginPath();
            if (ctx.roundRect) ctx.roundRect(gx, -r * 0.28, r * 0.44, r * 0.40, 6);
            else ctx.rect(gx, -r * 0.28, r * 0.44, r * 0.40);
            ctx.stroke();
          });
          if (kind === "mode-tutor") {
            // Tiny exam paper sheet icon on bottom left
            ctx.save();
            ctx.translate(-r * 1.24, r * 0.26);
            ctx.rotate(-0.14);
            ctx.fillStyle = "#ffffff";
            ctx.strokeStyle = pal.pDark;
            ctx.lineWidth = 1.6;
            if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(-10, -13, 20, 26, 4); ctx.fill(); ctx.stroke(); }
            else { ctx.fillRect(-10, -13, 20, 26); ctx.strokeRect(-10, -13, 20, 26); }
            ctx.fillStyle = pal.mid;
            ctx.fillRect(-6, -7, 12, 2.5);
            ctx.fillRect(-6, -1, 10, 2.5);
            ctx.fillRect(-6, 5, 11, 2.5);
            ctx.restore();
          }
        } else if (kind === "theme-pink" || kind === "mode-translator") {
          const pal = CARD_PALS.rose;
          ctx.save();
          ctx.lineCap = "round";
          ctx.strokeStyle = pal.pDark; ctx.lineWidth = r * 0.24;
          ctx.beginPath(); ctx.moveTo(r * 0.28, r * 0.34); ctx.lineTo(r * 0.12, r * 1.05); ctx.stroke();
          ctx.strokeStyle = pal.pMid; ctx.lineWidth = r * 0.17;
          ctx.beginPath(); ctx.moveTo(r * 0.28, r * 0.34); ctx.lineTo(r * 0.12, r * 1.05); ctx.stroke();
          ctx.strokeStyle = "rgba(255,255,255,0.85)"; ctx.lineWidth = 2.8;
          ctx.beginPath(); ctx.arc(r * 1.22, -r * 0.20, r * 0.38, -0.78, 0.58); ctx.stroke();
          ctx.beginPath(); ctx.arc(r * 1.22, -r * 0.20, r * 0.62, -0.72, 0.52); ctx.stroke();
          ctx.restore();
          ctx.save();
          ctx.rotate(-0.22);
          ctx.beginPath();
          ctx.moveTo(r * 0.08, -r * 0.32);
          ctx.lineTo(r * 1.12, -r * 0.68);
          ctx.quadraticCurveTo(r * 1.32, 0, r * 1.12, r * 0.64);
          ctx.lineTo(r * 0.08, r * 0.30);
          ctx.closePath();
          const mg = ctx.createLinearGradient(0, -r * 0.6, r * 0.4, r * 0.6);
          mg.addColorStop(0, pal.hi); mg.addColorStop(0.4, pal.mid); mg.addColorStop(1, pal.deep);
          ctx.fillStyle = mg; ctx.fill();
          ctx.strokeStyle = "rgba(255,255,255,0.68)"; ctx.lineWidth = 2; ctx.stroke();
          ctx.fillStyle = pal.pDark;
          ctx.beginPath(); ctx.ellipse(r * 1.12, -r * 0.02, r * 0.20, r * 0.64, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          sphere(ctx, -r * 0.10, r * 0.04, r * 0.90, pal, 0.96);
          ctx.save(); ctx.translate(-r * 0.10, r * 0.04); eyes(ctx, r * 0.88); ctx.restore();
        } else if (kind === "theme-ocean") {
          const pal = CARD_PALS.teal;
          [-1, 0, 1].forEach((idx, i) => {
            const h = r * [0.85, 1.38, 1.08][i];
            const bx = r * 0.92 + idx * r * 0.26;
            const by = r * 0.85 - h;
            ctx.fillStyle = pal.pDark;
            if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(bx - 5, by, 10, h, 5); ctx.fill(); }
            else ctx.fillRect(bx - 5, by, 10, h);
            ctx.fillStyle = pal.pMid;
            if (ctx.roundRect) { ctx.beginPath(); ctx.roundRect(bx - 4, by + 1, 8, h - 2, 4); ctx.fill(); }
            else ctx.fillRect(bx - 4, by + 1, 8, h - 2);
          });
          sphere(ctx, -r * 0.16, 0, r * 0.94, pal, 0.96);
          ctx.save(); ctx.translate(-r * 0.16, 0); eyes(ctx, r * 0.92); ctx.restore();
        } else if (kind === "voice-cute") {
          // Rounded glossy melody cloud-squircle with twin ribbon-buds, happy ^ ^ eyes & musical notes
          const rr = r * 0.96;
          function cutePath(c) {
            const w = rr * 1.98, h = rr * 1.66, x = -w / 2, y = -h / 2 + 4, rad = 22;
            c.beginPath();
            c.moveTo(x + rad, y);
            c.lineTo(x + w - rad, y);
            c.quadraticCurveTo(x + w, y, x + w, y + rad);
            c.lineTo(x + w, y + h - rad);
            c.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
            c.lineTo(x + rad, y + h);
            c.quadraticCurveTo(x, y + h, x, y + h - rad);
            c.lineTo(x, y + rad);
            c.quadraticCurveTo(x, y, x + rad, y);
            c.closePath();
          }
          // Twin cute ribbon-buds on top
          [-14, 14].forEach((ox, idx) => {
            ctx.save();
            ctx.translate(ox, -rr * 0.86);
            ctx.rotate(idx === 0 ? -0.35 : 0.35);
            const bg = ctx.createLinearGradient(-10, -10, 10, 10);
            bg.addColorStop(0, "#f5d0fe");
            bg.addColorStop(0.6, "#818cf8");
            bg.addColorStop(1, "#4338ca");
            ctx.fillStyle = bg;
            ctx.beginPath(); ctx.ellipse(0, 0, 11, 7.5, 0, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "rgba(255,255,255,0.65)";
            ctx.beginPath(); ctx.ellipse(-3, -2.5, 4, 2, -0.2, 0, Math.PI * 2); ctx.fill();
            ctx.restore();
          });
          // Soft shadow
          ctx.save();
          ctx.fillStyle = "rgba(30,27,75,0.22)";
          ctx.beginPath(); ctx.ellipse(0, rr * 1.06, rr * 0.92, 7.5, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          // Glossy squircle body
          const g = ctx.createLinearGradient(-rr, -rr, rr * 0.9, rr);
          g.addColorStop(0, "#e0e7ff");
          g.addColorStop(0.32, "#818cf8");
          g.addColorStop(0.75, "#4f46e5");
          g.addColorStop(1, "#312e81");
          cutePath(ctx);
          ctx.fillStyle = g;
          ctx.fill();
          ctx.lineWidth = 2;
          ctx.strokeStyle = "rgba(255,255,255,0.65)";
          ctx.stroke();
          // Upper specular sheen
          ctx.save();
          cutePath(ctx);
          ctx.clip();
          const sg = ctx.createLinearGradient(0, -rr, 0, 0);
          sg.addColorStop(0, "rgba(255,255,255,0.58)");
          sg.addColorStop(1, "rgba(255,255,255,0)");
          ctx.fillStyle = sg;
          ctx.beginPath(); ctx.ellipse(-8, -rr * 0.56, rr * 0.92, rr * 0.42, -0.1, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          // Joyful curved ^ ^ eyes + blush cheeks + sweet smile
          ctx.save();
          ctx.strokeStyle = "#1e1b4b";
          ctx.lineWidth = 4.2;
          ctx.lineCap = "round";
          [-13, 13].forEach((ex) => {
            ctx.beginPath();
            ctx.arc(ex, 2, 7, Math.PI * 1.12, Math.PI * 1.88);
            ctx.stroke();
          });
          ctx.fillStyle = "rgba(244,114,182,0.72)";
          ctx.beginPath(); ctx.ellipse(-20, 11, 6, 3.8, 0, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.ellipse(20, 11, 6, 3.8, 0, 0, Math.PI * 2); ctx.fill();
          ctx.strokeStyle = "#1e1b4b";
          ctx.lineWidth = 2.8;
          ctx.beginPath(); ctx.arc(0, 8, 6, 0.25, Math.PI - 0.25); ctx.stroke();
          ctx.restore();
          // Floating music notes
          ctx.fillStyle = "rgba(255,255,255,0.92)";
          ctx.font = "700 19px Fredoka, sans-serif";
          ctx.fillText("♪", -r * 1.56, -r * 0.35);
          ctx.font = "700 15px Fredoka, sans-serif";
          ctx.fillText("♫", r * 1.16, -r * 0.55);
          ctx.fillStyle = "rgba(255,255,255,0.7)";
          ctx.beginPath(); ctx.arc(-r * 1.38, r * 0.42, 3.5, 0, Math.PI * 2); ctx.fill();
          ctx.beginPath(); ctx.arc(r * 1.36, r * 0.34, 4, 0, Math.PI * 2); ctx.fill();
        } else if (kind === "voice-sweet") {
          // Sculpted coral-rose glossy velvet heart voice capsule with serene smiling eyes & ripples
          const s = r * 0.96;
          ctx.save();
          [1.24, 1.5].forEach((m, i) => {
            ctx.strokeStyle = "rgba(255,255,255," + (i ? "0.34" : "0.62") + ")";
            ctx.lineWidth = 2.6;
            ctx.beginPath(); ctx.arc(0, 2, s * m, -0.75, 0.75); ctx.stroke();
            ctx.beginPath(); ctx.arc(0, 2, s * m, Math.PI - 0.75, Math.PI + 0.75); ctx.stroke();
          });
          ctx.restore();
          function heartPath(c, sc) {
            c.beginPath();
            c.moveTo(0, sc * 0.88);
            c.bezierCurveTo(-sc * 1.15, sc * 0.28, -sc * 1.24, -sc * 0.72, -sc * 0.54, -sc * 0.86);
            c.bezierCurveTo(-sc * 0.16, -sc * 0.93, 0, -sc * 0.62, 0, -sc * 0.48);
            c.bezierCurveTo(0, -sc * 0.62, sc * 0.16, -sc * 0.93, sc * 0.54, -sc * 0.86);
            c.bezierCurveTo(sc * 1.24, -sc * 0.72, sc * 1.15, sc * 0.28, 0, sc * 0.88);
            c.closePath();
          }
          // Soft shadow
          ctx.save();
          ctx.fillStyle = "rgba(131,24,67,0.22)";
          ctx.beginPath(); ctx.ellipse(0, s * 1.08, s * 0.76, 6.5, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          const hg = ctx.createLinearGradient(-s, -s, s, s);
          hg.addColorStop(0, "#ffe4ec");
          hg.addColorStop(0.28, "#f472b6");
          hg.addColorStop(0.72, "#db2777");
          hg.addColorStop(1, "#831843");
          heartPath(ctx, s * 1.06);
          ctx.fillStyle = hg;
          ctx.fill();
          ctx.lineWidth = 2;
          ctx.strokeStyle = "rgba(255,255,255,0.68)";
          ctx.stroke();
          // Gloss highlight
          ctx.save();
          heartPath(ctx, s * 1.06);
          ctx.clip();
          ctx.fillStyle = "rgba(255,255,255,0.48)";
          ctx.beginPath(); ctx.ellipse(-s * 0.42, -s * 0.42, s * 0.28, s * 0.16, -0.5, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          // Calm peaceful eyes + sweet smile
          ctx.save();
          ctx.strokeStyle = "#4a0424";
          ctx.lineWidth = 3.5;
          ctx.lineCap = "round";
          [-12, 12].forEach((ex) => {
            ctx.beginPath();
            ctx.arc(ex, -2, 6, 0.2, Math.PI - 0.2);
            ctx.stroke();
          });
          ctx.lineWidth = 2.6;
          ctx.beginPath(); ctx.arc(0, 7, 5.5, 0.25, Math.PI - 0.25); ctx.stroke();
          ctx.restore();
          // Floating pearl sparkles
          ctx.fillStyle = "rgba(255,255,255,0.92)";
          ctx.font = "700 15px Fredoka, sans-serif";
          ctx.fillText("✦", -r * 1.48, -r * 0.6);
          ctx.fillText("✦", r * 1.16, r * 0.56);
        } else if (kind === "voice-bright") {
          // Faceted sunlit-amber glossy voice prism with golden equalizer bars on both sides
          const s = r * 0.94;
          const barHeights = [14, 28, 18];
          [-1, 1].forEach((dir) => {
            barHeights.forEach((bh, i) => {
              const bx = dir * (s * 1.18 + i * 9.5);
              ctx.save();
              ctx.fillStyle = i === 1 ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.68)";
              ctx.beginPath();
              ctx.roundRect ? ctx.roundRect(bx - 2.6, -bh / 2, 5.2, bh, 3) : ctx.rect(bx - 2.6, -bh / 2, 5.2, bh);
              ctx.fill();
              ctx.restore();
            });
          });
          // Soft shadow
          ctx.save();
          ctx.fillStyle = "rgba(120,53,15,0.24)";
          ctx.beginPath(); ctx.ellipse(0, s * 1.12, s * 0.72, 6.5, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          function prismPath(c, sc) {
            c.beginPath();
            c.moveTo(0, -sc * 1.06);
            c.quadraticCurveTo(sc * 0.14, -sc * 0.96, sc * 0.96, -sc * 0.12);
            c.quadraticCurveTo(sc * 1.08, 0, sc * 0.96, sc * 0.12);
            c.quadraticCurveTo(sc * 0.14, sc * 0.96, 0, sc * 1.06);
            c.quadraticCurveTo(-sc * 0.14, sc * 0.96, -sc * 0.96, sc * 0.12);
            c.quadraticCurveTo(-sc * 1.08, 0, -sc * 0.96, -sc * 0.12);
            c.quadraticCurveTo(-sc * 0.14, -sc * 0.96, 0, -sc * 1.06);
            c.closePath();
          }
          const pg = ctx.createLinearGradient(-s, -s, s, s);
          pg.addColorStop(0, "#fef9c3");
          pg.addColorStop(0.32, "#facc15");
          pg.addColorStop(0.7, "#ea580c");
          pg.addColorStop(1, "#9a3412");
          prismPath(ctx, s);
          ctx.fillStyle = pg;
          ctx.fill();
          ctx.lineWidth = 2.2;
          ctx.strokeStyle = "rgba(255,255,255,0.72)";
          ctx.stroke();
          ctx.save();
          prismPath(ctx, s);
          ctx.clip();
          ctx.fillStyle = "rgba(255,255,255,0.34)";
          ctx.beginPath();
          ctx.moveTo(0, -s * 1.05);
          ctx.lineTo(s * 0.56, -s * 0.25);
          ctx.lineTo(-s * 0.56, -s * 0.25);
          ctx.closePath();
          ctx.fill();
          ctx.restore();
          ctx.save();
          ctx.fillStyle = "#451a03";
          [-11, 11].forEach((ex) => {
            ctx.beginPath(); ctx.ellipse(ex, -1, 4.8, 6.2, 0, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "#ffffff";
            ctx.beginPath(); ctx.arc(ex - 1.5, -3.5, 2, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "#451a03";
          });
          ctx.strokeStyle = "#451a03";
          ctx.lineWidth = 2.6;
          ctx.lineCap = "round";
          ctx.beginPath(); ctx.arc(0, 8, 6.5, 0.2, Math.PI - 0.2); ctx.stroke();
          ctx.restore();
        } else if (kind === "voice-breezy") {
          // Aerodynamic sky-aqua wind-chime teardrop with flowing breeze ribbons on both sides
          const s = r * 0.96;
          ctx.save();
          ctx.strokeStyle = "rgba(255,255,255,0.82)";
          ctx.lineWidth = 2.8;
          ctx.lineCap = "round";
          [-16, 2, 20].forEach((dy, i) => {
            ctx.beginPath();
            ctx.moveTo(s * 0.88, dy);
            ctx.bezierCurveTo(s * 1.18, dy - 9, s * 1.44, dy + 9, s * 1.66 - i * 4, dy - 2);
            ctx.stroke();
            ctx.globalAlpha = 0.58;
            ctx.beginPath();
            ctx.moveTo(-s * 0.88, dy - 3);
            ctx.bezierCurveTo(-s * 1.16, dy + 8, -s * 1.4, dy - 8, -s * 1.58 + i * 4, dy + 2);
            ctx.stroke();
            ctx.globalAlpha = 1;
          });
          ctx.restore();
          ctx.save();
          ctx.fillStyle = "rgba(12,74,110,0.22)";
          ctx.beginPath(); ctx.ellipse(0, s * 1.12, s * 0.72, 6.5, 0, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          function dropPath(c, sc) {
            c.beginPath();
            c.moveTo(0, -sc * 1.08);
            c.bezierCurveTo(sc * 0.28, -sc * 0.65, sc * 0.96, -sc * 0.14, sc * 0.9, sc * 0.34);
            c.bezierCurveTo(sc * 0.84, sc * 0.88, sc * 0.42, sc * 1.02, 0, sc * 1.02);
            c.bezierCurveTo(-sc * 0.42, sc * 1.02, -sc * 0.84, sc * 0.88, -sc * 0.9, sc * 0.34);
            c.bezierCurveTo(-sc * 0.96, -sc * 0.14, -sc * 0.28, -sc * 0.65, 0, -sc * 1.08);
            c.closePath();
          }
          const dg = ctx.createLinearGradient(-s, -s, s, s);
          dg.addColorStop(0, "#e0f2fe");
          dg.addColorStop(0.32, "#38bdf8");
          dg.addColorStop(0.75, "#0284c7");
          dg.addColorStop(1, "#075985");
          dropPath(ctx, s);
          ctx.fillStyle = dg;
          ctx.fill();
          ctx.lineWidth = 2;
          ctx.strokeStyle = "rgba(255,255,255,0.72)";
          ctx.stroke();
          ctx.save();
          dropPath(ctx, s);
          ctx.clip();
          ctx.fillStyle = "rgba(255,255,255,0.52)";
          ctx.beginPath(); ctx.ellipse(-s * 0.32, -s * 0.08, s * 0.16, s * 0.42, 0.22, 0, Math.PI * 2); ctx.fill();
          ctx.restore();
          ctx.save();
          ctx.fillStyle = "#082f49";
          [-11, 11].forEach((ex) => {
            ctx.beginPath(); ctx.ellipse(ex, 12, 4.4, 5.6, 0, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "#ffffff";
            ctx.beginPath(); ctx.arc(ex - 1.3, 9.8, 1.8, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = "#082f49";
          });
          ctx.strokeStyle = "#082f49";
          ctx.lineWidth = 2.4;
          ctx.lineCap = "round";
          ctx.beginPath(); ctx.arc(0, 20, 5, 0.25, Math.PI - 0.25); ctx.stroke();
          ctx.restore();
        }

        ctx.restore();
      }

      const scaleFit = Math.min(W / 152, H / 118, 1);
      if (scaleFit < 0.99) {
        ctx.clearRect(0, 0, W, H);
        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(scaleFit, scaleFit);
        ctx.translate(-76, -59);
        drawMascot(ctx, kind || "theme-light", 152, 118);
        ctx.restore();
      } else {
        drawMascot(ctx, kind || "theme-light", W, H);
      }
    }

    (function initDrawerAgentArt() {
      const canvases = document.querySelectorAll("canvas.showcase-art-canvas[data-mascot]");
      if (!canvases.length) return;
      canvases.forEach((canvas) => {
        drawOlirmMascot(canvas, canvas.getAttribute("data-mascot") || "theme-light");
      });
    })();

    (function initThemeAmbientArt() {
      const ambCanvas = document.getElementById("themeAmbientCanvas");
      if (!ambCanvas || !ambCanvas.getContext) return;
      const ctx = ambCanvas.getContext("2d");
      let w = 0, h = 0, dpr = 1, t = 0;

      function resize() {
        dpr = 1;
        w = window.innerWidth || document.documentElement.clientWidth || 390;
        h = window.innerHeight || document.documentElement.clientHeight || 844;
        ambCanvas.width = Math.max(1, Math.floor(w * dpr));
        ambCanvas.height = Math.max(1, Math.floor(h * dpr));
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      resize();
      window.addEventListener("resize", resize);

      let seed = 4242;
      function rand() {
        seed = (seed * 16807) % 2147483647;
        return (seed - 1) / 2147483646;
      }

      const glyphs = ["<", ">", "{", "}", "/", "0", "1", ";", "(", ")"];
      const particles = Array.from({ length: 34 }, (_, i) => ({
        x: rand(),
        y: rand(),
        r: 6 + rand() * 18,
        vy: 0.00045 + rand() * 0.0012,
        vx: (rand() - 0.5) * 0.0005,
        phase: rand() * Math.PI * 2,
        rot: rand() * Math.PI * 2,
        rotSpd: (rand() - 0.5) * 0.025,
        glyph: glyphs[i % glyphs.length],
        alpha: 0.30 + rand() * 0.45,
      }));

      const ripples = Array.from({ length: 7 }, (_, i) => ({
        x: 0.1 + (i % 4) * 0.26,
        y: 0.16 + Math.floor(i / 4) * 0.64,
        p: rand(),
        spd: 0.0038 + rand() * 0.0028,
        maxR: 90 + rand() * 110,
      }));

      function drawSparkle(x, y, r, rot, alpha) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.fillStyle = "rgba(255,255,255," + alpha.toFixed(2) + ")";
        ctx.beginPath();
        for (let i = 0; i < 4; i++) {
          const a = (i * Math.PI) / 2;
          ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
          const a2 = a + Math.PI / 4;
          ctx.lineTo(Math.cos(a2) * (r * 0.24), Math.sin(a2) * (r * 0.24));
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }

      function drawFacet(x, y, r, rot, alpha) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.strokeStyle = "rgba(255,255,255," + (alpha * 0.85).toFixed(2) + ")";
        ctx.fillStyle = "rgba(255,255,255," + (alpha * 0.22).toFixed(2) + ")";
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(0, -r);
        ctx.lineTo(r * 0.72, 0);
        ctx.lineTo(0, r);
        ctx.lineTo(-r * 0.72, 0);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      }

      let lastAmbTs = 0;
      function renderAmbient(now) {
        requestAnimationFrame(renderAmbient);
        if (document.hidden) return;
        const authOn = authShell && !authShell.classList.contains("hidden");
        if (authOn) {
          ctx.clearRect(0, 0, w, h);
          return;
        }
        if (now && now - lastAmbTs < 32) return;
        lastAmbTs = now || performance.now();

        t += 0.032;
        ctx.clearRect(0, 0, w, h);
        const th = activeTheme || "light";

        if (th === "light") {
          // AZURE: Rising translucent glossy glass bubbles with specular dot
          for (const p of particles) {
            p.y = (p.y - p.vy * 0.85 + 1.08) % 1.08;
            const px = p.x * w + Math.sin(t * 1.1 + p.phase) * 16;
            const py = (p.y - 0.04) * h;
            const r = p.r * 1.05;
            ctx.save();
            ctx.beginPath();
            ctx.arc(px, py, r, 0, Math.PI * 2);
            ctx.fillStyle = "rgba(255,255,255," + (p.alpha * 0.24).toFixed(2) + ")";
            ctx.fill();
            ctx.strokeStyle = "rgba(255,255,255," + (p.alpha * 0.65).toFixed(2) + ")";
            ctx.lineWidth = 1.6;
            ctx.stroke();
            ctx.fillStyle = "rgba(255,255,255," + (p.alpha * 0.9).toFixed(2) + ")";
            ctx.beginPath();
            ctx.arc(px - r * 0.34, py - r * 0.34, Math.max(1.8, r * 0.18), 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
          }
        } else if (th === "sunset") {
          // SOLARA: Warm golden rising embers & glowing sun motes
          for (const p of particles) {
            p.y = (p.y - p.vy * 1.05 + 1.08) % 1.08;
            const px = p.x * w + Math.sin(t * 1.4 + p.phase) * 20;
            const py = (p.y - 0.04) * h;
            const pulse = 0.6 + 0.4 * Math.sin(t * 3.1 + p.phase);
            const r = p.r * 0.68 * pulse;
            const g = ctx.createRadialGradient(px, py, 0, px, py, r * 2.2);
            g.addColorStop(0, "rgba(255,250,205," + (0.82 * pulse).toFixed(2) + ")");
            g.addColorStop(0.45, "rgba(255,214,102," + (0.35 * pulse).toFixed(2) + ")");
            g.addColorStop(1, "rgba(255,200,80,0)");
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(px, py, r * 2.2, 0, Math.PI * 2);
            ctx.fill();
          }
        } else if (th === "mint") {
          // MATRIX: Floating crisp translucent code glyphs (<, >, {, }, /, 0, 1)
          ctx.save();
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          for (const p of particles) {
            p.y = (p.y + p.vy * 0.72) % 1.08;
            p.rot += p.rotSpd * 0.28;
            const px = p.x * w + Math.sin(t * 0.8 + p.phase) * 10;
            const py = (p.y - 0.04) * h;
            const fz = Math.round(18 + p.r * 1.3);
            ctx.save();
            ctx.translate(px, py);
            ctx.rotate(Math.sin(t * 0.6 + p.phase) * 0.22);
            ctx.font = "700 " + fz + "px ui-monospace, SFMono-Regular, Consolas, monospace";
            ctx.fillStyle = "rgba(255,255,255," + (0.28 + p.alpha * 0.36).toFixed(2) + ")";
            ctx.fillText(p.glyph, 0, 0);
            ctx.restore();
          }
          ctx.restore();
        } else if (th === "aurora") {
          // PRISM: Rotating 4-point diamond sparkles & floating translucent prism facets
          for (let i = 0; i < particles.length; i++) {
            const p = particles[i];
            p.y = (p.y - p.vy * 0.42 + 1.08) % 1.08;
            p.rot += p.rotSpd;
            const px = p.x * w + Math.sin(t * 0.9 + p.phase) * 14;
            const py = (p.y - 0.04) * h;
            const tw = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 2.4 + p.phase), 2);
            if (i % 3 === 0) {
              drawFacet(px, py, p.r * 0.95, p.rot, tw * 0.65);
            } else {
              drawSparkle(px, py, p.r * 0.92 * (0.65 + 0.35 * tw), p.rot * 0.6, tw * 0.78);
            }
          }
        } else if (th === "pink") {
          // PULSE: Expanding concentric sound-ripple rings & soft floating coral petals
          for (const rp of ripples) {
            rp.p = (rp.p + rp.spd) % 1;
            const rr = 12 + rp.p * rp.maxR;
            ctx.save();
            ctx.strokeStyle = "rgba(255,255,255," + ((1 - rp.p) * 0.52).toFixed(2) + ")";
            ctx.lineWidth = 2.6;
            ctx.beginPath();
            ctx.arc(rp.x * w, rp.y * h, rr, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
          }
          for (const p of particles.slice(0, 22)) {
            p.y = (p.y + p.vy * 0.75) % 1.08;
            p.rot += p.rotSpd;
            const px = p.x * w + Math.sin(t * 1.2 + p.phase) * 20;
            const py = (p.y - 0.04) * h;
            ctx.save();
            ctx.translate(px, py);
            ctx.rotate(p.rot);
            ctx.fillStyle = "rgba(255,255,255," + (p.alpha * 0.42).toFixed(2) + ")";
            ctx.beginPath();
            ctx.ellipse(0, 0, p.r * 0.62, p.r * 0.30, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
          }
        } else if (th === "ocean") {
          // TIDE: Flowing translucent sine-wave ribbons & floating teal telemetry bars/dots
          const bands = [
            { y: h * 0.76, amp: 20, freq: 0.0042, spd: 0.9, a: 0.16 },
            { y: h * 0.83, amp: 16, freq: 0.0058, spd: -0.75, a: 0.22 },
            { y: h * 0.90, amp: 14, freq: 0.0072, spd: 1.1, a: 0.28 },
          ];
          for (const b of bands) {
            ctx.save();
            ctx.beginPath();
            ctx.moveTo(0, h);
            for (let x = 0; x <= w; x += 28) {
              const yy = b.y + Math.sin(x * b.freq + t * b.spd) * b.amp;
              ctx.lineTo(x, yy);
            }
            ctx.lineTo(w, h);
            ctx.closePath();
            ctx.fillStyle = "rgba(255,255,255," + b.a + ")";
            ctx.fill();
            ctx.restore();
          }
          for (const p of particles.slice(0, 20)) {
            p.y = (p.y - p.vy * 0.55 + 1.08) % 1.08;
            const px = p.x * w;
            const py = (p.y - 0.04) * h;
            const bh = 14 + p.r * 1.4;
            ctx.save();
            ctx.fillStyle = "rgba(255,255,255," + (p.alpha * 0.42).toFixed(2) + ")";
            ctx.beginPath();
            if (ctx.roundRect) ctx.roundRect(px, py, 7, bh, 4);
            else ctx.rect(px, py, 7, bh);
            ctx.fill();
            ctx.restore();
          }
        }
      }
      renderAmbient();
    })();

    // Reusable Hold-to-Confirm helper for top "← Home" and bottom-left circular Logout
    (function setupVoiceCallerHoldButtons() {
      function wireHoldButton(btn, fill, label, toast, cfg) {
        if (!btn || !fill || !label) return;
        const holdMs = cfg.holdMs || 850;
        const idleText = label.textContent;
        let rafId = null, startTime = 0, holding = false, confirmed = false, toastTimer = null;

        function showToast(msg) {
          if (!toast) return;
          toast.textContent = msg;
          toast.classList.add("is-visible");
          clearTimeout(toastTimer);
          toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 1300);
        }

        function reset(showHint) {
          if (confirmed) return;
          if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
          if (holding) {
            holding = false;
            btn.classList.remove("is-holding");
            fill.style.transition = "transform 0.22s cubic-bezier(0.22, 1, 0.36, 1)";
            fill.style.transform = "scaleX(0)";
            label.textContent = idleText;
            if (showHint) showToast(cfg.cancelToast || "Hold to confirm");
          }
        }

        function step(now) {
          if (!holding || confirmed) return;
          const p = Math.min(1, (now - startTime) / holdMs);
          fill.style.transform = "scaleX(" + p.toFixed(4) + ")";
          if (p >= 1) {
            confirmed = true;
            holding = false;
            rafId = null;
            btn.classList.remove("is-holding");
            btn.classList.add("is-confirmed");
            fill.style.transform = "scaleX(1)";
            label.textContent = cfg.doneText || "✓ Done";
            if (toast) toast.classList.remove("is-visible");
            setTimeout(() => {
              cfg.onConfirm();
              if (cfg.rearm) {
                confirmed = false;
                btn.classList.remove("is-confirmed");
                fill.style.transform = "scaleX(0)";
                label.textContent = idleText;
              }
            }, 170);
            return;
          }
          rafId = requestAnimationFrame(step);
        }

        function begin() {
          if (confirmed || holding) return;
          holding = true;
          startTime = performance.now();
          fill.style.transition = "none";
          fill.style.transform = "scaleX(0)";
          btn.classList.add("is-holding");
          label.textContent = cfg.holdText || "Hold…";
          if (toast) toast.classList.remove("is-visible");
          rafId = requestAnimationFrame(step);
        }

        btn.addEventListener("pointerdown", (ev) => {
          if (ev.button !== undefined && ev.button !== 0) return;
          ev.stopPropagation();
          try { btn.setPointerCapture(ev.pointerId); } catch (_) {}
          begin();
        });
        btn.addEventListener("pointerup", (ev) => { ev.stopPropagation(); reset(true); });
        btn.addEventListener("pointercancel", () => reset(false));
        btn.addEventListener("pointerleave", () => reset(false));
        btn.addEventListener("contextmenu", (ev) => ev.preventDefault());
        btn.addEventListener("keydown", (ev) => {
          if (ev.repeat) return;
          if (ev.key === " " || ev.key === "Enter") { ev.preventDefault(); begin(); }
        });
        btn.addEventListener("keyup", (ev) => {
          if (ev.key === " " || ev.key === "Enter") reset(true);
        });
        btn.addEventListener("blur", () => reset(false));
      }

      // 1. Top bar "← Home" hold-to-confirm -> main Olirm website (./)
      const homeBtn = document.getElementById("topHomeHoldBtn");
      wireHoldButton(
        homeBtn,
        document.getElementById("topHomeHoldFill"),
        document.getElementById("topHomeHoldLabel"),
        document.getElementById("topHomeHoldToast"),
        {
          holdMs: 850,
          holdText: "Hold…",
          doneText: "✓ Going home",
          cancelToast: "Hold to go home",
          onConfirm: () => {
            window.location.href = (homeBtn && homeBtn.dataset.holdHref) || "./";
          },
        }
      );

      // 2. Bottom-left circular Logout -> opens Hold-to-Confirm Logout pill
      const circleBtn = document.getElementById("cornerLogoutBtn");
      const pop = document.getElementById("cornerLogoutPop");
      const wrap = document.getElementById("cornerLogoutWrap");
      const confirmBtn = document.getElementById("cornerLogoutConfirmBtn");

      // 3. Corner Olirm logo -> opens green Hold-to-Confirm "Contact us" -> Gmail compose
      const contactWrap = document.getElementById("cornerContactWrap");
      const contactBtn = document.getElementById("railHomeBtn");
      const contactPop = document.getElementById("cornerContactPop");
      const contactConfirmBtn = document.getElementById("cornerContactConfirmBtn");

      function closeLogoutPop() {
        if (pop) pop.classList.remove("is-open");
        if (circleBtn) {
          circleBtn.classList.remove("is-active");
          circleBtn.setAttribute("aria-expanded", "false");
        }
      }

      function closeContactPop() {
        if (contactPop) contactPop.classList.remove("is-open");
        if (contactBtn) {
          contactBtn.classList.remove("is-active");
          contactBtn.setAttribute("aria-expanded", "false");
        }
      }

      if (circleBtn && pop) {
        circleBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const willOpen = !pop.classList.contains("is-open");
          if (willOpen) closeContactPop();
          pop.classList.toggle("is-open", willOpen);
          circleBtn.classList.toggle("is-active", willOpen);
          circleBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
        });
        document.addEventListener("click", (ev) => {
          if (wrap && !wrap.contains(ev.target)) closeLogoutPop();
        });
      }

      if (contactBtn && contactPop) {
        contactBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          const willOpen = !contactPop.classList.contains("is-open");
          if (willOpen) closeLogoutPop();
          contactPop.classList.toggle("is-open", willOpen);
          contactBtn.classList.toggle("is-active", willOpen);
          contactBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
        });
        document.addEventListener("click", (ev) => {
          if (contactWrap && !contactWrap.contains(ev.target)) closeContactPop();
        });
      }

      wireHoldButton(
        confirmBtn,
        document.getElementById("cornerLogoutFill"),
        document.getElementById("cornerLogoutLabel"),
        document.getElementById("cornerLogoutToast"),
        {
          holdMs: 900,
          holdText: "Hold…",
          doneText: "✓ Logging out",
          cancelToast: "Hold to confirm",
          rearm: true,
          onConfirm: () => {
            closeLogoutPop();
            const realLogout = document.getElementById("logoutBtn");
            if (realLogout) realLogout.click();
          },
        }
      );

      wireHoldButton(
        contactConfirmBtn,
        document.getElementById("cornerContactFill"),
        document.getElementById("cornerContactLabel"),
        document.getElementById("cornerContactToast"),
        {
          holdMs: 900,
          holdText: "Hold…",
          doneText: "✓ Opening Gmail",
          cancelToast: "Hold to confirm",
          rearm: true,
          onConfirm: () => {
            closeContactPop();
            const gmailUrl = "https://mail.google.com/mail/?view=cm&fs=1&to=olirm.support%40gmail.com&su=Olirm%20Support";
            const opened = window.open(gmailUrl, "_blank", "noopener,noreferrer");
            if (!opened) window.location.href = gmailUrl;
          },
        }
      );
    })();

    if (INITIAL_CFG.authRequired && "serviceWorker" in navigator && location.protocol === "https:") {
      window.addEventListener("load", () => {
        navigator.serviceWorker.register("./sw.js").catch(() => {});
      });
    }

    // Keyboard typewriter + backspace erase loop for login backdrop watermark (synced with 3D mascot)
    (function () {
      const textEl = document.getElementById("authTypeText");
      const caretEl = document.getElementById("authTypeCaret");
      const shellEl = document.getElementById("authShell");
      const mascotWrap = document.getElementById("authMascotWrap");
      const mascotCanvas = document.getElementById("authMascotCanvas");
      if (!textEl || !shellEl) return;

      const entries = [
        { word: "Coder", mascot: "theme-mint" },
        { word: "Researcher", mascot: "theme-sunset" },
        { word: "Support", mascot: "theme-light" },
        { word: "Designer", mascot: "theme-aurora" },
        { word: "Translator", mascot: "theme-pink" },
        { word: "Analyst", mascot: "theme-ocean" },
        { word: "Olirm", mascot: "mode-assistant" },
      ];
      let wordIdx = 0;
      let charIdx = 0;
      let isDeleting = false;
      let swapTimer = null;

      function syncAuthMascot(idx, animate) {
        if (!mascotCanvas || typeof drawOlirmMascot !== "function") return;
        const entry = entries[idx % entries.length];
        if (!animate || !mascotWrap) {
          drawOlirmMascot(mascotCanvas, entry.mascot, 112, 96);
          return;
        }
        mascotWrap.classList.add("is-swapping");
        clearTimeout(swapTimer);
        swapTimer = setTimeout(() => {
          drawOlirmMascot(mascotCanvas, entry.mascot, 112, 96);
          mascotWrap.classList.remove("is-swapping");
        }, 120);
      }

      syncAuthMascot(wordIdx, false);

      function tick() {
        if (shellEl.classList.contains("hidden")) {
          setTimeout(tick, 400);
          return;
        }
        const word = entries[wordIdx].word;
        if (!isDeleting) {
          charIdx++;
          textEl.textContent = word.slice(0, charIdx);
          if (caretEl) caretEl.classList.add("is-typing");
          if (charIdx >= word.length) {
            if (caretEl) caretEl.classList.remove("is-typing");
            isDeleting = true;
            setTimeout(tick, 1450);
          } else {
            setTimeout(tick, 95 + Math.floor(Math.random() * 45));
          }
        } else {
          charIdx--;
          textEl.textContent = word.slice(0, Math.max(0, charIdx));
          if (caretEl) caretEl.classList.add("is-typing");
          if (charIdx <= 0) {
            if (caretEl) caretEl.classList.remove("is-typing");
            isDeleting = false;
            wordIdx = (wordIdx + 1) % entries.length;
            syncAuthMascot(wordIdx, true);
            setTimeout(tick, 320);
          } else {
            setTimeout(tick, 58 + Math.floor(Math.random() * 24));
          }
        }
      }

      tick();
    })();
"""
