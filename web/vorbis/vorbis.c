/* The Ogg Vorbis reader of the page, for browsers that have none: an iPhone before iOS 18.4 plays no .ogg file.
 *
 * It is stb_vorbis 1.22 by Sean Barrett (MIT or public domain, as you choose) with the few functions of a C library it asks for.
 * web/static/sound.js runs the result, web/static/vorbis.wasm, only where the browser cannot play Ogg itself.
 *
 *     bash web/vorbis/build.sh        fetches stb_vorbis.c, checks it, builds the file again (clang with wasm-ld)
 *
 * One file, one instance: nothing is ever given back to the memory, the page drops the whole instance after reading.
 */
typedef __SIZE_TYPE__ size_t;

__attribute__((import_module("m"), import_name("sin"))) double sin(double);
__attribute__((import_module("m"), import_name("cos"))) double cos(double);
__attribute__((import_module("m"), import_name("exp"))) double exp(double);
__attribute__((import_module("m"), import_name("log"))) double log(double);
__attribute__((import_module("m"), import_name("pow"))) double pow(double, double);
#define floor(x) __builtin_floor(x)

extern unsigned char __heap_base;
static size_t top = 0;
static void *take(size_t n) {
  if (!top) top = (size_t)&__heap_base;
  size_t at = (top + 15) & ~(size_t)15, end = at + n, have = (size_t)__builtin_wasm_memory_size(0) << 16;
  if (end < at) return 0;
  if (end > have && __builtin_wasm_memory_grow(0, (end - have + 0xffff) >> 16) == (size_t)-1) return 0;
  top = end;
  return (void *)at;
}
void *memset(void *to, int v, size_t n) {
  unsigned char *a = to;
  while (n--) *a++ = (unsigned char)v;
  return to;
}
void *memcpy(void *restrict to, const void *restrict from, size_t n) {
  unsigned char *a = to;
  const unsigned char *b = from;
  while (n--) *a++ = *b++;
  return to;
}
static int memcmp(const void *x, const void *y, size_t n) {
  const unsigned char *a = x, *b = y;
  for (; n--; a++, b++)
    if (*a != *b) return *a - *b;
  return 0;
}
static double ldexp(double x, int e) { return x * pow(2, e); }
static int abs(int x) { return x < 0 ? -x : x; }
static void qsort(void *base, size_t n, size_t size, int (*order)(const void *, const void *)) { /* Shell's: short, and quick enough for a table */
  unsigned char *a = base;
  for (size_t gap = n / 2; gap; gap /= 2)
    for (size_t i = gap; i < n; i++)
      for (size_t j = i; j >= gap && order(a + (j - gap) * size, a + j * size) > 0; j -= gap)
        for (size_t k = 0; k < size; k++) {
          unsigned char t = a[(j - gap) * size + k];
          a[(j - gap) * size + k] = a[j * size + k];
          a[j * size + k] = t;
        }
}
#define assert(x) ((void)0)
#define alloca(n) ((void *)0) /* never reached: it works in the block of memory that opened() gives it */

#define STB_VORBIS_NO_STDIO
#define STB_VORBIS_NO_PUSHDATA_API
#define STB_VORBIS_NO_INTEGER_CONVERSION
#define STB_VORBIS_NO_CRT
#include "stb_vorbis.c"

#define PIECE 4096
#define WORK (4 << 20) /* what it needs besides the file: some 200 KB for two channels */
static stb_vorbis *file;
static float mono[PIECE];

/** Room for a file of ``n`` bytes; 0 when there is none left. */
__attribute__((export_name("room"))) void *room(size_t n) { return take(n); }
/** Opens it. The answer is its samples a second, 0 when it is no Ogg Vorbis. */
__attribute__((export_name("open"))) int opened(const unsigned char *bytes, int n) {
  int fault = 0;
  stb_vorbis_alloc work = {take(WORK), WORK};
  if (!work.alloc_buffer) return 0;
  file = stb_vorbis_open_memory(bytes, n, &fault, &work);
  return file ? (int)stb_vorbis_get_info(file).sample_rate : 0;
}
/** The next samples, all channels mixed into one, at ``where()``. The answer is how many; 0 at the end. */
__attribute__((export_name("next"))) int next(void) {
  static float **ch;
  static int have = 0, used = 0, n = 0;
  if (used >= have) {
    have = stb_vorbis_get_frame_float(file, &n, &ch);
    used = 0;
    if (have <= 0) return 0;
  }
  int some = have - used < PIECE ? have - used : PIECE;
  for (int i = 0; i < some; i++) {
    float s = 0;
    for (int c = 0; c < n; c++) s += ch[c][used + i];
    mono[i] = s / n;
  }
  used += some;
  return some;
}
__attribute__((export_name("where"))) float *where(void) { return mono; }
