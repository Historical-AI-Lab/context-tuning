situate
=======

An experiment that tests whether it's possible to produce models that are more easily prompted to have a specific persona or vantage point.

The domain we explore is English-language writing between 1831 and 1930, with primary metadata categories of "genre" and "period." We also consider authorial occupation, nationality, and gender as secondary categories

We test two different ways of making models more steerable: continued pretraining and supervised fine-tuning. We are interested in assessing not only whether these approaches reduce bias, but how they affect variance within and between categories.

sft
-----
Subdirectory with information on the process used to produce supervised fine-tuning data (and also metadata prefixes generally).

stf-experiments
---------------
Subdirectory that contains experiments with the sft data.

See `wikimeta/session-log.md` for a running log of notable Claude Code sessions on the metadata-calibration pipeline (decisions and why, not a transcript).