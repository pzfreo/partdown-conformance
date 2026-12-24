"""Extend the original translation only when it cannot express a request."""

from families.junctions import convert as solids
from families.rim_models import convert as rims
from translate import Gap
import rewrite as rules


def translate(request, source):
    try:
        return source(request)
    except (Gap, rules.Gap):
        for convert in (solids, rims):
            try:
                reduced = convert(request)
                if reduced != request:
                    return source(reduced)
            except (Gap, rules.Gap):
                continue
        raise
