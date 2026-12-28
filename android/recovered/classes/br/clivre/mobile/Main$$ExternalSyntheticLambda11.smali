.class public final synthetic Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Landroid/content/DialogInterface$OnClickListener;


# instance fields
.field public final synthetic f$0:Lbr/clivre/mobile/Main;

.field public final synthetic f$1:Ljava/lang/String;

.field public final synthetic f$2:Ljava/lang/String;


# direct methods
.method public synthetic constructor <init>(Lbr/clivre/mobile/Main;Ljava/lang/String;Ljava/lang/String;)V
    .registers 4

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$0:Lbr/clivre/mobile/Main;

    iput-object p2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$1:Ljava/lang/String;

    iput-object p3, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$2:Ljava/lang/String;

    return-void
.end method


# virtual methods
.method public final onClick(Landroid/content/DialogInterface;I)V
    .registers 6

    .line 0
    iget-object v0, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$0:Lbr/clivre/mobile/Main;

    iget-object v1, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$1:Ljava/lang/String;

    iget-object v2, p0, Lbr/clivre/mobile/Main$$ExternalSyntheticLambda11;->f$2:Ljava/lang/String;

    invoke-virtual {v0, v1, v2, p1, p2}, Lbr/clivre/mobile/Main;->lambda$preview$18$br-clivre-mobile-Main(Ljava/lang/String;Ljava/lang/String;Landroid/content/DialogInterface;I)V

    return-void
.end method
