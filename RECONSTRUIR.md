> O APK final da segunda rodada foi assinado e verificado com o certificado original. O script de construção gera um intermediário sem assinatura. A etapa de assinatura exige a chave privada mantida à parte.

# Reconstrução da candidata 0.3.3

Execute os comandos na raiz do repositório. A pasta irmã `bases` precisa conter o ZIP Windows em inglês e o APK original assinado da 0.2.11. Os insumos privados não acompanham este repositório. Os testes das fontes podem ser executados sem eles.

## Ambiente

- Para gerar os quatro pacotes, instale CPython 3.14 x64. O empacotador usa somente a biblioteca padrão. Foi testado em Linux com 3.14.10. Use um interpretador confiável, sem otimização. Não substitua as bases por variantes não verificadas. O script valida seus hashes antes de trabalhar.
- Para desenvolver a ponte em código-fonte, use Python 3.12 com Tk, Pillow e pypdf. O ZIP inclui o runtime do Windows, portanto jogadores não precisam instalar Python. Para testar o APK extraído, use CPython 3.11 com typed-ast 1.5.5.
- Somente em arquivos locais confiáveis. A verificação executa módulos do pacote.

```sh
python3.14 -B build_release.py ../bases
python3.12 -B -m unittest discover -s tests
python3.12 -B verify_update.py ../bases
for file in dist/*.zip; do python3.14 -B verify_release.py "$file" || exit 1; done
python3.11 -B verify_release.py dist/ConversaLivre-Android-v0.3.3-release.apk
zipalign -c -p 4 dist/ConversaLivre-Android-v0.3.3-release.apk
aapt dump badging dist/ConversaLivre-Android-v0.3.3-release.apk
```

Em Linux sem tela, prefixe os comandos de unittest e verificação de ZIP com `xvfb-run -a`. Para o ensaio HTTP use uma cópia descartável de cada ZIP. Extraia, execute `ConversaLivre.exe --demo pt-BR` e no diretório do código rode `python -B verify_release.py wine`. Esse teste altera o diário e o histórico da demonstração. Nunca execute contra uma ponte pessoal. Feche a demo antes de passar à próxima distribuição.

## Como funciona a montagem

- `bridge/` contém a ponte e menus. `submod/ConversaLivre` e `android/ConversaLivre` contêm os clientes. `android/mobile.py` e `android/apk/session.py` fazem a integração com o app.
- Windows usa o bootloader e os componentes de runtime do PyInstaller fornecidos. O script compila os módulos do projeto no arquivo PYZ e atualiza seu índice. O launcher original é conservado. Alterar o launcher, acrescentar dependências nativas ou trocar a versão do Python requer refazer a base. O configurador foi adaptado dos fontes anteriores.
- Android usa o manifesto binário, recursos, ícone e bibliotecas do aplicativo fornecido. O script atualiza o cliente, módulos Python, índice Chaquopy, versão do manifesto e identificação visual no DEX, recalcula os campos de integridade e gera um APK sem assinatura. Os dados descompactados das bibliotecas nativas começam em offsets múltiplos de 16384. Isso não testa a compatibilidade interna de cada biblioteca com kernels de páginas de 16 KiB.
- `android/recovered` contém em Smali as 55 classes do aplicativo recuperadas dos dois DEX. Para alterações nessa camada, instale Java e Smali/Baksmali 2.5.2. Defina `SMALI_CP` com o classpath dos JARs e dependências e use `python3.14 -B build_release.py ../bases --rebuild-dex`. A montagem alternativa foi verificada com aapt e zipalign. A distribuição entregue usa a rota padrão. O código Java legado em `android/apk/src` é referência histórica incompleta. O Gradle e os scripts Termux históricos não são a rota para reproduzir esta versão.
- A reconstrução depende das bases externas. Não constitui um build independente de todos os binários originais. Datas de cabeçalhos ZIP podem mudar entre compilações.

## Assinar a atualização

O APK intermediário em dist ainda está sem assinatura. O publicado já foi assinado. Mantenha o original em local seguro. No computador que guarda a chave de lançamento, use o apksigner do Android SDK, digitando as senhas só nos prompts locais. Use o alias real se diferir do informado.

```sh
apksigner sign --ks /caminho/privado/original.p12 --ks-type PKCS12 --ks-key-alias conversalivre --out assinado.apk dist/ConversaLivre-Android-v0.3.3-release.apk
apksigner verify --verbose --print-certs assinado.apk
apksigner verify --print-certs ../bases/ConversaLivre-Android-v0.2.11-release.apk
```

Compare os certificados antes de atualizar. Não desinstale o aplicativo para contornar incompatibilidade de assinatura. Renomeie a cópia assinada para o nome de distribuição em pasta separada. Gere hashes novos depois de assinar. O manifesto da Beta cobre os quatro pacotes finais.
