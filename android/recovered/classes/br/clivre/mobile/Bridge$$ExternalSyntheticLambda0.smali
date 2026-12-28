.class public final synthetic Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lbr/clivre/mobile/Bridge;

.field public final synthetic f$1:Landroid/content/Intent;

.field public final synthetic f$2:Ljava/lang/String;

.field public final synthetic f$3:I


# direct methods
.method public synthetic constructor <init>(Lbr/clivre/mobile/Bridge;Landroid/content/Intent;Ljava/lang/String;I)V
    .registers 5

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$0:Lbr/clivre/mobile/Bridge;

    iput-object p2, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$1:Landroid/content/Intent;

    iput-object p3, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$2:Ljava/lang/String;

    iput p4, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$3:I

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 5

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$0:Lbr/clivre/mobile/Bridge;

    iget-object v1, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$1:Landroid/content/Intent;

    iget-object v2, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$2:Ljava/lang/String;

    iget v3, p0, Lbr/clivre/mobile/Bridge$$ExternalSyntheticLambda0;->f$3:I

    invoke-virtual {v0, v1, v2, v3}, Lbr/clivre/mobile/Bridge;->lambda$onStartCommand$0$br-clivre-mobile-Bridge(Landroid/content/Intent;Ljava/lang/String;I)V

    return-void
.end method
