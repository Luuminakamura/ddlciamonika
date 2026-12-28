.class Lbr/clivre/mobile/Main$3;
.super Ljava/lang/Object;
.source "Main.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lbr/clivre/mobile/Main;->onCreate(Landroid/os/Bundle;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field attempts:I

.field final synthetic this$0:Lbr/clivre/mobile/Main;

.field final synthetic val$prefs:Landroid/content/SharedPreferences;

.field final synthetic val$updateKey:Ljava/lang/Runnable;


# direct methods
.method constructor <init>(Lbr/clivre/mobile/Main;Ljava/lang/Runnable;Landroid/content/SharedPreferences;)V
    .registers 4
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 76
    iput-object p1, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    iput-object p2, p0, Lbr/clivre/mobile/Main$3;->val$updateKey:Ljava/lang/Runnable;

    iput-object p3, p0, Lbr/clivre/mobile/Main$3;->val$prefs:Landroid/content/SharedPreferences;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    const/4 p1, 0x0

    iput p1, p0, Lbr/clivre/mobile/Main$3;->attempts:I

    return-void
.end method


# virtual methods
.method public run()V
    .registers 4

    .line 77
    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->val$updateKey:Ljava/lang/Runnable;

    invoke-interface {v0}, Ljava/lang/Runnable;->run()V

    .line 78
    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    invoke-virtual {v0}, Lbr/clivre/mobile/Main;->isFinishing()Z

    move-result v0

    if-nez v0, :cond_63

    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    invoke-virtual {v0}, Lbr/clivre/mobile/Main;->isDestroyed()Z

    move-result v0

    if-nez v0, :cond_63

    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    invoke-virtual {v0}, Lbr/clivre/mobile/Main;->hasWindowFocus()Z

    move-result v0

    if-nez v0, :cond_1e

    goto :goto_63

    .line 79
    :cond_1e
    sget-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string v1, "C\u00f3digo"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_46

    .line 80
    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    invoke-virtual {v0}, Lbr/clivre/mobile/Main;->getPackageManager()Landroid/content/pm/PackageManager;

    move-result-object v0

    const-string v1, "com.z.mas.portby.just6889"

    invoke-virtual {v0, v1}, Landroid/content/pm/PackageManager;->getLaunchIntentForPackage(Ljava/lang/String;)Landroid/content/Intent;

    move-result-object v0

    if-eqz v0, :cond_63

    .line 81
    iget-object v1, p0, Lbr/clivre/mobile/Main$3;->val$prefs:Landroid/content/SharedPreferences;

    const-string v2, "pin"

    invoke-interface {v1, v2}, Landroid/content/SharedPreferences;->contains(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_63

    iget-object v1, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    invoke-virtual {v1, v0}, Lbr/clivre/mobile/Main;->startActivity(Landroid/content/Intent;)V

    goto :goto_63

    .line 82
    :cond_46
    iget v0, p0, Lbr/clivre/mobile/Main$3;->attempts:I

    add-int/lit8 v0, v0, 0x1

    iput v0, p0, Lbr/clivre/mobile/Main$3;->attempts:I

    const/16 v1, 0x3c

    if-ge v0, v1, :cond_63

    sget-object v0, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    const-string v1, "Falha"

    invoke-virtual {v0, v1}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v0

    if-nez v0, :cond_63

    iget-object v0, p0, Lbr/clivre/mobile/Main$3;->this$0:Lbr/clivre/mobile/Main;

    iget-object v0, v0, Lbr/clivre/mobile/Main;->ui:Landroid/os/Handler;

    const-wide/16 v1, 0xfa

    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    :cond_63
    :goto_63
    return-void
.end method
