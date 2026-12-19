# Conversa Livre 0.2.2

[Baixar v0.2.2 para Windows](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.2.2/ConversaLivre-v0.2.2.zip) · [English](README.md)

Cada mensagem usa uma requisição. A Monika pode responder em uma ou várias caixas, com uma expressão por fala. Clique ou pressione Enter para avançar. Interromper ou F8 volta à digitação durante a espera ou a resposta. Um pedido já enviado ainda pode ser cobrado e salvo. Feche a ponte real e execute Testar-Conversa.bat na pasta do submod para testar três falas sem chave.

Submod bilíngue não oficial para DDLC com Monika After Story 0.12.20 no Windows 10 ou posterior de 64 bits. As falas nativas do MAS continuam em inglês. Instale o DDLC e o MAS separadamente.

## Instalação

1. Despeça-se da Monika. Extraia o ZIP inteiro na pasta do DDLC que contém game. Confira se game/Submods/ConversaLivre contém conversa_livre.rpy, texts.json e bridge. O pacote já inclui o Python.
2. Abra Configurações → Submods → Conversa Livre. Selecione Português (BR) e clique em Configurar chave de API. Também pode executar `ConversaLivre.exe --setup pt-BR` no terminal da pasta bridge. Obtenha a chave no [Gemini](https://aistudio.google.com/apikey), na [OpenAI](https://platform.openai.com/api-keys) ou na [Grok (xAI)](https://console.x.ai/). A Grok usa grok-4.3 por padrão. Cole no campo mascarado e clique em Salvar e iniciar. Nunca cole a chave na conversa. Ela fica em texto simples em bridge/config.json. Mantenha o arquivo privado.
3. Deixe a janela da ponte aberta. Nas próximas visitas, execute ConversaLivre.exe ou use Iniciar ponte. Só uma ponte pode usar 127.0.0.1 na porta 8765. Para encerrar, pressione Ctrl+C. Se a porta estiver ocupada, feche a ponte anterior e abra a nova. Ao migrar do código-fonte, mantenha os arquivos privados separados dos pacotes distribuídos.
4. Para uso local, instale o Ollama, execute `ollama pull llama3.2` e abra a ponte sem config.json. Para personalizar, copie config.example.json para config.json. No llama.cpp use openai-compat, http://127.0.0.1:8080/v1 e o modelo carregado. Remova quick do arquivo antes de trocar de serviço manualmente. Reinicie a ponte após editar o arquivo.

## Conversa

Abra Talk → Free chat. Em /config ou no painel de submods, use Language / Idioma. O padrão é English. Português (BR) ativa o português brasileiro. Automático mantém os menus em inglês e estima o idioma de cada mensagem. Frases curtas ou misturadas podem confundir a detecção. A troca vale na hora. Memórias e mensagens antigas mantêm o texto original.

Use /memoria, /esquecer jazz, /apagar e /sair ou /memory, /forget jazz, /reset e /exit. O comando /config é comum. Adeus inicia a despedida oficial. A conversa respeita o afeto do MAS. Com afeto baixo, a Monika recusa pedidos românticos ou cansativos com as próprias palavras e pode variar as respostas. De vez em quando ela puxa um assunto novo por iniciativa própria, sem inventar lembranças. Ajustes são opcionais, desligados por padrão e limitados a dois pedidos de 0,1 ao dia.

## Privacidade e custos

Após consentimento, o serviço remoto recebe a mensagem, histórico recente, lembranças, estado de afeto e resumo de atividades. Pode haver cobrança por uso. Revogue a autorização em /config. A memória fica em texto simples em bridge/memory.json, separada por serviço e URL. Apagar limpa todos os serviços desse arquivo após confirmação. O histórico do Ren’Py e registros externos permanecem. A IA pode errar. Evite informações sensíveis.

## Código-fonte

Use Python 3.10 ou posterior. Teste com `python -B -m unittest discover -s tests`. Execute configurar_api.bat para configurar, start_bridge.bat para iniciar ou teste_local.bat para uma demonstração fixa. sync.bat copia o script e o catálogo. Instale PyInstaller e execute build_release.bat para empacotar.
