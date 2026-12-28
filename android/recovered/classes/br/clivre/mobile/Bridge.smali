.class public Lbr/clivre/mobile/Bridge;
.super Landroid/app/Service;
.source "Bridge.java"


# static fields
.field static volatile pendingKey:Ljava/lang/String;

.field static volatile status:Ljava/lang/String;

.field static final worker:Ljava/util/concurrent/ExecutorService;


# direct methods
.method static constructor <clinit>()V
    .registers 1

    .line 9
    invoke-static {}, Ljava/util/concurrent/Executors;->newSingleThreadExecutor()Ljava/util/concurrent/ExecutorService;

    move-result-object v0

    sput-object v0, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    .line 11
    const-string v0, "Ponte desligada"

    sput-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    return-void
.end method

.method public constructor <init>()V
    .registers 1

    .line 8
    invoke-direct {p0}, Landroid/app/Service;-><init>()V

    return-void
.end method

.method static active()Z
    .registers 2

    .line 12
    sget-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string v1, "Falha"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-nez v0, :cond_16

    sget-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string v1, "Ponte desligada"

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-nez v0, :cond_16

    const/4 v0, 0x1

    goto :goto_17

    :cond_16
    const/4 v0, 0x0

    :goto_17
    return v0
.end method

.method static synthetic lambda$onDestroy$1()V
    .registers 5

    .line 36
    const-string v0, "Ponte desligada"

    const-string v1, "Parando\u2026"

    :try_start_4
    invoke-static {}, Lcom/chaquo/python/Python;->isStarted()Z

    move-result v2

    if-eqz v2, :cond_1c

    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v2

    const-string v3, "session"

    invoke-virtual {v2, v3}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v2

    const-string v3, "stop"

    const/4 v4, 0x0

    new-array v4, v4, [Ljava/lang/Object;

    invoke-virtual {v2, v3, v4}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;
    :try_end_1c
    .catchall {:try_start_4 .. :try_end_1c} :catchall_27

    .line 37
    :cond_1c
    sget-object v2, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_26

    sput-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    :cond_26
    return-void

    :catchall_27
    move-exception v2

    sget-object v3, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    invoke-virtual {v3, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_32

    sput-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    :cond_32
    throw v2
.end method


# virtual methods
.method synthetic lambda$onStartCommand$0$br-clivre-mobile-Bridge(Landroid/content/Intent;Ljava/lang/String;I)V
    .registers 12

    .line 24
    const-string v0, "provider"

    const-string v1, "cl"

    .line 0
    const-string v2, "C\u00f3digo de conex\u00e3o  \u2022  "

    const/4 v3, 0x0

    .line 24
    :try_start_7
    invoke-virtual {p0, v1, v3}, Lbr/clivre/mobile/Bridge;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v4

    invoke-virtual {p1, v0}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v5

    invoke-static {v4, v5, p2}, Lbr/clivre/mobile/Vault;->resolve(Landroid/content/SharedPreferences;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p2
    :try_end_13
    .catch Ljava/lang/Exception; {:try_start_7 .. :try_end_13} :catch_6f

    .line 26
    :try_start_13
    invoke-static {}, Lcom/chaquo/python/Python;->isStarted()Z

    move-result v4

    if-nez v4, :cond_25

    new-instance v4, Lcom/chaquo/python/android/AndroidPlatform;

    invoke-virtual {p0}, Lbr/clivre/mobile/Bridge;->getApplicationContext()Landroid/content/Context;

    move-result-object v5

    invoke-direct {v4, v5}, Lcom/chaquo/python/android/AndroidPlatform;-><init>(Landroid/content/Context;)V

    invoke-static {v4}, Lcom/chaquo/python/Python;->start(Lcom/chaquo/python/Python$Platform;)V

    .line 27
    :cond_25
    invoke-static {}, Lcom/chaquo/python/Python;->getInstance()Lcom/chaquo/python/Python;

    move-result-object v4

    const-string v5, "session"

    invoke-virtual {v4, v5}, Lcom/chaquo/python/Python;->getModule(Ljava/lang/String;)Lcom/chaquo/python/PyObject;

    move-result-object v4

    const-string v5, "launch"

    invoke-virtual {p0}, Lbr/clivre/mobile/Bridge;->getFilesDir()Ljava/io/File;

    move-result-object v6

    invoke-virtual {v6}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;

    move-result-object v6

    invoke-virtual {p1, v0}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object v0

    const-string v7, "model"

    invoke-virtual {p1, v7}, Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;

    move-result-object p1

    invoke-virtual {p0, v1, v3}, Lbr/clivre/mobile/Bridge;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;

    move-result-object v1

    const-string v3, "pin"

    const-string v7, ""

    invoke-interface {v1, v3, v7}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v1

    filled-new-array {v6, v0, p2, p1, v1}, [Ljava/lang/Object;

    move-result-object p1

    invoke-static {p0, p1}, Lbr/clivre/mobile/Controls;->options(Landroid/content/Context;[Ljava/lang/Object;)[Ljava/lang/Object;

    move-result-object p1

    invoke-virtual {v4, v5, p1}, Lcom/chaquo/python/PyObject;->callAttr(Ljava/lang/String;[Ljava/lang/Object;)Lcom/chaquo/python/PyObject;

    move-result-object p1

    invoke-virtual {p1}, Lcom/chaquo/python/PyObject;->toString()Ljava/lang/String;

    move-result-object p1

    .line 28
    new-instance p2, Ljava/lang/StringBuilder;

    invoke-direct {p2, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p2, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p1

    invoke-virtual {p1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p1

    sput-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    goto :goto_7e

    .line 25
    :catch_6f
    const-string p1, "Falha na chave salva. Apague e cole a chave novamente."

    sput-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    invoke-virtual {p0, p3}, Lbr/clivre/mobile/Bridge;->stopSelf(I)V
    :try_end_76
    .catch Ljava/lang/Exception; {:try_start_13 .. :try_end_76} :catch_77

    return-void

    .line 29
    :catch_77
    const-string p1, "Falha ao iniciar. Verifique a configura\u00e7\u00e3o e a porta 18766."

    sput-object p1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    invoke-virtual {p0, p3}, Lbr/clivre/mobile/Bridge;->stopSelf(I)V

    :goto_7e
    return-void
.end method

.method public onBind(Landroid/content/Intent;)Landroid/os/IBinder;
    .registers 2

    const/4 p1, 0x0

    return-object p1
.end method

.method public onDestroy()V
    .registers 3

    .line 34
    sget-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string v1, "Falha"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-nez v0, :cond_e

    const-string v0, "Parando\u2026"

    sput-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    .line 35
    :cond_e
    sget-object v0, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    new-instance v1, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda1;

    invoke-direct {v1}, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda1;-><init>()V

    invoke-interface {v0, v1}, Ljava/util/concurrent/ExecutorService;->execute(Ljava/lang/Runnable;)V

    .line 39
    invoke-super {p0}, Landroid/app/Service;->onDestroy()V

    return-void
.end method

.method public onStartCommand(Landroid/content/Intent;II)I
    .registers 8

    .line 15
    const-class p2, Landroid/app/NotificationManager;

    invoke-virtual {p0, p2}, Lbr/clivre/mobile/Bridge;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;

    move-result-object p2

    check-cast p2, Landroid/app/NotificationManager;

    new-instance v0, Landroid/app/NotificationChannel;

    const/4 v1, 0x2

    const-string v2, "cl"

    const-string v3, "Conversa Livre"

    invoke-direct {v0, v2, v3, v1}, Landroid/app/NotificationChannel;-><init>(Ljava/lang/String;Ljava/lang/CharSequence;I)V

    invoke-virtual {p2, v0}, Landroid/app/NotificationManager;->createNotificationChannel(Landroid/app/NotificationChannel;)V

    .line 16
    new-instance p2, Landroid/content/Intent;

    const-class v0, Lbr/clivre/mobile/Main;

    invoke-direct {p2, p0, v0}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V

    const/high16 v0, 0x4000000

    const/4 v1, 0x0

    invoke-static {p0, v1, p2, v0}, Landroid/app/PendingIntent;->getActivity(Landroid/content/Context;ILandroid/content/Intent;I)Landroid/app/PendingIntent;

    move-result-object p2

    .line 17
    new-instance v0, Landroid/app/Notification$Builder;

    invoke-direct {v0, p0, v2}, Landroid/app/Notification$Builder;-><init>(Landroid/content/Context;Ljava/lang/String;)V

    const v1, 0x1080077

    invoke-virtual {v0, v1}, Landroid/app/Notification$Builder;->setSmallIcon(I)Landroid/app/Notification$Builder;

    move-result-object v0

    .line 18
    invoke-virtual {v0, v3}, Landroid/app/Notification$Builder;->setContentTitle(Ljava/lang/CharSequence;)Landroid/app/Notification$Builder;

    move-result-object v0

    const-string v1, "Toque para ver o c\u00f3digo ou parar a ponte"

    invoke-virtual {v0, v1}, Landroid/app/Notification$Builder;->setContentText(Ljava/lang/CharSequence;)Landroid/app/Notification$Builder;

    move-result-object v0

    invoke-virtual {v0, p2}, Landroid/app/Notification$Builder;->setContentIntent(Landroid/app/PendingIntent;)Landroid/app/Notification$Builder;

    move-result-object p2

    const/4 v0, 0x1

    invoke-virtual {p2, v0}, Landroid/app/Notification$Builder;->setOngoing(Z)Landroid/app/Notification$Builder;

    move-result-object p2

    invoke-virtual {p2}, Landroid/app/Notification$Builder;->build()Landroid/app/Notification;

    move-result-object p2

    .line 17
    invoke-virtual {p0, v0, p2}, Lbr/clivre/mobile/Bridge;->startForeground(ILandroid/app/Notification;)V

    .line 19
    const-string p2, "Iniciando\u2026"

    sput-object p2, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    .line 20
    sget-object p2, Lbr/clivre/mobile/Bridge;->pendingKey:Ljava/lang/String;

    const/4 v0, 0x0

    sput-object v0, Lbr/clivre/mobile/Bridge;->pendingKey:Ljava/lang/String;

    .line 21
    sget-object v0, Lbr/clivre/mobile/Bridge;->worker:Ljava/util/concurrent/ExecutorService;

    new-instance v1, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;

    invoke-direct {v1, p0, p1, p2, p3}, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;-><init>(Lbr/clivre/mobile/Bridge;Landroid/content/Intent;Ljava/lang/String;I)V

    invoke-interface {v0, v1}, Ljava/util/concurrent/ExecutorService;->execute(Ljava/lang/Runnable;)V

    const/4 p1, 0x3

    return p1
.end method
