# Conversa Livre 0.3.3 🌸

[Português](README.pt-BR.md) · [English](README.md) · [Español](README.es.md)

[Experimental Beta](https://github.com/Luuminakamura/ddlciamonika/releases/tag/v0.3.3) · [Android APK](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-Android-v0.3.3-release.apk) · [Windows ES](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-ES-v0.3.3.zip) · [Windows PT-BR](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-PT-BR-v0.3.3.zip) · [Windows EN](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-v0.3.3.zip) · [SHA-256](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/SHA256SUMS.txt)

## 🇺🇸 English

Welcome to the beta! Start with an imaginary coffee, plan a trip or write a poem together. Type `/help` or open `/hub` to explore.

### What's new since 0.2.6

- **Chat and AI.** Groq and OpenRouter join Gemini, OpenAI and compatible APIs, Grok, Aion Labs and Ollama. Improvements cover provider switching, refusals, Gemini HTTP 400 errors, JSON, Markdown and incomplete replies. Test the connection, change model or reply length and approve a fallback when quota runs out.
- **Memories and personality.** Choose default, calm, playful or poetic in `/profile`. Use `/memories` to approve suggestions, correct preferences, pin facts or set expiry. There are 12 categories and optional spontaneous follow-ups about plans and projects. Rule-based interpretation can miss context.
- **Letters, diary and surprise notes.** `/letters` and `/diary` offer free local writing and optional AI. Diary recording is opt-in. Review the data before sending and check the draft before saving a letter or page. Set note frequency in the hub.
- **Time together.** `/dates` offers coffee, stargazing, a movie, an imaginary trip and shared poems. Each activity has three decisions. Save your verses before leaving. Discarding a draft requires confirmation. Enjoy 17 expressions, optional pauses and contextual details.
- **Games and study.** Try guessing and either-or games in `/games`, or switch to `/study`, `/quiz` or `/story`. Return with `/normal`.
- **Files and keepsakes.** Preview images, PDFs and DOCX alongside text, Markdown, JSON and CSV. Use `/file`, `/read` and `/detach`. Images require vision support. Revisit conversations with `/save`, `/album`, `/history` and `/retry`. Large collections now have pages.
- **Controls.** `/economy` shows estimates and a daily cap. Check local setup with `/diagnostics`. Use `/export`, `/import` and `/undo` for backups and recovery. On Android, use the companion app for files and backups. `/forget term` removes matching records. `/reset` keeps the cap and counter.

### Install and configure

Back up your save and memories. Say goodbye in game and close the bridge before updating. DDLC and MAS are required separately.

1. **64-bit Windows 10+ with MAS 0.12.20.** Extract the language ZIP into the DDLC folder containing `game`. Check `game/Submods/ConversaLivre`. Run `ConversaLivre.exe --setup` in its `bridge` folder or use Submod settings. Select a provider and leave the bridge running. For a scripted demo, close the bridge and run `Testar-Conversa.bat`.
2. **64-bit Android 8+ with MASL 3.0.2.** Install the signed APK over a compatible version. Tap **Instalar no MASL** or **Reinstalar no MASL**, then select the `game` folder. Configure a provider or the demo, start the bridge and leave the app running. Enter the eight-digit code if prompted. If signatures conflict, preserve your data before uninstalling anything.

### Before you chat

Cloud providers may receive messages, game context, memories and attachments. Requests, tests, retries and invitations can cost credit. The local counter cannot show your balance. Windows may store your key in plain text in `bridge/config.json`. Never paste keys in chat. Protect backups and pairing codes. Local deletion does not remove external exports or provider records.

**Experimental beta.** Native testing inside MAS and MASL is pending. AI can invent facts. Privacy filters and keyword corrections have limits. F8 may stop waiting while a billable request continues. Download this beta manually. The updater checks only the latest stable release.

For local chat on Windows, install Ollama, run `ollama pull llama3.2` and choose Ollama. Cloud providers require an API key. Open Free Chat in the MAS Talk menu.

[Changelog](CHANGELOG.md) · [Android](android/README.md) · [Development](DEVELOPMENT.md) · [Credits](CREDITS.md) · [License](LICENSE)
