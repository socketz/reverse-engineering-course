#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/init.h>

static int veces = 1;
module_param(veces, int, 0444);
MODULE_PARM_DESC(veces, "cuantas veces saludar");

static int __init hola_init(void)
{
    int i;
    for (i = 0; i < veces; i++)
        pr_info("hola desde el kernel: ronda %d\n", i + 1);
    return 0;
}

static void __exit hola_exit(void)
{
    pr_info("adios desde el kernel\n");
}

module_init(hola_init);
module_exit(hola_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("curso de reverse engineering");
MODULE_DESCRIPTION("modulo de ejemplo del curso");
