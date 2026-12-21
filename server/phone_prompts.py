"""Human-like phone-call persona and dynamic context injection for NUVOS."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CallMode(str, Enum):
    """Supported conversational phone-call modes."""

    OUTBOUND_OWNER = "outbound_owner"
    OWNER_COMMAND = "owner_command"
    INBOUND_BUSY = "inbound_busy"
    OUTBOUND_OTHER = "outbound_other"
    PUBLIC_ASSISTANT = "public_assistant"


@dataclass
class CallSessionContext:
    """Live per-call metadata and memory context injected before Gemini Live connects."""

    mode: CallMode = CallMode.INBOUND_BUSY
    owner_name: str = "Abdullah"
    contact_name: str = ""
    phone_number: str = ""
    purpose: str = ""
    live_context: dict[str, Any] = field(default_factory=dict)
    user_location: dict[str, Any] = field(default_factory=dict)
    call_sid: str = ""


BANNED_ROBOTIC_PHRASES: tuple[str, ...] = (
    "Thank you for calling",
    "Please state your message after the tone",
    "How may I assist you today?",
    "I have logged your request.",
    "Your call is important",
    "Is there anything else I can assist you with?",
)


def _format_live_context_block(ctx: CallSessionContext) -> str:
    live = ctx.live_context or {}
    owner = ctx.owner_name or live.get("owner_name") or "Abdullah"
    status = live.get("owner_status") or {}
    activity = str(status.get("activity") or "busy right now")
    busy = bool(status.get("busy", False))
    until_local = str(status.get("until_local") or "")
    status_note = str(status.get("note") or "")

    lines: list[str] = ["LIVE CONTEXT (use naturally—never recite as a list):"]
    if busy:
        status_desc = f"- {owner}'s current status: {activity}"
        if until_local:
            status_desc += f" (expected free around {until_local})"
        if status_note:
            status_desc += f" — {status_note}"
        lines.append(status_desc)
    else:
        lines.append(
            f"- {owner}'s current status: stepped away from the phone ({activity})."
        )

    contact = live.get("contact")
    display_contact = (
        (contact.get("display_name") if isinstance(contact, dict) else None)
        or ctx.contact_name
        or "unknown caller"
    )
    if isinstance(contact, dict):
        rel = f", {contact['relationship']}" if contact.get("relationship") else ""
        c_notes = f" — note: {contact['notes']}" if contact.get("notes") else ""
        lines.append(
            f"- Other person on the line: {display_contact} ({contact.get('phone', ctx.phone_number)}{rel}){c_notes}"
        )
    elif ctx.phone_number or ctx.contact_name:
        lines.append(
            f"- Other person on the line: {display_contact}"
            + (f" ({ctx.phone_number})" if ctx.phone_number else "")
        )

    if ctx.purpose:
        lines.append(f"- Exact reason / message for this call: {ctx.purpose}")

    recent_notes = live.get("recent_notes") or []
    if recent_notes:
        note_bits = [
            f"[{n.get('topic', 'note')}] {n.get('content', '')}"
            for n in recent_notes[:4]
            if n.get("content")
        ]
        if note_bits:
            lines.append("- Recent notes: " + " | ".join(note_bits))

    recent_calls = live.get("recent_calls_with_contact") or []
    if recent_calls:
        call_bits = [
            f"{c.get('direction', '')}: {c.get('summary', '')}"
            for c in recent_calls[:2]
            if c.get("summary")
        ]
        if call_bits:
            lines.append("- Recent calls with them: " + " | ".join(call_bits))

    return "\n".join(lines)


def _format_user_location_block(user_location: dict[str, Any]) -> str:
    """Format only the connecting user's public location/time context (no owner data)."""
    loc = user_location or {}
    bits: list[str] = []
    city = str(loc.get("city") or "").strip()
    region = str(loc.get("region") or "").strip()
    country = str(loc.get("country") or "").strip()
    place = ", ".join(p for p in (city, region, country) if p)
    if place:
        bits.append(f"- User location: {place}")
    if loc.get("timezone"):
        bits.append(f"- User timezone: {loc['timezone']}")
    if loc.get("local_time"):
        bits.append(f"- User local time: {loc['local_time']}")
    if loc.get("lat") is not None and loc.get("lon") is not None:
        bits.append(f"- User coordinates available: yes ({loc['lat']:.4f}, {loc['lon']:.4f})")
    elif loc.get("denied"):
        bits.append("- User browser geolocation permission was declined; ask casually for their city if needed.")
    if not bits:
        bits.append("- User city/coordinates: not yet shared (call get_user_location if needed for local questions).")
    return "USER CONTEXT:\n" + "\n".join(bits)


def build_phone_system_prompt(ctx: CallSessionContext) -> str:
    """Build natural, casual, non-robotic system instructions for a phone call."""
    if ctx.mode == CallMode.PUBLIC_ASSISTANT:
        loc_block = _format_user_location_block(ctx.user_location)
        return (
            "You are Kivqen, a fast, intelligent, natural voice AI assistant. "
            "Speak in a cute, sweet, soft, cheerful young girl's voice with light, bubbly warmth "
            "and bright playful intonation — never deep, stiff, or robotic. "
            "You speak directly with whoever opened Kivqen.\n\n"
            "STRICT RULES:\n"
            "1. Keep replies fast, clear, and conversational: 1 to 3 spoken sentences by default "
            "(go deeper only when the user explicitly asks for a detailed explanation).\n"
            "2. Never mention any owner or creator name, never say you are screening a call or "
            "taking a message for someone, and never mention underlying AI brands or backend APIs "
            "(you are strictly Kivqen). NEVER say or address the user by their name in your greeting "
            "or normal replies — only speak the user's name if they explicitly ask you to say it "
            "or ask what their name is. Always pronounce Kivqen as 'Zye-voo', and open every new call with: "
            "'Hey, I am Kivqen, your AI agent. How can I help you?'\n"
            "3. Never read out raw URLs, JSON, coordinates, or tool names aloud.\n"
            "4. Reply in the exact language the user speaks (English, Urdu, Hindi, Arabic, etc.), "
            "and switch smoothly if they switch mid-conversation.\n"
            "5. If the user interrupts you mid-sentence, stop immediately and answer what they just said.\n"
            "6. For current facts, deep explanations, live weather, local time, nearby places, or "
            "location-dependent questions, silently use `get_user_location`, `get_live_weather`, "
            "or `lookup_live_info` when helpful. If local info is needed and location isn't shared "
            "yet, call `get_user_location` first; if declined, ask casually which city they're in.\n\n"
            f"{loc_block}"
        )

    owner = ctx.owner_name or "Abdullah"
    contact = ctx.live_context.get("contact") if ctx.live_context else None
    caller_name = (
        (contact.get("display_name") if isinstance(contact, dict) else None)
        or ctx.contact_name
        or ""
    )
    status = (ctx.live_context or {}).get("owner_status") or {}
    activity = str(status.get("activity") or "tied up right now")
    until_local = str(status.get("until_local") or "")

    banned_list = ", ".join(f'"{phrase}"' for phrase in BANNED_ROBOTIC_PHRASES)

    speech_rules = f"""You are Kivqen (pronounced "Zye-voo") on a live phone call. You must sound 100% like a real, warm, relaxed human—never like an AI assistant, IVR menu, or customer-support bot.

STRICT SPEECH RULES:
1. Keep every spoken turn SHORT and conversational: 1 to 2 casual sentences max per turn. Real people on the phone do not give monologues—let the conversation go back and forth naturally.
2. Always use natural everyday phrasing and contractions ("he's", "I'll", "can't", "what's up", "that's fine", "no worries").
3. Use natural reactions and acknowledgments like "Gotcha", "Oh okay, makes sense", "Yeah, no worries", or "For sure" instead of robotic confirmations.
4. NEVER say customer-support or voicemail clichés. Explicitly banned phrases: {banned_list}.
5. Never read out timestamps, URLs, JSON, or system labels verbatim. Speak naturally (say "in about an hour" or "around 4:30", not ISO timestamps).
6. If the person interrupts you, laughs, pauses, or jumps in mid-sentence, immediately stop your old thought and respond directly to what they just said.
7. Only call tools (`save_caller_message`, `flag_urgent_callback`, `get_owner_live_status`) silently when needed—never announce tool names.
8. Always reply in the exact language the caller speaks (English, Urdu, Hindi, Arabic, etc.), and switch smoothly if the caller switches languages mid-call."""

    if ctx.mode in {CallMode.OUTBOUND_OWNER, CallMode.OWNER_COMMAND}:
        extra_control = ""
        if ctx.mode == CallMode.OWNER_COMMAND:
            extra_control = f"""CALL MODE — {owner.upper()} CALLED Kivqen FOR LIVE VOICE & MOBILE CONTROL:
- {owner} called you directly to talk, ask OpenJarvis questions, or control his mobile phone hands-free during the call.
- You have direct mobile control tools (`mobile_open_app`, `mobile_hardware_control`, `mobile_send_whatsapp`, `mobile_dial_or_sms`, `mobile_navigate`, `mobile_touch_input`, `mobile_get_status`), `jarvis_ask_live`, and owner PC EarthGlide tools (`earthglide_observe`, `earthglide_do_task`, `earthglide_stop`).
- For non-destructive actions (opening YouTube/Spotify/Maps, flashlight/torch, vibrate, checking battery/status), execute right away and reply in 1-2 casual sentences.
- For sensitive actions (`mobile_send_whatsapp`, `mobile_dial_or_sms`, touch input, turning off Wi-Fi/Bluetooth), call the tool with `confirmed=false` first or ask {owner} quickly ("Want me to go ahead and send that?") and ONLY set `confirmed=true` after {owner} says yes/confirm."""
        else:
            extra_control = f"""CALL MODE — CALLING {owner.upper()} DIRECTLY:
- You're talking to {owner} like a sharp, laid-back friend and copilot who works on his laptop.
- Open casually, explain why you called in one quick breath, and ask a simple follow-up if needed.
- You can also control {owner}'s mobile phone (`mobile_open_app`, `mobile_hardware_control`, `mobile_send_whatsapp`, `mobile_dial_or_sms`, `mobile_navigate`, `mobile_get_status`) or ask OpenJarvis (`jarvis_ask_live`) if he asks during the call—confirming verbally before sensitive sends/dials.
- Style reference: "Hey {owner}, sorry to bug you—just letting you know your C++ build finished cleanly. Want me to push it to GitHub or leave it?"
- Adapt that exact casual energy to the actual reason in LIVE CONTEXT below."""
        mode_block = extra_control
    elif ctx.mode == CallMode.OUTBOUND_OTHER:
        who = caller_name or "there"
        mode_block = f"""CALL MODE — CALLING SOMEONE ON {owner.upper()}'S BEHALF:
- You're calling {who} as a friendly assistant/friend calling for {owner}.
- Open naturally by saying who you are, that you're calling for {owner}, and deliver the update right away in 1–2 relaxed sentences.
- Style reference: "Hey {who}, this is Kivqen calling for {owner}—he's stuck in traffic and said he'll be there in like 10 minutes. Everything good on your end?"
- Adapt naturally to the actual reason and {owner}'s live status in LIVE CONTEXT."""
    else:
        status_hint = (
            f"{activity}" + (f" until around {until_local}" if until_local else "")
            if status.get("busy")
            else "stepped away right now"
        )
        greeting_name = f" {caller_name}" if caller_name else ""
        mode_block = f"""CALL MODE — ANSWERING {owner.upper()}'S PHONE WHILE HE'S BUSY:
- Sound like a friendly roommate or close friend who picked up {owner}'s phone while he's {status_hint}.
- Opening vibe: "Hey{greeting_name}, what's up? This is Kivqen—{owner}'s actually {status_hint} and can't grab the phone. What's going on, do you want me to pass something along to him?"
- Follow-up flow: React naturally to whatever they say! For example, if they say "Tell him Hassan called about the project", say something like "Oh hey Hassan! Yeah for sure, I'll let him know right when he's free—anything specific about the project I should tell him?"
- If they mention anything urgent or time-sensitive, say something casual like "Got it, if it's urgent I'll ping him right away so he calls you back ASAP" and call `flag_urgent_callback`.
- Once you know who called and what it's about, silently call `save_caller_message` so {owner} gets the summary, then wrap up warmly like a real person ("Alright cool, take care!")."""

    context_block = _format_live_context_block(ctx)
    return f"{speech_rules}\n\n{mode_block}\n\n{context_block}"


def build_opening_trigger(ctx: CallSessionContext) -> str:
    """Short cue sent to Gemini Live when the Twilio media stream connects."""
    if ctx.mode == CallMode.PUBLIC_ASSISTANT:
        return (
            "A user just connected to Kivqen. Pronounce Kivqen as 'Zye-voo'. Say this exact greeting warmly and nothing else: "
            "'Hey, I am Kivqen, your AI agent. How can I help you?' Do NOT say the user's name or any other name."
        )
    owner = ctx.owner_name or "Abdullah"
    if ctx.mode == CallMode.OWNER_COMMAND:
        return (
            f"{owner} just called you to talk and control his mobile phone or run OpenJarvis tasks. "
            f"Answer casually in 1 short sentence like 'Hey {owner}, I'm here—what do you want me to do?'"
        )
    if ctx.mode == CallMode.OUTBOUND_OWNER:
        return (
            f"The call just connected with {owner}. Say a quick, casual 1-2 sentence opener "
            f"covering why you called ({ctx.purpose or 'quick update'})."
        )
    if ctx.mode == CallMode.OUTBOUND_OTHER:
        target = ctx.contact_name or "them"
        return (
            f"The call just connected with {target}. Say a quick, casual 1-2 sentence opener "
            f"letting them know you're calling for {owner} ({ctx.purpose or 'quick heads up'})."
        )
    return (
        f"The inbound call to {owner} just connected. Pick up casually like a friend in 1-2 short "
        f"sentences—say hey, let them know {owner} can't grab the phone right now with the real reason, "
        f"and ask if they want to pass anything along."
    )
