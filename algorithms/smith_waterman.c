#define _POSIX_C_SOURCE 200809L
#include <ctype.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int64_t now_ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) exit(2);
    return (int64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

static char *read_sequence(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f || fseek(f, 0, SEEK_END)) exit(2);
    long size = ftell(f);
    if (size < 0) exit(2);
    rewind(f);
    char *s = malloc((size_t)size + 1);
    if (!s) exit(2);
    int c;
    size_t i = 0;
    while ((c = fgetc(f)) != EOF)
        if (!isspace(c)) s[i++] = (char)toupper(c);
    if (ferror(f)) exit(2);
    s[i] = 0;
    fclose(f);
    return s;
}

static int64_t sw(const char *a, const char *b, int64_t match,
                  int64_t mismatch, int64_t gap, char **x, char **y) {
    size_t n = strlen(a), m = strlen(b), w = m + 1;
    if (n + 1 > SIZE_MAX / w) exit(2);
    int64_t *h = calloc((n + 1) * w, sizeof *h);
    if (!h) exit(2);
    size_t ei = 0, ej = 0;
    int64_t best = 0;
    for (size_t i = 1; i <= n; i++) {
        for (size_t j = 1; j <= m; j++) {
            size_t k = i * w + j;
            int64_t d = a[i-1] == b[j-1] ? match : mismatch;
            int64_t v = h[k-w-1] + d;
            if (h[k-w] + gap > v) v = h[k-w] + gap;
            if (h[k-1] + gap > v) v = h[k-1] + gap;
            h[k] = v > 0 ? v : 0;
            if (v > best) {
                best = v;
                ei = i;
                ej = j;
            }
        }
    }
    size_t i = ei, j = ej, pos = n + m;
    *x = malloc(pos + 1);
    *y = malloc(pos + 1);
    if (!*x || !*y) exit(2);
    (*x)[pos] = (*y)[pos] = 0;
    while (h[i*w+j] > 0) {
        size_t k = i*w+j;
        --pos;
        int64_t d = a[i-1] == b[j-1] ? match : mismatch;
        if (h[k] == h[k-w-1] + d) {
            (*x)[pos] = a[--i];
            (*y)[pos] = b[--j];
        } else if (h[k] == h[k-w] + gap) {
            (*x)[pos] = a[--i];
            (*y)[pos] = '-';
        } else {
            (*x)[pos] = '-';
            (*y)[pos] = b[--j];
        }
    }
    memmove(*x, *x + pos, n + m - pos + 1);
    memmove(*y, *y + pos, n + m - pos + 1);
    free(h);
    return best;
}

int main(int argc, char **argv) {
    if (argc != 6) return 2;
    char *a = read_sequence(argv[1]), *b = read_sequence(argv[2]), *x, *y;
    long long match = atoll(argv[3]), mismatch = atoll(argv[4]), gap = atoll(argv[5]);
    int64_t start = now_ns();
    int64_t score = sw(a, b, match, mismatch, gap, &x, &y);
    int64_t elapsed = now_ns() - start;
    printf("%lld,%lld,%s,%s\n", (long long)elapsed, (long long)score, x, y);
    free(a);
    free(b);
    free(x);
    free(y);
    return 0;
}
