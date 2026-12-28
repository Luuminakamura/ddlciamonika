# Conversa Livre 0.3.3 🌸

[Português](README.pt-BR.md) · [English](README.md) · [Español](README.es.md)

[Experimental Beta](https://github.com/Luuminakamura/ddlciamonika/releases/tag/v0.3.3) · [Android APK](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-Android-v0.3.3-release.apk) · [Windows ES](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-ES-v0.3.3.zip) · [Windows PT-BR](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-PT-BR-v0.3.3.zip) · [Windows EN](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/ConversaLivre-v0.3.3.zip) · [SHA-256](https://github.com/Luuminakamura/ddlciamonika/releases/download/v0.3.3/SHA256SUMS.txt)

## 🇪🇸 Español

¡Te damos la bienvenida a la beta! Comparte un café imaginario, planea un viaje o escribe un poema a dos voces. Escribe `/ayuda` o abre `/centro` para empezar.

### Novedades desde la 0.2.6

- **Conversación e IA.** Groq y OpenRouter se suman a Gemini, OpenAI y API compatibles, Grok, Aion Labs y Ollama. Mejoramos el cambio de proveedor, las negativas y el manejo de JSON, Markdown, respuestas incompletas y errores HTTP 400 de Gemini. Prueba la conexión, ajusta el modelo y la longitud y autoriza un proveedor de reserva si se agota la cuota.
- **Recuerdos y personalidad.** Elige el estilo predeterminado, tranquilo, juguetón o poético en `/perfil`. En `/recuerdos`, aprueba sugerencias, corrige preferencias, fija datos o define su caducidad. Hay 12 categorías y seguimiento espontáneo opcional de planes y proyectos. Las reglas pueden interpretar mal el contexto.
- **Cartas, diario y notas sorpresa.** `/cartas` y `/diario` ofrecen escritura local gratuita e IA opcional. El diario requiere activación. Revisa los datos antes de enviarlos y el borrador antes de guardar la carta o página. El centro permite ajustar la frecuencia de notas.
- **Tiempo juntos.** `/encuentros` ofrece café, estrellas, cine, viaje imaginario y poemas compartidos. Cada actividad tiene tres decisiones. Guarda los versos antes de salir. Descartar el borrador requiere confirmación. Hay 17 expresiones, pausas y contexto opcionales.
- **Juegos y estudio.** Prueba adivinanzas y elecciones con `/juegos`, o activa `/estudio`, `/quiz` o `/historia`. Vuelve con `/normal`.
- **Archivos y momentos.** Vista previa de imágenes, PDF y DOCX, además de texto, Markdown, JSON y CSV. Usa `/archivo`, `/leer` y `/quitar`. Las imágenes requieren visión. Usa `/guardar`, `/album`, `/historial` y `/regenerar` para volver a conversaciones anteriores. Las colecciones grandes tienen páginas.
- **Controles.** `/ahorro` muestra estimaciones y el límite diario. `/diagnostico` revisa la instalación. Usa `/exportar`, `/importar` y `/deshacer` para copias y recuperación. En Android, usa la aplicación para archivos y copias. `/olvidar término` elimina registros relacionados. `/borrar` conserva el límite y el contador.

### Instalación y configuración

Guarda una copia de la partida y la memoria. Despídete en el juego y cierra el puente antes de actualizar. DDLC y MAS se necesitan por separado.

1. **Windows 10+ de 64 bits con MAS 0.12.20.** Extrae el ZIP del idioma en la carpeta de DDLC que contiene `game`. Comprueba `game/Submods/ConversaLivre`. Ejecuta `ConversaLivre.exe --setup` en la subcarpeta `bridge` o usa los ajustes de submods. Elige un proveedor y mantén el puente abierto. Para una demo con respuestas fijas, cierra el puente y ejecuta `Testar-Conversa.bat`.
2. **Android 8+ de 64 bits con MASL 3.0.2.** Instala el APK firmado sobre la versión compatible. Pulsa **Instalar no MASL** o **Reinstalar no MASL** y selecciona la carpeta `game`. Configura el proveedor o la demo, inicia el puente y deja la aplicación abierta. Introduce el código de ocho dígitos si se solicita. Si las firmas no coinciden, protege tus datos antes de desinstalar.

### Antes de conversar

La nube puede recibir mensajes, contexto del juego, recuerdos y adjuntos. Las peticiones, pruebas, regeneraciones e invitaciones pueden consumir crédito. El contador local no muestra el saldo. En Windows la clave puede guardarse en texto plano en `bridge/config.json`. Nunca pegues claves en el chat. Protege las copias y el código de vinculación. Borrar datos locales no elimina copias externas ni registros del proveedor.

**Beta experimental.** Las pruebas nativas dentro de MAS y MASL siguen pendientes. La IA puede inventar hechos. Los filtros de privacidad y las correcciones por palabras tienen límites. F8 puede interrumpir la espera mientras la petición sigue generando costes. Descarga esta beta manualmente. El actualizador solo consulta la última versión estable.

Para conversar localmente en Windows, instala Ollama, ejecuta `ollama pull llama3.2` y elige Ollama. Para la nube usa una clave API del proveedor. Abre la conversación libre en el menú de diálogo de MAS.

[Changelog](CHANGELOG.es.md) · [Android](android/README.md) · [Development](DEVELOPMENT.md) · [Credits](CREDITS.md) · [License](LICENSE)
