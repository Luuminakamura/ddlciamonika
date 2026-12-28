.class public Lbr/clivre/mobile/Main;
.super Landroid/app/Activity;
.source "Main.java"


# instance fields
.field column:Landroid/widget/LinearLayout;

.field refresh:Ljava/lang/Runnable;

.field status:Landroid/widget/TextView;

.field ui:Landroid/os/Handler;


# direct methods
.method public constructor <init>()V
    .registers 3

    .line 8
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V

    .line 11
    new-instance v0, Landroid/os/Handler;

    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;

    move-result-object v1

    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    iput-object v0, p0, Lbr/clivre/mobile/Main;->ui:Landroid/os/Handler;

    .line 12
    new-instance v0, Lbr/clivre/mobile/Main$1;

    invoke-direct {v0, p0}, Lbr/clivre/mobile/Main$1;-><init>(Lbr/clivre/mobile/Main;)V

    iput-object v0, p0, Lbr/clivre/mobile/Main;->refresh:Ljava/lang/Runnable;

    return-void
.end method

.method static synthetic lambda$onCreate$3([Ljava/lang/String;Landroid/widget/Spinner;Landroid/content/SharedPreferences;Landroid/widget/EditText;Landroid/widget/Button;)V
    .registers 6

    .line 45
    invoke-virtual {p1}, Landroid/widget/Spinner;->getSelectedItemPosition()I

    move-result p1

    aget-object p0, p0, p1

    .line 46
    new-instance p1, Ljava/lang/StringBuilder;

    const-string v0, "cl.key."

    invoke-direct {p1, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p1, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    invoke-interface {p2, p0}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result p0

    if-eqz p0, :cond_1e

    .line 47
    const-string p1, "\u2022\u2022\u2022\u2022\u2022\u2022\u2022\u2022  Salva \u2022 cole outra para trocar"

    goto :goto_20

    :cond_1e
    const-string p1, "Cole a chave de API"

    :goto_20
    invoke-virtual {p3, p1}, Landroid/widget/EditText;->setHint(Ljava/lang/CharSequence;)V

    if-eqz p0, :cond_27

    const/4 p0, 0x0

    goto :goto_29

    :cond_27
    const/16 p0, 0x8

    .line 48
    :goto_29
    invoke-virtual {p4, p0}, Landroid/widget/Button;->setVisibility(I)V

    return-void
.end method


# virtual methods
.method browse(Ljava/lang/String;)V
    .registers 4

    .line 114
    :try_start_0
    new-instance v0, Landroid/content/Intent;

    const-string v1, "android.intent.action.VIEW"

    invoke-static {p1}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;

    move-result-object p1

    invoke-direct {v0, v1, p1}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->startActivity(Landroid/content/Intent;)V
    :try_end_e
    .catch Landroid/content/ActivityNotFoundException; {:try_start_0 .. :try_end_e} :catch_f

    goto :goto_14

    .line 115
    :catch_f
    const-string p1, "Abra o GitHub em um navegador."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    :goto_14
    return-void
.end method

.method button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V
    .registers 4

    .line 18
    new-instance v0, Landroid/widget/Button;

    invoke-direct {v0, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0, p1}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    const/4 p1, 0x0

    invoke-virtual {v0, p1}, Landroid/widget/Button;->setAllCaps(Z)V

    invoke-virtual {v0, p2}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    iget-object p1, p0, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {p1, v0}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    return-void
.end method

.method synthetic lambda$onActivityResult$21$br-clivre-mobile-Main(Landroid/content/Intent;)V
    .registers 2

    .line 141
    invoke-virtual {p1}, Landroid/content/Intent;->getData()Landroid/net/Uri;

    move-result-object p1

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->preview(Landroid/net/Uri;)V

    return-void
.end method

.method synthetic lambda$onActivityResult$22$br-clivre-mobile-Main()V
    .registers 2

    .line 151
    const-string v0, "Instalado! Escolha a conex\u00e3o e toque em Iniciar."

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->recreate()V

    return-void
.end method

.method synthetic lambda$onActivityResult$23$br-clivre-mobile-Main()V
    .registers 2

    .line 152
    const-string v0, "N\u00e3o conclu\u00eddo. Selecione game no MASL ou use o ZIP."

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$onActivityResult$24$br-clivre-mobile-Main(Landroid/content/Intent;)V
    .registers 8

    .line 147
    const-string v0, "pin"

    :try_start_2
    const-string v1, "cl"

    const/4 v2, 0x0

    invoke-virtual {p0, v1, v2}, Lbr/clivre/mobile/Main;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v1

    .line 148
    sget-object v2, Ljava/util/Locale;->US:Ljava/util/Locale;

    const-string v3, "%08d"

    new-instance v4, Ljava/security/SecureRandom;

    invoke-direct {v4}, Ljava/security/SecureRandom;-><init>()V

    const v5, 0x5f5e100

    invoke-virtual {v4, v5}, Ljava/security/SecureRandom;->nextInt(I)I

    move-result v4

    invoke-static {v4}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v4

    filled-new-array {v4}, [Ljava/lang/Object;

    move-result-object v4

    invoke-static {v2, v3, v4}, Ljava/lang/String;->format(Ljava/util/Locale;Ljava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;

    move-result-object v2

    invoke-interface {v1, v0, v2}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v2

    .line 149
    new-instance v3, Lbr/clivre/mobile/Install;

    invoke-direct {v3, p0}, Lbr/clivre/mobile/Install;-><init>(Landroid/content/Context;)V

    invoke-virtual {p1}, Landroid/content/Intent;->getData()Landroid/net/Uri;

    move-result-object p1

    invoke-virtual {v3, p0, p1, v2}, Lbr/clivre/mobile/Install;->run(Landroid/content/Context;Landroid/net/Uri;Ljava/lang/String;)V

    .line 150
    invoke-interface {v1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    invoke-interface {p1, v0, v2}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    invoke-interface {p1}, Landroid/content/SharedPreferences$Editor;->commit()Z

    move-result p1

    if-eqz p1, :cond_4c

    .line 151
    new-instance p1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda18;

    invoke-direct {p1, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda18;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V

    goto :goto_5a

    .line 150
    :cond_4c
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
    :try_end_52
    .catch Ljava/lang/Exception; {:try_start_2 .. :try_end_52} :catch_52

    .line 152
    :catch_52
    new-instance p1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda19;

    invoke-direct {p1, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda19;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V

    :goto_5a
    return-void
.end method

.method synthetic lambda$onCreate$0$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 4

    .line 30
    new-instance p1, Landroid/content/Intent;

    const-string v0, "https://github.com/New-Traduction-Club/MonikaAfterStory-Android-port/releases/tag/V3.0.2"

    invoke-static {v0}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;

    move-result-object v0

    const-string v1, "android.intent.action.VIEW"

    invoke-direct {p1, v1, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->startActivity(Landroid/content/Intent;)V

    return-void
.end method

.method synthetic lambda$onCreate$1$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 4

    .line 33
    new-instance p1, Landroid/content/Intent;

    const-string v0, "android.intent.action.OPEN_DOCUMENT_TREE"

    invoke-direct {p1, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    .line 34
    const-string v0, "com.z.mas.portby.just6889.internal.documents"

    const-string v1, "root"

    invoke-static {v0, v1}, Landroid/provider/DocumentsContract;->buildDocumentUri(Ljava/lang/String;Ljava/lang/String;)Landroid/net/Uri;

    move-result-object v0

    const-string v1, "android.provider.extra.INITIAL_URI"

    invoke-virtual {p1, v1, v0}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Landroid/os/Parcelable;)Landroid/content/Intent;

    const/16 v0, 0xa

    .line 35
    :try_start_16
    invoke-virtual {p0, p1, v0}, Lbr/clivre/mobile/Main;->startActivityForResult(Landroid/content/Intent;I)V
    :try_end_19
    .catch Landroid/content/ActivityNotFoundException; {:try_start_16 .. :try_end_19} :catch_1a

    goto :goto_1f

    :catch_1a
    const-string p1, "Use a instala\u00e7\u00e3o pelo ZIP."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    :goto_1f
    return-void
.end method

.method synthetic lambda$onCreate$10$br-clivre-mobile-Main(Ljava/lang/String;)V
    .registers 5

    .line 105
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_5c

    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->isDestroyed()Z

    move-result v0

    if-eqz v0, :cond_d

    goto :goto_5c

    .line 106
    :cond_d
    invoke-virtual {p1}, Ljava/lang/String;->isEmpty()Z

    move-result v0

    if-eqz v0, :cond_19

    const-string p1, "Nenhuma atualiza\u00e7\u00e3o dispon\u00edvel."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    .line 107
    :cond_19
    new-instance v0, Landroid/app/AlertDialog$Builder;

    invoke-direct {v0, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    const-string v1, "Atualiza\u00e7\u00e3o dispon\u00edvel"

    invoke-virtual {v0, v1}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const/16 v2, 0x2f

    invoke-virtual {p1, v2}, Ljava/lang/String;->lastIndexOf(I)I

    move-result v2

    add-int/lit8 v2, v2, 0x1

    invoke-virtual {p1, v2}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v2

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    const-string v2, "\nAp\u00f3s instalar o APK, toque em Reinstalar no MASL."

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Landroid/app/AlertDialog$Builder;->setMessage(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    new-instance v1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda0;

    invoke-direct {v1, p0, p1}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda0;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/String;)V

    const-string p1, "Baixar"

    invoke-virtual {v0, p1, v1}, Landroid/app/AlertDialog$Builder;->setPositiveButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    const-string v0, "Agora n\u00e3o"

    const/4 v1, 0x0

    invoke-virtual {p1, v0, v1}, Landroid/app/AlertDialog$Builder;->setNegativeButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    invoke-virtual {p1}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    :cond_5c
    :goto_5c
    return-void
.end method

.method synthetic lambda$onCreate$11$br-clivre-mobile-Main()V
    .registers 2

    .line 109
    const-string v0, "https://github.com/Luuminakamura/ddlciamonika/releases/latest"

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->browse(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$onCreate$12$br-clivre-mobile-Main()V
    .registers 5

    .line 102
    :try_start_0
    invoke-static {}, Lcom/chaquo/python/Python;->isStarted()Z

    move-result v0

    if-nez v0, :cond_12

    new-instance v0, Lcom/chaquo/python/android/AndroidPlatform;

    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getApplicationContext()Landroid/content/Context;

    move-result-object v1

    invoke-direct {v0, v1}, Lcom/chaquo/python/android/AndroidPlatform;-><init>(Landroid/content/Context;)V

    invoke-static {v0}, Lcom/chaquo/python/Python;->start(Lcom/chaquo/python/Python$Platform;)V

    .line 103
    :cond_12
    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v0

    const-string v1, "server"

    invoke-virtual {v0, v1}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    const-string v1, "check_update"

    const/4 v2, 0x1

    invoke-static {v2}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;

    move-result-object v2

    const-string v3, "pt-BR"

    filled-new-array {v2, v3}, [Ljava/lang/Object;

    move-result-object v2

    invoke-virtual {v0, v1, v2}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    invoke-virtual {v0}, Lcom/chaquo/python/PyObject;->toString()Ljava/lang/String;

    move-result-object v0

    .line 104
    new-instance v1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda15;

    invoke-direct {v1, p0, v0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda15;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/String;)V

    invoke-virtual {p0, v1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_39
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_39} :catch_3a

    goto :goto_42

    .line 109
    :catch_3a
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda16;

    invoke-direct {v0, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda16;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V

    :goto_42
    return-void
.end method

.method synthetic lambda$onCreate$13$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 3

    .line 100
    sget-object p1, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda17;

    invoke-direct {v0, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda17;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-interface {p1, v0}, Ljava/util/concurrent/ExecutorService;->execute(Ljava/lang/Runnable;)V

    return-void
.end method

.method synthetic lambda$onCreate$14$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 3

    .line 111
    new-instance p1, Landroid/content/Intent;

    const-class v0, Lbr/clivre/mobile/Bridge;

    invoke-direct {p1, p0, v0}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->stopService(Landroid/content/Intent;)Z

    return-void
.end method

.method synthetic lambda$onCreate$2$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 4

    .line 37
    new-instance p1, Landroid/content/Intent;

    const-string v0, "android.intent.action.CREATE_DOCUMENT"

    invoke-direct {p1, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    const-string v0, "application/zip"

    invoke-virtual {p1, v0}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const-string v0, "android.intent.category.OPENABLE"

    invoke-virtual {p1, v0}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const-string v0, "android.intent.extra.TITLE"

    const-string v1, "ConversaLivre-026.zip"

    invoke-virtual {p1, v0, v1}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const/16 v0, 0x9

    invoke-virtual {p0, p1, v0}, Lbr/clivre/mobile/Main;->startActivityForResult(Landroid/content/Intent;I)V

    return-void
.end method

.method synthetic lambda$onCreate$4$br-clivre-mobile-Main(Landroid/content/SharedPreferences;[Ljava/lang/String;Landroid/widget/Spinner;Landroid/widget/EditText;Ljava/lang/Runnable;Landroid/view/View;)V
    .registers 8

    .line 51
    invoke-static {}, Lbr/clivre/mobile/Bridge;->active()Z

    move-result p6

    if-eqz p6, :cond_c

    const-string p1, "Pare a ponte primeiro."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    .line 52
    :cond_c
    invoke-interface {p1}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    new-instance p6, Ljava/lang/StringBuilder;

    const-string v0, "cl.key."

    invoke-direct {p6, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p3}, Landroid/widget/Spinner;->getSelectedItemPosition()I

    move-result p3

    aget-object p2, p2, p3

    invoke-virtual {p6, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p2

    invoke-virtual {p2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p2

    invoke-interface {p1, p2}, Landroid/content/SharedPreferences$Editor;->remove(Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    invoke-interface {p1}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 53
    const-string p1, ""

    invoke-virtual {p4, p1}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V

    invoke-interface {p5}, Ljava/lang/Runnable;->run()V

    const-string p1, "Chave removida deste aparelho."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$onCreate$5$br-clivre-mobile-Main(Landroid/widget/Spinner;Landroid/widget/EditText;[Ljava/lang/String;Landroid/content/SharedPreferences;Landroid/widget/EditText;Ljava/lang/Runnable;Landroid/view/View;)V
    .registers 12

    .line 65
    invoke-static {}, Lbr/clivre/mobile/Bridge;->active()Z

    move-result p7

    if-eqz p7, :cond_c

    const-string p1, "Pare a ponte antes de trocar a conex\u00e3o."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    .line 66
    :cond_c
    invoke-virtual {p1}, Landroid/widget/Spinner;->getSelectedItemPosition()I

    move-result p1

    invoke-virtual {p2}, Landroid/widget/EditText;->getText()Landroid/text/Editable;

    move-result-object p7

    invoke-virtual {p7}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p7

    invoke-virtual {p7}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object p7

    .line 67
    aget-object p3, p3, p1

    .line 68
    const-string v0, ""

    if-eqz p1, :cond_57

    const/4 v1, 0x5

    if-ne p1, v1, :cond_26

    goto :goto_57

    .line 69
    :cond_26
    invoke-virtual {p7}, Ljava/lang/String;->isEmpty()Z

    move-result v1

    if-eqz v1, :cond_41

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v2, "cl.key."

    invoke-direct {v1, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v1, p3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-interface {p4, v1}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v1

    if-nez v1, :cond_58

    :cond_41
    const-string v1, "[!-~]{1,4096}"

    invoke-virtual {p7, v1}, Ljava/lang/String;->matches(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_51

    const-string v1, "://"

    invoke-virtual {p7, v1}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v1

    if-eqz v1, :cond_58

    :cond_51
    const-string p1, "Confira sua chave."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    :cond_57
    :goto_57
    move-object p7, v0

    .line 70
    :cond_58
    invoke-virtual {p5}, Landroid/widget/EditText;->getText()Landroid/text/Editable;

    move-result-object p5

    invoke-virtual {p5}, Ljava/lang/Object;->toString()Ljava/lang/String;

    move-result-object p5

    invoke-virtual {p5}, Ljava/lang/String;->trim()Ljava/lang/String;

    move-result-object p5

    .line 71
    invoke-interface {p4}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v1

    const-string v2, "provider"

    invoke-interface {v1, v2, p1}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v3, "model."

    invoke-direct {v1, v3}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v1, p3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-interface {p1, v1, p5}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    move-result-object p1

    invoke-interface {p1}, Landroid/content/SharedPreferences$Editor;->apply()V

    .line 72
    sput-object p7, Lbr/clivre/mobile/Bridge;->pendingKey:Ljava/lang/String;

    const-string p1, "Iniciando\u2026"

    sput-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    .line 73
    :try_start_8a
    new-instance p1, Landroid/content/Intent;

    const-class p7, Lbr/clivre/mobile/Bridge;

    invoke-direct {p1, p0, p7}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V

    invoke-virtual {p1, v2, p3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const-string p3, "model"

    invoke-virtual {p1, p3, p5}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->startForegroundService(Landroid/content/Intent;)Landroid/content/ComponentName;
    :try_end_9e
    .catch Ljava/lang/RuntimeException; {:try_start_8a .. :try_end_9e} :catch_ae

    .line 75
    invoke-virtual {p2, v0}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V

    .line 76
    iget-object p1, p0, Lbr/clivre/mobile/Main;->ui:Landroid/os/Handler;

    new-instance p2, Lbr/clivre/mobile/Main$3;

    invoke-direct {p2, p0, p6, p4}, Lbr/clivre/mobile/Main$3;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/Runnable;Landroid/content/SharedPreferences;)V

    const-wide/16 p3, 0xfa

    invoke-virtual {p1, p2, p3, p4}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void

    :catch_ae
    const/4 p1, 0x0

    .line 74
    sput-object p1, Lbr/clivre/mobile/Bridge;->pendingKey:Ljava/lang/String;

    const-string p1, "Falha ao iniciar a ponte."

    sput-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    return-void
.end method

.method synthetic lambda$onCreate$6$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 5

    .line 0
    const-string p1, "package:"

    .line 88
    :try_start_2
    new-instance v0, Landroid/content/Intent;

    const-string v1, "android.settings.APPLICATION_DETAILS_SETTINGS"

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, p1}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getPackageName()Ljava/lang/String;

    move-result-object p1

    invoke-virtual {v2, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    invoke-static {p1}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;

    move-result-object p1

    invoke-direct {v0, v1, p1}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->startActivity(Landroid/content/Intent;)V
    :try_end_21
    .catch Ljava/lang/RuntimeException; {:try_start_2 .. :try_end_21} :catch_22

    goto :goto_27

    .line 89
    :catch_22
    const-string p1, "Abra Configura\u00e7\u00f5es \u2192 Apps \u2192 Conversa Livre \u2192 Bateria."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    :goto_27
    return-void
.end method

.method synthetic lambda$onCreate$7$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 3

    .line 92
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getPackageManager()Landroid/content/pm/PackageManager;

    move-result-object p1

    const-string v0, "com.z.mas.portby.just6889"

    invoke-virtual {p1, v0}, Landroid/content/pm/PackageManager;->getLaunchIntentForPackage(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    if-nez p1, :cond_12

    .line 93
    const-string p1, "Instale o MASL 3.0.2 primeiro."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    .line 94
    :cond_12
    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->startActivity(Landroid/content/Intent;)V

    return-void
.end method

.method synthetic lambda$onCreate$8$br-clivre-mobile-Main(Landroid/view/View;)V
    .registers 3

    .line 97
    :try_start_0
    new-instance p1, Landroid/content/Intent;

    const-string v0, "android.intent.action.OPEN_DOCUMENT"

    invoke-direct {p1, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V

    const-string v0, "android.intent.category.OPENABLE"

    invoke-virtual {p1, v0}, Landroid/content/Intent;->addCategory(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const-string v0, "*/*"

    invoke-virtual {p1, v0}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object p1

    const/16 v0, 0xc

    invoke-virtual {p0, p1, v0}, Lbr/clivre/mobile/Main;->startActivityForResult(Landroid/content/Intent;I)V
    :try_end_18
    .catch Landroid/content/ActivityNotFoundException; {:try_start_0 .. :try_end_18} :catch_19

    goto :goto_1e

    .line 98
    :catch_19
    const-string p1, "Instale um gerenciador de arquivos."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    :goto_1e
    return-void
.end method

.method synthetic lambda$onCreate$9$br-clivre-mobile-Main(Ljava/lang/String;Landroid/content/DialogInterface;I)V
    .registers 4

    .line 107
    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->browse(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$preview$15$br-clivre-mobile-Main()V
    .registers 2

    .line 132
    const-string v0, "Digite /ler no jogo em at\u00e9 30 minutos."

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$preview$16$br-clivre-mobile-Main()V
    .registers 2

    .line 133
    const-string v0, "Inicie a ponte e escolha TXT, MD, JSON ou CSV sem chaves."

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void
.end method

.method synthetic lambda$preview$17$br-clivre-mobile-Main(Ljava/lang/String;Ljava/lang/String;)V
    .registers 5

    .line 132
    :try_start_0
    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v0

    const-string v1, "session"

    invoke-virtual {v0, v1}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v0

    const-string v1, "attach"

    filled-new-array {p1, p2}, [Ljava/lang/Object;

    move-result-object p1

    invoke-virtual {v0, v1, p1}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    new-instance p1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda20;

    invoke-direct {p1, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda20;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_1b
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_1b} :catch_1c

    goto :goto_24

    .line 133
    :catch_1c
    new-instance p1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda21;

    invoke-direct {p1, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda21;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V

    :goto_24
    return-void
.end method

.method synthetic lambda$preview$18$br-clivre-mobile-Main(Ljava/lang/String;Ljava/lang/String;Landroid/content/DialogInterface;I)V
    .registers 5

    .line 131
    sget-object p3, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    new-instance p4, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda22;

    invoke-direct {p4, p0, p1, p2}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda22;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/String;Ljava/lang/String;)V

    invoke-interface {p3, p4}, Ljava/util/concurrent/ExecutorService;->execute(Ljava/lang/Runnable;)V

    return-void
.end method

.method synthetic lambda$preview$19$br-clivre-mobile-Main(Ljava/lang/String;Ljava/lang/String;)V
    .registers 7

    .line 129
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_48

    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->isDestroyed()Z

    move-result v0

    if-eqz v0, :cond_d

    goto :goto_48

    .line 130
    :cond_d
    new-instance v0, Landroid/widget/ScrollView;

    invoke-direct {v0, p0}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V

    new-instance v1, Landroid/widget/TextView;

    invoke-direct {v1, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    const/16 v2, 0x20

    const/16 v3, 0x14

    invoke-virtual {v1, v2, v3, v2, v3}, Landroid/widget/TextView;->setPadding(IIII)V

    invoke-virtual {v1, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v0, v1}, Landroid/widget/ScrollView;->addView(Landroid/view/View;)V

    .line 131
    new-instance v1, Landroid/app/AlertDialog$Builder;

    invoke-direct {v1, p0}, Landroid/app/AlertDialog$Builder;-><init>(Landroid/content/Context;)V

    const-string v2, "Confira os dados privados antes de enviar \u00e0 IA"

    invoke-virtual {v1, v2}, Landroid/app/AlertDialog$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;

    move-result-object v1

    invoke-virtual {v1, v0}, Landroid/app/AlertDialog$Builder;->setView(Landroid/view/View;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    const-string v1, "Cancelar"

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2}, Landroid/app/AlertDialog$Builder;->setNegativeButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object v0

    new-instance v1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;

    invoke-direct {v1, p0, p2, p1}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/String;Ljava/lang/String;)V

    const-string p1, "Anexar"

    invoke-virtual {v0, p1, v1}, Landroid/app/AlertDialog$Builder;->setPositiveButton(Ljava/lang/CharSequence;Landroid/content/DialogInterface$OnClickListener;)Landroid/app/AlertDialog$Builder;

    move-result-object p1

    .line 134
    invoke-virtual {p1}, Landroid/app/AlertDialog$Builder;->show()Landroid/app/AlertDialog;

    :cond_48
    :goto_48
    return-void
.end method

.method synthetic lambda$preview$20$br-clivre-mobile-Main()V
    .registers 2

    .line 137
    const-string v0, "Escolha um texto UTF-8 de at\u00e9 12 KB."

    invoke-virtual {p0, v0}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
    .registers 6

    .line 140
    invoke-super {p0, p1, p2, p3}, Landroid/app/Activity;->onActivityResult(IILandroid/content/Intent;)V

    invoke-static {p0, p1, p2, p3}, Lbr/clivre/mobile/Controls;->result(Landroid/app/Activity;IILandroid/content/Intent;)Z

    move-result v0

    if-eqz v0, :cond_a

    return-void

    :cond_a
    const/16 v0, 0xc

    const/4 v1, -0x1

    if-ne p1, v0, :cond_21

    if-ne p2, v1, :cond_21

    if-eqz p3, :cond_21

    .line 141
    new-instance p1, Ljava/lang/Thread;

    new-instance p2, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;

    invoke-direct {p2, p0, p3}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;-><init>(Lbr/clivre/mobile/Main;Landroid/content/Intent;)V

    invoke-direct {p1, p2}, Ljava/lang/Thread;-><init>(Ljava/lang/Runnable;)V

    invoke-virtual {p1}, Ljava/lang/Thread;->start()V

    return-void

    :cond_21
    const/16 v0, 0xa

    if-ne p1, v0, :cond_54

    if-ne p2, v1, :cond_54

    if-eqz p3, :cond_54

    .line 143
    sget-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string p2, "C\u00f3digo"

    invoke-virtual {p1, p2}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result p1

    if-nez p1, :cond_4e

    sget-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string p2, "Iniciando"

    invoke-virtual {p1, p2}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result p1

    if-eqz p1, :cond_3e

    goto :goto_4e

    .line 144
    :cond_3e
    const-string p1, "Instalando\u2026"

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    .line 145
    sget-object p1, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    new-instance p2, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda14;

    invoke-direct {p2, p0, p3}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda14;-><init>(Lbr/clivre/mobile/Main;Landroid/content/Intent;)V

    invoke-interface {p1, p2}, Ljava/util/concurrent/ExecutorService;->execute(Ljava/lang/Runnable;)V

    return-void

    .line 143
    :cond_4e
    :goto_4e
    const-string p1, "Pare a ponte antes de instalar."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    :cond_54
    const/16 v0, 0x9

    if-ne p1, v0, :cond_af

    if-ne p2, v1, :cond_af

    if-nez p3, :cond_5d

    goto :goto_af

    .line 156
    :cond_5d
    :try_start_5d
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getAssets()Landroid/content/res/AssetManager;

    move-result-object p1

    const-string p2, "Submod.zip"

    invoke-virtual {p1, p2}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object p1
    :try_end_67
    .catch Ljava/lang/Exception; {:try_start_5d .. :try_end_67} :catch_aa

    :try_start_67
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object p2

    invoke-virtual {p3}, Landroid/content/Intent;->getData()Landroid/net/Uri;

    move-result-object p3

    invoke-virtual {p2, p3}, Landroid/content/ContentResolver;->openOutputStream(Landroid/net/Uri;)Ljava/io/OutputStream;

    move-result-object p2
    :try_end_73
    .catchall {:try_start_67 .. :try_end_73} :catchall_9e

    const/16 p3, 0x2000

    .line 157
    :try_start_75
    new-array p3, p3, [B

    :goto_77
    invoke-virtual {p1, p3}, Ljava/io/InputStream;->read([B)I

    move-result v0

    if-lez v0, :cond_82

    const/4 v1, 0x0

    invoke-virtual {p2, p3, v1, v0}, Ljava/io/OutputStream;->write([BII)V
    :try_end_81
    .catchall {:try_start_75 .. :try_end_81} :catchall_92

    goto :goto_77

    :cond_82
    if-eqz p2, :cond_87

    .line 158
    :try_start_84
    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V
    :try_end_87
    .catchall {:try_start_84 .. :try_end_87} :catchall_9e

    :cond_87
    if-eqz p1, :cond_8c

    :try_start_89
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_8c
    .catch Ljava/lang/Exception; {:try_start_89 .. :try_end_8c} :catch_aa

    :cond_8c
    const-string p1, "ZIP salvo."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    return-void

    :catchall_92
    move-exception p3

    if-eqz p2, :cond_9d

    .line 156
    :try_start_95
    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V
    :try_end_98
    .catchall {:try_start_95 .. :try_end_98} :catchall_99

    goto :goto_9d

    :catchall_99
    move-exception p2

    :try_start_9a
    invoke-virtual {p3, p2}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_9d
    :goto_9d
    throw p3
    :try_end_9e
    .catchall {:try_start_9a .. :try_end_9e} :catchall_9e

    :catchall_9e
    move-exception p2

    if-eqz p1, :cond_a9

    :try_start_a1
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_a4
    .catchall {:try_start_a1 .. :try_end_a4} :catchall_a5

    goto :goto_a9

    :catchall_a5
    move-exception p1

    :try_start_a6
    invoke-virtual {p2, p1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_a9
    :goto_a9
    throw p2
    :try_end_aa
    .catch Ljava/lang/Exception; {:try_start_a6 .. :try_end_aa} :catch_aa

    .line 158
    :catch_aa
    const-string p1, "N\u00e3o foi poss\u00edvel salvar o ZIP."

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->toast(Ljava/lang/String;)V

    :cond_af
    :goto_af
    return-void
.end method

.method public onCreate(Landroid/os/Bundle;)V
    .registers 20

    move-object/from16 v8, p0

    .line 21
    invoke-super/range {p0 .. p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V

    invoke-virtual/range {p0 .. p0}, Lbr/clivre/mobile/Main;->getWindow()Landroid/view/Window;

    move-result-object v0

    const/16 v1, 0x2000

    invoke-virtual {v0, v1}, Landroid/view/Window;->addFlags(I)V

    .line 22
    new-instance v0, Landroid/widget/ScrollView;

    invoke-direct {v0, v8}, Landroid/widget/ScrollView;-><init>(Landroid/content/Context;)V

    new-instance v1, Landroid/widget/LinearLayout;

    invoke-direct {v1, v8}, Landroid/widget/LinearLayout;-><init>(Landroid/content/Context;)V

    iput-object v1, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    const/4 v2, 0x1

    invoke-virtual {v1, v2}, Landroid/widget/LinearLayout;->setOrientation(I)V

    .line 23
    invoke-virtual/range {p0 .. p0}, Lbr/clivre/mobile/Main;->getResources()Landroid/content/res/Resources;

    move-result-object v1

    invoke-virtual {v1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;

    move-result-object v1

    iget v1, v1, Landroid/util/DisplayMetrics;->density:F

    const/high16 v3, 0x41a00000    # 20.0f

    mul-float/2addr v1, v3

    float-to-int v1, v1

    iget-object v3, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v3, v1, v1, v1, v1}, Landroid/widget/LinearLayout;->setPadding(IIII)V

    iget-object v1, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v1}, Landroid/widget/ScrollView;->addView(Landroid/view/View;)V

    const v1, -0xc050a

    invoke-virtual {v0, v1}, Landroid/widget/ScrollView;->setBackgroundColor(I)V

    invoke-virtual {v8, v0}, Lbr/clivre/mobile/Main;->setContentView(Landroid/view/View;)V

    .line 24
    const-string v0, "Conversa Livre"

    const/16 v1, 0x1e

    invoke-virtual {v8, v0, v1}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    const-string v0, "ANDROID   /    0.3.3"

    const/16 v1, 0xd

    invoke-virtual {v8, v0, v1}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 25
    const-string v0, "1   Instale o submod"

    const/16 v9, 0x14

    invoke-virtual {v8, v0, v9}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 26
    const-string v0, "Com o jogo fechado, selecione a pasta game do MASL e toque em Usar esta pasta. S\u00f3 precisa fazer isso uma vez."

    const/16 v10, 0x10

    invoke-virtual {v8, v0, v10}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 27
    const-string v0, "cl"

    const/4 v1, 0x0

    invoke-virtual {v8, v0, v1}, Lbr/clivre/mobile/Main;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v7

    .line 28
    const-string v0, "pin"

    invoke-interface {v7, v0}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v0

    .line 29
    invoke-virtual/range {p0 .. p0}, Lbr/clivre/mobile/Main;->getPackageManager()Landroid/content/pm/PackageManager;

    move-result-object v3

    const-string v4, "com.z.mas.portby.just6889"

    invoke-virtual {v3, v4}, Landroid/content/pm/PackageManager;->getLaunchIntentForPackage(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object v3

    if-nez v3, :cond_7e

    .line 30
    new-instance v3, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda1;

    invoke-direct {v3, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda1;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v4, "Baixar MASL 3.0.2"

    invoke-virtual {v8, v4, v3}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    :cond_7e
    if-eqz v0, :cond_83

    .line 32
    const-string v0, "Reinstalar no MASL"

    goto :goto_85

    :cond_83
    const-string v0, "Instalar no MASL"

    :goto_85
    new-instance v3, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda3;

    invoke-direct {v3, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda3;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {v8, v0, v3}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 37
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda4;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda4;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v3, "Alternativa \u2022 Salvar ZIP"

    invoke-virtual {v8, v3, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 38
    const-string v0, "2   Escolha a conex\u00e3o"

    invoke-virtual {v8, v0, v9}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 39
    new-instance v6, Landroid/widget/Spinner;

    invoke-direct {v6, v8}, Landroid/widget/Spinner;-><init>(Landroid/content/Context;)V

    new-instance v0, Landroid/widget/ArrayAdapter;

    const/16 v3, 0x8

    new-array v4, v3, [Ljava/lang/String;

    const-string v5, "Demo offline"

    aput-object v5, v4, v1

    const-string v5, "Gemini"

    aput-object v5, v4, v2

    const-string v5, "OpenAI"

    const/4 v11, 0x2

    aput-object v5, v4, v11

    const-string v5, "Grok"

    const/4 v12, 0x3

    aput-object v5, v4, v12

    const-string v5, "AionLabs"

    const/4 v13, 0x4

    aput-object v5, v4, v13

    const-string v5, "Ollama local"

    const/4 v14, 0x5

    aput-object v5, v4, v14

    const/4 v14, 0x6

    const-string v5, "Groq"

    aput-object v5, v4, v14

    const/4 v14, 0x7

    const-string v5, "OpenRouter"

    aput-object v5, v4, v14

    const/4 v14, 0x5

    const v5, 0x1090009

    invoke-direct {v0, v8, v5, v4}, Landroid/widget/ArrayAdapter;-><init>(Landroid/content/Context;I[Ljava/lang/Object;)V

    invoke-virtual {v6, v0}, Landroid/widget/Spinner;->setAdapter(Landroid/widget/SpinnerAdapter;)V

    iget-object v0, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v6}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    const-string v0, "provider"

    invoke-interface {v7, v0, v1}, Landroid/content/SharedPreferences;->getInt(Ljava/lang/String;I)I

    move-result v0

    invoke-virtual {v6, v0}, Landroid/widget/Spinner;->setSelection(I)V

    .line 40
    new-instance v5, Landroid/widget/EditText;

    invoke-direct {v5, v8}, Landroid/widget/EditText;-><init>(Landroid/content/Context;)V

    const-string v0, "Chave de API"

    invoke-virtual {v5, v0}, Landroid/widget/EditText;->setHint(Ljava/lang/CharSequence;)V

    const/16 v0, 0x81

    invoke-virtual {v5, v0}, Landroid/widget/EditText;->setInputType(I)V

    invoke-virtual {v5, v1}, Landroid/widget/EditText;->setSaveEnabled(Z)V

    invoke-virtual {v5, v11}, Landroid/widget/EditText;->setImportantForAutofill(I)V

    iget-object v0, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v5}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 41
    new-instance v4, Landroid/widget/EditText;

    invoke-direct {v4, v8}, Landroid/widget/EditText;-><init>(Landroid/content/Context;)V

    const-string v0, "Modelo opcional"

    invoke-virtual {v4, v0}, Landroid/widget/EditText;->setHint(Ljava/lang/CharSequence;)V

    invoke-virtual {v4}, Landroid/widget/EditText;->setSingleLine()V

    iget-object v0, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v4}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 42
    new-array v3, v3, [Ljava/lang/String;

    const-string v0, "demo"

    aput-object v0, v3, v1

    const-string v0, "gemini"

    aput-object v0, v3, v2

    const-string v0, "openai-compat"

    aput-object v0, v3, v11

    const-string v0, "grok"

    aput-object v0, v3, v12

    const-string v0, "aionlabs"

    aput-object v0, v3, v13

    const-string v0, "ollama"

    aput-object v0, v3, v14

    const/4 v14, 0x6

    const-string v0, "groq"

    aput-object v0, v3, v14

    const/4 v14, 0x7

    const-string v0, "openrouter"

    aput-object v0, v3, v14

    const/4 v14, 0x5

    .line 43
    new-instance v2, Landroid/widget/Button;

    invoke-direct {v2, v8}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V

    const-string v0, "Apagar chave salva deste provedor"

    invoke-virtual {v2, v0}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V

    invoke-virtual {v2, v1}, Landroid/widget/Button;->setAllCaps(Z)V

    iget-object v0, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v2}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    .line 44
    new-instance v17, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;

    move-object/from16 v11, v17

    move-object v12, v3

    move-object v13, v6

    move-object v14, v7

    move-object v15, v5

    move-object/from16 v16, v2

    invoke-direct/range {v11 .. v16}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;-><init>([Ljava/lang/String;Landroid/widget/Spinner;Landroid/content/SharedPreferences;Landroid/widget/EditText;Landroid/widget/Button;)V

    .line 50
    new-instance v11, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;

    move-object v0, v11

    move-object/from16 v1, p0

    move-object v12, v2

    move-object v2, v7

    move-object v13, v3

    move-object v14, v4

    move-object v4, v6

    move-object v10, v6

    move-object/from16 v6, v17

    invoke-direct/range {v0 .. v6}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;-><init>(Lbr/clivre/mobile/Main;Landroid/content/SharedPreferences;[Ljava/lang/String;Landroid/widget/Spinner;Landroid/widget/EditText;Ljava/lang/Runnable;)V

    invoke-virtual {v12, v11}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    .line 55
    new-instance v11, Lbr/clivre/mobile/Main$2;

    move-object v0, v11

    move-object v2, v15

    move-object v3, v14

    move-object v4, v7

    move-object v5, v13

    invoke-direct/range {v0 .. v6}, Lbr/clivre/mobile/Main$2;-><init>(Lbr/clivre/mobile/Main;Landroid/widget/EditText;Landroid/widget/EditText;Landroid/content/SharedPreferences;[Ljava/lang/String;Ljava/lang/Runnable;)V

    invoke-virtual {v10, v11}, Landroid/widget/Spinner;->setOnItemSelectedListener(Landroid/widget/AdapterView$OnItemSelectedListener;)V

    .line 63
    const-string v0, "Ao iniciar, a chave fica salva com criptografia neste aparelho. Na nuvem, o provedor recebe mensagens e contexto e pode cobrar. A demo usa respostas simuladas."

    const/16 v11, 0xf

    invoke-virtual {v8, v0, v11}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 64
    new-instance v12, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda7;

    move-object v0, v12

    move-object v2, v10

    move-object v3, v15

    move-object v4, v13

    move-object v5, v7

    move-object v6, v14

    move-object/from16 v7, v17

    invoke-direct/range {v0 .. v7}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda7;-><init>(Lbr/clivre/mobile/Main;Landroid/widget/Spinner;Landroid/widget/EditText;[Ljava/lang/String;Landroid/content/SharedPreferences;Landroid/widget/EditText;Ljava/lang/Runnable;)V

    invoke-static {v8, v10, v14, v12}, Lbr/clivre/mobile/Controls;->confirm(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;)Landroid/view/View$OnClickListener;

    move-result-object v12

    const-string v0, "Iniciar ponte"

    invoke-virtual {v8, v0, v12}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    iget-object v0, v8, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-static {v8, v0}, Lbr/clivre/mobile/Controls;->add(Landroid/app/Activity;Landroid/widget/LinearLayout;)V

    .line 85
    const-string v0, ""

    invoke-virtual {v8, v0, v9}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    move-result-object v0

    iput-object v0, v8, Lbr/clivre/mobile/Main;->status:Landroid/widget/TextView;

    const-string v0, "3   Deixe o app aberto em segundo plano. No MAS, abra Talk \u2192 Conversar livremente. Na instala\u00e7\u00e3o manual, digite o c\u00f3digo acima."

    const/16 v1, 0x10

    invoke-virtual {v8, v0, v1}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 86
    const-string v0, "A ponte fecha sozinha? Em Bateria, escolha Conversa Livre e desative a otimiza\u00e7\u00e3o s\u00f3 para este app. Em Xiaomi, Redmi e POCO procure Sem restri\u00e7\u00f5es. Isso pode aumentar o consumo. Ao terminar, toque em Parar ponte."

    invoke-virtual {v8, v0, v11}, Lbr/clivre/mobile/Main;->text(Ljava/lang/String;I)Landroid/widget/TextView;

    .line 87
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda8;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda8;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v1, "Abrir ajustes de bateria"

    invoke-virtual {v8, v1, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 91
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda9;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda9;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v1, "Abrir MASL"

    invoke-virtual {v8, v1, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 96
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda10;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda10;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v1, "Anexar arquivo"

    invoke-virtual {v8, v1, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 100
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda12;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda12;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v1, "Ver atualiza\u00e7\u00f5es"

    invoke-virtual {v8, v1, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    .line 111
    new-instance v0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda2;

    invoke-direct {v0, v8}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda2;-><init>(Lbr/clivre/mobile/Main;)V

    const-string v1, "Parar ponte"

    invoke-virtual {v8, v1, v0}, Lbr/clivre/mobile/Main;->button(Ljava/lang/String;Landroid/view/View$OnClickListener;)V

    return-void
.end method

.method protected onPause()V
    .registers 3

    .line 14
    iget-object v0, p0, Lbr/clivre/mobile/Main;->ui:Landroid/os/Handler;

    iget-object v1, p0, Lbr/clivre/mobile/Main;->refresh:Ljava/lang/Runnable;

    invoke-virtual {v0, v1}, Landroid/os/Handler;->removeCallbacks(Ljava/lang/Runnable;)V

    invoke-super {p0}, Landroid/app/Activity;->onPause()V

    return-void
.end method

.method protected onResume()V
    .registers 2

    .line 13
    invoke-super {p0}, Landroid/app/Activity;->onResume()V

    iget-object v0, p0, Lbr/clivre/mobile/Main;->refresh:Ljava/lang/Runnable;

    invoke-interface {v0}, Ljava/lang/Runnable;->run()V

    return-void
.end method

.method preview(Landroid/net/Uri;)V
    .registers 10

    .line 119
    :try_start_0
    const-string v0, "content"

    invoke-virtual {p1}, Landroid/net/Uri;->getScheme()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_92

    .line 120
    const-string v0, "_display_name"

    .line 121
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v1

    const/4 v2, 0x1

    new-array v3, v2, [Ljava/lang/String;

    const/4 v7, 0x0

    aput-object v0, v3, v7

    const/4 v5, 0x0

    const/4 v6, 0x0

    const/4 v4, 0x0

    move-object v2, p1

    invoke-virtual/range {v1 .. v6}, Landroid/content/ContentResolver;->query(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;)Landroid/database/Cursor;

    move-result-object v0
    :try_end_20
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_20} :catch_98

    :try_start_20
    invoke-virtual {p0}, Lbr/clivre/mobile/Main;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object v1

    invoke-virtual {v1, p1}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;

    move-result-object p1
    :try_end_28
    .catchall {:try_start_20 .. :try_end_28} :catchall_86

    if-eqz v0, :cond_74

    .line 122
    :try_start_2a
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z

    move-result v1

    if-eqz v1, :cond_74

    if-eqz p1, :cond_74

    .line 123
    invoke-interface {v0, v7}, Landroid/database/Cursor;->getString(I)Ljava/lang/String;

    move-result-object v1

    const/16 v2, 0x3001

    .line 124
    new-array v3, v2, [B

    move v4, v7

    :goto_3b
    if-ge v4, v2, :cond_47

    rsub-int v5, v4, 0x3001

    .line 125
    invoke-virtual {p1, v3, v4, v5}, Ljava/io/InputStream;->read([BII)I

    move-result v5

    if-lez v5, :cond_47

    add-int/2addr v4, v5

    goto :goto_3b

    :cond_47
    if-eq v4, v2, :cond_6e

    .line 127
    sget-object v2, Ljava/nio/charset/StandardCharsets;->UTF_8:Ljava/nio/charset/Charset;

    invoke-virtual {v2}, Ljava/nio/charset/Charset;->newDecoder()Ljava/nio/charset/CharsetDecoder;

    move-result-object v2

    invoke-static {v3, v7, v4}, Ljava/nio/ByteBuffer;->wrap([BII)Ljava/nio/ByteBuffer;

    move-result-object v3

    invoke-virtual {v2, v3}, Ljava/nio/charset/CharsetDecoder;->decode(Ljava/nio/ByteBuffer;)Ljava/nio/CharBuffer;

    move-result-object v2

    invoke-virtual {v2}, Ljava/nio/CharBuffer;->toString()Ljava/lang/String;

    move-result-object v2

    .line 128
    new-instance v3, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda23;

    invoke-direct {v3, p0, v2, v1}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda23;-><init>(Lbr/clivre/mobile/Main;Ljava/lang/String;Ljava/lang/String;)V

    invoke-virtual {p0, v3}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V
    :try_end_63
    .catchall {:try_start_2a .. :try_end_63} :catchall_7a

    if-eqz p1, :cond_68

    .line 136
    :try_start_65
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_68
    .catchall {:try_start_65 .. :try_end_68} :catchall_86

    :cond_68
    if-eqz v0, :cond_a0

    :try_start_6a
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :try_end_6d
    .catch Ljava/lang/Exception; {:try_start_6a .. :try_end_6d} :catch_98

    goto :goto_a0

    .line 126
    :cond_6e
    :try_start_6e
    new-instance v1, Ljava/io/IOException;

    invoke-direct {v1}, Ljava/io/IOException;-><init>()V

    throw v1

    .line 122
    :cond_74
    new-instance v1, Ljava/io/IOException;

    invoke-direct {v1}, Ljava/io/IOException;-><init>()V

    throw v1
    :try_end_7a
    .catchall {:try_start_6e .. :try_end_7a} :catchall_7a

    :catchall_7a
    move-exception v1

    if-eqz p1, :cond_85

    .line 121
    :try_start_7d
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_80
    .catchall {:try_start_7d .. :try_end_80} :catchall_81

    goto :goto_85

    :catchall_81
    move-exception p1

    :try_start_82
    invoke-virtual {v1, p1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_85
    :goto_85
    throw v1
    :try_end_86
    .catchall {:try_start_82 .. :try_end_86} :catchall_86

    :catchall_86
    move-exception p1

    if-eqz v0, :cond_91

    :try_start_89
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :try_end_8c
    .catchall {:try_start_89 .. :try_end_8c} :catchall_8d

    goto :goto_91

    :catchall_8d
    move-exception v0

    :try_start_8e
    invoke-virtual {p1, v0}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_91
    :goto_91
    throw p1

    .line 119
    :cond_92
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
    :try_end_98
    .catch Ljava/lang/Exception; {:try_start_8e .. :try_end_98} :catch_98

    .line 137
    :catch_98
    new-instance p1, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda24;

    invoke-direct {p1, p0}, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda24;-><init>(Lbr/clivre/mobile/Main;)V

    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Main;->runOnUiThread(Ljava/lang/Runnable;)V

    :cond_a0
    :goto_a0
    return-void
.end method

.method text(Ljava/lang/String;I)Landroid/widget/TextView;
    .registers 4

    .line 16
    new-instance v0, Landroid/widget/TextView;

    invoke-direct {v0, p0}, Landroid/widget/TextView;-><init>(Landroid/content/Context;)V

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    int-to-float p1, p2

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setTextSize(F)V

    const p1, -0xdbc0ca

    invoke-virtual {v0, p1}, Landroid/widget/TextView;->setTextColor(I)V

    const/4 p1, 0x0

    const/16 p2, 0x10

    invoke-virtual {v0, p1, p2, p1, p2}, Landroid/widget/TextView;->setPadding(IIII)V

    iget-object p1, p0, Lbr/clivre/mobile/Main;->column:Landroid/widget/LinearLayout;

    invoke-virtual {p1, v0}, Landroid/widget/LinearLayout;->addView(Landroid/view/View;)V

    return-object v0
.end method

.method toast(Ljava/lang/String;)V
    .registers 3

    const/4 v0, 0x1

    .line 19
    invoke-static {p0, p1, v0}, Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;

    move-result-object p1

    invoke-virtual {p1}, Landroid/widget/Toast;->show()V

    return-void
.end method
