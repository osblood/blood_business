/* The rows of the demo company (corpus.bin, made by `compatibility_test/compare.py --corpus`), in the program. */
#include <stdint.h>

#ifdef __APPLE__
#define SYM(x) "_" x
#define LOCAL(x) "L" x
#define BEGIN ".section __TEXT,__const\n"
#define END "\n.text\n"
#else
#define SYM(x) x
#define LOCAL(x) ".L" x
#define BEGIN ".pushsection .rodata\n"
#define END "\n.popsection\n"
#endif
__asm__(BEGIN ".balign 16\n" SYM("demo_corpus") ":\n.incbin \"corpus.bin\"\n" LOCAL("demo_corpus_end") ":\n"
        ".balign 8\n" SYM("demo_corpus_len") ":\n.quad " LOCAL("demo_corpus_end") " - " SYM("demo_corpus") "\n" END);
extern const uint8_t demo_corpus[] __attribute__((visibility("hidden")));
extern const uint64_t demo_corpus_len __attribute__((visibility("hidden")));

uint64_t demo_corpus_size(void) { return demo_corpus_len; }

/* `len` is the size from above. */
void demo_corpus_copy(uint8_t *out, uint64_t len) { __builtin_memcpy(out, demo_corpus, len); }
