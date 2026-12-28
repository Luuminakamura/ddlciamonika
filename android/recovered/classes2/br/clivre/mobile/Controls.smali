.class public final Lbr/clivre/mobile/Controls;
.super Ljava/lang/Object;
.source "Controls.java"


# static fields
.field private static volatile app:Landroid/content/Context;

.field private static final lang:[Ljava/lang/String;

.field private static final modes:[Ljava/lang/String;

.field private static final words:[[Ljava/lang/String;


# direct methods
.method static constructor <clinit>()V
    .registers 9

    .line 8
    const-string v0, "medium"

    const-string v1, "long"

    const-string v2, "short"

    filled-new-array {v2, v0, v1}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lbr/clivre/mobile/Controls;->modes:[Ljava/lang/String;

    .line 9
    const-string v0, "en"

    const-string v1, "es"

    const-string v2, "pt-BR"

    filled-new-array {v2, v0, v1}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lbr/clivre/mobile/Controls;->lang:[Ljava/lang/String;

    .line 10
    nop

    .line 11
    const-string v6, "Enviar s\u00f3 uma mensagem de teste pela ponte ativa? Pode gastar cota."

    const-string v7, "Testando\u2026"

    const-string v1, "Respostas curtas"

    const-string v2, "Respostas m\u00e9dias"

    const-string v3, "Respostas longas"

    const-string v4, "Testar conex\u00e3o"

    const-string v5, "Inicie a ponte com o provedor desejado e tente novamente."

    filled-new-array/range {v1 .. v7}, [Ljava/lang/String;

    move-result-object v0

    .line 12
    const-string v6, "Send only a test message through the active bridge? It may use quota."

    const-string v7, "Testing\u2026"

    const-string v1, "Short replies"

    const-string v2, "Medium replies"

    const-string v3, "Long replies"

    const-string v4, "Test connection"

    const-string v5, "Start the bridge with the desired provider and try again."

    filled-new-array/range {v1 .. v7}, [Ljava/lang/String;

    move-result-object v1

    .line 13
    const-string v7, "\u00bfEnviar solo una prueba por el puente activo? Puede consumir cuota."

    const-string v8, "Probando\u2026"

    const-string v2, "Respuestas cortas"

    const-string v3, "Respuestas medias"

    const-string v4, "Respuestas largas"

    const-string v5, "Probar conexi\u00f3n"

    const-string v6, "Inicia el puente con el proveedor deseado e int\u00e9ntalo de nuevo."

    filled-new-array/range {v2 .. v8}, [Ljava/lang/String;

    move-result-object v2

    filled-new-array {v0, v1, v2}, [[Ljava/lang/String;

    move-result-object v0

    .line 10
    sput-object v0, Lbr/clivre/mobile/Controls;->words:[[Ljava/lang/String;

    .line 26
    return-void
.end method

.method public constructor <init>()V
    .registers 1

    .line 7
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static add(Landroid/app/Activity;Landroid/widget/LinearLayout;)V
    .registers 12

    .line 34
    invoke-virtual {p0}, Landroid/app/Activity;->getApplicationContext()Landroid/content/Context;

    move-result-object v0

    sput-object v0, Lbr/clivre/mobile/Controls;->app:Landroid/content/Context;

    .line 35
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v0

    .line 36
    const-string v1, "es"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    const/4 v2, 0x1

    const/4 v3, 0x0

    if-eqz v1, :cond_1a

    const/4 v0, 0x2

    goto :goto_25

    :cond_1a
    const-string v1, "en"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_24

    move v0, v2

    goto :goto_25

    :cond_24
    move v0, v3

    .line 37
    :goto_25
    sget-object v1, Lbr/clivre/mobile/Controls;->words:[[Ljava/lang/String;

    aget-object v1, v1, v0

    .line 38
    const-string v4, "cl"

    invoke-virtual {p0, v4, v3}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v4

    .line 39
    new-instance v5, Landroid/widget/Spinner;

    invoke-direct {v5, p0}, Landroid/widget/Spinner;-><init>(Landroid/content/Context;)V

    .line 40
    new-instance v6, Landroid/widget/ArrayAdapter;

    const/4 v7, 0x3

    invoke-static {v1, v7}, Ljava/util/Arrays;->copyOf([Ljava/lang/Object;I)[Ljava/lang/Object;

    move-result-object v8

    check-cast v8, [Ljava/lang/String;

    const v9, 0x1090009

    invoke-direct {v6, p0, v9, v8}, Landroid/widget/ArrayAdapter;-><init>(Landroid/content/Context;I[Ljava/lang/Object;)V

    invoke-virtual {v5, v6}, Landroid/widget/Spinner;->setAdapter(Landroid/widget/SpinnerAdapter;)V

    .line 41
    const-string v6, "replyLength"

    invoke-interface {v4, v6, v2}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v2

    invoke-virtual {v5, v2}, Landroid/widget/Spinner;->setSelection(I)V

    .line 42
    new-instance v2, Lbr/clivre/mobile/Controls$1;

    invoke-direct {v2, v4}, Lbr/clivre/mobile/Controls$1;-><init>(Landroid/content/SharedPreferences;)V

    invoke-virtual {v5, v2}, Landroid/widget/Spinner;->setOnItemSelectedListener(Landroid/widget/AdapterView$OnItemSelectedListener;)V

    .line 48
    invoke-virtual {p1, v5}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 49
    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->backups(Landroid/app/Activity;Landroid/widget/LinearLayout;)V

    .line 50
    new-instance v2, Landroid/widget/TextView;

    invoke-direct {v2, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    .line 51
    nop

    .line 52
    nop

    .line 53
    nop

    .line 54
    const-string v4, "OpenRouter \u00b7 openrouter/free elige modelos gratuitos. Hay l\u00edmites de uso y los modelos pueden cambiar."

    const-string v5, "OpenRouter \u00b7 openrouter/free escolhe modelos gratuitos. H\u00e1 limites de uso e os modelos podem mudar."

    const-string v6, "OpenRouter \u00b7 openrouter/free selects free models. Usage limits apply and models may change."

    filled-new-array {v5, v6, v4}, [Ljava/lang/String;

    move-result-object v4

    aget-object v4, v4, v0

    .line 51
    invoke-virtual {v2, v4}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    .line 55
    invoke-virtual {p1, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 56
    new-instance v2, Landroid/widget/Button;

    invoke-direct {v2, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V

    .line 57
    aget-object v4, v1, v7

    invoke-virtual {v2, v4}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v2, v3}, Landroid/widget/Button;->setAllCaps(Z)V

    invoke-virtual {p1, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 58
    new-instance p1, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;

    invoke-direct {p1, v0, p0, v1, v2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;-><init>(ILandroid/app/Activity;[Ljava/lang/String;Landroid/widget/Button;)V

    invoke-virtual {v2, p1}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    .line 74
    return-void
.end method

.method private static asset(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;
    .registers 6
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/lang/Exception;
        }
    .end annotation

    .line 136
    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v0

    const-string v1, "session"

    invoke-virtual {v0, v1}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    sget-object v1, Lbr/clivre/mobile/Controls;->lang:[Ljava/lang/String;

    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result v2

    aget-object v1, v1, v2

    filled-new-array {v1, p0, p1, p2}, [Ljava/lang/Object;

    move-result-object p0

    const-string p1, "asset"

    invoke-virtual {v0, p1, p0}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p0

    .line 137
    new-instance p1, Lorg/json/JSONObject;

    invoke-direct {p1, p0}, Lorg/json/JSONObject;-><init>(Ljava/lang/String;)V

    return-object p1
.end method

.method private static backups(Landroid/app/Activity;Landroid/widget/LinearLayout;)V
    .registers 7

    .line 123
    const/4 v0, 0x0

    move v1, v0

    :goto_2
    const/4 v2, 0x2

    if-lt v1, v2, :cond_6

    .line 134
    return-void

    .line 124
    :cond_6
    add-int/lit8 v2, v1, 0x5b

    .line 125
    new-instance v3, Landroid/widget/Button;

    invoke-direct {v3, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V

    .line 126
    invoke-static {}, Lbr/clivre/mobile/Controls;->labels()[Ljava/lang/String;

    move-result-object v4

    aget-object v4, v4, v1

    invoke-virtual {v3, v4}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v3, v0}, Landroid/widget/Button;->setAllCaps(Z)V

    invoke-virtual {p1, v3}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 127
    new-instance v4, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda5;

    invoke-direct {v4, p0, v2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda5;-><init>(Landroid/app/Activity;I)V

    invoke-virtual {v3, v4}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    .line 123
    add-int/lit8 v1, v1, 0x1

    goto :goto_2
.end method

.method private static call(ILjava/lang/String;)Ljava/lang/String;
    .registers 5

    .line 22
    :try_start_0
    invoke-static {}, Lcom/chaquo/python/Python;->isStarted()Z

    move-result v0

    if-eqz v0, :cond_24

    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v0

    const-string v1, "session"

    invoke-virtual {v0, v1}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    const-string v1, "connection"

    sget-object v2, Lbr/clivre/mobile/Controls;->lang:[Ljava/lang/String;

    aget-object p0, v2, p0

    filled-new-array {p0, p1}, [Ljava/lang/Object;

    move-result-object p0

    invoke-virtual {v0, v1, p0}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p0
    :try_end_22
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_22} :catch_23

    return-object p0

    .line 23
    :catch_23
    move-exception p0

    .line 24
    :cond_24
    const-string p0, ""

    return-object p0
.end method

.method public static confirm(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;)Landroid/view/View$OnClickListener;
    .registers 5

    .line 80
    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;

    invoke-direct {v0, p0, p1, p2, p3}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;-><init>(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;)V

    return-object v0
.end method

.method private static done(Landroid/app/Activity;Z)V
    .registers 3

    .line 111
    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda13;

    invoke-direct {v0, p0, p1}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda13;-><init>(Landroid/app/Activity;Z)V

    invoke-virtual {p0, v0}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 112
    return-void
.end method

.method private static labels()[Ljava/lang/String;
    .registers 8

    .line 98
    nop

    .line 99
    const-string v4, "Conclu\u00eddo."

    const-string v5, "Falha. Confira o arquivo e inicie a ponte antes de transferir."

    const-string v0, "Exportar dados"

    const-string v1, "Importar dados"

    const-string v2, "A c\u00f3pia inclui conversas, mem\u00f3ria e \u00e1lbum de todos os provedores deste modo, em texto simples. Escolha um local privado."

    const-string v3, "C\u00f3pia validada. Substituir mem\u00f3ria, \u00e1lbum e hist\u00f3rico deste modo? Os dados atuais ser\u00e3o salvos localmente. Use /desfazer para recuper\u00e1-los."

    filled-new-array/range {v0 .. v5}, [Ljava/lang/String;

    move-result-object v0

    .line 100
    const-string v5, "Done."

    const-string v6, "Failed. Check the file and start the bridge before transferring."

    const-string v1, "Export data"

    const-string v2, "Import data"

    const-string v3, "This plain-text backup includes chats, memory and moments for all providers in this mode. Choose a private location."

    const-string v4, "Backup validated. Replace all memory, moments and history for this mode? The current data will be saved locally. Use /undo to recover it."

    filled-new-array/range {v1 .. v6}, [Ljava/lang/String;

    move-result-object v1

    .line 101
    const-string v6, "Listo."

    const-string v7, "Error. Revisa el archivo e inicia el puente antes de transferir."

    const-string v2, "Exportar datos"

    const-string v3, "Importar datos"

    const-string v4, "La copia incluye chats, memoria y \u00e1lbum de todos los proveedores de este modo en texto plano. Elige una ubicaci\u00f3n privada."

    const-string v5, "Copia validada. \u00bfSustituir memoria, \u00e1lbum e historial de este modo? Los datos actuales se guardar\u00e1n localmente. Usa /deshacer para recuperarlos."

    filled-new-array/range {v2 .. v7}, [Ljava/lang/String;

    move-result-object v2

    filled-new-array {v0, v1, v2}, [[Ljava/lang/String;

    move-result-object v0

    .line 102
    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result v1

    .line 98
    aget-object v0, v0, v1

    return-object v0
.end method

.method static synthetic lambda$0(ILandroid/app/Activity;[Ljava/lang/String;Landroid/widget/Button;Landroid/view/View;)V
    .registers 13

    .line 59
    const-string p4, ""

    invoke-static {p0, p4}, Lbr/clivre/mobile/Controls;->call(ILjava/lang/String;)Ljava/lang/String;

    move-result-object p4

    const-string v0, "[|]"

    const/4 v1, 0x2

    invoke-virtual {p4, v0, v1}, Ljava/lang/String;->split(Ljava/lang/String;I)[Ljava/lang/String;

    move-result-object v6

    .line 60
    array-length p4, v6

    const/4 v0, 0x1

    if-eq p4, v1, :cond_1c

    const/4 p0, 0x4

    aget-object p0, p2, p0

    invoke-static {p1, p0, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p0

    invoke-virtual {p0}, Landroid/widget/Toast;->show()V

    return-void

    .line 61
    :cond_1c
    new-instance p4, Landroid/app/AlertDialog$Builder;

    invoke-direct {p4, p1}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    new-instance v1, Ljava/lang/StringBuilder;

    const/4 v2, 0x3

    aget-object v2, p2, v2

    invoke-static {v2}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v2

    invoke-direct {v1, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    const-string v2, " \u00b7 "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    aget-object v0, v6, v0

    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p4, v0}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p4

    const/4 v0, 0x5

    aget-object v0, p2, v0

    invoke-virtual {p4, v0}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p4

    .line 62
    const/high16 v0, 0x1040000

    const/4 v1, 0x0

    invoke-virtual {p4, v0, v1}, Landroid/app/AlertDialog$Builder;->setNegativeButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p4

    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;

    move-object v2, v0

    move-object v3, p3

    move-object v4, p2

    move v5, p0

    move-object v7, p1

    invoke-direct/range {v2 .. v7}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;-><init>(Landroid/widget/Button;[Ljava/lang/String;I[Ljava/lang/String;Landroid/app/Activity;)V

    const p0, 0x104000a

    invoke-virtual {p4, p0, v0}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    .line 72
    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    .line 73
    return-void
.end method

.method static synthetic lambda$1(Landroid/widget/Button;[Ljava/lang/String;I[Ljava/lang/String;Landroid/app/Activity;Landroid/content/DialogInterface;I)V
    .registers 13

    .line 63
    const/4 p5, 0x0

    invoke-virtual {p0, p5}, Landroid/widget/Button;->setEnabled(Z)V

    const/4 p5, 0x6

    aget-object p5, p1, p5

    invoke-virtual {p0, p5}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    .line 64
    new-instance p5, Ljava/lang/Thread;

    new-instance p6, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;

    move-object v0, p6

    move v1, p2

    move-object v2, p3

    move-object v3, p4

    move-object v4, p0

    move-object v5, p1

    invoke-direct/range {v0 .. v5}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;-><init>(I[Ljava/lang/String;Landroid/app/Activity;Landroid/widget/Button;[Ljava/lang/String;)V

    invoke-direct {p5, p6}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    .line 71
    invoke-virtual {p5}, Ljava/lang/Thread;->start()V

    .line 72
    return-void
.end method

.method static synthetic lambda$10(Landroid/app/Activity;Lorg/json/JSONObject;Landroid/graphics/Bitmap;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    .registers 12

    .line 177
    invoke-virtual {p0}, Landroid/app/Activity;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_96

    invoke-virtual {p0}, Landroid/app/Activity;->isDestroyed()Z

    move-result v0

    if-eqz v0, :cond_e

    goto/16 :goto_96

    .line 178
    :cond_e
    new-instance v0, Landroid/widget/ScrollView;

    invoke-direct {v0, p0}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V

    .line 179
    new-instance v1, Landroid/widget/LinearLayout;

    invoke-direct {v1, p0}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Landroid/widget/LinearLayout;->setOrientation(I)V

    const/16 v3, 0x28

    const/16 v4, 0x10

    invoke-virtual {v1, v3, v4, v3, v4}, Landroid/widget/LinearLayout;->setPadding(IIII)V

    .line 180
    new-instance v3, Landroid/widget/TextView;

    invoke-direct {v3, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    new-instance v4, Ljava/lang/StringBuilder;

    const-string v5, "warning"

    invoke-virtual {p1, v5}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v5

    invoke-static {v5}, Ljava/lang/String;->valueOf(Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v5

    invoke-direct {v4, v5}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    const-string v5, "\n"

    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v4

    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v3, v4}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v1, v3}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 181
    if-eqz p2, :cond_58

    new-instance v3, Landroid/widget/ImageView;

    invoke-direct {v3, p0}, Landroid/widget/ImageView;-><init>(Landroid/content/Context;)V

    invoke-virtual {v3, v2}, Landroid/widget/ImageView;->setAdjustViewBounds(Z)V

    invoke-virtual {v3, p2}, Landroid/widget/ImageView;->setImageBitmap(Landroid/graphics/Bitmap;)V

    invoke-virtual {v1, v3}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    goto :goto_69

    .line 182
    :cond_58
    new-instance p2, Landroid/widget/TextView;

    invoke-direct {p2, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    const-string v2, "text"

    invoke-virtual {p1, v2}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {p2, v2}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v1, p2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 183
    :goto_69
    invoke-virtual {v0, v1}, Landroid/widget/ScrollView;->addView(Landroid/view/View;)V

    .line 184
    new-instance p2, Landroid/app/AlertDialog$Builder;

    invoke-direct {p2, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    const-string v1, "title"

    invoke-virtual {p1, v1}, Lorg/json/JSONObject;->optString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p2, p1}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    invoke-virtual {p1, v0}, Landroid/app/AlertDialog$Builder;->setView(Landroid/view/View;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    .line 185
    const/high16 p2, 0x1040000

    const/4 v0, 0x0

    invoke-virtual {p1, p2, v0}, Landroid/app/AlertDialog$Builder;->setNegativeButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    new-instance p2, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda16;

    invoke-direct {p2, p3, p4, p0, p5}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda16;-><init>(Ljava/lang/String;Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;)V

    const p0, 0x104000a

    invoke-virtual {p1, p0, p2}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    .line 188
    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    .line 189
    return-void

    .line 177
    :cond_96
    :goto_96
    return-void
.end method

.method static synthetic lambda$11(Ljava/lang/String;Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;Landroid/content/DialogInterface;I)V
    .registers 6

    .line 185
    new-instance p4, Ljava/lang/Thread;

    new-instance p5, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda12;

    invoke-direct {p5, p0, p1, p2, p3}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda12;-><init>(Ljava/lang/String;Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;)V

    invoke-direct {p4, p5}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    .line 188
    invoke-virtual {p4}, Ljava/lang/Thread;->start()V

    return-void
.end method

.method static synthetic lambda$12(Ljava/lang/String;Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;)V
    .registers 5

    .line 186
    :try_start_0
    const-string v0, "yes"

    invoke-static {p0, p1, v0}, Lbr/clivre/mobile/Controls;->asset(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;

    move-result-object p0

    const-string p1, "notice"

    const-string v0, "error"

    invoke-virtual {p0, v0, p3}, Lorg/json/JSONObject;->optString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p0, p1, v0}, Lorg/json/JSONObject;->optString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    invoke-static {p2, p0}, Lbr/clivre/mobile/Controls;->notifyUser(Landroid/app/Activity;Ljava/lang/String;)V
    :try_end_15
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_15} :catch_16

    goto :goto_1a

    .line 187
    :catch_16
    move-exception p0

    invoke-static {p2, p3}, Lbr/clivre/mobile/Controls;->notifyUser(Landroid/app/Activity;Ljava/lang/String;)V

    .line 188
    :goto_1a
    return-void
.end method

.method static synthetic lambda$13(Landroid/app/Activity;Landroid/content/Intent;)V
    .registers 2

    .line 194
    invoke-virtual {p1}, Landroid/content/Intent;->getData()Landroid/net/Uri;

    move-result-object p1

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->previewAsset(Landroid/app/Activity;Landroid/net/Uri;)V

    return-void
.end method

.method static synthetic lambda$14(ILandroid/app/Activity;Landroid/net/Uri;)V
    .registers 10

    .line 203
    const/16 v0, 0x5b

    const/4 v1, 0x0

    const-string v2, ""

    const/4 v3, 0x0

    if-ne p0, v0, :cond_48

    .line 204
    :try_start_8
    const-string p0, "export"

    invoke-static {p0, v2, v2}, Lbr/clivre/mobile/Controls;->transfer(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0

    .line 205
    invoke-virtual {p0}, Ljava/lang/String;->isEmpty()Z

    move-result v0

    if-eqz v0, :cond_18

    invoke-static {p1, v3}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V
    :try_end_17
    .catch Ljava/lang/Exception; {:try_start_8 .. :try_end_17} :catch_ba

    return-void

    .line 206
    :cond_18
    :try_start_18
    invoke-virtual {p1}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v0

    const-string v2, "wt"

    invoke-virtual {v0, p2, v2}, Landroid/content/ContentResolver;->openOutputStream(Landroid/net/Uri;Ljava/lang/String;)Ljava/io/OutputStream;

    move-result-object p2
    :try_end_22
    .catchall {:try_start_18 .. :try_end_22} :catchall_3e

    .line 207
    :try_start_22
    const-string v0, "UTF-8"

    invoke-virtual {p0, v0}, Ljava/lang/String;->getBytes(Ljava/lang/String;)[B

    move-result-object p0

    invoke-virtual {p2, p0}, Ljava/io/OutputStream;->write([B)V
    :try_end_2b
    .catchall {:try_start_22 .. :try_end_2b} :catchall_36

    .line 208
    if-eqz p2, :cond_30

    :try_start_2d
    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V
    :try_end_30
    .catchall {:try_start_2d .. :try_end_30} :catchall_3e

    .line 209
    :cond_30
    const/4 p0, 0x1

    :try_start_31
    invoke-static {p1, p0}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V
    :try_end_34
    .catch Ljava/lang/Exception; {:try_start_31 .. :try_end_34} :catch_ba

    .line 210
    goto/16 :goto_be

    .line 208
    :catchall_36
    move-exception p0

    move-object v1, p0

    if-eqz p2, :cond_3d

    :try_start_3a
    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V

    :cond_3d
    throw v1
    :try_end_3e
    .catchall {:try_start_3a .. :try_end_3e} :catchall_3e

    :catchall_3e
    move-exception p0

    if-eqz v1, :cond_47

    if-eq v1, p0, :cond_46

    :try_start_43
    invoke-virtual {v1, p0}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_46
    move-object p0, v1

    :cond_47
    throw p0

    .line 211
    :cond_48
    new-instance p0, Ljava/io/ByteArrayOutputStream;

    invoke-direct {p0}, Ljava/io/ByteArrayOutputStream;-><init>()V
    :try_end_4d
    .catch Ljava/lang/Exception; {:try_start_43 .. :try_end_4d} :catch_ba

    .line 212
    :try_start_4d
    invoke-virtual {p1}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v0

    invoke-virtual {v0, p2}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;

    move-result-object p2
    :try_end_55
    .catchall {:try_start_4d .. :try_end_55} :catchall_b0

    .line 213
    const/16 v0, 0x4000

    :try_start_57
    new-array v0, v0, [B

    .line 215
    nop

    :goto_5a
    invoke-virtual {p2, v0}, Ljava/io/InputStream;->read([B)I

    move-result v4
    :try_end_5e
    .catchall {:try_start_57 .. :try_end_5e} :catchall_a8

    const/4 v5, -0x1

    if-ne v4, v5, :cond_95

    .line 219
    if-eqz p2, :cond_66

    :try_start_63
    invoke-virtual {p2}, Ljava/io/InputStream;->close()V
    :try_end_66
    .catchall {:try_start_63 .. :try_end_66} :catchall_b0

    .line 220
    :cond_66
    :try_start_66
    sget-object p2, Ljava/nio/charset/StandardCharsets;->UTF_8:Ljava/nio/charset/Charset;

    invoke-virtual {p2}, Ljava/nio/charset/Charset;->newDecoder()Ljava/nio/charset/CharsetDecoder;

    move-result-object p2

    invoke-virtual {p0}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object p0

    invoke-static {p0}, Ljava/nio/ByteBuffer;->wrap([B)Ljava/nio/ByteBuffer;

    move-result-object p0

    invoke-virtual {p2, p0}, Ljava/nio/charset/CharsetDecoder;->decode(Ljava/nio/ByteBuffer;)Ljava/nio/CharBuffer;

    move-result-object p0

    invoke-virtual {p0}, Ljava/nio/CharBuffer;->toString()Ljava/lang/String;

    move-result-object p0

    .line 221
    const-string p2, "inspect"

    invoke-static {p2, p0, v2}, Lbr/clivre/mobile/Controls;->transfer(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p2

    .line 222
    invoke-virtual {p2}, Ljava/lang/String;->isEmpty()Z

    move-result v0

    if-eqz v0, :cond_8c

    invoke-static {p1, v3}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    return-void

    .line 223
    :cond_8c
    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda6;

    invoke-direct {v0, p1, p0, p2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda6;-><init>(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V

    invoke-virtual {p1, v0}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_94
    .catch Ljava/lang/Exception; {:try_start_66 .. :try_end_94} :catch_ba

    .line 229
    goto :goto_be

    .line 216
    :cond_95
    :try_start_95
    invoke-virtual {p0}, Ljava/io/ByteArrayOutputStream;->size()I

    move-result v5

    add-int/2addr v5, v4

    const/high16 v6, 0x2000000

    if-gt v5, v6, :cond_a2

    .line 217
    invoke-virtual {p0, v0, v3, v4}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto :goto_5a

    .line 216
    :cond_a2
    new-instance p0, Ljava/io/IOException;

    invoke-direct {p0}, Ljava/io/IOException;-><init>()V

    throw p0
    :try_end_a8
    .catchall {:try_start_95 .. :try_end_a8} :catchall_a8

    .line 219
    :catchall_a8
    move-exception p0

    move-object v1, p0

    if-eqz p2, :cond_af

    :try_start_ac
    invoke-virtual {p2}, Ljava/io/InputStream;->close()V

    :cond_af
    throw v1
    :try_end_b0
    .catchall {:try_start_ac .. :try_end_b0} :catchall_b0

    :catchall_b0
    move-exception p0

    if-eqz v1, :cond_b9

    if-eq v1, p0, :cond_b8

    :try_start_b5
    invoke-virtual {v1, p0}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_b8
    move-object p0, v1

    :cond_b9
    throw p0
    :try_end_ba
    .catch Ljava/lang/Exception; {:try_start_b5 .. :try_end_ba} :catch_ba

    .line 229
    :catch_ba
    move-exception p0

    invoke-static {p1, v3}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    .line 230
    :goto_be
    return-void
.end method

.method static synthetic lambda$15(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V
    .registers 6

    .line 224
    invoke-virtual {p0}, Landroid/app/Activity;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_34

    invoke-virtual {p0}, Landroid/app/Activity;->isDestroyed()Z

    move-result v0

    if-eqz v0, :cond_d

    goto :goto_34

    .line 225
    :cond_d
    new-instance v0, Landroid/app/AlertDialog$Builder;

    invoke-direct {v0, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    invoke-static {}, Lbr/clivre/mobile/Controls;->labels()[Ljava/lang/String;

    move-result-object v1

    const/4 v2, 0x3

    aget-object v1, v1, v2

    invoke-virtual {v0, v1}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    const/high16 v1, 0x1040000

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/app/AlertDialog$Builder;->setNegativeButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    .line 226
    new-instance v1, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda10;

    invoke-direct {v1, p0, p1, p2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda10;-><init>(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V

    const p0, 0x104000a

    invoke-virtual {v0, p0, v1}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    .line 227
    return-void

    .line 224
    :cond_34
    :goto_34
    return-void
.end method

.method static synthetic lambda$16(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;Landroid/content/DialogInterface;I)V
    .registers 5

    .line 226
    new-instance p3, Ljava/lang/Thread;

    new-instance p4, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda11;

    invoke-direct {p4, p0, p1, p2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda11;-><init>(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V

    invoke-direct {p3, p4}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    invoke-virtual {p3}, Ljava/lang/Thread;->start()V

    return-void
.end method

.method static synthetic lambda$17(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V
    .registers 4

    .line 226
    const-string v0, "restore"

    invoke-static {v0, p1, p2}, Lbr/clivre/mobile/Controls;->transfer(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    const-string p2, "OK"

    invoke-virtual {p2, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    return-void
.end method

.method static synthetic lambda$2(I[Ljava/lang/String;Landroid/app/Activity;Landroid/widget/Button;[Ljava/lang/String;)V
    .registers 6

    .line 65
    const/4 v0, 0x0

    aget-object p1, p1, v0

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->call(ILjava/lang/String;)Ljava/lang/String;

    move-result-object p0

    .line 66
    new-instance p1, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda14;

    invoke-direct {p1, p3, p4, p2, p0}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda14;-><init>(Landroid/widget/Button;[Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;)V

    invoke-virtual {p2, p1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 71
    return-void
.end method

.method static synthetic lambda$3(Landroid/widget/Button;[Ljava/lang/String;Landroid/app/Activity;Ljava/lang/String;)V
    .registers 6

    .line 67
    const/4 v0, 0x1

    invoke-virtual {p0, v0}, Landroid/widget/Button;->setEnabled(Z)V

    const/4 v0, 0x3

    aget-object v1, p1, v0

    invoke-virtual {p0, v1}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    .line 68
    invoke-virtual {p2}, Landroid/app/Activity;->isFinishing()Z

    move-result p0

    if-nez p0, :cond_39

    invoke-virtual {p2}, Landroid/app/Activity;->isDestroyed()Z

    move-result p0

    if-nez p0, :cond_39

    new-instance p0, Landroid/app/AlertDialog$Builder;

    invoke-direct {p0, p2}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    aget-object p2, p1, v0

    invoke-virtual {p0, p2}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    .line 69
    invoke-virtual {p3}, Ljava/lang/String;->isEmpty()Z

    move-result p2

    if-eqz p2, :cond_2a

    const/4 p2, 0x4

    aget-object p3, p1, p2

    :cond_2a
    invoke-virtual {p0, p3}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    const p1, 0x104000a

    const/4 p2, 0x0

    invoke-virtual {p0, p1, p2}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    .line 70
    :cond_39
    return-void
.end method

.method static synthetic lambda$4(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;Landroid/view/View;)V
    .registers 8

    .line 81
    const-string v0, "cl"

    const/4 v1, 0x0

    invoke-virtual {p0, v0, v1}, Landroid/app/Activity;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v0

    .line 82
    invoke-virtual {p1}, Landroid/widget/Spinner;->getSelectedItemPosition()I

    move-result p1

    const/4 v2, 0x7

    if-ne p1, v2, :cond_55

    invoke-virtual {p2}, Landroid/widget/EditText;->getText()Landroid/text/Editable;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object p1

    const-string p2, "openai/gpt-4o-mini"

    invoke-virtual {p2, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    if-eqz p1, :cond_55

    .line 83
    nop

    .line 84
    nop

    .line 85
    const-string p1, "OpenRouter cobra por openai/gpt-4o-mini. \u00bfUsar este modelo de pago?"

    const-string p2, "O OpenRouter cobra pelo uso de openai/gpt-4o-mini. Usar este modelo pago?"

    const-string v1, "OpenRouter charges for openai/gpt-4o-mini. Use this paid model?"

    filled-new-array {p2, v1, p1}, [Ljava/lang/String;

    move-result-object p1

    .line 83
    nop

    .line 86
    new-instance p2, Landroid/app/AlertDialog$Builder;

    invoke-direct {p2, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result p0

    aget-object p0, p1, p0

    invoke-virtual {p2, p0}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    const/high16 p1, 0x1040000

    const/4 p2, 0x0

    invoke-virtual {p0, p1, p2}, Landroid/app/AlertDialog$Builder;->setNegativeButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    .line 87
    new-instance p1, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda9;

    invoke-direct {p1, v0, p3, p4}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda9;-><init>(Landroid/content/SharedPreferences;Landroid/view/View$OnClickListener;Landroid/view/View;)V

    const p2, 0x104000a

    invoke-virtual {p0, p2, p1}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    .line 90
    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    .line 91
    goto :goto_65

    .line 92
    :cond_55
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    const-string p1, "paidChoice"

    invoke-interface {p0, p1, v1}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    invoke-interface {p0}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 93
    invoke-interface {p3, p4}, Landroid/view/View$OnClickListener;->onClick(Landroid/view/View;)V

    .line 95
    :goto_65
    return-void
.end method

.method static synthetic lambda$5(Landroid/content/SharedPreferences;Landroid/view/View$OnClickListener;Landroid/view/View;Landroid/content/DialogInterface;I)V
    .registers 5

    .line 88
    invoke-interface {p0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    const-string p3, "paidChoice"

    const/4 p4, 0x1

    invoke-interface {p0, p3, p4}, Landroid/content/SharedPreferences$Editor;->putBoolean(Ljava/lang/String;Z)Landroid/content/SharedPreferences$Editor;

    move-result-object p0

    invoke-interface {p0}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 89
    invoke-interface {p1, p2}, Landroid/view/View$OnClickListener;->onClick(Landroid/view/View;)V

    .line 90
    return-void
.end method

.method static synthetic lambda$6(Landroid/app/Activity;Z)V
    .registers 3

    .line 111
    invoke-static {}, Lbr/clivre/mobile/Controls;->labels()[Ljava/lang/String;

    move-result-object v0

    if-eqz p1, :cond_8

    const/4 p1, 0x4

    goto :goto_9

    :cond_8
    const/4 p1, 0x5

    :goto_9
    aget-object p1, v0, p1

    const/4 v0, 0x1

    invoke-static {p0, p1, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p0

    invoke-virtual {p0}, Landroid/widget/Toast;->show()V

    return-void
.end method

.method static synthetic lambda$7(Landroid/app/Activity;ILandroid/view/View;)V
    .registers 5

    .line 128
    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result p2

    const-string v0, ""

    invoke-static {p2, v0}, Lbr/clivre/mobile/Controls;->call(ILjava/lang/String;)Ljava/lang/String;

    move-result-object p2

    invoke-virtual {p2}, Ljava/lang/String;->isEmpty()Z

    move-result p2

    if-eqz p2, :cond_15

    const/4 p1, 0x0

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    return-void

    .line 129
    :cond_15
    const/16 p2, 0x5b

    if-ne p1, p2, :cond_40

    new-instance p2, Landroid/app/AlertDialog$Builder;

    invoke-direct {p2, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    invoke-static {}, Lbr/clivre/mobile/Controls;->labels()[Ljava/lang/String;

    move-result-object v0

    const/4 v1, 0x2

    aget-object v0, v0, v1

    invoke-virtual {p2, v0}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object p2

    const/high16 v0, 0x1040000

    const/4 v1, 0x0

    invoke-virtual {p2, v0, v1}, Landroid/app/AlertDialog$Builder;->setNegativeButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p2

    .line 130
    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda8;

    invoke-direct {v0, p0, p1}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda8;-><init>(Landroid/app/Activity;I)V

    const p0, 0x104000a

    invoke-virtual {p2, p0, v0}, Landroid/app/AlertDialog$Builder;->setPositiveButton(ILandroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p0

    invoke-virtual {p0}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    goto :goto_43

    .line 131
    :cond_40
    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->picker(Landroid/app/Activity;I)V

    .line 132
    :goto_43
    return-void
.end method

.method static synthetic lambda$8(Landroid/app/Activity;ILandroid/content/DialogInterface;I)V
    .registers 4

    .line 130
    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->picker(Landroid/app/Activity;I)V

    return-void
.end method

.method static synthetic lambda$9(Landroid/app/Activity;Ljava/lang/String;)V
    .registers 3

    .line 140
    const/4 v0, 0x1

    invoke-static {p0, p1, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p0

    invoke-virtual {p0}, Landroid/widget/Toast;->show()V

    return-void
.end method

.method private static language()I
    .registers 2

    .line 76
    invoke-static {}, Ljava/util/Locale;->getDefault()Ljava/util/Locale;

    move-result-object v0

    invoke-virtual {v0}, Ljava/util/Locale;->getLanguage()Ljava/lang/String;

    move-result-object v0

    .line 77
    const-string v1, "es"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_12

    const/4 v0, 0x2

    goto :goto_1d

    :cond_12
    const-string v1, "en"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_1c

    const/4 v0, 0x1

    goto :goto_1d

    :cond_1c
    const/4 v0, 0x0

    :goto_1d
    return v0
.end method

.method private static notifyUser(Landroid/app/Activity;Ljava/lang/String;)V
    .registers 3

    .line 140
    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda7;

    invoke-direct {v0, p0, p1}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda7;-><init>(Landroid/app/Activity;Ljava/lang/String;)V

    invoke-virtual {p0, v0}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V

    .line 141
    return-void
.end method

.method public static options(Landroid/content/Context;[Ljava/lang/Object;)[Ljava/lang/Object;
    .registers 8

    .line 15
    const/4 v0, 0x7

    invoke-static {p1, v0}, Ljava/util/Arrays;->copyOf([Ljava/lang/Object;I)[Ljava/lang/Object;

    move-result-object p1

    .line 16
    sget-object v0, Lbr/clivre/mobile/Controls;->modes:[Ljava/lang/String;

    const-string v1, "cl"

    const/4 v2, 0x0

    invoke-virtual {p0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v3

    const-string v4, "replyLength"

    const/4 v5, 0x1

    invoke-interface {v3, v4, v5}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v3

    aget-object v0, v0, v3

    const/4 v3, 0x5

    aput-object v0, p1, v3

    .line 17
    invoke-virtual {p0, v1, v2}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object p0

    const-string v0, "paidChoice"

    invoke-interface {p0, v0, v2}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z

    move-result p0

    if-eqz p0, :cond_29

    const-string p0, "yes"

    goto :goto_2b

    :cond_29
    const-string p0, "no"

    :goto_2b
    const/4 v0, 0x6

    aput-object p0, p1, v0

    .line 18
    return-object p1
.end method

.method private static picker(Landroid/app/Activity;I)V
    .registers 6

    .line 115
    :try_start_0
    new-instance v0, Landroid/content/Intent;

    const/16 v1, 0x5b

    if-ne p1, v1, :cond_9

    const-string v2, "android.intent.action.CREATE_DOCUMENT"

    goto :goto_b

    :cond_9
    const-string v2, "android.intent.action.OPEN_DOCUMENT"

    :goto_b
    invoke-direct {v0, v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    .line 116
    const-string v2, "application/json"

    invoke-virtual {v0, v2}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object v2

    const-string v3, "android.intent.category.OPENABLE"

    invoke-virtual {v2, v3}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;

    .line 117
    const-string v2, "android.intent.extra.LOCAL_ONLY"

    const/4 v3, 0x1

    invoke-virtual {v0, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Z)Landroid/content/Intent;

    .line 118
    if-ne p1, v1, :cond_28

    const-string v1, "android.intent.extra.TITLE"

    const-string v2, "ConversaLivre-backup.json"

    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;

    .line 119
    :cond_28
    invoke-virtual {p0, v0, p1}, Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V
    :try_end_2b
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_2b} :catch_2c

    .line 120
    goto :goto_31

    :catch_2c
    move-exception p1

    const/4 p1, 0x0

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    .line 121
    :goto_31
    return-void
.end method

.method private static previewAsset(Landroid/app/Activity;Landroid/net/Uri;)V
    .registers 15

    .line 143
    const-string v0, "error"

    const-string v1, "Invalid or oversized file (4 MiB, 16 MP)."

    const-string v2, "Archivo inv\u00e1lido o demasiado grande (4 MiB, 16 MP)."

    const-string v3, "Arquivo inv\u00e1lido ou muito grande (4 MiB, 16 MP)."

    filled-new-array {v3, v1, v2}, [Ljava/lang/String;

    move-result-object v1

    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result v2

    aget-object v1, v1, v2

    .line 145
    const/4 v2, 0x0

    if-eqz p1, :cond_130

    :try_start_15
    const-string v3, "content"

    invoke-virtual {p1}, Landroid/net/Uri;->getScheme()Ljava/lang/String;

    move-result-object v4

    invoke-virtual {v3, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v3

    if-eqz v3, :cond_130

    invoke-static {}, Lbr/clivre/mobile/Controls;->language()I

    move-result v3

    const-string v4, ""

    invoke-static {v3, v4}, Lbr/clivre/mobile/Controls;->call(ILjava/lang/String;)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v3}, Ljava/lang/String;->isEmpty()Z

    move-result v3
    :try_end_2f
    .catch Ljava/lang/Exception; {:try_start_15 .. :try_end_2f} :catch_134

    if-eqz v3, :cond_33

    goto/16 :goto_130

    .line 147
    :cond_33
    const/4 v3, 0x0

    :try_start_34
    invoke-virtual {p0}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v4

    const-string v5, "_display_name"

    filled-new-array {v5}, [Ljava/lang/String;

    move-result-object v6

    const/4 v8, 0x0

    const/4 v9, 0x0

    const/4 v7, 0x0

    move-object v5, p1

    invoke-virtual/range {v4 .. v9}, Landroid/content/ContentResolver;->query(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;)Landroid/database/Cursor;

    move-result-object v4
    :try_end_46
    .catchall {:try_start_34 .. :try_end_46} :catchall_126

    .line 148
    if-eqz v4, :cond_118

    :try_start_48
    invoke-interface {v4}, Landroid/database/Cursor;->moveToFirst()Z

    move-result v5

    if-eqz v5, :cond_118

    .line 149
    invoke-interface {v4, v2}, Landroid/database/Cursor;->getString(I)Ljava/lang/String;

    move-result-object v7
    :try_end_52
    .catchall {:try_start_48 .. :try_end_52} :catchall_11e

    .line 150
    if-eqz v4, :cond_57

    :try_start_54
    invoke-interface {v4}, Landroid/database/Cursor;->close()V
    :try_end_57
    .catchall {:try_start_54 .. :try_end_57} :catchall_126

    .line 151
    :cond_57
    :try_start_57
    new-instance v4, Ljava/io/ByteArrayOutputStream;

    invoke-direct {v4}, Ljava/io/ByteArrayOutputStream;-><init>()V
    :try_end_5c
    .catch Ljava/lang/Exception; {:try_start_57 .. :try_end_5c} :catch_134

    .line 152
    :try_start_5c
    invoke-virtual {p0}, Landroid/app/Activity;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v5

    invoke-virtual {v5, p1}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;

    move-result-object p1
    :try_end_64
    .catchall {:try_start_5c .. :try_end_64} :catchall_10e

    .line 153
    const/16 v5, 0x4000

    :try_start_66
    new-array v5, v5, [B

    .line 155
    nop

    :goto_69
    invoke-virtual {p1, v5}, Ljava/io/InputStream;->read([B)I

    move-result v6
    :try_end_6d
    .catchall {:try_start_66 .. :try_end_6d} :catchall_106

    const/4 v8, -0x1

    if-ne v6, v8, :cond_f2

    .line 159
    if-eqz p1, :cond_75

    :try_start_72
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_75
    .catchall {:try_start_72 .. :try_end_75} :catchall_10e

    .line 160
    :cond_75
    :try_start_75
    invoke-virtual {v4}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object p1

    .line 161
    const/4 v4, 0x2

    invoke-static {p1, v4}, Landroid/util/Base64;->encodeToString([BI)Ljava/lang/String;

    move-result-object v8

    .line 162
    const-string v4, "no"

    invoke-static {v7, v8, v4}, Lbr/clivre/mobile/Controls;->asset(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Lorg/json/JSONObject;

    move-result-object v5

    .line 163
    invoke-virtual {v5, v0}, Lorg/json/JSONObject;->has(Ljava/lang/String;)Z

    move-result v4

    if-eqz v4, :cond_92

    invoke-virtual {v5, v0}, Lorg/json/JSONObject;->getString(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->notifyUser(Landroid/app/Activity;Ljava/lang/String;)V

    return-void

    .line 164
    :cond_92
    nop

    .line 165
    const-string v0, "image"

    invoke-virtual {v5, v0}, Lorg/json/JSONObject;->optBoolean(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_e4

    .line 166
    new-instance v0, Landroid/graphics/BitmapFactory$Options;

    invoke-direct {v0}, Landroid/graphics/BitmapFactory$Options;-><init>()V

    .line 167
    const/4 v3, 0x1

    iput-boolean v3, v0, Landroid/graphics/BitmapFactory$Options;->inJustDecodeBounds:Z

    .line 168
    array-length v4, p1

    invoke-static {p1, v2, v4, v0}, Landroid/graphics/BitmapFactory;->decodeByteArray([BIILandroid/graphics/BitmapFactory$Options;)Landroid/graphics/Bitmap;

    .line 169
    iget v4, v0, Landroid/graphics/BitmapFactory$Options;->outWidth:I

    if-lez v4, :cond_de

    iget v4, v0, Landroid/graphics/BitmapFactory$Options;->outHeight:I

    if-lez v4, :cond_de

    iget v4, v0, Landroid/graphics/BitmapFactory$Options;->outWidth:I

    int-to-long v9, v4

    iget v4, v0, Landroid/graphics/BitmapFactory$Options;->outHeight:I

    int-to-long v11, v4

    mul-long/2addr v9, v11

    const-wide/32 v11, 0xf42400

    cmp-long v4, v9, v11

    if-gtz v4, :cond_de

    .line 170
    iput-boolean v2, v0, Landroid/graphics/BitmapFactory$Options;->inJustDecodeBounds:Z

    .line 171
    iget v4, v0, Landroid/graphics/BitmapFactory$Options;->outWidth:I

    iget v6, v0, Landroid/graphics/BitmapFactory$Options;->outHeight:I

    invoke-static {v4, v6}, Ljava/lang/Math;->max(II)I

    move-result v4

    div-int/lit16 v4, v4, 0x384

    invoke-static {v3, v4}, Ljava/lang/Math;->max(II)I

    move-result v3

    iput v3, v0, Landroid/graphics/BitmapFactory$Options;->inSampleSize:I

    .line 172
    array-length v3, p1

    invoke-static {p1, v2, v3, v0}, Landroid/graphics/BitmapFactory;->decodeByteArray([BIILandroid/graphics/BitmapFactory$Options;)Landroid/graphics/Bitmap;

    move-result-object p1

    .line 173
    if-eqz p1, :cond_d8

    move-object v6, p1

    goto :goto_e5

    :cond_d8
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    .line 169
    :cond_de
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    .line 165
    :cond_e4
    move-object v6, v3

    .line 175
    :goto_e5
    nop

    .line 176
    new-instance p1, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda15;

    move-object v3, p1

    move-object v4, p0

    move-object v9, v1

    invoke-direct/range {v3 .. v9}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda15;-><init>(Landroid/app/Activity;Lorg/json/JSONObject;Landroid/graphics/Bitmap;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V

    invoke-virtual {p0, p1}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_f1
    .catch Ljava/lang/Exception; {:try_start_75 .. :try_end_f1} :catch_134

    .line 190
    goto :goto_138

    .line 156
    :cond_f2
    :try_start_f2
    invoke-virtual {v4}, Ljava/io/ByteArrayOutputStream;->size()I

    move-result v8

    add-int/2addr v8, v6

    const/high16 v9, 0x400000

    if-gt v8, v9, :cond_100

    .line 157
    invoke-virtual {v4, v5, v2, v6}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto/16 :goto_69

    .line 156
    :cond_100
    new-instance v0, Ljava/io/IOException;

    invoke-direct {v0}, Ljava/io/IOException;-><init>()V

    throw v0
    :try_end_106
    .catchall {:try_start_f2 .. :try_end_106} :catchall_106

    .line 159
    :catchall_106
    move-exception v0

    move-object v3, v0

    if-eqz p1, :cond_10d

    :try_start_10a
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V

    :cond_10d
    throw v3
    :try_end_10e
    .catchall {:try_start_10a .. :try_end_10e} :catchall_10e

    :catchall_10e
    move-exception p1

    if-eqz v3, :cond_117

    if-eq v3, p1, :cond_116

    :try_start_113
    invoke-virtual {v3, p1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_116
    move-object p1, v3

    :cond_117
    throw p1
    :try_end_118
    .catch Ljava/lang/Exception; {:try_start_113 .. :try_end_118} :catch_134

    .line 148
    :cond_118
    :try_start_118
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
    :try_end_11e
    .catchall {:try_start_118 .. :try_end_11e} :catchall_11e

    .line 150
    :catchall_11e
    move-exception p1

    move-object v3, p1

    if-eqz v4, :cond_125

    :try_start_122
    invoke-interface {v4}, Landroid/database/Cursor;->close()V

    :cond_125
    throw v3
    :try_end_126
    .catchall {:try_start_122 .. :try_end_126} :catchall_126

    :catchall_126
    move-exception p1

    if-eqz v3, :cond_12f

    if-eq v3, p1, :cond_12e

    :try_start_12b
    invoke-virtual {v3, p1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_12e
    move-object p1, v3

    :cond_12f
    throw p1

    .line 145
    :cond_130
    :goto_130
    invoke-static {p0, v2}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V
    :try_end_133
    .catch Ljava/lang/Exception; {:try_start_12b .. :try_end_133} :catch_134

    return-void

    .line 190
    :catch_134
    move-exception p1

    invoke-static {p0, v1}, Lbr/clivre/mobile/Controls;->notifyUser(Landroid/app/Activity;Ljava/lang/String;)V

    .line 191
    :goto_138
    return-void
.end method

.method public static reserveKey(Ljava/lang/String;)Ljava/lang/String;
    .registers 5

    .line 29
    const-string v0, ""

    :try_start_2
    sget-object v1, Lbr/clivre/mobile/Controls;->app:Landroid/content/Context;

    if-eqz v1, :cond_15

    sget-object v1, Lbr/clivre/mobile/Controls;->app:Landroid/content/Context;

    const-string v2, "cl"

    const/4 v3, 0x0

    invoke-virtual {v1, v2, v3}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v1

    invoke-static {v1, p0, v0}, Lbr/clivre/mobile/Vault;->resolve(Landroid/content/SharedPreferences;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p0
    :try_end_13
    .catch Ljava/lang/Exception; {:try_start_2 .. :try_end_13} :catch_14

    return-object p0

    .line 30
    :catch_14
    move-exception p0

    .line 31
    :cond_15
    return-object v0
.end method

.method public static result(Landroid/app/Activity;IILandroid/content/Intent;)Z
    .registers 8

    .line 193
    const/16 v0, 0xc

    const/4 v1, -0x1

    const/4 v2, 0x1

    if-ne p1, v0, :cond_18

    .line 194
    if-ne p2, v1, :cond_17

    if-eqz p3, :cond_17

    new-instance p1, Ljava/lang/Thread;

    new-instance p2, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda2;

    invoke-direct {p2, p0, p3}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda2;-><init>(Landroid/app/Activity;Landroid/content/Intent;)V

    invoke-direct {p1, p2}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    invoke-virtual {p1}, Ljava/lang/Thread;->start()V

    .line 195
    :cond_17
    return v2

    .line 197
    :cond_18
    const/16 v0, 0x5b

    const/4 v3, 0x0

    if-eq p1, v0, :cond_22

    const/16 v0, 0x5c

    if-eq p1, v0, :cond_22

    return v3

    .line 198
    :cond_22
    if-ne p2, v1, :cond_4c

    if-nez p3, :cond_27

    goto :goto_4c

    .line 199
    :cond_27
    invoke-virtual {p3}, Landroid/content/Intent;->getData()Landroid/net/Uri;

    move-result-object p2

    .line 200
    if-eqz p2, :cond_48

    const-string p3, "content"

    invoke-virtual {p2}, Landroid/net/Uri;->getScheme()Ljava/lang/String;

    move-result-object v0

    invoke-virtual {p3, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p3

    if-nez p3, :cond_3a

    goto :goto_48

    .line 201
    :cond_3a
    new-instance p3, Ljava/lang/Thread;

    new-instance v0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;

    invoke-direct {v0, p1, p0, p2}, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;-><init>(ILandroid/app/Activity;Landroid/net/Uri;)V

    invoke-direct {p3, v0}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    .line 230
    invoke-virtual {p3}, Ljava/lang/Thread;->start()V

    .line 231
    return v2

    .line 200
    :cond_48
    :goto_48
    invoke-static {p0, v3}, Lbr/clivre/mobile/Controls;->done(Landroid/app/Activity;Z)V

    return v2

    .line 198
    :cond_4c
    :goto_4c
    return v2
.end method

.method private static transfer(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .registers 5

    .line 106
    :try_start_0
    invoke-static {}, Lcom/chaquo/python/Python;->isStarted()Z

    move-result v0

    if-eqz v0, :cond_20

    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v0

    const-string v1, "session"

    invoke-virtual {v0, v1}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    const-string v1, "transfer"

    filled-new-array {p0, p1, p2}, [Ljava/lang/Object;

    move-result-object p0

    invoke-virtual {v0, v1, p0}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p0
    :try_end_1e
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_1e} :catch_1f

    return-object p0

    .line 107
    :catch_1f
    move-exception p0

    .line 108
    :cond_20
    const-string p0, ""

    return-object p0
.end method
