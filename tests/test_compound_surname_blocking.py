#!/usr/bin/env python3
"""Compound-surname Tier1 keys: Hanovice/Palermo-style names share a block."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.normalize import surname_block_keys
from engine.tiers import build_profile_blocks, same_block

COMPOUNDS = ["garcia marmolejo", "gonzales ramos", "hanovice palermo", "dos santos"]

CFG = {
    "tier1": {
        "compound_surnames": COMPOUNDS,
        "strategies": [
            {
                "id": "court_surname",
                "key_template": "{court}|{surname}",
            },
            {
                "id": "court_initials",
                "key_template": "{court}|{initials}",
            },
        ],
        "residual_bucket": "_UNBLOCKED_",
    }
}


def _m(mid: str, name: str, court: str = "txsd") -> dict:
    toks = name.split()
    return {
        "mention_id": mid,
        "normalized_name": name,
        "surname": toks[-1] if toks else "",
        "court": court,
        "year": 2017,
    }


def test_surname_block_keys_hanovice_palermo():
    short = surname_block_keys("dena hanovice", compound_surnames=COMPOUNDS)
    long = surname_block_keys("dena hanovice palermo", compound_surnames=COMPOUNDS)
    assert "hanovice" in short
    assert "palermo" in long
    assert "hanovice" in long
    assert set(short) & set(long)


def test_surname_block_keys_garcia_marmolejo_and_hyphen():
    a = surname_block_keys("marina garcia marmolejo", compound_surnames=COMPOUNDS)
    b = surname_block_keys("marina garcia", compound_surnames=COMPOUNDS)
    c = surname_block_keys("marina garcia-marmolejo", compound_surnames=COMPOUNDS)
    assert "garcia" in a and "marmolejo" in a
    assert "garcia" in b
    assert "garcia" in c and "marmolejo" in c
    assert set(a) & set(b)
    assert set(b) & set(c)


def test_hanovice_palermo_share_court_surname_block():
    ments = [
        _m("a", "dena hanovice"),
        _m("b", "dena hanovice palermo"),
        _m("c", "dena palermo"),
        _m("d", "stephen smith"),
    ]
    blocks = build_profile_blocks(ments, CFG)
    assert same_block("a", "b", blocks), (blocks["a"], blocks["b"])
    assert same_block("b", "c", blocks), (blocks["b"], blocks["c"])
    assert not same_block("a", "d", blocks)


def test_plain_last_token_still_blocks_smith():
    ments = [_m("s1", "stephen smith"), _m("s2", "stephen wm smith")]
    blocks = build_profile_blocks(ments, CFG)
    assert same_block("s1", "s2", blocks)
