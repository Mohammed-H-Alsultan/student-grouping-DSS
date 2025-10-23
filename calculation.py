from typing import Any, Callable, Sequence, Tuple
import random


Point = Tuple[Any, ...]


def L1(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(abs(x - y) for x, y in zip(a, b))


def make_gower(
    numeric_idx: Sequence[int],
    categorical_idx: Sequence[int],
    weights: dict[int, float] | None = None,
) -> Callable[[Point, Point], float]:
    idxs = list(numeric_idx) + list(categorical_idx)

    if weights:
        w = {i: float(weights.get(i, 1.0)) for i in idxs}
        denom = sum(abs(v) for v in w.values()) or 1.0 
    else:
        w = {i: 1.0 for i in idxs}
        denom = float(len(idxs)) or 1.0

    def dist(a: Point, b: Point) -> float:
        d = 0.0
        for i in numeric_idx:
            d += w[i] * abs(float(a[i]) - float(b[i]))
        for i in categorical_idx:
            d += w[i] * (0.0 if a[i] == b[i] else 1.0)
        return d / denom

    return dist


def assign(points: list[Point], medoids: list[Point], dist: Callable[[Point, Point], float]) -> list[list[Point]]:
    clusters: list[list[Point]] = [[] for _ in medoids]
    for p in points:
        j = min(range(len(medoids)), key=lambda idx: dist(p, medoids[idx]))
        clusters[j].append(p)
    return clusters


def medoid(cluster: list[Point], dist: Callable[[Point, Point], float]) -> Point | None:
    if not cluster:
        return None
    return min(cluster, key=lambda m: sum(dist(m, q) for q in cluster))


def kmedoids(points: list[Point],
             init_medoids: list[Point],
             max_iter: int = 50,
             dist: Callable[[Point, Point], float] | None = None):
    if dist is None:
        dist = L1

    medoids = init_medoids[:]
    history: list[tuple[int, list[Point]]] = []

    for i in range(max_iter):
        clusters = assign(points, medoids, dist)

        new_medoids: list[Point] = []
        for j, c in enumerate(clusters):
            m = medoid(c, dist)
            new_medoids.append(m if m is not None else medoids[j])

        history.append((i + 1, new_medoids[:]))
        if new_medoids == medoids:
            break
        medoids = new_medoids

    clusters = assign(points, medoids, dist)
    labels = [min(range(len(medoids)), key=lambda j: dist(p, medoids[j])) for p in points]

    return {
        "medoids": medoids,
        "clusters": clusters,
        "labels": labels,
        "iterations": len(history),
        "history": history
    }
    
def kmedoids_pp_init(points: Sequence[Point], k: int, dist: Callable[[Point, Point], float], rng=None):
    if rng is None:
        rng = random
    n = len(points)
    if n == 0:
        return []
    k = max(1, min(k, n))

    medoids = [rng.choice(points)]

    nearest = [dist(p, medoids[0]) for p in points]

    for _ in range(1, k):
        maxd = max(nearest)
        if maxd == 0.0:
            candidates = [p for p in points if p not in medoids]
            if not candidates:
                break
            chosen = rng.choice(candidates)
            medoids.append(chosen)
            for i, p in enumerate(points):
                d = dist(p, chosen)
                if d < nearest[i]:
                    nearest[i] = d
            continue

        weights = [d * d for d in nearest]
        total = sum(weights)
        r = rng.random() * total

        c = 0.0
        idx = 0
        for i, w in enumerate(weights):
            c += w
            if c >= r:
                idx = i
                break

        chosen = points[idx]
        if chosen in medoids:
            candidates = [i for i in range(n) if points[i] not in medoids]
            if not candidates:
                break
            idx = rng.choice(candidates)
            chosen = points[idx]

        medoids.append(chosen)

        for i, p in enumerate(points):
            d = dist(p, chosen)
            if d < nearest[i]:
                nearest[i] = d

    return medoids
