"""Split the SFT set's `treatise` volumes into scientific/technical/medical (STM) and a rump.

Decision of 2026-12-19 (see grid-proposal.md): STM treatises keep the genre "treatise"
and form a grid group; the rump joins the genre-unassigned pool, and the word
"treatise" is taken out of its questions (question_edits_v1.csv).

Rule, for a volume whose genre_top is "treatise":
  STM if its predicted LC class (genre/metadata_slim.parquet: topic_or_subject_gen)
  is SCIENCE or MEDICINE and it isn't in VETO, or the class is TECHNOLOGY and it
  isn't in TECH_EXCLUDE, or it is in ADD.
Agriculture stays in the rump (user decision).

The barcode lists were audited by hand against the 539 treatise volumes in
sft/work/4/pairs.jsonl. They are not meant to generalize beyond that set.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SLIM = ROOT / "genre" / "metadata_slim.parquet"

STM_CLASSES = {"SCIENCE", "MEDICINE"}

# SCIENCE/MEDICINE by predicted class, but travel narratives, biography, religion,
# and other misfilings by title.
VETO = {
    "32044010509461",  # Eastern hospitals and English nurses ; the narrative of twelve months
    "32044010678951",  # The book-worm.
    "32044011506409",  # Four months in Algeria: with a visit to Carthage.
    "32044014194682",  # Narrative of the Arctic land expedition to the mouth of the Great Fish
    "32044020389474",  # Journey to the north of India, overland from England, through Russia,
    "32044024442931",  # Views in India : chiefly among the Himalaya Mountains
    "32044024465643",  # Life of Jay Gould : how he made his millions
    "32044029837184",  # Thirty years in Madagascar
    "32044037722451",  # The kingdom and people of Siam; with a narrative of the mission
    "32044042149955",  # The Icelandic discoverers of America
    "32044043475821",  # From Ruwenzori to the Congo : a naturalist's journey across Africa
    "32044055331102",  # Narrative of events in Borneo and Celebes
    "32044069689776",  # ...Session.
    "32044081817595",  # Minute of Warwickshire North monthly meeting of the Society of Friends
    "32044081817728",  # Thoughts and suggestions submitted to ... the Society of Friends
    "32044082372269",  # A narrative of the visit of H.R.H. the Duke of Edinburgh
    "32044087529277",  # The Peaslees and others of Haverhill and vicinity.
    "32044088663281",  # The British expedition to Abyssinia
    "32044095062451",  # Tours in upper India, and in parts of the Himalaya mountains
    "32044096983424",  # Observations on Upper Canada College
    "32044105339170",  # Two happy years in Ceylon,
    "32044106370182",  # Hector Alliot (1862-1919) : obituary.
    "32044107262487",  # A narrative of the life and medical discoveries of Samuel Thomson.
    "AH25JC",  # A stellar key to the summer land
    "AH4G2N",  # Independency; a deduction from the laws of the universe.
    "HN3LVH",  # Adventures in the great forest of equatorial Africa
    "HN5DT4",  # Peter Parley's book of curiosities
    "HN5GF9",  # A boy's adventures in the wilds of Australia
    "HN63CM",  # Life of Sir Isaac Newton.
    "HNA9T6",  # Journeys in Balochistan, Afghanistan the Panjab, & Kalat.
    "HNBN5S",  # Gabriel Naudé, M.D., preeminent savant, bibliophile, philanthropist.
    "HNSE7G",  # The Adula Alps
    "HNUVBV",  # The Polar regions : or a search after Sir John Franklin's expedition
    "HW2AYU",  # Travels and researches in Caffraria
    "HW3DRP",  # On Surrey Hills,
    "HWJQL7",  # The Arctic whaleman, or, Winter in the Arctic Ocean
    "HWJQLD",  # Stray leaves from an Arctic journal
    "HWKNI7",  # A Moosehead journal; My garden acquaintance; A good word for winter,
    "HWLBVI",  # The great pilot and his lessons.
    "HWNS2K",  # Heaven, "My Father's House".
    "HXCSHK",  # Anecdotes for the young. Or, Principles illustrated by facts.
    "HXDAWI",  # Joseph Leidy ...
    "HXDXNH",  # The Zambesi Basin and Nyassaland,
}

# TECHNOLOGY by predicted class, but economics, business, exhibitions, essays.
TECH_EXCLUDE = {
    "32044024410334",  # The pure theory of domestic values.
    "32044028641504",  # Training for store service
    "32044080284730",  # First impressions; or The psychology of paper and ink.
    "32044105212302",  # The exhibitions and fairs of Massachusetts Charitable Mechanic Assoc.
    "HB0OA6",  # Manufacturing costs and accounts,
    "HNQ85J",  # Manhood of humanity; the science and art of human engineering,
    "HNWSY1",  # Days with industrials
    "HWXJNS",  # An historical inquiry into the production and consumption of the precious metals
    "HXHHCB",  # Convention
}

# Science or engineering that the class predictor misfiled (mostly low confidence).
ADD = {
    "32044107330193",  # Notes on a porpoise of the genus Prodelphinus (FINE ARTS 0.65)
    "32044091947655",  # Treatise on ... the manufacture of porcelain and glass (FINE ARTS 0.84)
    "HN7UY1",  # A treatise upon the telegraphic science (MUSIC 0.42)
    "32044080704083",  # On the construction of improved ordnance (MILITARY SCIENCE)
    "HC4XWX",  # Functional periodicity; an experimental study of mental and motor abilities
}


def lc_classes(barcodes) -> pd.DataFrame:
    m = pd.read_parquet(SLIM, columns=["barcode", "topic_or_subject_gen", "topic_or_subject_score_gen"])
    m = m[m.barcode.isin(set(barcodes))]
    return m.rename(columns={"topic_or_subject_gen": "lc_class", "topic_or_subject_score_gen": "lc_score"})


def is_stm(barcode: str, lc_class: str) -> bool:
    if barcode in ADD:
        return True
    if lc_class in STM_CLASSES:
        return barcode not in VETO
    if lc_class == "TECHNOLOGY":
        return barcode not in TECH_EXCLUDE
    return False
