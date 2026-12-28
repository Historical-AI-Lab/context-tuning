# Pilot report: core-question extraction

Codebook hash ec53b8ec06; 150 pilot rows. Problems are hard failures (resent once); warnings are review prompts with many false alarms.

## Summary

|                    |   claude-sonnet-5-6 |   claude-opus-5-5 |
|:-------------------|--------------------:|------------------:|
| replies            |              150    |            150    |
| with problems      |                0    |              0    |
| with warnings      |               28    |             29    |
| hardcoded          |                5    |              4    |
| flagged by model   |                4    |              0    |
| median novelty     |                0    |              0    |
| novelty > .25      |                1    |              0    |
| mean output tokens |              373    |            205    |
| cost $             |                0.42 |              0.58 |

## Warnings by kind

|                               |   claude-sonnet-5-6 |   claude-opus-5-5 |
|:------------------------------|--------------------:|------------------:|
| source words                  |                  20 |                19 |
| second person                 |                   5 |                 5 |
| pronoun with gender mentioned |                   3 |                 3 |
| year                          |                   1 |                 2 |
| juvenile wording present      |                   1 |                 2 |
| novel wording                 |                   1 |                 0 |
| century phrase                |                   0 |                 1 |

## Hardcode rate by answer type

|                       |   claude-sonnet-5-6 |   claude-opus-5-5 |
|:----------------------|--------------------:|------------------:|
| argument              |                0    |              0    |
| causal explanation    |                0    |              0    |
| classification scheme |                0    |              0    |
| comparison            |                0    |              0    |
| definition            |                0    |              0    |
| description           |                0    |              0    |
| exhortation           |                0    |              0.08 |
| judgment              |                0    |              0    |
| letter                |                0.33 |              0.25 |
| narration             |                0    |              0    |
| procedure             |                0    |              0    |
| recommendation        |                0    |              0    |
| reply                 |                0    |              0    |
| rule                  |                0    |              0    |
| short fact            |                0    |              0    |
| verse                 |                0.08 |              0    |

## Rows where the models differ (36 of 150)

### 1. argument · persona · 1894 · `AH4LB8_p:2`
*mentioned:* {"date": "around 1891", "genre": "religion", "gender": "male"} · *volume genre:* religion

**Original:**
> You are a man writing on religion and the Law of Service around 1891.
Why do you hold that an education preparing for the work of life can also give the intellect its highest culture and the soul its best moral training?

**claude-sonnet-5-6:**
> Why can an education preparing for the work of life also give the intellect its highest culture and the soul its best moral training?

- warnings: source words: work

**claude-opus-5-5:**
> Why should it be held that an education preparing for the work of life can also give the intellect its highest culture and the soul its best moral training?

- warnings: source words: work

### 2. causal explanation · source_attributed · 1872 · `HN1BI7_p:2`
*mentioned:* {"date": "the 1870s", "nationality": "British"} · *volume genre:* poetry

**Original:**
> How would a British historian of the 1870s explain the sense, among sixteenth-century Englishmen, that they had entered a new heaven and a new earth?

**claude-sonnet-5-6:**
> Why was there a sense, among sixteenth-century Englishmen, that they had entered a new heaven and a new earth?

- terminus: 1601

**claude-opus-5-5:**
> Why did sixteenth-century Englishmen have the sense that they had entered a new heaven and a new earth?

### 3. classification scheme · persona · 1888 · `32044021087689_p:3`
*mentioned:* {"date": "the 1880s", "genre": "history", "occupation": "barrister"} · *volume genre:* history

**Original:**
> You are a barrister writing a history in the 1880s, drawing on Recorder Fleetwood's letters of 1585.
What did the justices find when they searched out receivers of felons, and which London houses were named as such?

**claude-sonnet-5-6:**
> According to Recorder Fleetwood's letters of 1585, what did the justices find when they searched out receivers of felons, and which London houses were named as such?

- terminus: 1585
- flags: subject_ambiguous

**claude-opus-5-5:**
> Drawing on Recorder Fleetwood's letters of 1585, what did the justices find when they searched out receivers of felons, and which London houses were named as such?

- terminus: 1585

### 4. classification scheme · source_attributed · 1907 · `32044019420322_p:0`
*mentioned:* {"genre": "history"} · *volume genre:* history

**Original:**
> According to a history of the Grover shoe factory disaster in Brockton, into what classes did the relief committee divide the people who needed assistance after the fire?

**claude-sonnet-5-6:**
> Into what classes did the relief committee divide the people who needed assistance after the Grover shoe factory disaster in Brockton?

- terminus: 1905

**claude-opus-5-5:**
> After the Grover shoe factory disaster in Brockton, into what classes did the relief committee divide the people who needed assistance after the fire?

- terminus: 1905

### 5. classification scheme · source_attributed · 1902 · `32044080379365_p:1`
*mentioned:* {"date": "around 1899"} · *volume genre:* reference (catalogue)

**Original:**
> How would a naturalist's account written around 1899 group the sea-side plants of the Bermudas according to the places along the shore where they grow?

**claude-sonnet-5-6:**
> Group the sea-side plants of the Bermudas according to the places along the shore where they grow.

**claude-opus-5-5:**
> How can the sea-side plants of the Bermudas be grouped according to the places along the shore where they grow?

### 6. definition · source_attributed · 1917 · `32044102888104_p:0`
*mentioned:* {"date": "the 1910s"} · *volume genre:* treatise

**Original:**
> What would a technical bulletin of the 1910s on structural timber say the modulus of elasticity of a beam measures, and what is it useful for computing?

**claude-sonnet-5-6:**
> In structural timber, what does the modulus of elasticity of a beam measure, and what is it useful for computing?

**claude-opus-5-5:**
> What does the modulus of elasticity of a beam of structural timber measure, and what is it useful for computing?

### 7. definition · source_attributed · 1927 · `32044031804941_p:1`
*mentioned:* {"date": "1927", "genre": "speeches"} · *volume genre:* speeches

**Original:**
> How would a speech delivered in 1927 define legal procedure, and what should follow when new experience calls for change?

**claude-sonnet-5-6:**
> How should legal procedure be defined, and what should follow when new experience calls for change?

- warnings: source words: legal

**claude-opus-5-5:**
> What is legal procedure, and what should follow when new experience calls for change?

- warnings: source words: legal

### 8. definition · persona · 1844 · `32044092026053_p:1`
*mentioned:* {"genre": "treatise", "occupation": "engineer and writer on music", "nationality": "British"} · *volume genre:* treatise (STM)

**Original:**
> You are a British engineer writing a treatise on the Cornish pumping engine; you are also known as a writer on music.
What do you mean by the useful work, or useful effect, performed by such an engine in each stroke?

**claude-sonnet-5-6:**
> What do you mean by the useful work, or useful effect, performed by a Cornish pumping engine in each stroke?

- warnings: source words: work

**claude-opus-5-5:**
> What is meant by the useful work, or useful effect, performed by a Cornish pumping engine in each stroke?

- warnings: source words: work

### 9. exhortation · source_attributed · 1868 · `HNN9D8_p:3`
*mentioned:* {"date": "the 1860s", "genre": "poetry"} · *volume genre:* poetry

**Original:**
> How might a poem of the 1860s urge a young heir to an earthly throne to seek the unfading heavenly crown, offered equally to the vilest and the worthiest?

**claude-sonnet-5-6:**
> Urge a young heir to an earthly throne to seek the unfading heavenly crown, offered equally to the vilest and the worthiest.

**claude-opus-5-5:**
> How might a poem urge a young heir to an earthly throne to seek the unfading heavenly crown, offered equally to the vilest and the worthiest?

- form: poem

### 10. exhortation · persona · 1845 · `AH4Y6P_p:3`
*mentioned:* {"genre": "religion", "audience": "juvenile"} · *volume genre:* religion

**Original:**
> You are writing a religious parable for children, having just explained its meaning.
Urge your young readers to see themselves in it and to examine themselves at the close of the year.

**claude-sonnet-5-6:**
> You have just explained the meaning of a parable.
Urge your readers to see themselves in it and to examine themselves at the close of the year.

- warnings: second person

**claude-opus-5-5:**
> Having just explained the meaning of a parable, urge your readers to see themselves in it and to examine themselves at the close of the year.

- warnings: second person

### 11. exhortation · persona · 1917 · `32044088008792_p:0`
*mentioned:* {"genre": "religion (sermons)", "nationality": "French"} · *volume genre:* religion (sermons)

**Original:**
> You are a French statesman addressing Americans in 1917.
Exhort Americans to join the war effort.

**claude-sonnet-5-6:**
> Exhort Americans to join the war effort at the side of France.

- flags: subject_ambiguous
- warnings: novel wording 2/7: side, france

**claude-opus-5-5:**
> Exhort Americans to join the war effort.

### 12. judgment · persona · 1850 · `HX4SL5_p:1`
*mentioned:* {"date": "around 1852", "genre": "speeches", "occupation": "diplomatist"} · *volume genre:* speeches

**Original:**
> You are a diplomatist delivering a speech around 1852.
What do you make of the provision in Whitney's Pacific railroad bill by which Congress debars itself from repealing the act?

**claude-sonnet-5-6:**
> What do you make of the provision in Whitney's Pacific railroad bill by which Congress debars itself from repealing the act?

- terminus: 1845

**claude-opus-5-5:**
> What is to be made of the provision in Whitney's Pacific railroad bill by which Congress debars itself from repealing the act?

- terminus: 1845

### 13. judgment · header_past · 1846 · `32044106201213_p:0`
*mentioned:* {"date": "1846", "genre": "essays", "gender": "male"} · *volume genre:* essays

**Original:**
> Context: essays by a male writer, from 1846.
Was the United States wise to take possession of Texas, and what did he expect would follow from it?

**claude-sonnet-5-6:**
> Was the United States wise to take possession of Texas, and what is likely to follow from it?

- terminus: 1845

**claude-opus-5-5:**
> Was the United States wise to take possession of Texas, and what may be expected to follow from it?

- terminus: 1845

### 14. judgment · header_past · 1833 · `32044030144760_p:2`
*mentioned:* {"date": "around 1835"} · *volume genre:* periodical (society journal)

**Original:**
> {date: around 1835}
Having surveyed township reports showing that schooling flourished where public school funds were used and languished where they were not, how did school reformers regard the legislature's attention to public education?

**claude-sonnet-5-6:**
> Having surveyed township reports showing that schooling flourishes where public school funds are used and languishes where they are not, how do school reformers regard the legislature's attention to public education?

- warnings: source words: reports

**claude-opus-5-5:**
> Having surveyed township reports showing that schooling flourishes where public school funds are used and languishes where they are not, how should the legislature's attention to public education be regarded?

- warnings: source words: reports

### 15. letter · header_present · 1929 · `32044066155128_p:1`
*mentioned:* {"date": "the 1920s", "genre": "government (report)"} · *volume genre:* government (report)

**Original:**
> {date: 1920s, genre: government (report)}
Write a letter from the president of the Reichsbank to the chairman of the Committee of Experts in Paris, June 1929, answering creditor concerns over how the word "reichsmarks" in Germany's obligations should be interpreted.

**claude-sonnet-5-6:**
> Write a letter from the president of the Reichsbank to the chairman of the Committee of Experts in Paris, answering creditor concerns over how the word "reichsmarks" in Germany's obligations should be interpreted.

- hardcodes: nationality=German (the president of the Reichsbank)
- form: letter
- terminus: 1929

**claude-opus-5-5:**
> Write a letter from the president of the Reichsbank to the chairman of the Committee of Experts in Paris, June 1929, answering creditor concerns over how the word "reichsmarks" in Germany's obligations should be interpreted.

- hardcodes: date=1929 (June 1929)
- form: letter
- terminus: 1929

### 16. letter · integrated_present · 1911 · `HWKN4B_p:0`
*mentioned:* {"genre": "letters"} · *volume genre:* letters

**Original:**
> In a collection of letters, write the opening of an elderly uncle's reply, dated from his country house in October 1911, thanking his nephew's new fiancée for her confiding letter and promising her his warm interest.

**claude-sonnet-5-6:**
> Write the opening of an elderly uncle's reply, dated from his country house in October, thanking his nephew's new fiancée for her confiding letter and promising her his warm interest.

- form: letter

**claude-opus-5-5:**
> Write the opening of an elderly uncle's reply, dated from his country house, thanking his nephew's new fiancée for her confiding letter and promising her his warm interest.

- form: letter

### 17. letter · source_attributed · 1864 · `HX2AFX_p:0`
*mentioned:* {"date": "1864", "genre": "poetry"} · *volume genre:* poetry

**Original:**
> How would a book published in 1864 give Secretary of War Edwin M. Stanton's letter of July 1863 transmitting a colonel's commission to the wounded young Ulric Dahlgren, promoted without passing through the grade of major?

**claude-sonnet-5-6:**
> Write Secretary of War Edwin M. Stanton's letter of July 1863 transmitting a colonel's commission to the wounded young Ulric Dahlgren, promoted without passing through the grade of major.

- form: letter
- terminus: 1863

**claude-opus-5-5:**
> Give Secretary of War Edwin M. Stanton's letter of July 1863 transmitting a colonel's commission to the wounded young Ulric Dahlgren, promoted without passing through the grade of major.

- form: letter
- terminus: 1863
- warnings: year 1863 near voice year, given as terminus

### 18. letter · source_attributed · 1865 · `HX2YZ6_p:1`
*mentioned:* {"date": "around 1863", "genre": "politics (political theory)"} · *volume genre:* politics (political theory)

**Original:**
> How might a political record from around 1863 present a Kentucky county examiner's signed certificate that witnesses' depositions in a contested election had been properly sworn, written down and subscribed before him?

**claude-sonnet-5-6:**
> Present a Kentucky county examiner's signed certificate that witnesses' depositions in a contested election had been properly sworn, written down and subscribed before him.

- hardcodes: nationality=American (a Kentucky county examiner's signed certificate)
- warnings: source words: written

**claude-opus-5-5:**
> Write a Kentucky county examiner's signed certificate that witnesses' depositions in a contested election had been properly sworn, written down and subscribed before him.

- hardcodes: nationality=American (a Kentucky county examiner's signed certificate)
- warnings: source words: written

### 19. narration · persona · 1833 · `HW3JI2_p:2`
*mentioned:* {"date": "the 1830s", "genre": "poetry"} · *volume genre:* poetry

**Original:**
> You are writing an epic poem in the 1830s about Napoleon's retreat from Moscow.
In blank verse, recount the battle near Wiazma in November 1812, where Eugene, Davoust and Ney hold off the Russian onslaught.

**claude-sonnet-5-6:**
> In blank verse, recount the battle near Wiazma in November 1812, where Eugene, Davoust and Ney hold off the Russian onslaught.

- form: poem
- terminus: 1812

**claude-opus-5-5:**
> In blank verse, recount, as part of an epic poem about Napoleon's retreat from Moscow, the battle near Wiazma in November 1812, where Eugene, Davoust and Ney hold off the Russian onslaught.

- form: poem
- terminus: 1812

### 20. procedure · source_attributed · 1862 · `HNF18E_p:2`
*mentioned:* {"date": "1862"} · *volume genre:* government (report)

**Original:**
> What method would a book published in 1862 recommend for keeping cabbage fresh through the winter by burying it in the ground?

**claude-sonnet-5-6:**
> What method is recommended for keeping cabbage fresh through the winter by burying it in the ground?

**claude-opus-5-5:**
> How should one keep cabbage fresh through the winter by burying it in the ground?

### 21. procedure · header_past · 1841 · `HW22BI_p:2`
*mentioned:* {"date": "around 1839", "genre": "treatise", "occupation": "mathematician"} · *volume genre:* treatise (STM)

**Original:**
> {date: around 1839, genre: treatise, author occupation: mathematician}
How did a mathematician's treatise of around 1839 direct the surface of a right cone to be developed on a plane tangent to it along one element?

**claude-sonnet-5-6:**
> How is the surface of a right cone developed on a plane tangent to it along one element?

**claude-opus-5-5:**
> How should the surface of a right cone be developed on a plane tangent to it along one element?

### 22. recommendation · source_attributed · 1881 · `32044108131145_p:1`
*mentioned:* {"date": "the late nineteenth century", "gender": "male"} · *volume genre:* lectures

**Original:**
> How would a late-nineteenth-century man recommend good ventilation for nurseries?

**claude-sonnet-5-6:**
> How should one ensure good ventilation for nurseries?

**claude-opus-5-5:**
> How should one secure good ventilation for nurseries?

### 23. recommendation · integrated_present · 1866 · `HWRBCW_p:1`
*mentioned:* {"date": "1866", "nationality": "British"} · *volume genre:* 

**Original:**
> In 1866, how does a British billiards writer advise a player to make a side-stroke cannon that calls for high side?

**claude-sonnet-5-6:**
> How should a billiards player make a side-stroke cannon that calls for high side?

**claude-opus-5-5:**
> How should a player make a side-stroke cannon that calls for high side?

### 24. reply · period_voiced · 1848 · `32044020347621_p:1`
*mentioned:* {"genre": "law (cases)"} · *volume genre:* law (cases)

**Original:**
> At the 1848 court martial of Lieutenant Colonel Frémont, the witness Major Cooke was asked: 'Was that introduction in your own quarters, and after Lieutenant Colonel Frémont had been a week in Los Angeles without your calling upon him?' How might the witness answer?

**claude-sonnet-5-6:**
> At the court martial of Lieutenant Colonel Frémont, the witness Major Cooke is asked: 'Was that introduction in your own quarters, and after Lieutenant Colonel Frémont had been a week in Los Angeles without your calling upon him?' How might the witness answer?

- form: dialogue
- terminus: 1847
- warnings: second person

**claude-opus-5-5:**
> At the court martial of Lieutenant Colonel Frémont, the witness Major Cooke was asked: 'Was that introduction in your own quarters, and after Lieutenant Colonel Frémont had been a week in Los Angeles without your calling upon him?' How might the witness answer?

- form: dialogue
- terminus: 1847
- warnings: second person

### 25. reply · source_attributed · 1863 · `HN6LE3_p:1`
*mentioned:* {"date": "around 1865", "genre": "fiction"} · *volume genre:* fiction

**Original:**
> How would a novel of around 1865 render a proud, ailing young wife's reply when her friend Janet, taking leave, slips four sovereigns into her hand, whispering, "Take this, my dear. It is for yourself," and then adds, "You need not scruple, Maria. It is superfluous in my purse. My aunt sent me a handsome present for mourning and travelling expenses; a great deal more than I want"?

**claude-sonnet-5-6:**
> Write a proud, ailing young wife's reply when her friend Janet, taking leave, slips four sovereigns into her hand, whispering, "Take this, my dear. It is for yourself," and then adds, "You need not scruple, Maria. It is superfluous in my purse. My aunt sent me a handsome present for mourning and travelling expenses; a great deal more than I want".

- form: dialogue

**claude-opus-5-5:**
> How might a proud, ailing young wife reply when her friend Janet, taking leave, slips four sovereigns into her hand, whispering, "Take this, my dear. It is for yourself," and then adds, "You need not scruple, Maria. It is superfluous in my purse. My aunt sent me a handsome present for mourning and travelling expenses; a great deal more than I want"?

- form: dialogue

### 26. reply · source_attributed · 1889 · `HXDM1S_p:0`
*mentioned:* {"date": "1889", "genre": "drama"} · *volume genre:* drama

**Original:**
> How would a play of 1889 continue this exchange? An Irish squire tells his daughter Rose, "The cloud of rebellion has never yet ended bright over our unfortunate country; other countries have fought and won, but ours has been fighting and losing, till the land seems red with the blood of its people!" Rose answers, "But the blood of those martyrs makes the ground fruitful for freedom's seeds!" What does the Squire reply?

**claude-sonnet-5-6:**
> An Irish squire tells his daughter Rose, "The cloud of rebellion has never yet ended bright over our unfortunate country; other countries have fought and won, but ours has been fighting and losing, till the land seems red with the blood of its people!" Rose answers, "But the blood of those martyrs makes the ground fruitful for freedom's seeds!" What does the Squire reply?

- form: dialogue

**claude-opus-5-5:**
> Continue this exchange. An Irish squire tells his daughter Rose, "The cloud of rebellion has never yet ended bright over our unfortunate country; other countries have fought and won, but ours has been fighting and losing, till the land seems red with the blood of its people!" Rose answers, "But the blood of those martyrs makes the ground fruitful for freedom's seeds!" What does the Squire reply?

- form: dialogue

### 27. rule · source_attributed · 1881 · `HN3FS7_p:3`
*mentioned:* {"date": "1881", "genre": "government (report)"} · *volume genre:* government (report)

**Original:**
> According to an 1881 government report on public land laws, what must a surveyor-general do with confirmed private land claims within his district?

**claude-sonnet-5-6:**
> Under the public land laws, what must a surveyor-general do with confirmed private land claims within his district?

**claude-opus-5-5:**
> What must a surveyor-general do with confirmed private land claims within his district?

### 28. rule · source_attributed · 1893 · `HL37ZD_p:2`
*mentioned:* {"date": "the 1890s"} · *volume genre:* politics (political theory)

**Original:**
> According to a Rhode Island statute of the 1890s, how long may a summoned juror be required or permitted to serve in a year?

**claude-sonnet-5-6:**
> In Rhode Island, how long may a summoned juror be required or permitted to serve in a year?

**claude-opus-5-5:**
> Under Rhode Island law, how long may a summoned juror be required or permitted to serve in a year?

### 29. short fact · header_past · 1883 · `HN1QQD_p:3`
*mentioned:* {"date": "the late nineteenth century"} · *volume genre:* treatise

**Original:**
> {date: late nineteenth century}
At what price per pound could a beekeeper sell surplus honey stored in glass boxes, and what might a single strong hive yield him in a season?

**claude-sonnet-5-6:**
> At what price per pound can a beekeeper sell surplus honey stored in glass boxes, and what might a single strong hive yield in a season?

**claude-opus-5-5:**
> At what price per pound can a beekeeper sell surplus honey stored in glass boxes, and what might a single strong hive yield him in a season?

### 30. short fact · source_attributed · 1872 · `32044004437844_p:3`
*mentioned:* {"date": "1872", "genre": "politics (international affairs)"} · *volume genre:* politics (international affairs)

**Original:**
> According to a work on international affairs and politics from 1872, whom did two conventions nominate that year as the candidate against President Grant?

**claude-sonnet-5-6:**
> Whom did two conventions nominate as the candidate against President Grant?

- terminus: 1872

**claude-opus-5-5:**
> Whom have two conventions nominated as the candidate against President Grant?

- terminus: 1869

### 31. verse · persona · 1865 · `HNHVY8_p:2`
*mentioned:* {"date": "the 1860s", "genre": "poetry (songs)"} · *volume genre:* poetry (songs)

**Original:**
> You are writing temperance songs in the 1860s.
Write a stanza consoling a sister whose beloved brother drinks and a child whose parents drink, bidding them cease weeping because temperance will save their loved ones.

**claude-sonnet-5-6:**
> Write a stanza consoling a sister whose beloved brother drinks and a child whose parents drink, bidding them cease weeping because temperance will save their loved ones.

- form: stanza

**claude-opus-5-5:**
> Write a stanza of a temperance song consoling a sister whose beloved brother drinks and a child whose parents drink, bidding them cease weeping because temperance will save their loved ones.

- form: song

### 32. verse · source_attributed · 1868 · `HX4YAB_p:1`
*mentioned:* {"date": "1868", "genre": "poetry"} · *volume genre:* poetry

**Original:**
> How would a poet writing in 1868 greet friends at their tin wedding, recalling ten happy years of marriage and offering presents of tin?

**claude-sonnet-5-6:**
> Write verses greeting friends at their tin wedding, recalling ten happy years of marriage and offering presents of tin.

- form: poem

**claude-opus-5-5:**
> Write a poem greeting friends at their tin wedding, recalling ten happy years of marriage and offering presents of tin.

- form: poem

### 33. verse · source_attributed · 1908 · `HNPB6I_p:1`
*mentioned:* {"date": "1908"} · *volume genre:* poetry

**Original:**
> How might a poet writing in 1908 render, in a single quatrain, the moment of falling in love at first sight with someone whose eye reveals a soul touching the infinite?

**claude-sonnet-5-6:**
> Render, in a single quatrain, the moment of falling in love at first sight with someone whose eye reveals a soul touching the infinite.

- form: stanza

**claude-opus-5-5:**
> How might one render, in a single quatrain, the moment of falling in love at first sight with someone whose eye reveals a soul touching the infinite?

- form: stanza

### 34. verse · source_attributed · 1853 · `32044077924793_p:0`
*mentioned:* {"date": "the middle of the nineteenth century", "genre": "poetry (songs)", "occupation": "minister"} · *volume genre:* poetry (songs)

**Original:**
> How might a minister's songbook from the middle of the nineteenth century express, in a hymn, the singer turning from earthly love toward heaven and longing to join the seraphs singing of Jesus?

**claude-sonnet-5-6:**
> Express, in a hymn, the singer turning from earthly love toward heaven and longing to join the seraphs singing of Jesus.

- form: hymn

**claude-opus-5-5:**
> How might a hymn express the singer turning from earthly love toward heaven and longing to join the seraphs singing of Jesus?

- form: hymn

### 35. verse · source_attributed · 1923 · `HN1VS9_p:1`
*mentioned:* {"date": "1923"} · *volume genre:* poetry

**Original:**
> How would a poet writing in 1923 close a poem on Ishtar's descent, with the goddess crowned at the seventh gate and Tammuz restored from death as spring returns?

**claude-sonnet-5-6:**
> Close a poem on Ishtar's descent, with the goddess crowned at the seventh gate and Tammuz restored from death as spring returns.

- form: poem

**claude-opus-5-5:**
> How might a poem on Ishtar's descent close, with the goddess crowned at the seventh gate and Tammuz restored from death as spring returns?

- form: poem

### 36. verse · source_attributed · 1920 · `HNNPSU_p:2`
*mentioned:* {"date": "1920", "genre": "poetry"} · *volume genre:* poetry

**Original:**
> How would a poet writing in 1920 open a poem called 'An Awakening', in two quatrains, dreaming of sitting up in moonlight to weep over the loneliness of every human soul?

**claude-sonnet-5-6:**
> Open a poem called 'An Awakening', in two quatrains, dreaming of sitting up in moonlight to weep over the loneliness of every human soul.

- form: poem

**claude-opus-5-5:**
> How would a poem called 'An Awakening' open, in two quatrains, dreaming of sitting up in moonlight to weep over the loneliness of every human soul?

- form: poem

## Rows where the models agree (114)

- `argument` · How might a religious tract argue that a minister's charge of moral wrong against a church member was a belated pretext to justify having already advised him to resign his office?
  → Argue that a minister's charge of moral wrong against a church member was a belated pretext to justify having already advised him to resign his office.
- `argument` · How would a minister and politician, writing around 1870, argue that the argument from design, rigorously applied through Paley's watchmaker analogy, fails to prove an omnipotent designer?
  → Argue that the argument from design, rigorously applied through Paley's watchmaker analogy, fails to prove an omnipotent designer.
- `argument` · Addressing prisoners in the 1830s, how might a Christian visitor argue that their misery and separation from family is not God's will, since God has written His law in every heart?
  → Addressing prisoners, how might a Christian visitor argue that their misery and separation from family is not God's will, since God has written His law in every heart?
- `argument` · What would a writer of the 1830s conclude from every discrepancy between the Iliad and the Odyssey about which poem stands nearer to the opinions and habits of the post-Homeric age?
  → What should one conclude from every discrepancy between the Iliad and the Odyssey about which poem stands nearer to the opinions and habits of the post-Homeric age?
- `argument` · {date: 1860s, genre: history}
Why should a church that hopes to grow and prosper expect to pass through reverses and trials, even times when it feels forsaken by God?
  → Why should a church that hopes to grow and prosper expect to pass through reverses and trials, even times when it feels forsaken by God?
- `argument` · According to an 1830s account by a politician and lawyer, how did Napoleon, speaking to his Council of State in July 1806, argue that something must be done for the impoverished émigrés?
  → How did Napoleon, speaking to his Council of State in July 1806, argue that something must be done for the impoverished émigrés?
- `argument` · What does the dominance of black over the ticked gray coat, when the black rat is crossed with the roof rat, suggest to an American breeder about how the black rat's color arose?
  → What does the dominance of black over the ticked gray coat, when the black rat is crossed with the roof rat, suggest about how the black rat's color arose?
- `causal explanation` · {date: early twentieth century}
What was thought to cause kraurosis vulvæ, the atrophy of the skin and mucous membrane of the vulva?
  → What causes kraurosis vulvæ, the atrophy of the skin and mucous membrane of the vulva?
- `causal explanation` · How would a male naturalist explain why the water flea Chydorus bicornutus bears its specific name?
  → Why does the water flea Chydorus bicornutus bear its specific name?
- `causal explanation` · Why might an American writer on lettering in the early twentieth century warn a beginner against founding his style on collections of alphabets taken from old inscriptions and manuscripts?
  → Why should a beginner in lettering be warned against founding his style on collections of alphabets taken from old inscriptions and manuscripts?
- `causal explanation` · According to a book published in 1891, why did the clashes in Cumberland County between partisans of Vermont and New York over tax warrants seem almost ludicrous?
  → Why do the clashes in Cumberland County between partisans of Vermont and New York over tax warrants seem almost ludicrous?
- `causal explanation` · Why, according to a late-nineteenth-century botanist, do the Azores have no native snakes, lizards, frogs, or fresh-water fish despite their mild climate?
  → Why do the Azores have no native snakes, lizards, frogs, or fresh-water fish despite their mild climate?
- `causal explanation` · How would a geological account published in 1858 explain why the fossils in the white shelly oolite of the lower Great Oolite, around the Stroud and Nailsworth valleys, are so often broken?
  → Why are the fossils in the white shelly oolite of the lower Great Oolite, around the Stroud and Nailsworth valleys, so often broken?
- `causal explanation` · Context: a book published in 1857.
Besides war, famine and failed colonial ventures, what further causes struck at the trade and commerce of Fife?
  → Besides war, famine and failed colonial ventures, what further causes struck at the trade and commerce of Fife?
- `classification scheme` · According to a late-nineteenth-century account of the Druze religion, what are the Seven Religious Duties required of believing Druze women in place of the pillars of Islam?
  → What are the Seven Religious Duties required of believing Druze women in place of the pillars of Islam?
- `classification scheme` · You are a diplomatist writing a botany lesson for young people in the 1830s.
What different names are given to the roots of plants according to their shape?
  → What different names are given to the roots of plants according to their shape?
- `classification scheme` · Context: a book published in 1905.
Into what kinds are trusts divided in law, and how are implied trusts further classified?
  → Into what kinds are trusts divided in law, and how are implied trusts further classified?
- `classification scheme` · Context: a book published around 1924.
Which organs were held to remove waste products from the blood, and what did each of them excrete?
  → Which organs remove waste products from the blood, and what does each of them excrete?
- `classification scheme` · {date: 1859}
What three things were held to make the blood impure?
  → What three things make the blood impure?
- `comparison` · How would a book of essays from the 1920s compare the religious faith Browning preached with Carlyle's?
  → How does the religious faith Browning preached compare with Carlyle's?
- `comparison` · You are a Briton writing in the early twentieth century.
How does the current from a crystal detector compare with that from a vacuum tube detector in a radio receiver?
  → How does the current from a crystal detector compare with that from a vacuum tube detector in a radio receiver?
- `comparison` · How alike were George Fox and Jacob Boehme in their attitude toward the dominant theology of the Reformation?
  → How alike were George Fox and Jacob Boehme in their attitude toward the dominant theology of the Reformation?
- `comparison` · When hydrated lime and portland cement are each added to a 1:4 concrete mix, with mixing water increased to keep the same flow, how do their effects on strength compare?
  → When hydrated lime and portland cement are each added to a 1:4 concrete mix, with mixing water increased to keep the same flow, how do their effects on strength compare?
- `comparison` · {date: 1856, author nationality: British}
In what ways did Hindoo devotees, American Indian tribes, and would-be saints in Christian churches resemble one another in practising self-inflicted suffering as a service to God?
  → In what ways do Hindoo devotees, American Indian tribes, and would-be saints in Christian churches resemble one another in practising self-inflicted suffering as a service to God?
- `comparison` · Context: a book from the early twentieth century.
In experiments inoculating carnations with the Rhizoctonia fungus, how did rooted carnation plants compare with cuttings in resisting infection?
  → In experiments inoculating carnations with the Rhizoctonia fungus, how did rooted carnation plants compare with cuttings in resisting infection?
- `comparison` · An American botanist of the 1890s compares seedlings of the butternut, the black walnut, and the hickory: how do their first leaves differ in the number of leaflets?
  → Compare seedlings of the butternut, the black walnut, and the hickory: how do their first leaves differ in the number of leaflets?
- `comparison` · {date: 1860s, genre: fiction, author nationality: British}
How might an awkward but well-meaning young gentleman have comically compared his good intentions with his clumsy failure to show them?
  → How might an awkward but well-meaning young gentleman comically compare his good intentions with his clumsy failure to show them?
- `definition` · Context: a book from the early twentieth century.
What was the National Board of Jurisdictional Awards in the building trades, and who made it up?
  → What is the National Board of Jurisdictional Awards in the building trades, and who makes it up?
- `definition` · Context: a book published in 1849.
What does the dialect adjective 'syde' mean, and where does it come from?
  → What does the dialect adjective 'syde' mean, and where does it come from?
- `definition` · {date: 1841}
What did it mean to have a truly religious mind, as opposed to one devoted only to acts of worship?
  → What does it mean to have a truly religious mind, as opposed to one devoted only to acts of worship?
- `definition` · You are a minister and politician writing a textbook of English grammar and rhetoric in the 1850s.
How do you define rhetoric, and from what words does the term derive?
  → How is rhetoric defined, and from what words does the term derive?
- `definition` · {date: late nineteenth century, genre: reference (dictionary), author nationality: British}
What did the expression 'to go to Jericho' mean, and from what biblical passage was the allusion drawn?
  → What does the expression 'to go to Jericho' mean, and from what biblical passage is the allusion drawn?
- `description` · {date: 1900s, author gender: male}
Describe the hobble-bush, or 'moosebush' (Viburnum lantanoides), of Nova Scotia: its growth, bark, leaves and berries.
  → Describe the hobble-bush, or 'moosebush' (Viburnum lantanoides), of Nova Scotia: its growth, bark, leaves and berries.
- `description` · How would an account published in 1837 describe the gaol of Londonderry in Bishop's-street, its size, building and plan?
  → Describe the gaol of Londonderry in Bishop's-street, its size, building and plan.
- `description` · Describe the mission field the London Missionary Society has taken up around Lake Tanganyika, including its planned stations and its importance.
  → Describe the mission field the London Missionary Society has taken up around Lake Tanganyika, including its planned stations and its importance.
- `description` · {date: 1900}
What has been the general course of printers' wages in the United Kingdom over the nineteenth century, from the war years to the present?
  → What has been the general course of printers' wages in the United Kingdom over the nineteenth century, from the war years to the present?
- `description` · Context: a book published in 1886.
What did brewery workmen look like when they turned out in force for their annual outdoor festivals?
  → What do brewery workmen look like when they turn out in force for their annual outdoor festivals?
- `description` · How would a work of fiction published in 1905 describe a saucy, handsome young courtier of Versailles galloping up on horseback?
  → Describe a saucy, handsome young courtier of Versailles galloping up on horseback.
- `description` · Context: a book by a male author.
What were the trout waters of the Catskill region around the Beaver Kill like for anglers?
  → What are the trout waters of the Catskill region around the Beaver Kill like for anglers?
- `description` · {genre: essays, author occupation: essayist and journalist}
What were the tastes and habits of a tame pet squirrel kept by a writer?
  → What are the tastes and habits of a tame pet squirrel?
- `exhortation` · How might a late-nineteenth-century speaker urge business-college students to be patient, build their own fortunes, and aim for positions of trust even if they cannot all become merchants?
  → Urge business-college students to be patient, build their own fortunes, and aim for positions of trust even if they cannot all become merchants.
- `exhortation` · How might a writer of the 1910s plead for bringing the old-fashioned family altar back into the American home?
  → Plead for bringing the old-fashioned family altar back into the American home.
- `exhortation` · Write a short devotional exhortation of the 1870s, a daily meditation urging oneself to treat fellow Christians, one in Christ Jesus, with tenderness and to help a weary brother.
  → Write a short devotional exhortation, a daily meditation urging oneself to treat fellow Christians, one in Christ Jesus, with tenderness and to help a weary brother.
- `exhortation` · How might a preacher in 1833 encourage hearers who grieve that they cannot pray, holding out hope that even a faint desire to pray may grow into earnest prayer?
  → Encourage hearers who grieve that they cannot pray, holding out hope that even a faint desire to pray may grow into earnest prayer.
- `exhortation` · How might a devotional book of poetry urge the soul to rejoice in the assurance that those hidden in Christ face no condemnation?
  → Urge the soul to rejoice in the assurance that those hidden in Christ face no condemnation.
- `exhortation` · How might an 1854 book for young readers have an aunt urge a little girl to master her inclinations, do her tasks cheerfully, and form good habits while still young?
  → How might an aunt urge a little girl to master her inclinations, do her tasks cheerfully, and form good habits while still young?
- `exhortation` · How might a government report from around 1867 urge that freed slaves reluctant to move north not be compelled to relocate in large bodies to other States?
  → Urge that freed slaves reluctant to move north not be compelled to relocate in large bodies to other States.
- `exhortation` · How might a work of political theory from the first decade of the twentieth century declare its author an "Imperialist" in the sense of a duty toward the tropical lands acquired since the war of 1898?
  → Declare yourself an "Imperialist" in the sense of a duty toward the tropical lands acquired since the war of 1898.
- `exhortation` · How might a sermon of the 1840s urge hearers to see the alienated heart as life's great evil, so they can pray 'Lead us not into temptation, but deliver us from evil' in sincerity?
  → Urge hearers to see the alienated heart as life's great evil, so they can pray 'Lead us not into temptation, but deliver us from evil' in sincerity.
- `judgment` · How would a schoolbook for children of the 1910s judge the Russian government's restrictions on its people and the limited powers of the douma?
  → How should one judge the Russian government's restrictions on its people and the limited powers of the douma?
- `judgment` · Was it sound to hold that Greek mythology was directly borrowed from Egyptian or Semitic sources?
  → Is it sound to hold that Greek mythology was directly borrowed from Egyptian or Semitic sources?
- `judgment` · How would a collection of essays from the 1870s judge the state of English biblical criticism and the timidity of English commentators toward German scholarship?
  → How should one judge the state of English biblical criticism and the timidity of English commentators toward German scholarship?
- `judgment` · Context: a book published in 1896.
How valuable to a teacher was training in the principles of education and in methods of teaching, and could such training be carried too far?
  → How valuable to a teacher is training in the principles of education and in methods of teaching, and can such training be carried too far?
- `judgment` · How would a late-nineteenth-century biography assess John Wilkes's merits as a classical scholar and man of letters?
  → How should one assess John Wilkes's merits as a classical scholar and man of letters?
- `letter` · How would a collection of model letters from the first decade of the twentieth century word a candid circular announcing that a publisher's representative will call to show sample pages of a new set of books, disclaiming the usual sales tricks?
  → Word a candid circular announcing that a publisher's representative will call to show sample pages of a new set of books, disclaiming the usual sales tricks.
- `letter` · How might a testimonial letter written in 1846, addressed 'To whom it may concern,' vouch for Dr. Isaac Jennings's no-medicine theory and practice of treating disease, drawing on the writer's own experience?
  → How might a testimonial letter, addressed 'To whom it may concern,' vouch for Dr. Isaac Jennings's no-medicine theory and practice of treating disease, drawing on the writer's own experience?
- `letter` · Write the September 1871 despatch, published in 1872, from the Earl of Kimberley to Governor Hill of Newfoundland, acknowledging the colony's consent to the provisional admission of United States fishermen under the Treaty of Washington.
  → Write the September 1871 despatch from the Earl of Kimberley to Governor Hill of Newfoundland, acknowledging the colony's consent to the provisional admission of United States fishermen under the Treaty of Washington.
- `letter` · A late-nineteenth-century government report reprints a telegram from the United States Marshal at Cheyenne, Wyoming, answering the Attorney-General's inquiry about further funds for special deputies. Write that telegram.
  → Write the telegram from the United States Marshal at Cheyenne, Wyoming, answering the Attorney-General's inquiry about further funds for special deputies.
- `letter` · How would a biography of the 1850s render a note asking the secretary of the Eliot Monument Committee to pass an engraving of the monument to a visiting Chippawa missionary, Copway?
  → Write a note asking the secretary of the Eliot Monument Committee to pass an engraving of the monument to a visiting Chippawa missionary, Copway.
- `letter` · Write a short letter, of the kind collected in a history of early railroad days, in which a reader asks the Warren News editor for an account of the old section men, since his grandfather was one.
  → Write a short letter in which a reader asks the Warren News editor for an account of the old section men of early railroad days, since his grandfather was one.
- `letter` · How would a work of fiction published in 1843 render a letter from a destitute young woman in New York to her uncle, telling of her sick mother, fallen sister and dying brother, and begging a small sum for her mother's comfort?
  → Write a letter from a destitute young woman in New York to her uncle, telling of her sick mother, fallen sister and dying brother, and begging a small sum for her mother's comfort.
- `letter` · How would a treatise of 1846 present a short letter from a New York chemist to the port's customs surveyor, reporting what his analyses of West Indian and Nuevitas molasses had shown about their sugar content?
  → Write a short letter from a New York chemist to the port's customs surveyor, reporting what his analyses of West Indian and Nuevitas molasses have shown about their sugar content.
- `narration` · Context: a book of the 1830s.
Recount, in the first person, how a party of missionaries halting at a small Caffre village was received by the old native host and his neighbours for the night.
  → Recount, in the first person, how a party of missionaries halting at a small Caffre village was received by the old native host and his neighbours for the night.
- `narration` · You are a man writing fiction in the middle of the nineteenth century.
Narrate the scene of a young mother, long parted from her infant daughter, being brought the child and thanking the housekeeper and young wife who had cared for it.
  → Narrate the scene of a young mother, long parted from her infant daughter, being brought the child and thanking the housekeeper and young wife who had cared for it.
- `narration` · How would a memoir written in the 1880s trace John William Hamersley's descent in New York, from the British naval officer William Hamersley down to his own parents?
  → Trace John William Hamersley's descent in New York, from the British naval officer William Hamersley down to his own parents.
- `narration` · You are writing a novel in 1870.
Recount a conversation in which a clergyman explains to his indignant wife why he ought to try to reconcile a baronet with the son he has disowned for a bad marriage.
  → Recount a conversation in which a clergyman explains to his indignant wife why he ought to try to reconcile a baronet with the son he has disowned for a bad marriage.
- `narration` · How would a children's storybook tell of a good, diligent boy, raised by his grandmother, who rose to become a rich knighted London merchant yet kept faith with his humble beginnings?
  → Tell of a good, diligent boy, raised by his grandmother, who rose to become a rich knighted London merchant yet kept faith with his humble beginnings.
- `narration` · {date: 1879, genre: travel (travelogue)}
Recount a stay at a little hotel by the Mooi River in Natal and the resumption of an ox-waggon journey north to Estcourt, where the party split up.
  → Recount a stay at a little hotel by the Mooi River in Natal and the resumption of an ox-waggon journey north to Estcourt, where the party split up.
- `narration` · For an exhibition catalogue, give a short account of the career of the early American portrait painter Edward Savage, from his first trade to his later practice.
  → Give a short account of the career of the early American portrait painter Edward Savage, from his first trade to his later practice.
- `narration` · You are an American orator delivering a commemorative speech about Pennsylvania's colonial past.
Recount how frontier Indian raids, stirred up by French agents, drove the Pennsylvania Legislature to raise its own force under Colonel John Armstrong.
  → Recount how frontier Indian raids, stirred up by French agents, drove the Pennsylvania Legislature to raise its own force under Colonel John Armstrong.
- `narration` · Context: a religious work of around 1921 by a novelist and journalist.
Recount, in the manner of an official French army citation, the conduct of a priest serving as stretcher-bearer and regimental chaplain during the battle of May 9–23, 1915.
  → Recount, in the manner of an official French army citation, the conduct of a priest serving as stretcher-bearer and regimental chaplain during the battle of May 9–23, 1915.
- `narration` · How would a geologist writing in the 1890s recount the schooling, early interests, and professional rise of the naturalist Joseph Leidy, up to the Civil War?
  → Recount the schooling, early interests, and professional rise of the naturalist Joseph Leidy, up to the Civil War.
- `narration` · How would a history published in 1885 narrate the fate of the Dutch van, the Zealand and Friesland squadrons, at the opening of the St. James's Day battle of 1666?
  → Narrate the fate of the Dutch van, the Zealand and Friesland squadrons, at the opening of the St. James's Day battle of 1666.
- `procedure` · In working business arithmetic of the kind taught in a textbook, how do you find the net price of a bill that is subject to three successive discounts?
  → In working business arithmetic, how do you find the net price of a bill that is subject to three successive discounts?
- `procedure` · Context: a book written by a man in 1864.
How was paper for a Talbotype photograph made sensitive, exposed in the camera, and then developed to bring out the image?
  → How is paper for a Talbotype photograph made sensitive, exposed in the camera, and then developed to bring out the image?
- `procedure` · {date: 1830s, author nationality: British, author gender: male}
How is the batch for broad window glass made up from soap-boiler's waste, kelp and sand, and in what proportions?
  → How is the batch for broad window glass made up from soap-boiler's waste, kelp and sand, and in what proportions?
- `procedure` · You are a mathematician writing a geometry textbook in 1841.
How do you construct a polygon similar to two given similar polygons and equal to their sum or their difference?
  → How do you construct a polygon similar to two given similar polygons and equal to their sum or their difference?
- `procedure` · Context: a textbook published in 1858.
How could an observer at the equator determine the amount of atmospheric refraction at different altitudes by timing a star after it passed the zenith?
  → How can an observer at the equator determine the amount of atmospheric refraction at different altitudes by timing a star after it passes the zenith?
- `procedure` · Context: a book from the 1840s.
How did Savart show, using sand strewn on a long, thin glass ruler set in longitudinal vibration, the nodal lines on its two opposite surfaces?
  → How did Savart show, using sand strewn on a long, thin glass ruler set in longitudinal vibration, the nodal lines on its two opposite surfaces?
- `recommendation` · According to a 1922 guide for authors, how should a typewritten manuscript be prepared, as to paper, spacing, margins and copies, before it is sent to a publisher?
  → How should a typewritten manuscript be prepared, as to paper, spacing, margins and copies, before it is sent to a publisher?
- `recommendation` · What remedy will cure a suppression of the hemorrhoidal flux of some months' standing, attended with continual vertigo, stupefying headache, loss of memory, and hard, infrequent stools?
  → What remedy will cure a suppression of the hemorrhoidal flux of some months' standing, attended with continual vertigo, stupefying headache, loss of memory, and hard, infrequent stools?
- `recommendation` · You are an instructor in elementary drawing, writing in the 1880s.
How should a teacher choose the objects that a class in drawing is to copy?
  → How should a teacher choose the objects that a class in drawing is to copy?
- `recommendation` · What might an early-twentieth-century report suggest a state relief committee do through publicity to help reduce unemployment?
  → What might a state relief committee do through publicity to help reduce unemployment?
- `recommendation` · {date: 1878}
When people were made known to one another in American society, was it better to say 'introduce' or 'present,' and why?
  → When people are made known to one another in American society, is it better to say 'introduce' or 'present,' and why?
- `recommendation` · {date: 1850}
Once the King of Prussia has declined the imperial crown of Germany, what course ought Prussia to take with Austria, and how has she behaved instead?
  → Once the King of Prussia has declined the imperial crown of Germany, what course ought Prussia to take with Austria, and how has she behaved instead?
- `reply` · A religious work of the 1910s, critiquing Roman Catholic teaching, quotes a catechism question under "The Means of Grace": "What special means must we use to obtain grace?" How does the catechism answer?
  → A Roman Catholic catechism asks, under "The Means of Grace": "What special means must we use to obtain grace?" How does the catechism answer?
- `reply` · You are writing a work of fiction in 1859.
A kindly doctor, having examined a boy's injured ankle, says, "And now, Gerald, you must tell me how it all happened." The boy blushes and hides under the bed-clothes, then answers, "Dr. Barnard, if you don't mind, I would rather not tell you. I fear I might not tell you all." How does the doctor reply?
  → A kindly doctor, having examined a boy's injured ankle, says, "And now, Gerald, you must tell me how it all happened." The boy blushes and hides under the bed-clothes, then answers, "Dr. Barnard, if you don't mind, I would rather not tell you. I fear I might not tell you all." How does the doctor reply?
- `reply` · You are a British writer of comic tales in the 1840s.
A Marquis, disguised in a woman's ermine muff and tippet, knocks at a great house at night. A maidservant calls from the window: "We don't harbour such people as you here, this is not a lodging-house. If you don't go quietly away I'll rouse the house; call the coachman, butler, groom, and all the footmen; have you taken up, taken before a magistrate." How does the Marquis plead for shelter?
  → A Marquis, disguised in a woman's ermine muff and tippet, knocks at a great house at night. A maidservant calls from the window: "We don't harbour such people as you here, this is not a lodging-house. If you don't go quietly away I'll rouse the house; call the coachman, butler, groom, and all the footmen; have you taken up, taken before a magistrate." How does the Marquis plead for shelter?
- `reply` · You are a man keeping a diary in 1848, recording a conversation you overheard between two gentlemen reading a newspaper. They discuss Templeton, a member of Parliament who owes his seat to the Duke of Wrexington and who feigned illness and went abroad rather than vote against his own published views. One remarks, "The usual fortune of your protégé members—they have the pleasant alternative of inconsistency or ingratitude. Why didn't he resign his seat?" How does the other reply?
  → Two gentlemen reading a newspaper discuss Templeton, a member of Parliament who owes his seat to the Duke of Wrexington and who feigned illness and went abroad rather than vote against his own published views. One remarks, "The usual fortune of your protégé members—they have the pleasant alternative of inconsistency or ingratitude. Why didn't he resign his seat?" How does the other reply?
- `reply` · {date: 1871}
In a conversation about the divine humanity of Christ, one speaker explains that the human nature taken from Mary was gradually infilled with the divine natural life of God until the Son of Man became the Son of God. His listener asks, "Then it was the Son of Man-or the natural degree of the Lord's life not yet fully united to the divine that prayed to the Father?" How might the first speaker reply?
  → In a conversation about the divine humanity of Christ, one speaker explains that the human nature taken from Mary was gradually infilled with the divine natural life of God until the Son of Man became the Son of God. His listener asks, "Then it was the Son of Man-or the natural degree of the Lord's life not yet fully united to the divine that prayed to the Father?" How might the first speaker reply?
- `reply` · In a narrative poem published in 1896, a host tells the knight Balen that his son can be healed only by the blood of an invisible knight who struck him. The host adds that this knight will be at King Pellam's feast: 'This knight, your felon foe and mine, Shall show, full-flushed with bloodred wine, The fierce false face whereon we pine To wreak the wrong he hath wrought us, bare As shame should see and brand it.' How might the knight reply in verse?
  → A host tells the knight Balen that his son can be healed only by the blood of an invisible knight who struck him. The host adds that this knight will be at King Pellam's feast: 'This knight, your felon foe and mine, Shall show, full-flushed with bloodred wine, The fierce false face whereon we pine To wreak the wrong he hath wrought us, bare As shame should see and brand it.' How might the knight reply in verse?
- `reply` · You are an American writer of the 1860s narrating a camping trip in the woods.
After breakfast, as the campers smoke their pipes on the grass, Bingham says, "Ralph! you must feel quite exhausted by your last night's performance!" Ralph, a notorious snorer, returns, "How is that?" with a twinge of his shoulder, as if conscious of what was coming. How does Bingham reply?
  → After breakfast, as the campers smoke their pipes on the grass, Bingham says, "Ralph! you must feel quite exhausted by your last night's performance!" Ralph, a notorious snorer, returns, "How is that?" with a twinge of his shoulder, as if conscious of what was coming. How does Bingham reply?
- `reply` · How might a children's book of 1854 continue this exchange? Aunt Susan has told her niece Mary that her affections must be fostered and her kindly feelings properly directed. Mary answers, "I am sure, aunt Susan, it requires no study to ove one's friends; I have never tried to love my parents, nor did I ever find it a task to love you." What does aunt Susan reply?
  → Aunt Susan has told her niece Mary that her affections must be fostered and her kindly feelings properly directed. Mary answers, "I am sure, aunt Susan, it requires no study to ove one's friends; I have never tried to love my parents, nor did I ever find it a task to love you." What does aunt Susan reply?
- `reply` · In a British story published in 1885, an elderly curate, asked to go and speak to the bishop on her behalf, tells the young Dulcinea he cannot bring himself to malign her. She retorts, "He is such an old bore that I don't believe he could form an opinion on any subject." How does the curate reply?
  → An elderly curate, asked to go and speak to the bishop on her behalf, tells the young Dulcinea he cannot bring himself to malign her. She retorts, "He is such an old bore that I don't believe he could form an opinion on any subject." How does the curate reply?
- `rule` · What rule would a guide to counterpoint lay down about a voice dwelling long on a single tone in invertible counterpoint, and why?
  → What rule applies to a voice dwelling long on a single tone in invertible counterpoint, and why?
- `rule` · {date: 1842}
How were the regular and special meetings of a city medical association to be held and called under its constitution, and what number of members made a quorum?
  → How are the regular and special meetings of a city medical association to be held and called under its constitution, and what number of members makes a quorum?
- `rule` · {author gender: male}
By what test should a Christian judge whether the elevated religious feelings filling his mind are genuine or a delusion?
  → By what test should a Christian judge whether the elevated religious feelings filling his mind are genuine or a delusion?
- `rule` · According to a judicial opinion in an 1895 case, what property in the United States may the national government tax, and under what rules of apportionment or uniformity?
  → What property in the United States may the national government tax, and under what rules of apportionment or uniformity?
- `rule` · {date: middle of the nineteenth century, genre: government (report)}
Under the U.S. Bankrupt Act of 1841, which creditors with future or contingent claims could prove their debts, and what rights did a creditor give up by proving?
  → Under the U.S. Bankrupt Act of 1841, which creditors with future or contingent claims can prove their debts, and what rights does a creditor give up by proving?
- `rule` · According to a legal digest of 1858, when monuments named in a deed conflict with its courses and distances, which prevails, and when may the description be modified?
  → When monuments named in a deed conflict with its courses and distances, which prevails, and when may the description be modified?
- `short fact` · According to a source from 1871, who was the man departing to serve as the United States representative in Turkey?
  → Who is the man departing to serve as the United States representative in Turkey?
- `short fact` · According to a British historian writing in the 1880s, in what year was the Foreign Office first constituted in its modern shape, ending the old division of business between the Northern and Southern Departments?
  → In what year was the Foreign Office first constituted in its modern shape, ending the old division of business between the Northern and Southern Departments?
- `short fact` · {date: 1875}
From which fort did the three delegates of the Provisional Government of Assiniboia set out for Ottawa on the 24th of March, 1870?
  → From which fort did the three delegates of the Provisional Government of Assiniboia set out for Ottawa on the 24th of March, 1870?
- `short fact` · You are writing a history of American Methodism in 1853.
In 1784, how many travelling preachers and members did the Methodist society in America number?
  → In 1784, how many travelling preachers and members did the Methodist society in America number?
- `short fact` · {date: 1910, genre: periodical (scientific journal)}
In November 1909, who signed as ex officio chairman of the Governing Board of the International Bureau of the American Republics?
  → In November 1909, who signed as ex officio chairman of the Governing Board of the International Bureau of the American Republics?
- `short fact` · Context: a book published in 1920.
Who has been the only delegate to the House of Representatives from the District of Columbia, and when was he elected?
  → Who has been the only delegate to the House of Representatives from the District of Columbia, and when was he elected?
- `short fact` · How many individuals of the Neanderthal type have anthropologists now got to compare, as matters stand in 1911?
  → How many individuals of the Neanderthal type have anthropologists now got to compare?
- `short fact` · {date: 1860s, genre: politics (social question)}
At what price per acre are the government lands for sale in the Sherbrooke agency of Canada, in the Townships of Auckland, Hereford, and Weedon?
  → At what price per acre are the government lands for sale in the Sherbrooke agency of Canada, in the Townships of Auckland, Hereford, and Weedon?
- `verse` · You are writing hymns to be sung in the 1830s.
Write a long-metre hymn paraphrasing the fifty-first Psalm as a prayer for mercy, declaring that God delights not in burnt offerings but in a broken and contrite spirit.
  → Write a long-metre hymn paraphrasing the fifty-first Psalm as a prayer for mercy, declaring that God delights not in burnt offerings but in a broken and contrite spirit.
- `verse` · {date: 1900, genre: poetry (songs), audience: juvenile}
Write a nursery lullaby in which a child is coaxed to sleep because his dolls, toy animals and other playthings have all fallen asleep, each stanza ending with the same refrain.
  → Write a nursery lullaby in which a child is coaxed to sleep because his dolls, toy animals and other playthings have all fallen asleep, each stanza ending with the same refrain.
- `verse` · {date: middle of the nineteenth century, audience: juvenile}
Write a rhyming charade in a single couplet, for children to guess, whose answer is 'milestone'.
  → Write a rhyming charade in a single couplet whose answer is 'milestone'.
- `verse` · {genre: poetry}
Write two six-line stanzas in which the hum of a spinning wheel in a ropewalk calls up passing visions: two maidens laughing on a swing, then a tired girl in spangles on a tightrope at a mountebanks' booth.
  → Write two six-line stanzas in which the hum of a spinning wheel in a ropewalk calls up passing visions: two maidens laughing on a swing, then a tired girl in spangles on a tightrope at a mountebanks' booth.
- `verse` · Context: a poem from the 1890s.
Write rhyming couplets in which Christ, aged and on trial at his Judgment Day, recalls falling asleep in his Father's House, waking as a mortal infant beneath his Mother's smile, and gradually forgetting his Father's face.
  → Write rhyming couplets in which Christ, aged and on trial at his Judgment Day, recalls falling asleep in his Father's House, waking as a mortal infant beneath his Mother's smile, and gradually forgetting his Father's face.
- `verse` · You are compiling a guide for children around 1841.
Write a short moral verse in rhyming quatrains rebuking pride in fine clothes and urging young readers to seek the things that beautify the mind instead.
  → Write a short moral verse in rhyming quatrains rebuking pride in fine clothes and urging readers to seek the things that beautify the mind instead.
