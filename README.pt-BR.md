# Conversa Livre 0.2.6

[Español](README.es.md) · `ConversaLivre-ES-v0.2.6.zip`

## 0.2.6

Use **Anexar texto** no chat do PC ou no app Android com a ponte ligada. Confira a prévia e digite `/ler` no jogo. Faça perguntas sobre TXT, MD, CSV ou JSON em UTF-8 até 12 KiB. Cada pergunta reenvia o texto ao provedor e pode gerar custos. Evite dados privados. O anexo vale por 30 minutos. `/remover` ou `/sair` encerra a leitura. Essas trocas ficam fora da memória permanente da ponte.

Em `/config`, ative **Convites da IA** para receber perguntas nas conversas aleatórias do MAS (afeto normal ou superior, intervalo mínimo de 45 minutos, pode consumir créditos). Use **Ver atualizações** para baixar. Feche o jogo e a ponte antes de extrair o ZIP na pasta do jogo. No Android, instale o APK por cima e toque em **Reinstalar no MASL**.


O diálogo acompanha o assunto sem quantidade fixa de caixas. Expressões repetidas variam entre cliques. O padrão passou para 1.536 tokens, com até 4.096 caracteres de fala. Respostas longas podem custar mais. O Android guarda chaves criptografadas e modelos por provedor e orienta sobre bateria.

[MASL 3.0.2](https://github.com/New-Traduction-Club/MonikaAfterStory-Android-port/releases/tag/V3.0.2)
Aplicativo auxiliar para Android 8+ de 64 bits. Ainda sem teste em celular. [Instalação](android/README.md) · [Histórico](CHANGELOG.pt-BR.md)

## Windows

Cada mensagem usa uma requisição. A Monika pode responder em uma ou várias caixas, com uma expressão por fala. Clique ou pressione Enter para avançar. F8 volta à digitação durante a espera ou a resposta. Um pedido já enviado ainda pode ser cobrado e salvo. Feche a ponte real e execute Testar-Conversa.bat na pasta do submod para testar três falas sem chave.

Submod bilíngue não oficial para DDLC com Monika After Story 0.12.20 no Windows 10 ou posterior de 64 bits. As falas nativas do MAS continuam em inglês. Instale o DDLC e o MAS separadamente.

## Instalação

1. Despeça-se da Monika. Extraia o ZIP inteiro na pasta do DDLC que contém game. Confira se game/Submods/ConversaLivre contém conversa_livre.rpy, texts.json e bridge. O pacote já inclui o Python.
2. Abra Configurações → Submods → Conversa Livre. Selecione Português (BR) e clique em Configurar chave de API. Também pode executar `ConversaLivre.exe --setup pt-BR` no terminal da pasta bridge. Obtenha a chave no [Gemini](https://aistudio.google.com/apikey), na [OpenAI](https://platform.openai.com/api-keys), na [Grok (xAI)](https://console.x.ai/) ou na [Aion Labs](https://www.aionlabs.ai/app/api-keys/). A Grok usa grok-4.3 por padrão. A Aion Labs usa por padrão o modelo sem censura aion-labs/aion-3.0-mini; o plano gratuito exige verificação de cartão antes de a chave funcionar. Dá para trocar o modelo nas configurações da conversa. Cole no campo mascarado e clique em Salvar e iniciar. Nunca cole a chave na conversa. Ela fica em texto simples em bridge/config.json. Mantenha o arquivo privado.
3. Deixe a janela da ponte aberta. Nas próximas visitas, execute ConversaLivre.exe ou use Iniciar ponte. Só uma ponte pode usar 127.0.0.1 na porta 8765. Para encerrar, pressione Ctrl+C. Se a porta estiver ocupada, feche a ponte anterior e abra a nova. Ao migrar do código-fonte, mantenha os arquivos privados separados dos pacotes distribuídos.
4. Para uso local, instale o Ollama, execute `ollama pull llama3.2` e abra a ponte sem config.json. Para personalizar, copie config.example.json para config.json. No llama.cpp use openai-compat, http://127.0.0.1:8080/v1 e o modelo carregado. Remova quick do arquivo antes de trocar de serviço manualmente. Reinicie a ponte após editar o arquivo.

## Conversa

Abra Talk → Free chat. A caixa de mensagem mostra o nome do jogador e traz botões de Memória, Configurações e Sair, sem precisar digitar /memoria, /config ou /sair. Em Configurações ou no painel de submods, use Language / Idioma. O padrão é English. Português (BR) ativa o português brasileiro. Automático mantém os menus em inglês e estima o idioma de cada mensagem. Frases curtas ou misturadas podem confundir a detecção. A troca vale na hora. Memórias e mensagens antigas mantêm o texto original.

Os comandos continuam como atalhos: /memoria, /esquecer jazz, /apagar, /sair, /memory, /forget jazz, /reset, /exit e /config. Adeus inicia a despedida oficial. A conversa respeita o afeto do MAS. Mesmo brava, magoada ou distante, a Monika continua conversando de forma seca e breve e recusa pedidos românticos ou cansativos com as próprias palavras, variando as respostas. De vez em quando puxa um assunto novo por iniciativa própria, sem inventar lembranças. Conversar rende pequenos pontos de relação, com bônus maior para mensagens carinhosas ou de gratidão, até seis ganhos por dia e dentro do limite diário do MAS. Os pontos vêm ativados após a atualização e podem ser desligados em Configurações; as mudanças de afeto no jogo só acontecem pela conversa livre.

## Privacidade e custos

Após consentimento, o serviço remoto recebe a mensagem, histórico recente, lembranças, estado de afeto e resumo de atividades. Pode haver cobrança por uso. Revogue a autorização em Configurações. A memória fica em texto simples em bridge/memory.json, separada por serviço e URL. Apagar limpa todos os serviços desse arquivo após confirmação. O histórico do Ren’Py e registros externos permanecem. A IA pode errar. Evite informações sensíveis.

## Código-fonte

Use Python 3.10 ou posterior. Teste com `python -B -m unittest discover -s tests`. Execute configurar_api.bat para configurar, start_bridge.bat para iniciar ou teste_local.bat para uma demonstração fixa. sync.bat copia o script, o catálogo e a pasta ui. Instale PyInstaller e execute build_release.bat para empacotar.
