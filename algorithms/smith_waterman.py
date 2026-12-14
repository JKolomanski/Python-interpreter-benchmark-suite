def sw(a, b, match, mismatch, gap):
    """Local alignment of two byte strings. Ties prefer diagonal, then up."""
    n, m = len(a), len(b)
    width = m + 1
    h = [0] * ((n + 1) * width)
    best = end_i = end_j = 0

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            k = i * width + j
            delta = match if a[i - 1] == b[j - 1] else mismatch
            h[k] = max(0, h[k - width - 1] + delta,
                       h[k - width] + gap, h[k - 1] + gap)
            if h[k] > best:
                best, end_i, end_j = h[k], i, j

    i, j = end_i, end_j
    x, y = [0] * (n + m), [0] * (n + m)
    pos = n + m
    while h[i * width + j] > 0:
        k = i * width + j
        pos -= 1
        delta = match if a[i - 1] == b[j - 1] else mismatch
        if h[k] == h[k - width - 1] + delta:
            i -= 1
            j -= 1
            x[pos], y[pos] = a[i], b[j]
        elif h[k] == h[k - width] + gap:
            i -= 1
            x[pos], y[pos] = a[i], 45  # ASCII '-'
        else:
            j -= 1
            x[pos], y[pos] = 45, b[j]
    return best, x[pos:], y[pos:]
