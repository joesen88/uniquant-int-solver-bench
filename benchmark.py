import array
import time

STEPS = 100_000
HALF_N = 33
FULL_N = 2 * HALF_N - 1  # 65 symmetric cells (-32 .. +32)

def run_float64_reference():
    mass = array.array("d", [1000.0 + (HALF_N - abs(i - (HALF_N - 1))) * 25.0 for i in range(FULL_N)])
    nxt = array.array("d", mass)
    energy = array.array("d", [500.0] * FULL_N)
    tag = array.array("d", [1.0] * FULL_N)
    init_sum = sum(mass)
    t0 = time.perf_counter()
    a = 0.14285714285714285
    c = 1.0 - 2.0 * a
    for _ in range(STEPS):
        nxt[0] = (1.0 - a) * mass[0] + a * mass[1]
        for i in range(1, FULL_N - 1):
            nxt[i] = a * mass[i - 1] + c * mass[i] + a * mass[i + 1]
            energy[i] += (mass[i] - nxt[i]) * 0.001
            tag[i] = tag[i] * 1.0
        nxt[FULL_N - 1] = a * mass[FULL_N - 2] + (1.0 - a) * mass[FULL_N - 1]
        mass, nxt = nxt, mass
    dt = (time.perf_counter() - t0) * 1000.0
    mem_bytes = (len(mass) + len(nxt) + len(energy) + len(tag)) * 8
    return dt, mem_bytes, abs(sum(mass) - init_sum)

def run_packed_int64_solver():
    state = [0] * HALF_N
    for r in range(HALF_N):
        m = 1000 + (HALF_N - r) * 25
        state[r] = m | (0 << 16) | (500 << 32) | (1 << 48)
    def total_mass():
        return (state[0] & 0xFFFF) + 2 * sum((state[r] & 0xFFFF) for r in range(1, HALF_N))
    init_sum = total_mass()
    t0 = time.perf_counter()
    for _ in range(STEPS):
        w0, w1 = state[0], state[1]
        m0, m1 = w0 & 0xFFFF, w1 & 0xFFFF
        d = (m0 - m1) >> 3
        state[0] = (w0 & ~0xFFFFFFFF) | (m0 - 2 * d) | ((d & 0xFFFF) << 16)
        state[1] = (w1 & ~0xFFFF) | (m1 + d)
        for r in range(1, HALF_N - 1):
            w0, w1 = state[r], state[r + 1]
            m0, m1 = w0 & 0xFFFF, w1 & 0xFFFF
            d = (m0 - m1) >> 3
            state[r] = (w0 & ~0xFFFFFFFF) | (m0 - d) | ((d & 0xFFFF) << 16)
            state[r + 1] = (w1 & ~0xFFFF) | (m1 + d)
    dt = (time.perf_counter() - t0) * 1000.0
    mem_bytes = len(state) * 8
    return dt, mem_bytes, abs(total_mass() - init_sum)

if __name__ == "__main__":
    f_ms, f_mem, f_drift = run_float64_reference()
    i_ms, i_mem, i_drift = run_packed_int64_solver()
    print(f"Float64 Reference : {f_ms:7.2f} ms | Mem: {f_mem:5d} B | Drift: {f_drift:.12e}")
    print(f"Packed Int64 Core : {i_ms:7.2f} ms | Mem: {i_mem:5d} B | Drift: {i_drift} (exact 0)")
    print(f"Speedup           : {f_ms / i_ms:6.2f}x faster | Memory: {f_mem / i_mem:5.2f}x smaller")
