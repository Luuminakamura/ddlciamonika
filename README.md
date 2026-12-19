# Conversa Livre 0.2.2

[Download v0.2.2 for Windows](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.2.2/ConversaLivre-v0.2.2.zip) · [Português (BR)](README.pt-BR.md)

Each message uses one request. Monika can answer in one or several dialogue boxes, each with its own expression. Click or press Enter to advance. Stop reply or F8 returns to the input during a wait or reply. An already submitted request may still be billed and remembered. Close the real bridge and run Testar-Conversa.bat inside the submod for a three-box demo without a key.

An unofficial bilingual free chat submod for DDLC with Monika After Story 0.12.20 on 64-bit Windows 10 or later. Native MAS dialogue stays in English. DDLC and MAS are required and are not included.

## Install

1. Say goodbye in MAS. Extract the entire ZIP in the DDLC folder containing game. Check that game/Submods/ConversaLivre contains conversa_livre.rpy, texts.json and bridge. Python is bundled.
2. Open bridge/ConversaLivre.exe --setup from a terminal in the bridge directory or use **Settings → Submods → Conversa Livre → Set up API key**. Choose [Gemini](https://aistudio.google.com/apikey), [OpenAI](https://platform.openai.com/api-keys) or [Grok (xAI)](https://console.x.ai/), paste a key in the masked field and click Save and start. Grok uses grok-4.3 by default. Never paste keys in chat. Setup saves the key as plain text in bridge/config.json. Keep it private. Signing in to a chatbot does not provide API billing.
3. Leave the bridge window open. On later visits run ConversaLivre.exe or use Start bridge. Use only one bridge on 127.0.0.1 port 8765. Stop it with Ctrl+C. If setup reports a busy port, close the old bridge and start it again. When upgrading from source, close the old server and keep your private files separate from releases.
4. For offline chat install Ollama and run `ollama pull llama3.2`. Start the bridge without config.json. To customize, copy config.example.json to config.json first. For llama.cpp use openai-compat, http://127.0.0.1:8080/v1 and your loaded model. Remove quick from config.json before changing service URLs manually. Restart the bridge after editing the file.

## Chat

Open Talk → Free chat. Change Language / Idioma in /config or the MAS submod panel. English is the default. Português (BR) uses Brazilian Portuguese. Automatic keeps menus in English and estimates each message's language. Short or mixed messages may be misclassified. Switch without restarting. Historic messages and facts keep their original wording.

Use /memory, /forget jazz, /reset and /exit. Portuguese aliases are /memoria, /esquecer jazz, /apagar and /sair. The shared settings command is /config. Goodbye closes MAS through its own farewell. Free chat respects native relationship limits. When affection is low, Monika declines romantic or exhausting requests in her own words and can vary her replies. Now and then she brings up a new topic on her own, without inventing memories. Optional affection requests are off by default and limited to two changes of 0.1 per day.

## Privacy and costs

After consent, cloud services receive your message, recent history, remembered details, affection state and a brief activity summary. Providers may charge per use. Withdraw consent in /config. Memory is plain text in bridge/memory.json, separated by provider and URL. Reset clears all services in that file after confirmation. It cannot erase provider logs or Ren’Py history. AI can be wrong. Avoid sharing sensitive information.

## Source

Use Python 3.10+ for development. Run `python -B -m unittest discover -s tests`. Use configurar_api.bat for setup, start_bridge.bat to run, teste_local.bat for a fixed demo. sync.bat copies the script and catalog. Install PyInstaller and run build_release.bat for the standalone Windows package.
