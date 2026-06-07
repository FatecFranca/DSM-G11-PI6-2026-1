from collections import Counter, defaultdict
from math import dist


def kmeans(points: list[list[float]], k: int = 3, max_iterations: int = 50) -> dict:
    if not points:
        return {"centroids": [], "assignments": []}

    k = max(1, min(k, len(points)))
    ordered = sorted(points, key=lambda point: tuple(point))
    if k == 1:
        centroids = [ordered[0][:]]
    else:
        centroids = [
            ordered[round(index * (len(ordered) - 1) / (k - 1))][:]
            for index in range(k)
        ]

    assignments = [0] * len(points)
    for _ in range(max_iterations):
        new_assignments = [
            min(range(k), key=lambda index: dist(point, centroids[index]))
            for point in points
        ]
        if new_assignments == assignments and _ > 0:
            break
        assignments = new_assignments

        for cluster in range(k):
            members = [
                point for point, assignment in zip(points, assignments)
                if assignment == cluster
            ]
            if members:
                centroids[cluster] = [
                    sum(values) / len(values)
                    for values in zip(*members)
                ]

    return {
        "centroids": [[round(value, 4) for value in centroid] for centroid in centroids],
        "assignments": assignments,
    }


def build_analytics(records) -> dict:
    completed = [
        record for record in records
        if record.status == "concluido" and record.resultado and record.resultado.produto
    ]
    frequencies = Counter(record.resultado.produto.nome for record in completed)
    confidences = defaultdict(list)
    timeline = Counter()

    for record in completed:
        confidences[record.resultado.produto.nome].append(float(record.resultado.confianca))
        timeline[record.created_at.date().isoformat()] += 1

    points = [
        [float(record.created_at.hour), float(record.resultado.confianca)]
        for record in completed
    ]
    clusters = kmeans(points, k=3)
    cluster_counts = Counter(clusters["assignments"])

    return {
        "total": len(records),
        "concluidas": len(completed),
        "pendentes": sum(record.status in {"pendente", "processando"} for record in records),
        "erros": sum(record.status == "erro" for record in records),
        "confianca_media": (
            round(sum(point[1] for point in points) / len(points), 4)
            if points else None
        ),
        "frequencia_produtos": [
            {"produto": product, "quantidade": quantity}
            for product, quantity in frequencies.most_common(10)
        ],
        "confianca_por_produto": [
            {
                "produto": product,
                "media": round(sum(values) / len(values), 4),
                "amostras": len(values),
            }
            for product, values in sorted(confidences.items())
        ],
        "serie_temporal": [
            {"data": date, "quantidade": timeline[date]}
            for date in sorted(timeline)
        ],
        "clusters": [
            {
                "cluster": index + 1,
                "hora_media": centroid[0],
                "confianca_media": centroid[1],
                "quantidade": cluster_counts[index],
            }
            for index, centroid in enumerate(clusters["centroids"])
        ],
    }
