.class public Lcalc/Suma;
.super Ljava/lang/Object;
.source "Suma.java"

.field public static final OBJ:[I

.method static constructor <clinit>()V
    .locals 2
    const-string v0, "suma"
    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    const/4 v0, 0x6
    new-array v0, v0, [I
    fill-array-data v0, :array_0
    sput-object v0, Lcalc/Suma;->OBJ:[I
    return-void

    :array_0
    .array-data 4
        0x70 0x29 0x87 0x40 0xb6 0x5f
    .end array-data
.end method

.method public static native sumaNativo(II)I
.end method

.method public static valida(Ljava/lang/String;)Z
    .locals 6
    invoke-virtual {p0}, Ljava/lang/String;->length()I
    move-result v0
    const/4 v1, 0x6
    if-ne v0, v1, :cond_false
    const/4 v1, 0x0
    const/4 v2, 0x0
    :loop
    const/4 v5, 0x6
    if-ge v1, v5, :cond_ok
    invoke-virtual {p0, v1}, Ljava/lang/String;->charAt(I)C
    move-result v3
    mul-int/lit8 v2, v2, 0xd
    add-int/2addr v2, v3
    and-int/lit16 v2, v2, 0xff
    sget-object v4, Lcalc/Suma;->OBJ:[I
    aget v4, v4, v1
    if-ne v2, v4, :cond_false
    add-int/lit8 v1, v1, 0x1
    goto :loop
    :cond_ok
    const/4 v0, 0x1
    return v0
    :cond_false
    const/4 v0, 0x0
    return v0
.end method

.method public static native mezcla(II)I
.end method

.method public static validaNativo(Ljava/lang/String;)Z
    .locals 6
    invoke-virtual {p0}, Ljava/lang/String;->length()I
    move-result v0
    const/4 v1, 0x6
    if-ne v0, v1, :cond_f
    const/4 v1, 0x0
    const/4 v2, 0x0
    :loop
    const/4 v5, 0x6
    if-ge v1, v5, :cond_ok
    invoke-virtual {p0, v1}, Ljava/lang/String;->charAt(I)C
    move-result v3
    invoke-static {v2, v3}, Lcalc/Suma;->mezcla(II)I
    move-result v2
    sget-object v4, Lcalc/Suma;->OBJ:[I
    aget v4, v4, v1
    if-ne v2, v4, :cond_f
    add-int/lit8 v1, v1, 0x1
    goto :loop
    :cond_ok
    const/4 v0, 0x1
    return v0
    :cond_f
    const/4 v0, 0x0
    return v0
.end method

.method public static compruebaEntorno()Z
    .locals 3
    const-string v0, "/system/xbin/su"
    const-string v1, "frida-server"
    const-string v2, "ro.debuggable"
    const/4 v0, 0x0
    return v0
.end method

.method public static suma(II)I
    .registers 3
    add-int v0, p0, p1
    return v0
.end method

.method public static main([Ljava/lang/String;)V
    .registers 2
    return-void
.end method
