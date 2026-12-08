from collections import Counter
import pytest
from arsenal.aparare.detector import suspecti
from arsenal.aparare.parse_auth import pe_ip


def test_pragul_taie():
    esecuri = [{"user": "root", "ip": "a"}] * 13
    esecuri += [{"user": "ana", "ip": "b"}] * 2
    counts = pe_ip(esecuri)
    assert counts == Counter({"a": 13, "b": 2})
    assert suspecti(counts) == [("a", 13)]
    assert suspecti(counts, prag=2) == [("a", 13), ("b", 2)]


def test_prag_invalid():
    with pytest.raises(ValueError, match="prag invalid: 0"):
        suspecti({}, 0)
