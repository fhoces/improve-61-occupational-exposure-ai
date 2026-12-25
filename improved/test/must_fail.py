"""Wrong versions of the score. Each must fail the match rule, or the rule proves nothing."""
import numpy as np

import occupation_scores as chain
from occupation_scores import ability_scores, occupation_scores


def quiet(_):
    pass


def wrong_versions(weights, matrix, abilities, titles, scores):
    for app in weights["applications"]:
        w = weights.assign(score=weights["score"].where(weights["applications"] != app, 0))
        yield f"without the application '{app}'", occupation_scores(abilities, ability_scores(w, matrix), titles, True, quiet)
    s = scores.assign(onet_score=np.random.default_rng(1).permutation(scores["onet_score"].to_numpy()))
    yield "ability scores shuffled over the abilities", occupation_scores(abilities, s, titles, True, quiet)
    yield "each O*NET code counted once (the program of 2023)", occupation_scores(abilities, scores, titles, False, quiet)
    # Added after the first run: the same program with every number kept in double precision. Other rows then count as repeated.
    store = chain.single
    chain.single = lambda x: x.astype("float64")
    try:
        yield "nothing stored in single precision", occupation_scores(abilities, ability_scores(weights, matrix), titles, True, quiet)
    finally:
        chain.single = store
