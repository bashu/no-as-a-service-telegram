# group-mentions Specification

## Purpose

Lets people in a group or supergroup ask the bot for a reason to say no by mentioning it, whether the mention is in the text of a message or in the caption of a photo, video or other media.

## Requirements

### Requirement: Reply to a mention of the bot
In a group or supergroup, the bot SHALL reply to a new message that mentions its username, in the message text or in a media caption, with one random reason to say no. The reply SHALL quote that message. The username SHALL match case-insensitively.

#### Scenario: Mention in message text
- **WHEN** a user sends "@no_telegram_bot can you cover my shift?" in a group
- **THEN** the bot replies to that message with one random reason

#### Scenario: Mention in a media caption
- **WHEN** a user sends a photo captioned "@no_telegram_bot can you cover my shift?" in a group
- **THEN** the bot replies to that photo with one random reason

#### Scenario: Username in different case
- **WHEN** a user sends a message or caption that mentions "@No_Telegram_Bot" in a group
- **THEN** the bot replies with one random reason

#### Scenario: Bot mentioned more than once
- **WHEN** a user sends a message or caption that mentions the bot twice in a group
- **THEN** the bot sends exactly one reply

### Requirement: Ignore mentions of other accounts
The bot MUST NOT reply in a group to a message whose text or caption mentions only accounts other than the bot.

#### Scenario: Another account mentioned in text
- **WHEN** a user sends "@someone_else can you help?" in a group
- **THEN** the bot does not reply

#### Scenario: Another account mentioned in a caption
- **WHEN** a user sends a photo captioned "@someone_else look at this" in a group
- **THEN** the bot does not reply

#### Scenario: Bot and another account mentioned
- **WHEN** a user sends a message or caption that mentions both "@someone_else" and the bot in a group
- **THEN** the bot replies with one random reason

### Requirement: Reply only to people
The bot MUST NOT reply to a mention sent by a bot, an anonymous group admin or a channel, whether the mention is in text or in a caption.

#### Scenario: Mention from another bot
- **WHEN** another bot sends a message or a captioned photo that mentions the bot in a group
- **THEN** the bot does not reply

#### Scenario: Mention from an anonymous admin or a channel
- **WHEN** an anonymous admin or a channel sends a message or a captioned photo that mentions the bot in a group
- **THEN** the bot does not reply

### Requirement: Reply only to new messages
The bot MUST NOT reply to a mention that appears when a message or caption is edited.

#### Scenario: Mention added by editing a caption
- **WHEN** a user edits the caption of a photo in a group so that it mentions the bot
- **THEN** the bot does not reply

### Requirement: Commands take priority over mentions
A text message that starts with a bot command SHALL be handled only as a command, even if it also mentions the bot, so that it never gets two replies.

#### Scenario: Command that also mentions the bot
- **WHEN** a user sends "/no @no_telegram_bot" in a group
- **THEN** the bot sends exactly one reply, the one for the command
