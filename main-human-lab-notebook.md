# Main human lab notebook

User's top-level lab notebook for paper tentatively titled "Making the Past Addressable."

## Sun, Dec 27

Finalized a main-experimental-plan.md that gives an overview of the whole project. Previous paper-inspiration.md document now deprecated-paper-inspiration.md.

In sft-experiments/ phase I and II of the main plan initiated.

In structured-sft/ we built a codebook for translating the naturalistic dataset into a more structured form. Acting on a suggestion from Opus, created a terminus ad quem field to cover cases where a question mentions an event that implicitly dates it "not before YYYY." When we measure discrimination, random sampling should respect that obvious limit to avoid exaggerating the model's discernment.

We decided to represent genre as one of 53 display values, not as one of the 12 top-level rubrics. We also discovered, and corrected, a significant number of errors in the genre and audience fields. These discoveries will have consequences for our work in building the CPT dataset; the rules the assistant formulated for itself are preserved in sft-experiments/assistant-lab-notebook.md, and some generalizations are also recorded in the human lab notebook there.

## Mon, Dec 28

We've built the structured SFT dataset. In building it we recorded some hard-coded fields; e.g. a question that asks for a "stanza" is implying genre: poetry and that must be stated in the header to be transparent about what has been revealed to a model. When we build the training set for model G, with held out cells, these cells have to be withdrawn altogether (others can just have metadata blanked out, but you can't really blank out the question). This will make model G's training set ~100 items smaller than the others, but it's a difference of less than 1% and not a biggie. It also means the compositionality test for "poetry and drama" will be odd and small -- that should be an acknowledged limitation.

Slurm scripts for tuning parameters on the new structured SFT dataset have been submitted (Phase III). We have also created a LoRA adapter for model H: base Talkie 1930 + naturalistic SFT, and have submitted scripts to test Chronologic on models A and H (Phase IV.)

Note that there are some loose ends here: some of the corrections we made to metadata in the process of building structured SFT were missing from the naturalistic dataset. In particular, most consequentially, some false positives on "juvenile audience."

Also note that in writing Phase IV we discovered a bug in the Chronologic likelihood eval, having to do with the handling of a trailing space after "Answer:" This will need to be fixed in Chronologic.

Now initiating a survey of resources for CPT.

## Tues, Dec 29



## Wed, Dec 30

We decided to use Sonnet 5.6 for a metadata audit of CPT, and I ended up dropping about $100 on this. It was worthwhile, however, because the audit was pretty reliable, and a lot of genre labels were changed. Also, we gathered some information about juvenile audiences and authorial occupations from the title pages.

## Thursday, Dec 31

The changes made in the course of the CPT audit now need to be imported to the SFT dataset. A summary of the changes at this stage can be found in ../cpt/sft-relabel-handoff.md.

Just as importantly, we decided to create a central ledger to keep track of the current best-available knowledge about metadata volumes. This can be found at ../metadata/ledger.csv and metadata/ledger_report.md. Before we created the ledger, there were separate "versions" starting to develop in the CPT and SFT projects, and while it's nice to have versioning for reproducibility, we don't really want uncertainty about the latest, most-updated synoptic oveview.