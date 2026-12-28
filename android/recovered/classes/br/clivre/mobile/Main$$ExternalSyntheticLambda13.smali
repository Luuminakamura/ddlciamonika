.class public final synthetic Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lbr/clivre/mobile/Main;

.field public final synthetic f$1:Landroid/content/Intent;


# direct methods
.method public synthetic constructor <init>(Lbr/clivre/mobile/Main;Landroid/content/Intent;)V
    .registers 3

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;->f$0:Lbr/clivre/mobile/Main;

    iput-object p2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;->f$1:Landroid/content/Intent;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 3

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;->f$0:Lbr/clivre/mobile/Main;

    iget-object v1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda13;->f$1:Landroid/content/Intent;

    invoke-virtual {v0, v1}, Lbr/clivre/mobile/Main;->lambda$onActivityResult$21$br-clivre-mobile-Main(Landroid/content/Intent;)V

    return-void
.end method
