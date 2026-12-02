#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wave-14 Zero-Verbatim-Repeat Master Expansion (+180 Studio-Voiced JLPT N3 Cards):
  - 58 Blind-Ear 3-Option Listening Cards (46 variants covering 100% of 35 exhausted non-green
    listening points + 2nd scenarios for all 11 red points, PLUS 12 brand-new Core-165 primaries N3-L55..N3-L66)
  - 46 4-Choice Henkei Variants (covering 100% of 40 exhausted non-green Henkei points + 2nd
    scenarios for all 6 red points)
  - 73 4-Choice Grammar Variants (covering 100% of 73 exhausted non-green Grammar points)
  - 3 4-Choice Vocab Variants (covering 100% of 3 exhausted non-green Vocab points, zero audio spoiler)
"""
from __future__ import annotations

from weak_expansion_wave14_grammar import (
    WAVE14_G_CARDS_AUDIO,
    WAVE14_G_EXTRA_WORDS,
    WAVE14_G_VARIANT_CARDS,
)
from weak_expansion_wave14_henkei import (
    WAVE14_H_CARDS_AUDIO,
    WAVE14_H_EXTRA_WORDS,
    WAVE14_H_VARIANT_CARDS,
)
from weak_expansion_wave14_listening import (
    WAVE14_L_CARDS_AUDIO,
    WAVE14_L_EXTRA_WORDS,
    WAVE14_L_OPT_NOTES,
    WAVE14_L_POINT_META,
    WAVE14_L_PRIMARY_CARDS,
    WAVE14_L_VARIANT_CARDS,
)

WAVE14_PRIMARY_CARDS: list[dict] = list(WAVE14_L_PRIMARY_CARDS)
WAVE14_VARIANT_CARDS: list[dict] = (
    list(WAVE14_L_VARIANT_CARDS)
    + list(WAVE14_H_VARIANT_CARDS)
    + list(WAVE14_G_VARIANT_CARDS)
)
WAVE14_POINT_META: dict[str, dict] = dict(WAVE14_L_POINT_META)
WAVE14_LISTENING_OPT_NOTES: dict[str, dict[str, str]] = dict(WAVE14_L_OPT_NOTES)

WAVE14_CARDS_AUDIO: dict[str, dict] = {}
WAVE14_CARDS_AUDIO.update(WAVE14_L_CARDS_AUDIO)
WAVE14_CARDS_AUDIO.update(WAVE14_H_CARDS_AUDIO)
WAVE14_CARDS_AUDIO.update(WAVE14_G_CARDS_AUDIO)

WAVE14_EXTRA_WORDS: dict[str, dict] = {}
WAVE14_EXTRA_WORDS.update(WAVE14_L_EXTRA_WORDS)
WAVE14_EXTRA_WORDS.update(WAVE14_H_EXTRA_WORDS)
WAVE14_EXTRA_WORDS.update(WAVE14_G_EXTRA_WORDS)
