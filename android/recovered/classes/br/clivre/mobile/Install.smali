.class Lbr/clivre/mobile/Install;
.super Ljava/lang/Object;
.source "Install.java"


# static fields
.field static final AUTH:Ljava/lang/String; = "com.z.mas.portby.just6889.internal.documents"


# instance fields
.field final resolver:Landroid/content/ContentResolver;


# direct methods
.method constructor <init>(Landroid/content/Context;)V
    .registers 2

    .line 13
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    invoke-virtual {p1}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;

    move-result-object p1

    iput-object p1, p0, Lbr/clivre/mobile/Install;->resolver:Landroid/content/ContentResolver;

    return-void
.end method


# virtual methods
.method child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;
    .registers 15
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 15
    invoke-static {p1}, Landroid/provider/DocumentsContract;->getDocumentId(Landroid/net/Uri;)Ljava/lang/String;

    move-result-object v0

    invoke-static {p1, v0}, Landroid/provider/DocumentsContract;->buildChildDocumentsUriUsingTree(Landroid/net/Uri;Ljava/lang/String;)Landroid/net/Uri;

    move-result-object v2

    .line 16
    iget-object v1, p0, Lbr/clivre/mobile/Install;->resolver:Landroid/content/ContentResolver;

    const/4 v0, 0x3

    new-array v3, v0, [Ljava/lang/String;

    const-string v0, "_display_name"

    const/4 v7, 0x0

    aput-object v0, v3, v7

    const-string v0, "document_id"

    const/4 v8, 0x1

    aput-object v0, v3, v8

    const-string v0, "mime_type"

    const/4 v9, 0x2

    aput-object v0, v3, v9

    const/4 v5, 0x0

    const/4 v6, 0x0

    const/4 v4, 0x0

    invoke-virtual/range {v1 .. v6}, Landroid/content/ContentResolver;->query(Landroid/net/Uri;[Ljava/lang/String;Ljava/lang/String;[Ljava/lang/String;Ljava/lang/String;)Landroid/database/Cursor;

    move-result-object v0

    if-eqz v0, :cond_8d

    .line 18
    :cond_25
    :try_start_25
    invoke-interface {v0}, Landroid/database/Cursor;->moveToNext()Z

    move-result v1
    :try_end_29
    .catchall {:try_start_25 .. :try_end_29} :catchall_8b

    const-string v2, "vnd.android.document/directory"

    if-eqz v1, :cond_55

    :try_start_2d
    invoke-interface {v0, v7}, Landroid/database/Cursor;->getString(I)Ljava/lang/String;

    move-result-object v1

    invoke-virtual {p2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_25

    .line 19
    invoke-interface {v0, v9}, Landroid/database/Cursor;->getString(I)Ljava/lang/String;

    move-result-object p2

    invoke-virtual {v2, p2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p2

    if-ne p3, p2, :cond_4f

    .line 20
    invoke-interface {v0, v8}, Landroid/database/Cursor;->getString(I)Ljava/lang/String;

    move-result-object p2

    invoke-static {p1, p2}, Landroid/provider/DocumentsContract;->buildDocumentUriUsingTree(Landroid/net/Uri;Ljava/lang/String;)Landroid/net/Uri;

    move-result-object p1
    :try_end_49
    .catchall {:try_start_2d .. :try_end_49} :catchall_8b

    if-eqz v0, :cond_4e

    .line 22
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_4e
    return-object p1

    .line 19
    :cond_4f
    :try_start_4f
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
    :try_end_55
    .catchall {:try_start_4f .. :try_end_55} :catchall_8b

    :cond_55
    if-eqz v0, :cond_5a

    .line 22
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_5a
    if-nez p4, :cond_5e

    const/4 p1, 0x0

    return-object p1

    .line 24
    :cond_5e
    iget-object p4, p0, Lbr/clivre/mobile/Install;->resolver:Landroid/content/ContentResolver;

    if-eqz p3, :cond_63

    goto :goto_65

    :cond_63
    const-string v2, "application/octet-stream"

    :goto_65
    invoke-static {p4, p1, v2, p2}, Landroid/provider/DocumentsContract;->createDocument(Landroid/content/ContentResolver;Landroid/net/Uri;Ljava/lang/String;Ljava/lang/String;)Landroid/net/Uri;

    move-result-object p1

    if-eqz p1, :cond_85

    .line 25
    invoke-static {p1}, Landroid/provider/DocumentsContract;->getDocumentId(Landroid/net/Uri;)Ljava/lang/String;

    move-result-object p3

    new-instance p4, Ljava/lang/StringBuilder;

    const-string v0, "/"

    invoke-direct {p4, v0}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {p4, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p2

    invoke-virtual {p2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p2

    invoke-virtual {p3, p2}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z

    move-result p2

    if-eqz p2, :cond_85

    return-object p1

    :cond_85
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    :catchall_8b
    move-exception p1

    goto :goto_93

    .line 17
    :cond_8d
    :try_start_8d
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
    :try_end_93
    .catchall {:try_start_8d .. :try_end_93} :catchall_8b

    :goto_93
    if-eqz v0, :cond_9d

    .line 16
    :try_start_95
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :try_end_98
    .catchall {:try_start_95 .. :try_end_98} :catchall_99

    goto :goto_9d

    :catchall_99
    move-exception p2

    invoke-virtual {p1, p2}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_9d
    :goto_9d
    throw p1
.end method

.method put(Landroid/net/Uri;Ljava/lang/String;[B)V
    .registers 6
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    const/4 v0, 0x0

    const/4 v1, 0x1

    .line 29
    invoke-virtual {p0, p1, p2, v0, v1}, Lbr/clivre/mobile/Install;->child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;

    move-result-object p1

    .line 30
    iget-object p2, p0, Lbr/clivre/mobile/Install;->resolver:Landroid/content/ContentResolver;

    const-string v0, "wt"

    invoke-virtual {p2, p1, v0}, Landroid/content/ContentResolver;->openOutputStream(Landroid/net/Uri;Ljava/lang/String;)Ljava/io/OutputStream;

    move-result-object p2

    :try_start_e
    invoke-virtual {p2, p3}, Ljava/io/OutputStream;->write([B)V
    :try_end_11
    .catchall {:try_start_e .. :try_end_11} :catchall_3e

    if-eqz p2, :cond_16

    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V

    .line 31
    :cond_16
    iget-object p2, p0, Lbr/clivre/mobile/Install;->resolver:Landroid/content/ContentResolver;

    invoke-virtual {p2, p1}, Landroid/content/ContentResolver;->openInputStream(Landroid/net/Uri;)Ljava/io/InputStream;

    move-result-object p1

    .line 32
    :try_start_1c
    invoke-virtual {p0, p1}, Lbr/clivre/mobile/Install;->read(Ljava/io/InputStream;)[B

    move-result-object p2

    invoke-static {p3, p2}, Ljava/util/Arrays;->equals([B[B)Z

    move-result p2
    :try_end_24
    .catchall {:try_start_1c .. :try_end_24} :catchall_32

    if-eqz p2, :cond_2c

    if-eqz p1, :cond_2b

    .line 33
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V

    :cond_2b
    return-void

    .line 32
    :cond_2c
    :try_start_2c
    new-instance p2, Ljava/io/IOException;

    invoke-direct {p2}, Ljava/io/IOException;-><init>()V

    throw p2
    :try_end_32
    .catchall {:try_start_2c .. :try_end_32} :catchall_32

    :catchall_32
    move-exception p2

    if-eqz p1, :cond_3d

    .line 31
    :try_start_35
    invoke-virtual {p1}, Ljava/io/InputStream;->close()V
    :try_end_38
    .catchall {:try_start_35 .. :try_end_38} :catchall_39

    goto :goto_3d

    :catchall_39
    move-exception p1

    invoke-virtual {p2, p1}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_3d
    :goto_3d
    throw p2

    :catchall_3e
    move-exception p1

    if-eqz p2, :cond_49

    .line 30
    :try_start_41
    invoke-virtual {p2}, Ljava/io/OutputStream;->close()V
    :try_end_44
    .catchall {:try_start_41 .. :try_end_44} :catchall_45

    goto :goto_49

    :catchall_45
    move-exception p2

    invoke-virtual {p1, p2}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :cond_49
    :goto_49
    throw p1
.end method

.method read(Ljava/io/InputStream;)[B
    .registers 7
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 36
    new-instance v0, Ljava/io/ByteArrayOutputStream;

    invoke-direct {v0}, Ljava/io/ByteArrayOutputStream;-><init>()V

    const/16 v1, 0x2000

    new-array v1, v1, [B

    .line 37
    :goto_9
    invoke-virtual {p1, v1}, Ljava/io/InputStream;->read([B)I

    move-result v2

    if-lez v2, :cond_24

    invoke-virtual {v0}, Ljava/io/ByteArrayOutputStream;->size()I

    move-result v3

    add-int/2addr v3, v2

    const v4, 0x1e8480

    if-gt v3, v4, :cond_1e

    const/4 v3, 0x0

    invoke-virtual {v0, v1, v3, v2}, Ljava/io/ByteArrayOutputStream;->write([BII)V

    goto :goto_9

    :cond_1e
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    :cond_24
    invoke-virtual {v0}, Ljava/io/ByteArrayOutputStream;->toByteArray()[B

    move-result-object p1

    return-object p1
.end method

.method run(Landroid/content/Context;Landroid/net/Uri;Ljava/lang/String;)V
    .registers 11
    .annotation system Ldalvik/annotation/Throws;
        value = {
            Ljava/io/IOException;
        }
    .end annotation

    .line 40
    const-string v0, "com.z.mas.portby.just6889.internal.documents"

    invoke-virtual {p2}, Landroid/net/Uri;->getAuthority()Ljava/lang/String;

    move-result-object v1

    invoke-virtual {v0, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_f1

    .line 41
    invoke-static {p2}, Landroid/provider/DocumentsContract;->getTreeDocumentId(Landroid/net/Uri;)Ljava/lang/String;

    move-result-object v0

    .line 42
    invoke-static {p2, v0}, Landroid/provider/DocumentsContract;->buildDocumentUriUsingTree(Landroid/net/Uri;Ljava/lang/String;)Landroid/net/Uri;

    move-result-object p2

    .line 43
    new-instance v1, Ljava/lang/StringBuilder;

    const-string v2, "/"

    invoke-direct {v1, v2}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    const/16 v3, 0x3a

    invoke-virtual {v0, v3}, Ljava/lang/String;->indexOf(I)I

    move-result v3

    const/4 v4, 0x1

    add-int/2addr v3, v4

    invoke-virtual {v0, v3}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    .line 45
    const-string v1, "/game/Submods"

    invoke-virtual {v0, v1}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_38

    goto :goto_50

    .line 47
    :cond_38
    const-string v1, "/game"

    invoke-virtual {v0, v1}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z

    move-result v0

    if-eqz v0, :cond_41

    goto :goto_48

    :cond_41
    const-string v0, "game"

    const/4 v1, 0x0

    invoke-virtual {p0, p2, v0, v4, v1}, Lbr/clivre/mobile/Install;->child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;

    move-result-object p2

    :goto_48
    if-eqz p2, :cond_eb

    .line 49
    const-string v0, "Submods"

    invoke-virtual {p0, p2, v0, v4, v4}, Lbr/clivre/mobile/Install;->child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;

    move-result-object p2

    .line 51
    :goto_50
    const-string v0, "ConversaLivre"

    invoke-virtual {p0, p2, v0, v4, v4}, Lbr/clivre/mobile/Install;->child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;

    move-result-object p2

    const-string v0, "ui"

    invoke-virtual {p0, p2, v0, v4, v4}, Lbr/clivre/mobile/Install;->child(Landroid/net/Uri;Ljava/lang/String;ZZ)Landroid/net/Uri;

    move-result-object v0

    .line 53
    new-instance v1, Ljava/util/zip/ZipInputStream;

    invoke-virtual {p1}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;

    move-result-object p1

    const-string v3, "Submod.zip"

    invoke-virtual {p1, v3}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object p1

    invoke-direct {v1, p1}, Ljava/util/zip/ZipInputStream;-><init>(Ljava/io/InputStream;)V

    const/4 p1, 0x0

    .line 54
    :cond_6c
    :goto_6c
    :try_start_6c
    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->getNextEntry()Ljava/util/zip/ZipEntry;

    move-result-object v3
    :try_end_70
    .catchall {:try_start_6c .. :try_end_70} :catchall_e1

    const-string v4, "conversa_livre.rpy"

    if-eqz v3, :cond_c7

    .line 55
    :try_start_74
    const-string v5, "game/Submods/ConversaLivre/"

    .line 56
    invoke-virtual {v3}, Ljava/util/zip/ZipEntry;->getName()Ljava/lang/String;

    move-result-object v6

    invoke-virtual {v6, v5}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v6

    if-nez v6, :cond_81

    goto :goto_6c

    .line 57
    :cond_81
    invoke-virtual {v3}, Ljava/util/zip/ZipEntry;->getName()Ljava/lang/String;

    move-result-object v3

    invoke-virtual {v5}, Ljava/lang/String;->length()I

    move-result v5

    invoke-virtual {v3, v5}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v3

    .line 58
    invoke-virtual {v3, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v4

    if-eqz v4, :cond_98

    invoke-virtual {p0, v1}, Lbr/clivre/mobile/Install;->read(Ljava/io/InputStream;)[B

    move-result-object p1

    goto :goto_6c

    .line 59
    :cond_98
    const-string v4, "texts.json"

    invoke-virtual {v3, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v4

    if-eqz v4, :cond_a8

    invoke-virtual {p0, v1}, Lbr/clivre/mobile/Install;->read(Ljava/io/InputStream;)[B

    move-result-object v4

    invoke-virtual {p0, p2, v3, v4}, Lbr/clivre/mobile/Install;->put(Landroid/net/Uri;Ljava/lang/String;[B)V

    goto :goto_6c

    .line 60
    :cond_a8
    const-string v4, "ui/"

    invoke-virtual {v3, v4}, Ljava/lang/String;->startsWith(Ljava/lang/String;)Z

    move-result v4

    if-eqz v4, :cond_6c

    const/4 v4, 0x3

    invoke-virtual {v3, v4}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v5

    invoke-virtual {v5, v2}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v5

    if-nez v5, :cond_6c

    invoke-virtual {v3, v4}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v3

    invoke-virtual {p0, v1}, Lbr/clivre/mobile/Install;->read(Ljava/io/InputStream;)[B

    move-result-object v4

    invoke-virtual {p0, v0, v3, v4}, Lbr/clivre/mobile/Install;->put(Landroid/net/Uri;Ljava/lang/String;[B)V
    :try_end_c6
    .catchall {:try_start_74 .. :try_end_c6} :catchall_e1

    goto :goto_6c

    .line 62
    :cond_c7
    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->close()V

    if-eqz p1, :cond_db

    .line 64
    const-string v0, "US-ASCII"

    invoke-virtual {p3, v0}, Ljava/lang/String;->getBytes(Ljava/lang/String;)[B

    move-result-object p3

    const-string v0, "cl_pair.txt"

    invoke-virtual {p0, p2, v0, p3}, Lbr/clivre/mobile/Install;->put(Landroid/net/Uri;Ljava/lang/String;[B)V

    .line 65
    invoke-virtual {p0, p2, v4, p1}, Lbr/clivre/mobile/Install;->put(Landroid/net/Uri;Ljava/lang/String;[B)V

    return-void

    .line 63
    :cond_db
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    :catchall_e1
    move-exception p1

    .line 53
    :try_start_e2
    invoke-virtual {v1}, Ljava/util/zip/ZipInputStream;->close()V
    :try_end_e5
    .catchall {:try_start_e2 .. :try_end_e5} :catchall_e6

    goto :goto_ea

    :catchall_e6
    move-exception p2

    invoke-virtual {p1, p2}, Ljava/lang/Throwable;->addSuppressed(Ljava/lang/Throwable;)V

    :goto_ea
    throw p1

    .line 48
    :cond_eb
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1

    .line 40
    :cond_f1
    new-instance p1, Ljava/io/IOException;

    invoke-direct {p1}, Ljava/io/IOException;-><init>()V

    throw p1
.end method
