.class public final synthetic Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:I

.field public final synthetic f$1:Landroid/app/Activity;

.field public final synthetic f$2:Landroid/net/Uri;


# direct methods
.method public synthetic constructor <init>(ILandroid/app/Activity;Landroid/net/Uri;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput p1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$0:I

    iput-object p2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$1:Landroid/app/Activity;

    iput-object p3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$2:Landroid/net/Uri;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 4

    .line 0
    iget v0, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$0:I

    iget-object v1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$1:Landroid/app/Activity;

    iget-object v2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda3;->f$2:Landroid/net/Uri;

    invoke-static {v0, v1, v2}, Lbr/clivre/mobile/Controls;->lambda$14(ILandroid/app/Activity;Landroid/net/Uri;)V

    return-void
.end method
