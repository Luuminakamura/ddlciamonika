.class Lbr/clivre/mobile/Main$1;
.super Ljava/lang/Object;
.source "Main.java"

# interfaces
.implements Ljava/lang/Runnable;


# annotations
.annotation system Ldalvik/annotation/EnclosingClass;
    value = Lbr/clivre/mobile/Main;
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lbr/clivre/mobile/Main;


# direct methods
.method constructor <init>(Lbr/clivre/mobile/Main;)V
    .registers 2

    .line 12
    iput-object p1, p0, Lbr/clivre/mobile/Main$1;->this$0:Lbr/clivre/mobile/Main;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .registers 4

    .line 12
    iget-object v0, p0, Lbr/clivre/mobile/Main$1;->this$0:Lbr/clivre/mobile/Main;

    iget-object v0, v0, Lbr/clivre/mobile/Main;->status:Landroid/widget/TextView;

    sget-object v1, Lbr/clivre/mobile/Bridge;->status:Ljava/lang/String;

    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V

    iget-object v0, p0, Lbr/clivre/mobile/Main$1;->this$0:Lbr/clivre/mobile/Main;

    iget-object v0, v0, Lbr/clivre/mobile/Main;->ui:Landroid/os/Handler;

    const-wide/16 v1, 0x1f4

    invoke-virtual {v0, p0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z

    return-void
.end method
