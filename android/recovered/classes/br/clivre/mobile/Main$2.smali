.class Lbr/clivre/mobile/Main$2;
.super Ljava/lang/Object;
.source "Main.java"

# interfaces
.implements Landroid/widget/AdapterView$OnItemSelectedListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lbr/clivre/mobile/Main;->onCreate(Landroid/os/Bundle;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# instance fields
.field final synthetic this$0:Lbr/clivre/mobile/Main;

.field final synthetic val$ids:[Ljava/lang/String;

.field final synthetic val$key:Landroid/widget/EditText;

.field final synthetic val$model:Landroid/widget/EditText;

.field final synthetic val$prefs:Landroid/content/SharedPreferences;

.field final synthetic val$updateKey:Ljava/lang/Runnable;


# direct methods
.method constructor <init>(Lbr/clivre/mobile/Main;Landroid/widget/EditText;Landroid/widget/EditText;Landroid/content/SharedPreferences;[Ljava/lang/String;Ljava/lang/Runnable;)V
    .registers 7
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "()V"
        }
    .end annotation

    .line 55
    iput-object p1, p0, Lbr/clivre/mobile/Main$2;->this$0:Lbr/clivre/mobile/Main;

    iput-object p2, p0, Lbr/clivre/mobile/Main$2;->val$key:Landroid/widget/EditText;

    iput-object p3, p0, Lbr/clivre/mobile/Main$2;->val$model:Landroid/widget/EditText;

    iput-object p4, p0, Lbr/clivre/mobile/Main$2;->val$prefs:Landroid/content/SharedPreferences;

    iput-object p5, p0, Lbr/clivre/mobile/Main$2;->val$ids:[Ljava/lang/String;

    iput-object p6, p0, Lbr/clivre/mobile/Main$2;->val$updateKey:Ljava/lang/Runnable;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onItemSelected(Landroid/widget/AdapterView;Landroid/view/View;IJ)V
    .registers 9
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "(",
            "Landroid/widget/AdapterView<",
            "*>;",
            "Landroid/view/View;",
            "IJ)V"
        }
    .end annotation

    .line 58
    iget-object p1, p0, Lbr/clivre/mobile/Main$2;->val$key:Landroid/widget/EditText;

    const-string p2, ""

    invoke-virtual {p1, p2}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V

    iget-object p1, p0, Lbr/clivre/mobile/Main$2;->val$key:Landroid/widget/EditText;

    const/4 p4, 0x0

    const/16 p5, 0x8

    if-lez p3, :cond_13

    const/4 v0, 0x5

    if-eq p3, v0, :cond_13

    move v0, p4

    goto :goto_14

    :cond_13
    move v0, p5

    :goto_14
    invoke-virtual {p1, v0}, Landroid/widget/EditText;->setVisibility(I)V

    .line 59
    iget-object p1, p0, Lbr/clivre/mobile/Main$2;->val$model:Landroid/widget/EditText;

    iget-object v0, p0, Lbr/clivre/mobile/Main$2;->val$prefs:Landroid/content/SharedPreferences;

    new-instance v1, Ljava/lang/StringBuilder;

    const-string v2, "model."

    invoke-direct {v1, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    iget-object v2, p0, Lbr/clivre/mobile/Main$2;->val$ids:[Ljava/lang/String;

    aget-object v2, v2, p3

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-interface {v0, v1, p2}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object p2

    invoke-virtual {p1, p2}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V

    .line 60
    iget-object p1, p0, Lbr/clivre/mobile/Main$2;->val$model:Landroid/widget/EditText;

    if-nez p3, :cond_3a

    move p4, p5

    :cond_3a
    invoke-virtual {p1, p4}, Landroid/widget/EditText;->setVisibility(I)V

    iget-object p1, p0, Lbr/clivre/mobile/Main$2;->val$updateKey:Ljava/lang/Runnable;

    invoke-interface {p1}, Ljava/lang/Runnable;->run()V

    return-void
.end method

.method public onNothingSelected(Landroid/widget/AdapterView;)V
    .registers 2
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "(",
            "Landroid/widget/AdapterView<",
            "*>;)V"
        }
    .end annotation

    return-void
.end method
