.class public final synthetic Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Landroid/view/View$OnClickListener;


# instance fields
.field public final synthetic f$0:Lbr/clivre/mobile/Main;

.field public final synthetic f$1:Landroid/content/SharedPreferences;

.field public final synthetic f$2:[Ljava/lang/String;

.field public final synthetic f$3:Landroid/widget/Spinner;

.field public final synthetic f$4:Landroid/widget/EditText;

.field public final synthetic f$5:Ljava/lang/Runnable;


# direct methods
.method public synthetic constructor <init>(Lbr/clivre/mobile/Main;Landroid/content/SharedPreferences;[Ljava/lang/String;Landroid/widget/Spinner;Landroid/widget/EditText;Ljava/lang/Runnable;)V
    .registers 7

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$0:Lbr/clivre/mobile/Main;

    iput-object p2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$1:Landroid/content/SharedPreferences;

    iput-object p3, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$2:[Ljava/lang/String;

    iput-object p4, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$3:Landroid/widget/Spinner;

    iput-object p5, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$4:Landroid/widget/EditText;

    iput-object p6, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$5:Ljava/lang/Runnable;

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/view/View;)V
    .registers 9

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$0:Lbr/clivre/mobile/Main;

    iget-object v1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$1:Landroid/content/SharedPreferences;

    iget-object v2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$2:[Ljava/lang/String;

    iget-object v3, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$3:Landroid/widget/Spinner;

    iget-object v4, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$4:Landroid/widget/EditText;

    iget-object v5, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda6;->f$5:Ljava/lang/Runnable;

    move-object v6, p1

    invoke-virtual/range {v0 .. v6}, Lbr/clivre/mobile/Main;->lambda$onCreate$4$br-clivre-mobile-Main(Landroid/content/SharedPreferences;[Ljava/lang/String;Landroid/widget/Spinner;Landroid/widget/EditText;Ljava/lang/Runnable;Landroid/view/View;)V

    return-void
.end method
