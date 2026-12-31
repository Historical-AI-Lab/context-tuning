# Human lab notebook for development of CPT dataset

Initiating prompt:
You can find an overview of the project in this repo in main-experimental-plan.md. We have done work through phase IV, and while phase V is important, I've decided that it would be a good idea to front-load phase VI, developing a CPT dataset, because it might turn out to be time-consuming.

You'll find the general requirements for CPT in the main experimental plan. Some of the resources you'll need to construct it are likely detailed in sft/ as well, because we'll be drawing on the same basic metadata resources and strategies we used to construct metadata for the supervised fine-tuning dataset. We should in fact start with the volumes used for SFT (excluding those quarantined for overlap with Chronologic, or overlap with the SFT dev/eval sets), because those volumes have undergone several rounds of auditing and their genre tags (especially in the most recent version used for structured-SFT) are pretty reliable. We should use the same 51 genre display labels approved in the structured-sft directory. Also, volumes marked audience: juvenile in the structured dataset are really written for children, which was not the case before we audited them! Consult the record of the auditing process in the assistant lab notebook in structured-sft/.

But while the sft volumes provide a starting place, we are going to need more volumes than the SFT set can provide in order to achieve sufficient size and diversity. There are certainly more volumes in our ~160k-volume IDI set with metadata, but I'm not sure whether it will be possible to achieve the desired size (2 billion tokens) while still maintaining an even distribution across the 1831-1930 timeline. Volumes may be scarce early on. Also, I'm not sure that the strategies we used to audit genre labels ~4k volumes for SFT will scale up to (say) 20k volumes, if we need to get that big.

One safety valve we have is that I think it's acceptable to include metadata labels more sparsely in CPT. In SFT, I think date was present in more than 70% of volumes, and genre in almost 60%. It would be okay for those figures (especially genre) to be 10 or 15% lower in CPT. So if we have low confidence about genre in some subsets ("governmental," "periodical," etc) we could simply leave the genre field missing for training instances drawn from those volumes. Or we could do very cheap API calls (Sonnet, or Haiku, or something open-weight — not Opus) to audit enough volumes (and/or excerpts) to produce high-confidence positives and negatives.

You may also want to glance at the training code in sft-experiments, because I think it can largely be reused for continued pretraining. Your current task is not to adapt it or submit any training jobs: we're just developing the dataset. But taking a look at the code may give you a sense of how difficult/easy it will be to prevent the metadata prefix for one instance from leaking into the next instance. We don't want that to happen.

With that rather long preamble ... Your mission is to create a plan for constructing a dataset for continued pre-training, and especially to figure out strategies for handling metadata validation in cases where we know our SFT pipeline ran into issues. Feel free to list open questions at the end of the plan document; I usually write in-line answers to them.

## Wed Dec 30

I reviewed a plan written by Opus, and made these judgment calls:

    **Q1. Period budgets.** Accept 260M for 1831–50 against 420–440M elsewhere? Or push 1831–50
    toward 300M with a higher per-volume cap and 6 volumes per author before 1851? Also, do we
    accept that 1923–30 will be thin (about 2k volumes in all), or cap 1911–22 so the period is
    less lopsided within itself?

    [**User comment:** I would definitely raise the per-volume cap before 1851 and after 1922. 6 volumes per author might also be okay, although I'm not sure how much difference that one will make.]

    **Q2. More volumes, or more of each volume?** Is the default about 40k volumes at ≤ 32 windows
    each, or about 25k volumes taken nearly whole? More volumes means more authors and more
    variety, but more labels to validate.

    [**User comment:** Let's go big to start with, and hope that we can keep costs down by using a cheap model. So, yes, about 40k volumes.]

    **Q3. Genre mix within a period.** Natural proportions, tempered (∝ n^0.5, my default), or
    explicit caps on law, government and periodicals?

    [**User comment:** natural proportions, tempered, seems good. But let's not temper much. Let's say n^0.75]

    **Q4. Auditor model and scope.** Haiku 5.5 vs Sonnet 5.6 is decided by the pilot. Do you also
    want an open-weight model in the pilot? And for scope: risk classes plus spot-checks
    (default), or every selected volume?

    [**User comment:** Yes, let's definitely try an open-weight model. If I can run inference on a single B200 — or even maybe on two — it's going to be a lot cheaper than Anthropic's API, no offence to present company intended.]

    **Q5. Fallback-only genre labels.** Withhold them (default; they still set the probable cell
    for model G), or audit them to recover printable genres? Recovery isn't needed for coverage.

    [**User comment:** withold them]

    **Q6. Volumes with no genre label** (about 20% of the pool). Include them as text with no
    genre line (default)? Or let the auditor assign one of the 51 labels? I lean against
    assignment: it is a different and harder task than confirmation.

    [**User comment:** agreed — we should not try to invent genres, only confirm]

    **Q7. Translations.** Stage 0 flags only 221, and the auditor will find more. Exclude them, or
    keep the text and blank date-sensitive and author fields? Author fields would otherwise
    describe, say, Hugo, while the English prose is the translator's.

    [**User comment:** keep the text and blank date-sensitive and author fields. I suspect a lot survives translation, but I don't want to make our experiment contingent on that.]

    **Q8. Edited and compiled volumes, anthologies.** I propose blanking author fields whenever
    the title page names an editor or compiler. Agree?

    [**User comment:** agreed.]

    **Q9. Author gate for nationality and occupation.** Keep Stage 0's `author_prob ≥ 0.5`, or use
    ≥ 0.8 for these two transfer variables? RQ3 depends on their precision.

    [**User comment:** Keep 0.5, at least for now. I think we are going to discover how reliable this is from the title page audit.]

    **Q10. Occupation from title pages.** Credentials like "M.D." or "Rector of" could supply an
    occupation for authors with no Wikidata match. Default no: it would mix two vocabularies and
    two error profiles.

    [**User comment:** It does mix two error profiles, but this one is more reliable. I think at least in the cases you mention, doctors and clergymen, it makes sense to allow credentials to imply occupation.]

    **Q11. Field draws per window or per volume.** Default per window, so a volume's text appears
    under varied prefixes. Per volume would make volume-level ablations cleaner.

    [**User comment:** Definitely per window.]

    **Q12. Non-IDI HathiTrust text** (the Victorian workset) as an early-period supplement? Default
    no, unless Q1 calls for more 1831–50 text than IDI can give.

    [**User comment:** No. As you point out, we'd have to rerun the metadata pipeline.]

    **Q13. Field names.** "Author nationality" and "Author occupation", as in the codebook's
    example preface? Fixed field order as in §1?

    [**User comment:** Yes to the labels. I want to hear your rationale about fixed field order. Let's discuss. UPDATE: I am persuaded to use fixed order.]

    **Q14. Uncertain audience.** For a volume with an unresolved juvenile signal, print no audience
    line (default), rather than "adult"?

    [**User comment:** Yes, good catch.]

    **Q15. Cleaning aggressiveness.** How hard to filter tables, verse-heavy OCR and very short
    paragraphs? I'd set bpb thresholds by reading samples with you, since over-cleaning would
    remove legitimate text (poetry, tables in statistics volumes).

    [**User comment:** Yes, let's audit some samples. Maybe 40? Not a ton.]

    **Q16. The holdout grid.** The master plan suggests re-mixing the J cells so they aren't
    confounded with genre. The structured-SFT files (including model G) were built on the current
    `holdout_cells.yaml`. I assume the grid is frozen and CPT uses it as is. Correct?

    [**User comment:** I think the remix has already taken place. If there are now some genres that have both a J cell and some other held-out cell, it has taken place, and we can use the version used in structured-SFT. Otherwise I overlooked something. UPDATE: I had overlooked this, but the remix has *now* taken place.]

We decided to use Sonnet 5.6 for the metadata audit, and I ended up dropping about $100 on this. It was worthwhile, however, because the audit was pretty reliable, and a lot of genre labels were changed. Also, we gathered some information about juvenile audiences and authorial occupations from the title pages.

## Thursday, Dec 31

The changes made in the course of the CPT audit now need to be imported to the SFT dataset. A summary of the changes at this stage can be found in ../cpt/sft-relabel-handoff.md.

Just as importantly, we decided to create a central ledger to keep track of the current best-available knowledge about metadata volumes. This can be found at ../metadata/ledger.csv and metadata/ledger_report.md.