# Preparing for the first sft run

We want to do an initial SFT run as proof of concept. The instruction/answer pairs we'll use for that are already prepared in the /sft subdirectory, but there are a number of steps we need to take before we can actually use them.

## 1. Planning the experimental structure

In the long run, we're going to want to have a grid of genres and periods. We will also want to hold out a few cells of that grid to test compositionality.

Our first SFT run will cover all cells. But we should make some decisions about what to hold out in advance, so they aren't shaped by results on the first run.

### 1a. Plan a genre/period grid

**Decide on top-level genre categories.** How are different genres represented in our SFT corpus? If some are quite small, are there reasonable ways they could be grouped to create some larger high-level rubrics? Ideally, we would like five to fifteen genre categories with reasonably comparable sizes. In reality, they won't all be equal sized; there may be a disproportion of 6x or 8x between the largest and smallest. But we'd like to avoid 20x disproportions, or genre categories too small to have a significant number of volumes in each grid cell.

**Period grid.** In broad-convo-about-the-paper.md, Astra suggests five twenty-year periods. I think coverage is lower near the start of the century, though. How unequal will these spans be? Again, a single-digit disproportion might be okay, as long as the smallest cells don't scrape the bottom with fewer than, say, twenty books or thirty training instances.

**Cell sizes.** Once we have a reasonable set of genre categories, we should look at the grid of genres and 20-year spans, and see what the smallest / largest cells look like. Consult the user and think about fusing or dropping categories if some cells are too small.

### 1b. Decide what to hold out, in advance.

**Carefully cross-reference the works in our SFT set with the authors and titles, as well as just volume IDs, in the Chronologic benchmark corpus.** Anything that shares a volume ID or author with a Chronologic source should go into a holding cell. Don't delete, but those questions don't get used. Titles may overlap in trivial ways; there are lots of different *Collected Works* out there, after all. And I don't think we need to hold out all volumes of *Appletons Monthly* because one volume is in the benchmark. The authors will be mostly disjoint. But if it's really the same title -- e.g. the same govt report even though there is no author name -- hold it out too.

**Create a permanent, author-disjoint evaluation corpus covering the entire grid.** My sense is that at this scale a 10% or 15% subset should be enough; we don't need 20%. But correct me if I am wrong. Also, for all questions, preserve the metadata and source identifiers needed to reconstruct arbitrary training subsets later.

**Designate prospective compositional holdout cells in advance.** We want two reasonably balanced sets of holdout cells. Each should cover about 20% of the grid. They intersect by about half, so together they would cover 30% of the grid. The first set are those we will hold out of SFT. The second are those we will hold out of continued pretraining. We would like to be able to reason about the effects when a cell is held out of both processes, or only one.

**Designate an SFT training set that has complete coverage of the grid but is 20%-reduced in size.** This allows apples to apples comparison with the same number of training samples, where only coverage is the variable.

## 2. Developing code to actually do SFT on Talkie-base.

This will require some study of the GitHub repo I believe: https://github.com/talkie-lm/talkie

The user doesn't have a vivid sense of what the substeps are here; I will need guidance from the assistant.