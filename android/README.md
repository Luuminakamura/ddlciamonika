# Conversa Livre 0.2.6 · Android Beta 2

[MASL 3.0.2 — New-Traduction-Club](https://github.com/New-Traduction-Club/MonikaAfterStory-Android-port/releases/tag/V3.0.2)

## Português (BR)

Requer Android 8+ (ARM64 ou x86_64), DDLC e MAS configurado no MASL. Faça backup do progresso. A beta ainda não foi testada em celular.

1. Despeça-se e feche o jogo. Instale o APK do Conversa Livre.
2. Toque em **Instalar no MASL**, selecione a pasta **game** do MASL e confirme. Se não aparecer, use **Salvar ZIP** e instale pelo gerenciador do MASL.
3. Escolha **Demo offline** para respostas simuladas ou configure seu provedor. Toque em **Iniciar ponte**. Mantenha o aplicativo em segundo plano.
4. Abra **Talk → Conversar livremente**. Na instalação manual, abra o MASL e digite o código de oito dígitos quando solicitado.

Para usar Gemini, crie uma chave no [Google AI Studio](https://aistudio.google.com/apikey), escolha Gemini e cole a chave no app. Deixe o modelo em branco para usar o padrão. Toque em **Iniciar ponte**. Na próxima sessão basta tocar no mesmo botão. Para trocar ou apagar a chave, pare a ponte primeiro. Em uma atualização, use **Reinstalar no MASL** com o jogo fechado.

Se a conexão cair, abra **Abrir ajustes de bateria → Bateria → Sem restrições** para o Conversa Livre. O nome varia por aparelho. Pare a ponte ao terminar. A nuvem recebe mensagens e contexto e pode cobrar. A IA pode errar. Use `/apagar` para limpar a memória local. Não compartilhe `cl_pair.txt`. A assinatura de distribuição difere da versão de depuração. Desinstalar o app apaga a memória local dele.

## English

Requires 64-bit Android 8+ (ARM64 or x86_64), DDLC and MAS configured in MASL. Back up your save. This beta has not been tested on a phone.

1. Say goodbye, close the game and install the companion APK.
2. Tap **Instalar no MASL**, select MASL’s **game** folder and confirm. Alternatively use **Salvar ZIP** and MASL’s submod manager.
3. Choose **Demo offline** for simulated responses or configure your provider. Tap **Iniciar ponte**. Keep the app running in the background.
4. Open **Talk → Free chat** (Conversar livremente). For manual installs, open MASL and enter the eight-digit code when prompted.

Enter your API key once in the companion app. It is saved encrypted per provider. Stop the bridge before removing it. On updates, reinstall the submod in MASL. If disconnected, check the app’s battery restrictions. Cloud providers receive messages and context and may charge you. AI can make mistakes. Use `/reset` to clear local memory. Keep `cl_pair.txt` private. The distribution signature differs from debug builds. Uninstalling clears the app’s local memory.

## Build

With Python 3, JDK 17, Gradle 8.9 and Android SDK 35, run from the repository root. Sign the resulting release APK with your own key.

```sh
python android/apk/prepare.py
cd android/apk
gradle assembleRelease
```

---

## Alternativa para desenvolvedores · Termux (Beta 1)

Para MAS 0.12.20 em um port Android com suporte a submods .rpy e rede local, como MASL. A interface começa em português. English and Auto are available in Submods. Não inclui o jogo, MAS, APK ou modelos. Faça backup do save antes de testar. Não misture com o pacote Windows.

1. Extraia o ZIP diretamente em Download. Deve aparecer Download/CL024. Com o jogo fechado, copie somente CL024/game/Submods/ConversaLivre para a pasta game/Submods do jogo ativo pelo gerenciador do port. Confira se existe game/Submods/ConversaLivre/conversa_livre.rpy. Evite duplicar a pasta game.
2. Instale o Termux de https://github.com/termux/termux-app#installation e execute uma linha por vez. Aceite o acesso aos arquivos quando solicitado.

```sh
pkg update
pkg install python
termux-setup-storage
mkdir -p ~/cl
cp ~/storage/downloads/CL024/termux/*.py ~/storage/downloads/CL024/termux/texts.json ~/cl/
python ~/cl/mobile.py
```

3. Para testar, escolha 0. Deixe o Termux rodando em segundo plano. Abra o MAS, Conversar → Conversar livremente. Digite os oito dígitos exibidos pelo Termux e confirme pelo teclado. Envie “Oi, Mônica!” e avance as três falas fixas. Teste Interromper durante a espera. Experimente Memória, /config, English, /exit e adeus. O ajuste de afeto começa desligado.
4. Para trocar de provedor, encerre a ponte com Ctrl+C no Termux e execute novamente `python ~/cl/mobile.py`. Escolha Gemini, OpenAI, Grok, AionLabs ou um servidor local compatível com OpenAI já em execução no celular. Cole a chave somente no Termux quando solicitado, de forma invisível. Enter aceita o modelo sugerido. A opção de salvar grava em texto simples em ~/.conversa-livre/config.json dentro do Termux. Enter na seleção reutiliza essa configuração. Em cada reinício use Submods → Parear novamente e abra o chat. Não compartilhe o código.
5. Na nuvem, o provedor recebe suas mensagens, histórico e contexto do jogo, inclusive nome do jogador, após consentimento. Pode cobrar pelo uso e a IA pode errar. Use /esquecer texto ou /apagar para dados locais. A demo tem memória separada. Para sair, use adeus no jogo e Ctrl+C no Termux.

Se desconectar, confirme que o Android não suspendeu o Termux, confira a porta local 18766 e refaça o pareamento. Cinco erros bloqueiam o acesso por 15 segundos. Se o teclado cobrir a tela, use paisagem. A compatibilidade depende do port. Não há validação em aparelho físico nesta versão.
