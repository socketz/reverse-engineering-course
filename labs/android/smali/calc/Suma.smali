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

.method public static suma(II)I
    .registers 3
    add-int v0, p0, p1
    return v0
.end method
