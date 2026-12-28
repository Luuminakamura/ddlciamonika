.class public final synthetic Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:I

.field public final synthetic f$1:[Ljava/lang/String;

.field public final synthetic f$2:Landroid/app/Activity;

.field public final synthetic f$3:Landroid/widget/Button;

.field public final synthetic f$4:[Ljava/lang/String;


# direct methods
.method public synthetic constructor <init>(I[Ljava/lang/String;Landroid/app/Activity;Landroid/widget/Button;[Ljava/lang/String;)V
    .registers 6

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput p1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$0:I

    iput-object p2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$1:[Ljava/lang/String;

    iput-object p3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$2:Landroid/app/Activity;

    iput-object p4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$3:Landroid/widget/Button;

    iput-object p5, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$4:[Ljava/lang/String;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 6

    .line 0
    iget v0, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$0:I

    iget-object v1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$1:[Ljava/lang/String;

    iget-object v2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$2:Landroid/app/Activity;

    iget-object v3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$3:Landroid/widget/Button;

    iget-object v4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda4;->f$4:[Ljava/lang/String;

    invoke-static {v0, v1, v2, v3, v4}, Lbr/clivre/mobile/Controls;->lambda$2(I[Ljava/lang/String;Landroid/app/Activity;Landroid/widget/Button;[Ljava/lang/String;)V

    return-void
.end method
