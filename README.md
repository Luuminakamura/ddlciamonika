# Conversa Livre 0.2.6

[Español](README.es.md) · `ConversaLivre-ES-v0.2.6.zip`

## 0.2.6

Choose **Attach text** in PC chat or **Anexar texto** in the Android app with the bridge running. Check the preview and type `/read` in chat. Ask questions about UTF-8 TXT, MD, CSV or JSON up to 12 KiB. Each question resends the text to your provider and may cost extra. Avoid private data. Attachments expire after 30 minutes. Use `/detach` or `/exit` to stop. The bridge excludes these exchanges from permanent memory.

Enable **Spontaneous AI chats** in `/config` for optional questions during MAS random chatter (normal affection or above, at least 45 minutes apart, may consume credits). Use **Check for updates** to download. Close the game and bridge before extracting the ZIP into your game folder. On Android install the APK over the old app and tap **Reinstalar no MASL**.


Dialogue follows the topic without a fixed box count. Repeated expressions vary between clicks. The default budget is 1,536 tokens, with up to 4,096 dialogue characters. Longer replies may cost more. Android saves encrypted keys and model choices per provider and includes battery instructions.

[MASL 3.0.2](https://github.com/New-Traduction-Club/MonikaAfterStory-Android-port/releases/tag/V3.0.2)
Companion app for 64-bit Android 8+. Not yet tested on a phone. [Installation](android/README.md) · [Changelog](CHANGELOG.md)

## Windows

Each message uses one request. Monika can answer in one or several dialogue boxes, each with its own expression. Click or press Enter to advance. F8 returns to the input during a wait or reply. An already submitted request may still be billed and remembered. Close the real bridge and run Testar-Conversa.bat inside the submod for a three-box demo without a key.

An unofficial bilingual free chat submod for DDLC with Monika After Story 0.12.20 on 64-bit Windows 10 or later. Native MAS dialogue stays in English. DDLC and MAS are required and are not included.

## Install

1. Say goodbye in MAS. Extract the entire ZIP in the DDLC folder containing game. Check that game/Submods/ConversaLivre contains conversa_livre.rpy, texts.json and bridge. Python is bundled.
2. Open bridge/ConversaLivre.exe --setup from a terminal in the bridge directory or use **Settings → Submods → Conversa Livre → Set up API key**. Choose [Gemini](https://aistudio.google.com/apikey), [OpenAI](https://platform.openai.com/api-keys), [Grok (xAI)](https://console.x.ai/) or [Aion Labs](https://www.aionlabs.ai/app/api-keys/), paste a key in the masked field and click Save and start. Grok uses grok-4.3 by default. Aion Labs uses the uncensored aion-labs/aion-3.0-mini model by default; its free tier needs card verification before API keys work. You can change the model in the chat settings. Never paste keys in chat. Setup saves the key as plain text in bridge/config.json. Keep it private. Signing in to a chatbot does not provide API billing.
3. Leave the bridge window open. On later visits run ConversaLivre.exe or use Start bridge. Use only one bridge on 127.0.0.1 port 8765. Stop it with Ctrl+C. If setup reports a busy port, close the old bridge and start it again. When upgrading from source, close the old server and keep your private files separate from releases.
4. For offline chat install Ollama and run `ollama pull llama3.2`. Start the bridge without config.json. To customize, copy config.example.json to config.json first. For llama.cpp use openai-compat, http://127.0.0.1:8080/v1 and your loaded model. Remove quick from config.json before changing service URLs manually. Restart the bridge after editing the file.

## Chat

Open Talk → Free chat. The message box shows your player name and has buttons for Memory, Settings and Leave, so you do not need to type /memory, /config or /sair. Change Language / Idioma in Settings or the MAS submod panel. English is the default. Português (BR) uses Brazilian Portuguese. Automatic keeps menus in English and estimates each message's language. Short or mixed messages may be misclassified. Switch without restarting. Historic messages and facts keep their original wording.

Commands still work as shortcuts: /memory, /forget jazz, /reset, /exit, /memoria, /esquecer jazz, /apagar, /sair and /config. Goodbye closes MAS through its own farewell. Free chat respects native relationship limits. Even when Monika is hurt, angry or distant she still talks in a dry, brief tone, and declines romantic or exhausting requests in her own words with varied replies. Now and then she brings up a new topic on her own, without inventing memories. Chatting gives small relationship points, with a larger bonus for caring or grateful messages, up to six gains a day inside the MAS daily cap. Points start enabled after updating and can be turned off in Settings; in-game affection changes only happen through free chat.

## Privacy and costs

After consent, cloud services receive your message, recent history, remembered details, affection state and a brief activity summary. Providers may charge per use. Withdraw consent in Settings. Memory is plain text in bridge/memory.json, separated by provider and URL. Reset clears all services in that file after confirmation. It cannot erase provider logs or Ren'Py history. AI can be wrong. Avoid sharing sensitive information.

## Source

Use Python 3.10+ for development. Run `python -B -m unittest discover -s tests`. Use configurar_api.bat for setup, start_bridge.bat to run, teste_local.bat for a fixed demo. sync.bat copies the script, catalog and ui folder. Install PyInstaller and run build_release.bat for the standalone Windows package.
