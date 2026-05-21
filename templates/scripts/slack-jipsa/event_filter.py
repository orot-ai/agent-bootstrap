"""Pure Slack event filtering helpers for the slack-jipsa daemon."""

ALLOWED_MESSAGE_SUBTYPES = (None, 'bot_message')


def should_process_message_event(event: dict) -> bool:
    """Return True for message events the daemon should pass to handle_message."""
    if event.get('type') != 'message':
        return False
    return event.get('subtype') in ALLOWED_MESSAGE_SUBTYPES


def is_self_message(event: dict, bot_user_id: str) -> bool:
    """Return True when the event appears to be from this daemon's Slack bot."""
    user = event.get('user', '')
    bot_id = event.get('bot_id', '')
    return bool(bot_user_id) and (user == bot_user_id or bot_id == bot_user_id)


def is_other_bot_message(event: dict, target_user_id: str, bot_user_id: str) -> bool:
    """Return True for bot/app messages that are not from the target user or self."""
    user = event.get('user', '')
    bot_id = event.get('bot_id', '')
    subtype = event.get('subtype', '')

    if user == target_user_id or is_self_message(event, bot_user_id):
        return False

    return bool(bot_id) or subtype == 'bot_message'


def is_other_human_message(event: dict, target_user_id: str, bot_user_id: str) -> bool:
    """Return True for normal human messages from someone other than the target user."""
    user = event.get('user', '')
    return (
        bool(user)
        and user != target_user_id
        and not is_self_message(event, bot_user_id)
        and not is_other_bot_message(event, target_user_id, bot_user_id)
    )
