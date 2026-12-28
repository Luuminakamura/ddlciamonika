.class public final synthetic Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field public final synthetic f$0:I

.field public final synthetic f$1:Landroid/app/Activity;

.field public final synthetic f$2:[Ljava/lang/String;

.field public final synthetic f$3:Landroid/widget/Button;


# direct methods
.method public synthetic constructor <init>(ILandroid/app/Activity;[Ljava/lang/String;Landroid/widget/Button;)V
    .registers 5

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput p1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$0:I

    iput-object p2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$1:Landroid/app/Activity;

    iput-object p3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$2:[Ljava/lang/String;

    iput-object p4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$3:Landroid/widget/Button;

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/view/View;)V
    .registers 6

    .line 0
    iget v0, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$0:I

    iget-object v1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$1:Landroid/app/Activity;

    iget-object v2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$2:[Ljava/lang/String;

    iget-object v3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda1;->f$3:Landroid/widget/Button;

    invoke-static {v0, v1, v2, v3, p1}, Lbr/clivre/mobile/Controls;->lambda$0(ILandroid/app/Activity;[Ljava/lang/String;Landroid/widget/Button;Landroid/view/View;)V

    return-void
.end method
