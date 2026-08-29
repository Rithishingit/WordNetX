from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

import wn

from wordnetx.config import wordnet_data_dir


LEXICON = "oewn:2025"
_lock = threading.Lock()
_wordnet: Any | None = None


def configure() -> Path:
    data_dir = wordnet_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    # Wn derives wn.db and its download cache from data_directory.
    wn.config.data_directory = data_dir
    return data_dir


def installed() -> bool:
    configure()
    try:
        return any(item.id == "oewn" and item.version == "2025"
                   for item in wn.lexicons())
    except Exception:
        return False


def get_wordnet():
    global _wordnet
    configure()
    if _wordnet is None:
        with _lock:
            if _wordnet is None:
                _wordnet = wn.Wordnet(LEXICON, expand="")
    return _wordnet


def reset_cached_wordnet() -> None:
    global _wordnet
    with _lock:
        _wordnet = None


def setup_lexicon() -> bool:
    configure()
    if installed():
        return True

    wn.download(LEXICON)
    reset_cached_wordnet()
    return installed()


def lexicon_description() -> str | None:
    if not installed():
        return None
    return get_wordnet().describe()


def _safe_lemma(word) -> str:
    try:
        return word.lemma()
    except Exception:
        return str(word)


def search(term: str, pos: str | None = None, limit: int = 24) -> list[dict]:
    query = term.strip()
    if not query:
        return []

    wordnet = get_wordnet()
    results: list[dict] = []
    seen: set[str] = set()

    for word in wordnet.words(query, pos=pos):
        for synset in word.synsets():
            if synset.id in seen:
                continue
            seen.add(synset.id)
            results.append({
                "id": synset.id,
                "lemma": _safe_lemma(word),
                "pos": synset.pos,
                "definition": synset.definition() or "",
                "words": [_safe_lemma(w) for w in synset.words()],
            })
            if len(results) >= limit:
                return results
    return results


def concept(synset_id: str) -> dict:
    wordnet = get_wordnet()
    synset = wordnet.synset(synset_id)
    relations = synset.relations()

    return {
        "id": synset.id,
        "pos": synset.pos,
        "definition": synset.definition() or "",
        "lexfile": synset.lexfile(),
        "ili": synset.ili,
        "lexicalized": synset.lexicalized(),
        "words": [_safe_lemma(word) for word in synset.words()],
        "relations": {
            name: [
                {
                    "id": target.id,
                    "label": " / ".join(_safe_lemma(w) for w in target.words()),
                    "pos": target.pos,
                    "definition": target.definition() or "",
                }
                for target in targets
            ]
            for name, targets in relations.items()
        },
    }


def graph(synset_id: str, depth: int = 1, limit: int = 24) -> dict:
    depth = max(1, min(depth, 2))
    limit = max(4, min(limit, 48))
    wordnet = get_wordnet()
    root = wordnet.synset(synset_id)

    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    frontier = [(root, 0)]
    visited: set[str] = set()

    while frontier and len(nodes) < limit:
        current, level = frontier.pop(0)
        if current.id in visited:
            continue
        visited.add(current.id)

        nodes[current.id] = {
            "id": current.id,
            "label": " / ".join(_safe_lemma(w) for w in current.words()) or current.id,
            "definition": current.definition() or "",
            "pos": current.pos,
            "root": current.id == root.id,
        }

        if level >= depth:
            continue

        for relation_name, targets in current.relations().items():
            for target in targets:
                if len(nodes) >= limit:
                    break
                edges.append({
                    "source": current.id,
                    "target": target.id,
                    "relation": relation_name,
                })
                if target.id not in visited:
                    frontier.append((target, level + 1))

    # Keep only edges whose endpoints survived the node limit.
    valid = set(nodes)
    edges = [edge for edge in edges
             if edge["source"] in valid and edge["target"] in valid]

    # De-duplicate while preserving order.
    unique_edges = []
    seen_edges = set()
    for edge in edges:
        key = (edge["source"], edge["target"], edge["relation"])
        if key not in seen_edges:
            seen_edges.add(key)
            unique_edges.append(edge)

    return {"nodes": list(nodes.values()), "edges": unique_edges}


def analyze_text(text: str, limit: int = 40) -> dict:
    import re

    tokens = re.findall(r"[A-Za-z][A-Za-z'-]{1,63}", text)
    seen: set[str] = set()
    matches = []

    for token in tokens:
        normalized = token.lower()
        if normalized in seen:
            continue
        seen.add(normalized)

        senses = get_wordnet().senses(normalized)
        if not senses:
            continue

        synsets = []
        for sense in senses[:5]:
            try:
                ss = sense.synset()
                synsets.append({
                    "id": ss.id,
                    "definition": ss.definition() or "",
                    "pos": ss.pos,
                })
            except Exception:
                continue

        matches.append({
            "term": token,
            "senses": len(senses),
            "synsets": synsets,
        })

        if len(matches) >= limit:
            break

    return {
        "tokens_considered": len(tokens),
        "recognized_terms": len(matches),
        "matches": matches,
    }
