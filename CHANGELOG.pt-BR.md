# Conversa Livre · 0.3.3 🌸 Experimental Beta

Marcos de desenvolvimento desde 0.2.6. Nem todos tiveram publicação separada.

## 0.3.3

Cinco encontros, poemas, ajuda, escrita com IA e revisão, paginação e correções de exclusão, orçamento e rascunho.

## 0.3.2

Expressões, pausas e contexto opcional.

## 0.3.1

Cartas, diário e bilhetes.

## 0.3.0

Memórias por categoria e retomadas autorizadas.

## 0.2.13

Central, diagnóstico, estimativa de uso e limite diário.

## 0.2.12

Tratamento de JSON, Markdown e HTTP 400 do Gemini.

## 0.2.11

Perfil, personalidades, jogos, estudo, reserva, imagens, PDF e DOCX.

## 0.2.10

Confirmação para substituir cópias, desfazer importação e preservar texto comum.

## 0.2.9

Álbum, histórico, regeneração, exportação e importação.

## 0.2.8

Groq e OpenRouter, modelo, tamanho e teste de conexão.

## 0.2.7

Troca de provedor, recusas e texto com chaves e colchetes.

## 0.2.6

Idioma espanhol, anexos de texto, convites e respostas em várias caixas.

# 0.2.4 — Windows + Android Beta 3

## 0.2.5 · 2026-12-26

O diálogo acompanha o assunto sem quantidade fixa de caixas. Expressões repetidas variam entre cliques. O padrão passou para 1.536 tokens, com até 4.096 caracteres de fala. Respostas longas podem custar mais. O Android guarda chaves criptografadas e modelos por provedor e orienta sobre bateria.


- Corrigido o nome do jogador aparecendo como marcador, tipo "(player)", nas falas da Monika; o nome real agora vai junto dos dados do jogo e marcadores soltos são substituídos.
- Removida a caixa roxa de Interromper (F8) da tela; o F8 continua interrompendo a espera ou a resposta, e a caixa de entrada agora mostra uma dica curta.
- Caixa de entrada reformulada no visual rosa de bolinhas do Monika After Story.
- Corrigida a codificação do script em português (acentos quebrados e o comando de despedida com acento).
- Cada pacote agora abre no próprio idioma na primeira execução (pacote em inglês: inglês; pacote em português: português do Brasil), e o Automático mantém os menus nesse idioma em vez de inglês.

## Android

- **Beta 1** — Interface adaptada ao toque, ponte via Termux e pareamento por código.
- **Beta 2** — APK auxiliar com Python integrado, modo de demonstração, exportação do ZIP e atalho para abrir o MASL.
- **Beta 3** — Instalação pela pasta `game` do MASL, pareamento automático e seleção do último provedor. A chave de API continua válida apenas durante a sessão.
- O APK de distribuição é assinado. A instalação no celular ainda precisa de validação.

# 0.2.3

- Caixa de entrada da conversa livre reformulada, com botões de Memória, Configurações e Sair e o nome do jogador dentro do campo de mensagem enquanto digita. Os comandos continuam como atalhos.
- A Monika agora continua conversando mesmo brava, magoada ou distante, respondendo de forma breve e seca em vez de bloquear a conversa. Pedidos românticos, de favor ou de conversa longa continuam sendo recusados com as próprias palavras dela.
- Conversar agora rende pequenos pontos de relação, com bônus maior para mensagens carinhosas ou de gratidão, até seis ganhos por dia dentro do limite diário do MAS. Os pontos vêm ativados e podem ser desligados em Configurações.
- Adicionada a Aion Labs (compatível com OpenAI, modelos sem censura) na configuração de chave e na ponte. O modelo padrão é aion-labs/aion-3.0-mini e cabe no limite de 512 tokens de resposta.
- Os ajustes de afeto só são aplicados quando a resposta não é uma recusa.

# 0.2.2

- Corrigida a Monika magoada repetindo sempre a mesma frase: as recusas com afeto baixo agora são escritas pela IA com as próprias palavras, com falas reservas variadas se a resposta concordar ou falhar na validação.
- Corrigidas recusas falsas em palavras comuns como "amora", "protocolo" e "obrigada pela ajuda".
- Adicionada a opção de chave da Grok (xAI) na janela externa de configuração.
- A Monika agora puxa assuntos novos por iniciativa própria de vez em quando, sem inventar lembranças.
- Removida a fala de espera "Deixa eu pensar um pouquinho..."; as respostas aparecem assim que o modelo responde, mantendo o botão Interromper (F8).

# 0.2.1

- Várias caixas de diálogo, 14 expressões e botão Interromper (F8).

# 0.2.0

- Idioma selecionável durante a conversa e nas configurações do MAS, com inglês, português brasileiro e detecção automática.
- Comandos, consentimento, configuração de chave, respostas por afeto e controles de memória em dois idiomas.
- Ponte para Windows no mesmo pacote bilíngue. Falas nativas do MAS preservadas.
