.class public final synthetic Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Landroid/content/DialogInterface$OnClickListener;


# instance fields
.field public final synthetic f$0:Landroid/widget/Button;

.field public final synthetic f$1:[Ljava/lang/String;

.field public final synthetic f$2:I

.field public final synthetic f$3:[Ljava/lang/String;

.field public final synthetic f$4:Landroid/app/Activity;


# direct methods
.method public synthetic constructor <init>(Landroid/widget/Button;[Ljava/lang/String;I[Ljava/lang/String;Landroid/app/Activity;)V
    .registers 6

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$0:Landroid/widget/Button;

    iput-object p2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$1:[Ljava/lang/String;

    iput p3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$2:I

    iput-object p4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$3:[Ljava/lang/String;

    iput-object p5, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$4:Landroid/app/Activity;

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/content/DialogInterface;I)V
    .registers 10

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$0:Landroid/widget/Button;

    iget-object v1, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$1:[Ljava/lang/String;

    iget v2, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$2:I

    iget-object v3, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$3:[Ljava/lang/String;

    iget-object v4, p0, Lbr/clivre/mobile/Controls$$ExternalSyntheticLambda0;->f$4:Landroid/app/Activity;

    move-object v5, p1

    move v6, p2

    invoke-static/range {v0 .. v6}, Lbr/clivre/mobile/Controls;->lambda$1(Landroid/widget/Button;[Ljava/lang/String;I[Ljava/lang/String;Landroid/app/Activity;Landroid/content/DialogInterface;I)V

    return-void
.end method
