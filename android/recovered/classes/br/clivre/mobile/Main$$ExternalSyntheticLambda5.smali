.class public final synthetic Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:[Ljava/lang/String;

.field public final synthetic f$1:Landroid/widget/Spinner;

.field public final synthetic f$2:Landroid/content/SharedPreferences;

.field public final synthetic f$3:Landroid/widget/EditText;

.field public final synthetic f$4:Landroid/widget/Button;


# direct methods
.method public synthetic constructor <init>([Ljava/lang/String;Landroid/widget/Spinner;Landroid/content/SharedPreferences;Landroid/widget/EditText;Landroid/widget/Button;)V
    .registers 6

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$0:[Ljava/lang/String;

    iput-object p2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$1:Landroid/widget/Spinner;

    iput-object p3, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$2:Landroid/content/SharedPreferences;

    iput-object p4, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$3:Landroid/widget/EditText;

    iput-object p5, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$4:Landroid/widget/Button;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 6

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$0:[Ljava/lang/String;

    iget-object v1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$1:Landroid/widget/Spinner;

    iget-object v2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$2:Landroid/content/SharedPreferences;

    iget-object v3, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$3:Landroid/widget/EditText;

    iget-object v4, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda5;->f$4:Landroid/widget/Button;

    invoke-static {v0, v1, v2, v3, v4}, Lbr/clivre/mobile/Main;->lambda$onCreate$3([Ljava/lang/String;Landroid/widget/Spinner;Landroid/content/SharedPreferences;Landroid/widget/EditText;Landroid/widget/Button;)V

    return-void
.end method
