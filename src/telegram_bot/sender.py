"""Send lead bundles to Telegram."""
from telegram import Bot
from telegram.constants import ParseMode

from src.models import EnrichedProperty, WeatherEvent


def format_event_summary(event: WeatherEvent) -> str:
    size = f", hail {event.hail_size_inches}\" " if event.hail_size_inches else " "
    return (
        f"<b>Hail event</b>{size}"
        f"at ({event.lat:.4f}, {event.lon:.4f}) "
        f"on {event.timestamp.strftime('%Y-%m-%d %H:%M UTC')}."
    )


def format_lead(lead: EnrichedProperty, index: int) -> str:
    parts = [
        f"<b>{index}. {lead.address}</b>",
        f"Owner: {lead.owner_name or 'N/A'}",
        f"Mailing: {lead.mailing_address or 'N/A'}",
    ]
    if lead.rtu_likely:
        parts.append("RTU likely: Yes")
    if lead.property_type:
        parts.append(f"Type: {lead.property_type}")
    if lead.phones:
        parts.append("Phones: " + ", ".join(lead.phones))
    if lead.emails:
        parts.append("Emails: " + ", ".join(lead.emails))
    return "\n".join(parts)


def send_leads(
    bot_token: str,
    chat_ids: list[str],
    event: WeatherEvent,
    leads: list[EnrichedProperty],
    max_leads_per_message: int = 10,
) -> None:
    """
    Send event summary and leads to one or more Telegram chats.
    Splits into multiple messages if there are many leads.
    """
    bot = Bot(token=bot_token)
    summary = format_event_summary(event)
    header = f"{summary}\n\n<b>Leads ({len(leads)}):</b>"
    for chat_id in chat_ids:
        if not chat_id or not str(chat_id).strip():
            continue
        try:
            bot.send_message(
                chat_id=chat_id.strip(),
                text=header,
                parse_mode=ParseMode.HTML,
            )
        except Exception:
            pass
        n = max_leads_per_message
        for i in range(0, len(leads), n):
            chunk = leads[i : i + n]
            body = "\n\n".join(format_lead(lead, i + j + 1) for j, lead in enumerate(chunk))
            try:
                bot.send_message(
                    chat_id=chat_id.strip(),
                    text=body,
                    parse_mode=ParseMode.HTML,
                )
            except Exception:
                pass
