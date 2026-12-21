_NS = 1_000_000_000
_MS = 1_000

_NS_TO_MS = _MS / _NS
_MS_TO_NS = _NS / _MS
_MS_TO_S = 1 / _MS
_NS_TO_S = 1 / _NS


def ns_to_ms(ns: float) -> float:
    return ns * _NS_TO_MS


def ms_to_ns(ms: float) -> float:
    return ms * _MS_TO_NS


def s_to_ms(s: float) -> float:
    return s * _MS_TO_S
