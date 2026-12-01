import array
import time

def bench_1d_thermal(steps=100_000, half_n=33):
    full_n = 2 * half_n - 1
    m = array.array("d", [1000.0 + (half_n - abs(i - (half_n - 1))) * 25.0 for i in range(full_n)])
    nxt = array.array("d", m)
    init_f = sum(m)
    a, c = 0.14285714285714285, 1.0 - 2.0 * 0.14285714285714285
    t0 = time.perf_counter()
    for _ in range(steps):
        nxt[0] = (1.0 - a) * m[0] + a * m[1]
        for i in range(1, full_n - 1):
            nxt[i] = a * m[i - 1] + c * m[i] + a * m[i + 1]
        nxt[full_n - 1] = a * m[full_n - 2] + (1.0 - a) * m[full_n - 1]
        m, nxt = nxt, m
    f_ms, f_drift, f_mem = (time.perf_counter() - t0) * 1000.0, abs(sum(m) - init_f), full_n * 16

    st = [1000 + (half_n - r) * 25 for r in range(half_n)]
    init_i = st[0] + 2 * sum(st[1:])
    t0 = time.perf_counter()
    for _ in range(steps):
        d0 = (st[0] - st[1]) >> 3
        st[0] -= 2 * d0
        st[1] += d0
        for r in range(1, half_n - 1):
            d = (st[r] - st[r + 1]) >> 3
            st[r] -= d
            st[r + 1] += d
    i_ms = (time.perf_counter() - t0) * 1000.0
    i_drift = abs((st[0] + 2 * sum(st[1:])) - init_i)
    return ("1. 1D Thermal Pipe (100k)", f_ms, i_ms, f_mem, half_n * 8, f_drift, i_drift)

def bench_2d_chip_cooling(steps=2_500, half_n=17):
    full_n = 2 * half_n - 1
    g = [[1000.0 + (half_n - abs(x - (half_n - 1))) * 10.0 for x in range(full_n)] for _ in range(full_n)]
    init_f = sum(sum(r) for r in g)
    a = 0.125
    t0 = time.perf_counter()
    for _ in range(steps):
        for y in range(full_n):
            gy = g[y]
            for x in range(full_n - 1):
                d = (gy[x] - gy[x + 1]) * a
                gy[x] -= d; gy[x + 1] += d
        for y in range(full_n - 1):
            gy0, gy1 = g[y], g[y + 1]
            for x in range(full_n):
                d = (gy0[x] - gy1[x]) * a
                gy0[x] -= d; gy1[x] += d
    f_ms, f_drift, f_mem = (time.perf_counter() - t0) * 1000.0, abs(sum(sum(r) for r in g) - init_f), full_n * full_n * 8

    q = [[1000 + (half_n - x) * 10 for x in range(half_n)] for _ in range(half_n)]
    def sum_q():
        tot = q[0][0] + 2 * sum(q[0][1:]) + 2 * sum(q[y][0] for y in range(1, half_n))
        return tot + 4 * sum(sum(q[y][1:]) for y in range(1, half_n))
    init_i = sum_q()
    t0 = time.perf_counter()
    for _ in range(steps):
        for y in range(half_n):
            qy = q[y]
            d0 = (qy[0] - qy[1]) >> 3
            qy[0] -= 2 * d0
            qy[1] += d0
            for x in range(1, half_n - 1):
                d = (qy[x] - qy[x + 1]) >> 3
                qy[x] -= d
                qy[x + 1] += d
        for x in range(half_n):
            d0 = (q[0][x] - q[1][x]) >> 3
            q[0][x] -= 2 * d0
            q[1][x] += d0
            for y in range(1, half_n - 1):
                d = (q[y][x] - q[y + 1][x]) >> 3
                q[y][x] -= d
                q[y + 1][x] += d
    i_ms = (time.perf_counter() - t0) * 1000.0
    i_drift = abs(sum_q() - init_i)
    return ("2. 2D Chip Heat Grid (2.5k)", f_ms, i_ms, f_mem, half_n * half_n * 8, f_drift, i_drift)

if __name__ == "__main__":
    print(f"{'Benchmark Case':<28} | {'Float64':>8} | {'Int64':>8} | {'Speedup':>7} | {'Mem Save':>8} | {'F64 Drift':>10} | {'Int Drift':>9}")
    print("-" * 95)
    for name, f_ms, i_ms, f_mem, i_mem, f_d, i_d in [bench_1d_thermal(), bench_2d_chip_cooling()]:
        print(f"{name:<28} | {f_ms:6.1f}ms | {i_ms:6.1f}ms | {f_ms/i_ms:6.2f}x | {f_mem/i_mem:7.2f}x | {f_d:10.2e} | {i_d:>9}")
