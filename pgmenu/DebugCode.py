import os, time, random, statistics
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
pygame.init()
pygame.display.set_mode((800, 600))

import pgmenu

WORDS = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod "
         "tempor incididunt ut labore et dolore magna aliqua enim minim veniam").split()

SIZES = (50, 250, 1000)      # number of lines in the document
KEYSTROKES = 150             # timed calls per scenario


def make_doc(n, seed=0):
    rng = random.Random(seed)
    return "\n".join(" ".join(rng.choice(WORDS) for _ in range(rng.randint(4, 12)))
                     for _ in range(n))


def clear_caches():
    for c in pgmenu.vars.cache.values():
        c.clear()


def cache_mb():
    total = 0
    for c in pgmenu.vars.cache.values():
        for v in c.values():
            if isinstance(v, pygame.Surface):
                total += v.get_width() * v.get_height() * v.get_bytesize()
    return total / 2**20


# Scenarios build all texts up front so string building isn't timed
def texts_static(base):
    return [base] * KEYSTROKES                       # always a full-text cache hit


def texts_type_end(base):
    out, cur = [], base
    for i in range(KEYSTROKES):
        cur += chr(97 + i % 26)
        out.append(cur)
    return out


def texts_type_middle(base):
    out, cur, pos = [], base, len(base) // 2
    for i in range(KEYSTROKES):
        cur = cur[:pos + i] + chr(97 + i % 26) + cur[pos + i:]
        out.append(cur)
    return out


SCENARIOS = {
    "static (hit)": texts_static,
    "type at end": texts_type_end,
    "type in middle": texts_type_middle,
}


def with_copy(fn):
    # Emulates callers that copy the result. If your functions still call
    # .copy() internally, remove it first or this double-copies.
    return lambda *a, **k: fn(*a, **k).copy()


def run(fn, texts, base):
    clear_caches()
    fn(base)                                         # warm fonts and line cache
    times = []
    for t in texts:
        t0 = time.perf_counter_ns()
        fn(t)
        times.append((time.perf_counter_ns() - t0) / 1e6)
    return times


def main():
    render = pgmenu.text.render
    render_new = pgmenu.text.render_new
    variants = [
        ("old",          render),
        ("new",          render_new),
        ("old + copy",   with_copy(render)),
        ("new + copy",   with_copy(render_new)),
    ]

    print(f"{'lines':>6} {'scenario':<15} {'variant':<11} "
          f"{'mean ms':>8} {'median':>8} {'p95':>8} {'max':>8} {'cache MB':>9}")
    print("-" * 80)

    for n in SIZES:
        base = make_doc(n)
        for sname, build in SCENARIOS.items():
            texts = build(base)
            for vname, fn in variants:
                times = run(fn, texts, base)
                s = sorted(times)
                print(f"{n:>6} {sname:<15} {vname:<11} "
                      f"{statistics.mean(times):>8.2f} {statistics.median(times):>8.2f} "
                      f"{s[int(len(s) * 0.95) - 1]:>8.2f} {s[-1]:>8.2f} "
                      f"{cache_mb():>9.1f}")
        print()


if __name__ == "__main__":
    main()