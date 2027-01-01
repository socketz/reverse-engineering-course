.class public Lcalc/Suma;
.super Ljava/lang/Object;
.source "Suma.java"

.method static constructor <clinit>()V
    .registers 1
    const-string v0, "suma"
    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
    return-void
.end method

.method public static native sumaNativo(II)I
.end method

.method public static main([Ljava/lang/String;)V
    .registers 2
    return-void
.end method

.method public static acumula(I)I
    .registers 3
    const/4 v0, 0x0
    const/4 v1, 0x0
    :goto_0
    if-ge v1, p0, :cond_0
    add-int v0, v0, v1
    add-int/lit8 v1, v1, 0x1
    goto :goto_0
    :cond_0
    return v0
.end method

.method public static prueba(II)I
    .registers 4
    invoke-static {p0, p1}, Lcalc/Suma;->sumaNativo(II)I
    move-result v0
    invoke-static {p0, p1}, Lcalc/Suma;->suma(II)I
    move-result v1
    if-eq v0, v1, :cond_0
    const/4 v2, 0x1
    return v2
    :cond_0
    const/4 v2, 0x0
    return v2
.end method

.method public static suma(II)I
    .registers 3
    add-int v0, p0, p1
    return v0
.end method
