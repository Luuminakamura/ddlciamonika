.class public final synthetic Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field public final synthetic f$0:Landroid/app/Activity;

.field public final synthetic f$1:Landroid/widget/Spinner;

.field public final synthetic f$2:Landroid/widget/EditText;

.field public final synthetic f$3:Landroid/view/View$OnClickListener;


# direct methods
.method public synthetic constructor <init>(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;)V
    .registers 5

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$0:Landroid/app/Activity;

    iput-object p2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$1:Landroid/widget/Spinner;

    iput-object p3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$2:Landroid/widget/EditText;

    iput-object p4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$3:Landroid/view/View$OnClickListener;

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/view/View;)V
    .registers 6

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$0:Landroid/app/Activity;

    iget-object v1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$1:Landroid/widget/Spinner;

    iget-object v2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$2:Landroid/widget/EditText;

    iget-object v3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda17;->f$3:Landroid/view/View$OnClickListener;

    invoke-static {v0, v1, v2, v3, p1}, Lbr/clivre/mobile/Controls;->lambda$4(Landroid/app/Activity;Landroid/widget/Spinner;Landroid/widget/EditText;Landroid/view/View$OnClickListener;Landroid/view/View;)V

    return-void
.end method
