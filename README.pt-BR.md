# Conversa Livre 0.3.3 🌸

[Português](README.pt-BR.md) · [English](README.md) · [Español](README.es.md)

[Experimental Beta](https://github.com/Luuminakamura/ddlciamonika/releases/tag/v0.3.3) · [Android APK](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-Android-v0.3.3-release.apk) · [Windows ES](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-ES-v0.3.3.zip) · [Windows PT-BR](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-PT-BR-v0.3.3.zip) · [Windows EN](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-v0.3.3.zip) · [SHA-256](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/SHA256SUMS.txt)

## 🇧🇷 Português do Brasil

Boas-vindas à Beta! Comece com um café imaginário, planeje uma viagem ou escreva um poema a dois. Digite `/ajuda` ou abra `/central` para explorar as opções.

### Novidades desde a 0.2.6

- **Conversas e IA.** Groq e OpenRouter chegam ao lado de Gemini, OpenAI e APIs compatíveis, Grok, Aion Labs e Ollama. Melhoramos a troca de provedor, o tratamento de recusas e a leitura de JSON, Markdown, respostas incompletas e erros HTTP 400 do Gemini. Teste a conexão, ajuste modelo e tamanho da resposta e autorize a reserva quando a cota acabar.
- **Memórias e personalidade.** Em `/perfil`, escolha o estilo padrão, calmo, brincalhão ou poético. Em `/lembrancas`, aprove sugestões, corrija preferências, fixe fatos ou defina validade. Há 12 categorias e retomadas espontâneas opcionais de compromissos e projetos. A interpretação usa regras e pode errar.
- **Cartas, diário e bilhetes surpresa.** `/cartas` e `/diario` oferecem escrita local gratuita e IA opcional. O diário começa após ativação. Confira os dados antes do envio e revise a carta ou página antes de salvar. Use a central para bilhetes e frequência.
- **Tempo juntos.** `/encontros` oferece café, estrelas, filme, viagem imaginária e poemas compartilhados. São três escolhas por atividade. Salve os versos antes de sair. Há confirmação para descartar o rascunho, 17 expressões, pausas e contexto opcionais.
- **Jogos e estudo.** Experimente `/jogos`, adivinhação e escolhas, ou converse em `/estudo`, `/quiz` e `/historia`. Volte com `/normal`.
- **Arquivos e recordações.** Imagens, PDF e DOCX com prévia, além de texto, Markdown, JSON e CSV. Use `/arquivo`, `/ler` e `/remover`. Imagens exigem visão. `/guardar`, `/album`, `/historico` e `/regenerar` permitem revisitar conversas. As coleções grandes agora têm páginas.
- **Controle.** `/economia` mostra estimativas e limite diário. `/diagnostico` verifica a instalação. Use `/exportar`, `/importar` e `/desfazer` para cópias e recuperação. No Android, use o aplicativo para arquivos e backups. `/esquecer termo` remove registros relacionados. `/apagar` preserva limite e contador.

### Instalar e configurar

Faça backup do save e da memória. Despeça-se no jogo e feche a ponte antes de atualizar. DDLC e MAS são necessários e vêm separadamente.

1. **Windows 10+ de 64 bits e MAS 0.12.20.** Extraia o ZIP do idioma na pasta de DDLC que contém `game`. Confira `game/Submods/ConversaLivre`. Na subpasta `bridge`, execute `ConversaLivre.exe --setup` ou use as configurações de submods. Escolha um provedor e mantenha a ponte aberta. Para uma demonstração com falas fixas, feche a ponte e execute `Testar-Conversa.bat`.
2. **Android 8+ de 64 bits e MASL 3.0.2.** Instale o APK assinado sobre a versão compatível. Toque em **Instalar no MASL** ou **Reinstalar no MASL** e escolha a pasta `game`. Configure o provedor ou a demonstração, inicie a ponte e deixe o app aberto. Informe o código de oito dígitos se solicitado. Se a assinatura for incompatível, preserve os dados antes de qualquer desinstalação.

### Antes de conversar

A nuvem pode receber mensagens, contexto do jogo, lembranças e anexos. Pedidos, testes, regenerações e convites podem consumir crédito. O contador local não mede o saldo. No PC, a chave pode ficar em texto simples em `bridge/config.json`. Nunca a envie pelo chat. Proteja também os backups e o código de pareamento. A exclusão local não alcança exportações externas nem registros do provedor.

**Beta experimental.** Testes nativos dentro do MAS e MASL continuam pendentes. A IA pode inventar fatos. Filtros de privacidade e correções por palavras têm limites. F8 pode interromper a espera sem cancelar a cobrança. Baixe esta Beta manualmente. O atualizador consulta apenas a versão estável mais recente.

Para conversar localmente no PC, instale Ollama, execute `ollama pull llama3.2` e selecione Ollama. Para a nuvem, use uma chave da API do provedor. Abra a conversa livre no menu de fala do MAS.

[Changelog](CHANGELOG.pt-BR.md) · [Android](android/README.md) · [Development](DEVELOPMENT.md) · [Credits](CREDITS.md) · [License](LICENSE)
