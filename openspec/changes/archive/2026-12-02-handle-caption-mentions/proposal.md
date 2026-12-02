# Proposal

## Why

In a group, the bot answers only when it is mentioned in the text of a message. When someone mentions it in the caption of a photo, video or document, it stays silent, although the README promises a reply to any mention in a group. Telegram keeps captions and their mentions apart from message text, and the bot reads only the text.

## What Changes

- The bot answers a mention addressed to it in a media caption, the same way it answers one in message text: a reply with a random reason to say no.
- Mentions of other accounts, in text or in a caption, still get no reply.
- Messages from bots, anonymous admins and channels, edited messages and commands still get no reply.

## Capabilities

### New Capabilities
- `group-mentions`: when and how the bot replies to being mentioned in a group or supergroup, in message text or in a media caption.

### Modified Capabilities

None: the project has no specs yet.

## Impact

- Code: `bot/extensions/messages/__init__.py` (the filter of the mention handler) and `bot/extensions/messages/mention.py` (the check that the mention is addressed to this bot).
- Behavior: no change in private chats, for commands or for inline mode. Existing replies to mentions in text keep working.
- Dependencies: none. `python-telegram-bot` already provides what is needed.
- Load: the bot also receives captioned media that mention it, so it sends slightly more replies; the existing rate limiter covers them.
