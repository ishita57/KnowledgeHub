def rrf(rankings, k=60, top_k=8):
    scores, items = {}, {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, 1):
            key = item['id']
            scores[key] = scores.get(key, 0) + 1 / (k + rank)
            items[key] = item
    return [items[i] for i in sorted(scores, key=scores.get, reverse=True)[:top_k]]
