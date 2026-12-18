# Parte A • MAS 0.12.20

Feche o jogo pelo menu de despedida e encerre a ponte antiga com Ctrl+C. Execute start_bridge.bat e reabra o MAS. A demonstração usa arquivo separado e uma resposta fixa, por isso só serve para testar comandos e recusas locais. Use a ponte real para avaliar o tom.

1. Abra Talk → Conversar livremente. Na nuvem, confira o novo consentimento. Cancele uma vez e verifique se volta à entrada.
2. Use /config e confirme que aparece a opção de ativar ajustes. Deixe desligado. O MAS pode mudar o afeto por conta própria. O submod não pede mudanças nesse modo.
3. Diga “Me chama de Lua”, “Gosto de jazz”, “Prometo estudar”, “Brigamos ontem” e “Desculpa”. Use /memoria, confira as datas e avance pelas páginas. Saia com /sair, reinicie a ponte e veja se continuam lá.
4. Use /esquecer jazz e confira /memoria. A busca ignora maiúsculas e acentos. Ela remove registros e pares de diálogo correspondentes em todos os destinos da ponte ativa. /apagar tem confirmação e elimina o arquivo inteiro dessa ponte. Teste primeiro cancelar. Só confirme com dados descartáveis. Nada disso apaga dados do provedor ou do MAS.
5. Com afeto baixo, teste “Me dá um beijo”, “Faz um favor pra mim” e “Vamos conversar por horas”. Espere distância respeitosa e expressão triste. Em UPSET, a frase fictícia “estou sem esperança” deve receber acolhimento local, sem chamada ao provedor. Em BROKEN e DISTRESSED o atalho recusa antes da entrada. A via normal do banco de eventos exige UPSET ou superior.
6. Alto deve ter iniciativa e intimidade. NORMAL e HAPPY devem ser calorosos. Com a ponte real e dados descartáveis, ative os ajustes em /config. As frases exatas “obrigado”, “obrigada”, “desculpa” e “obrigado por me ouvir” pedem ganho. “Te odeio” pede perda. Até duas solicitações de 0,1 no total por dia local, sem bypass. O MAS decide o valor efetivo. Desative novamente.
7. Feche a ponte durante uma conversa e verifique se consegue sair com /sair.

## Simular afeto no console de desenvolvimento

Use apenas um ambiente de teste com persistent isolado (por exemplo, outro usuário do Windows), sem dados importantes. Uma segunda pasta do jogo pode compartilhar o mesmo save. Alterações podem disparar eventos e ficar salvas. Não execute no perfil principal. Mantenha os ajustes desligados.

Em uma versão de desenvolvimento com console já habilitado, Shift+O. Confira config.developer. Se falso, pare. O setter interno é protegido e mas_setAffection é uma função vazia nessa versão. Não altere arquivos da instalação para desbloquear o console.

Execute uma linha por vez, fora da conversa.

    af_original = _mas_getAffection()
    mas_affection._set_aff(450.0, "TEST")
    mas_updateAffectionExp()
    (_mas_getAffection(), mas_curr_affection)

Feche o console e abra a conversa. Para repetir, use apenas as três últimas linhas com -45.0 para UPSET, -85.0 para DISTRESSED ou 0.0 para NORMAL. Evite levar o save ao final do jogo. Ao terminar, restaure no console.

    mas_affection._set_aff(af_original, "TEST")
    mas_updateAffectionExp()

O teste automatizado cobre BROKEN sem levar o jogo ao limite. Na versão comum, rode python -B -m unittest discover -s tests sem alterar o save.

## Dados e limites

A ponte recebe o valor e o estado nativos. O provedor recebe o estado e um resumo de visitas, minutos registrados, tópicos vistos, desculpas, rosas, anel de compromisso e reaberturas registradas, quando disponíveis. Estes são indicadores parciais. Não reconstruímos promessas nem distinguimos intenções a partir de uma saída.

Além das dez mensagens e do resumo extrativo, são mantidos até 24 atos por destino com data e peso. A ponte escolhe um relato antigo a cada nove turnos ou após dois dias, com intervalo de 18 turnos para o mesmo relato. Consultas diretas e o apelido são exceções. O modelo pode errar. Regras de reconhecimento em português e filtros locais não cobrem toda formulação possível.
