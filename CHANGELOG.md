# 0.2.4 — Windows + Android Beta 3

- Fixed the player's name appearing as a placeholder like "(player)" in Monika's replies; the real name is now sent as game data and stray placeholders are replaced.
- Removed the purple Stop reply (F8) box from the screen; F8 still interrupts waiting or replies, and the input box now shows a short hint.
- Restyled the chat input box to the pink polka-dot look of Monika After Story.
- Fixed the Portuguese script encoding (broken accents and the accented goodbye command).
- Each package now opens in its own language at first launch (English package: English; Portuguese package: Português (BR)), and Automatic keeps menus in that language instead of English.

## Android

- **Beta 1** — Touch controls, a Termux bridge and pairing by code.
- **Beta 2** — Companion APK with bundled Python, offline demo, ZIP export and a shortcut to MASL.
- **Beta 3** — Install from MASL’s `game` folder, pair automatically and remember the last provider. API keys remain session-only.
- The distribution APK is signed. Installation on a physical device still needs testing.

# 0.2.3

- Redesigned the free chat input box with Memory, Settings and Leave buttons, and the player's name shown inside the message field while typing. Commands still work as shortcuts.
- Monika now keeps talking even when hurt, angry or distant, answering briefly and dryly instead of blocking the chat. Romantic, favor and long-session requests are still declined in her own words.
- Chatting now gives small relationship points and caring or grateful messages give a larger bonus, up to six gains a day inside the MAS daily cap. Points start enabled and can be switched off in Settings.
- Added Aion Labs (OpenAI-compatible, uncensored models) to API key setup and the bridge. The default model is aion-labs/aion-3.0-mini and fits the 512-token reply limit.
- Affection changes are only applied when the reply is not a refusal.

# 0.2.2

- Fixed hurt Monika repeating one refusal phrase: low-affection refusals are now written by the AI in its own words, with rotating safe fallbacks if a reply agrees or fails validation.
- Fixed false-positive refusals on ordinary words such as "amora", "protocolo" and "obrigada pela ajuda".
- Added Grok (xAI) as an API key option in the external setup window.
- Monika now brings up new topics on her own now and then, without inventing memories.
- Removed the "Let me think for a moment..." wait line; replies appear as soon as the model answers, with Stop reply (F8) still available.

# 0.2.1

- Added multiple dialogue boxes, 14 expressions and Stop reply (F8).

# 0.2.0

- Added English, Brazilian Portuguese and automatic reply language selection during chat and in MAS settings.
- Added bilingual commands, privacy prompts, key setup, affection-aware replies and local memory controls.
- Bundled the Windows bridge in one bilingual archive. MAS dialogue stays untouched.
