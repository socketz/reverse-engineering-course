typedef unsigned int __u32;
#define SEC(n) __attribute__((section(n), used))
enum { BPF_MAP_TYPE_ARRAY = 2 };
struct bpf_map_def { __u32 type, key_size, value_size, max_entries; };
struct bpf_map_def SEC("maps") contador = { BPF_MAP_TYPE_ARRAY, 4, 8, 1 };
struct __sk_buff { __u32 len; };
static void *(*bpf_map_lookup_elem)(void *map, const void *key) = (void *) 1;
SEC("socket") int filtro(struct __sk_buff *skb)
{
    __u32 clave = 0;
    __u32 *valor = bpf_map_lookup_elem(&contador, &clave);
    if (!valor)
        return 0;
    *valor += 1;
    return skb->len > 64 ? 1 : 0;
}
char _licencia[] SEC("license") = "GPL";
