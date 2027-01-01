# CPT review sample (step 9)

101 training instances, one per volume: 20 per period spread across genre groups, topped up so that juvenile and model-G cases appear. Seeded (`cpt/report.py sample`).

For each: the prefix exactly as the metadata variant prints it (after the `<|endoftext|>` token), the model-G prefix where it differs, the full ledger record including fields that were not drawn or are withheld, and the first 1500 characters of the window (windows run to about 1,968 tokens).

Please annotate inline, e.g. `> wrong genre` under an entry.

Tiers: gold (hand decision), trusted (printable), withheld (known but not printed), none.

---

## 1. `32044029837093#000` — 1831-1850, essays & oratory

**An address to the members of the Union Literary Society of Miami University, Ohio** — Campbell, Alexander; catalog year 1844; position 942,024 in the stream.

```
Context:
Date: 1844
Genre: speeches
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1844 | trusted | printed | ok |
| Genre | speeches | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Educle 5750.395/ AN ADDRESS TO THE MEMBERS OF THE Union Literary Society, OF MIAMI UNIVERSITY, OHIO. By A. CAMPBELL. BETHANY, VA. PRINTED BY A. CAMPBELL. HARVARD DIVINITY SCHOOL Harvard Theological Library Educk 5450.395% by AN ADDRESS TO THE MEMBERS OF THE Union Literary Society, OF MIAMI UNIVERSITY, OHIO. By A. CAMPBELL. BETHANY, VA. PRINTED BY A. CAMPBELL.

ANDOVER-HARVARD THEOLOGICAL LIBRARY CAMBRIDGE, MASS. AN ADDRESS TO THE MEMBERS OF THE Union Literary Society, OF MIAMI UNIVERSITY, OHIO. By A. CAMPBELL. BETHAN Y, VA. PRINTED BY A. CAMPBELL. Mr. Alexander Campbell: CORRESPONDENCE.

MIAMI UNIVERSITY, Oct. 14th, 1844. Dear Sir-The members of the "Miami Union Literary Society," through us their committee, tender you their sincere thanks for the eloquent and appropriate address delivered before them the 6th of August. We would respectfully request a copy of your speech for publication. Yours very respectfully, R. PATTERSON EFFINGER, H. C. NOBLE, JAMES CLARK, Committee.

BETHANY, Va., October 21, 1844. Gentlemen-Though the address which I had the honor to deliver to your very reputable and distinguished Society in August last, was got up in the midst of circumstances no way propitious to much concentration of mind; still, from the very flattering and complimentary terms in which you are pleased to speak of it, and from the convic tion that the subject of which it treats is one of no ordinary importance to the highly gifted youth of our country, I cannot withhold it from any  …
```

---

## 2. `32044024494593#018` — 1831-1850, essays & oratory

**Lectures on female prostitution; its nature, extent, effects, guilt, causes, and remedy** — Ralph Wardlaw; catalog year 1843; position 6,509 in the stream.

```
Context:
Genre: lectures
Author gender: male
Author nationality: British
Author occupation: clergyman
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1843 | withheld |  | later edition on title page |
| Genre | lectures | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | clergyman | trusted | printed |  |

```text
Those who have the moral courage, and are enabled, to return to their parents, endeavour to hide the defilement which they have contracted, and for which they could obtain no redress; but being generally of that age when the judgment is weak and the sense of shame strong, and finding their characters gone, their means of subsistence taken from them, and being polluted, probably in mind as well as in body, by the criminal intercourse to which they have been daily compelled to submit, they give themselves up for lost, and continue the course into which they have been entrapped; the final result of which is, that, shut out not only from the sympathies of their own sex, but from those of mankind, and treated with the greatest brutality, especially in the latter part of their career, they eventually perish, either by suicide or disease, the effects of misery and destitution.-A few weeks since another case was brought under the cognizance of the Committee. A woman had, by some sinister means, become possessed of the person of a young female from the country, the parents of whom were dead, and who had been residing with her uncle, a clergyman. This woman immediately forwarded a letter to a gentleman in the city, stating that she had just received a beautiful young girl from the country, and making an appoint- ment for the gentleman to meet her in the evening at a brothel, in a street near to Charing-cross. Upon the receipt of this letter, the gentleman immediately placed it in the h …
```

---

## 3. `HN5E5V#000` — 1831-1850, fiction

**The dream of little Tuk, and other tales** — Andersen, H. C.; catalog year 1848; position 745,021 in the stream.

```
Context:
Genre: fiction
Audience: juvenile
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1848 | withheld |  | translation |
| Genre | fiction | trusted | printed | audit: broad label kept |
| Audience | juvenile | trusted | printed | unresolved juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
TO HANS CHRISTIAN ANDERSEN. MY DEAR ANDERSEN, I herewith send you what in fact is your own already-some of your charming Stories, in the language of that country where your works, and lately yourself, have met with so hearty a welcome. The translation of "Little Tuk" was begun, you know, in your own room in London, one day while I was awaiting your return. and pleased to find me so employed; and your words, You were surprised when I asked if you would like me to do the others "Oh, yes!

Certainly! Pray do them all! "— determined me at once to complete the collection, part of which I had already sent you in 1846. They were, moreover, made doubly interesting by all you told me about them, and of the circumstances under which they were written.

where You see, then, I do" remember the fairy tales," as you write to me in your last letter; and as this little Volume which contains them-independent of the authorship-is thus in many ways connected with yourself, and with your stay in England, we were so much together, allow me to beg you will accept it in remembrance of those pleasant hours, which (I think I may say it) will not soon be forgot ten by either of us. Yours, dear Andersen, Faithfully and sincerely, CHARLES BONER. Donau Stauf, near Ratisbon, August 6th, 1847. CONTENTS.

PAGE THE DREAM OF LITTLE TUK 28 • THE TWO NEIGHBORING FAMILIES 33 THE DARNING-NEEDLE 55 THE LITTLE MATCH GIRL 63 • LITTLE ELLIE 69 THE NIGHTINGALE 93 THE FLYING TRUNK 114 • THE WILD SWANS 127 THE BUCKWHEAT …
```

---

## 4. `HNN36G#076` — 1831-1850, fiction

**The heiress; a novel** — Ellen Pickering; catalog year 1833; position 847,287 in the stream.

```
Context:
Genre: novel
Audience: adult
Author gender: female
Author occupation: novelist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1833 | trusted |  | ok |
| Genre | novel | trusted | printed | label passed spot-check |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | female | trusted | printed |  |
| Author nationality | British | trusted |  |  |
| Author occupation | novelist | trusted | printed |  |

```text
a sum! for one who had nothing, and who saw within his power the accomplishment of a strong desire. I had the prudence-I should say the selfishness to wish to decline further play, but my Your pardon, if too bold; but you are no gosantagonist proposed double or quits, and of course sip, and would scarcely dream of gambling quarI could not refuse. Even then I felt little anxiety, rels.

The report owns De Roos for its author. I my success had been too dazzling to permit me to can read his genius in the tale-his superlative doubt. We played, and the stake was mine. He talent of grafting the false on the true, till the gave me his note and left the room without speak-wisdom of a Solomon could scarcely decide on ing. Others urged me to play, but I was rich be- their respective claims.

He is daring as acute, or yond my expectations. They praised my skill, he durst not have breathed a word. May I ask and laughed at the doleful looks of my opponent; when first you heard this? and what were the but I was not quite so intoxicated as to believe particulars ?"' their flattery, or join in the laugh.

Had my success been doubtful, or had I lost, the pride of conquering fortune, or the desperation of despair might have made me a confirmed gambler. But I knew nothing of a gambler's hopes and fears, and the value of my success had not been increased by anxiety. I paid Lord Fitzallan his loạn, and finding he meant to return, left the house alone, never, I hope, to enter it more. Have I not t …
```

---

## 5. `32044105530166#111` — 1831-1850, government

**Reports of the secretary of the Treasury of the United States, prepared in obedience to the act of the 10th May, 1800 ... to which are prefixed the reports of Alexander Hamilton, on public credit, on a national bank, on manufactures, and on the establishment of a mint** — United States.; catalog year 1837; position 12,780 in the stream.

```
Context:
Date: 1837
Genre: government report
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1837 | trusted | printed | ok |
| Genre | government report | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Jars of grapes, oil, and olives. Kegs of lard and butter. crackers.... tobacco. half kegs tobacco.. shot Lead, in sheets and pigs in casks..

Nest casks... Onions, per 100 bunches. Oars, per m · Oil, whale and sperm. Oxen and cows Pipes.. half pipes. quarter pipes Packages merchandise Plaster, per ton Paper, wrapping, per ream. sheathing, &c., per ton printing, per ream Ploughs.

25 cents per ton. Slate Steel, in bundles and cases. tubs... Skins, sheep, in the wool. calf. Shooks... sugar box.

Bales of cotton and bags of hops... Bales, cases, crates, and trunks Barrels Boxes of glass, 100 feet Boxes of lemons Boxes Havana sugar · Butts from 150 to 200 gallons. Crates. Casks of raisins Chests of Bohea tea. Cordage.. Russia duck Fish.... Grains of all kinds Hemp Half barrels. Hides..

1 & 3 66 66 25 66 66 16 & 20 66 ton. 1 66 bush. .10 & 13 66 each. Tierces The wharfage of all goods shipped by, or consigned to, people residing out of the city, is to be paid by the master or owner of the vessel receiving or landing such goods. Goods, if taken away any time short of a month, pay the same rate of storage as for an entire month.

Goods brought on the wharf by trucks, or otherwise, for public sale, shall pay the same wharfage as if landed thereon. Goods put in store for public sale, to pay one month's storage. Goods taken by one vessel from another, to pay half the wharfage the same would have paid had they been landed or shipped from the wharf; the wharfage to be paid by the vessel …
```

---

## 6. `32044086394616#074` — 1831-1850, history

**Civil and political history of New Jersey** — Mulford, Issac S.; catalog year 1848; position 43,041 in the stream.

```
Context:
Date: 1848
Genre: history
Audience: adult
Author occupation: physician
```
Model G prints:
```
Context:
Audience: adult
Author occupation: physician
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1848 | trusted | printed | ok |
| Genre | history | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation | physician | trusted | printed |  |

```text
It was also distinctly declared that the right of determining as to the qualifications of members, was "in the House of Representatives when met in General Assembly. "2 The hopes of settlement and continued prosperity which the coming and conduct of Governor Lovelace had excited, were suddenly terminated by his death. The disappointment and regret occasioned by this event, were also further inereased on account of the accession of the Lieutenant Governor, who assumed the control of affairs. Ingoldsby had rendered himself unpopular in the province, and an application had been made to Governor Lovelace for a hearing in relation to the charges which had been made by Ingoldsby, and some of the Council, in their address to the Queen. A time had been appointed for the purpose, but the efforts of the Assembly had been defeated from time to time, and 1 It was prescribed in the instructions that no such changes should be made except "by an act or acts of the General Assembly there, and confirmed by us, our heirs or successors."

It has been seen that a former Assembly had made enactments upon the same subject; but different from the present law, in many particulars. INGOLDSBY'S ADMINISTRATION. at length, the death of the Governor, and the accession of Ingolds- by to the principal place in the province, rendered it necessary to suspend the design. At this period the distant relations of the country were such as to involve the interests, and to demand the attention of the provincial gov …
```

---

## 7. `HX1FJ5#048` — 1831-1850, history

**History of England in which it is intended to consider men and events on Christian principles** — Henry Walter; catalog year 1839; position 912,502 in the stream.

```
Context:
Date: 1839
Genre: history
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1839 | trusted | printed | ok |
| Genre | history | trusted | printed | audit: confirm |
| Audience |  | withheld |  | auditor unsure over rule adult (user ruling 2026-12-31) |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
But, when the king proceeded to cast off the pope's authority altogether, Reginald Pole's prejudices drove him into most violent hostility to the king, to which he gave utterance in a book against him, composed indeed upon the model of ancient specimens of passionate reviling, admired in heathen orators, but expressed in such bitter language as far outwent even Luther's unbecoming invective, and manifested the power which ungodly wrath had gained over his own breast, quite as plainly as it painted Henry's sins. In this book, Pole told the king, that he was bound to reverence and obey even the wickedest of popes, as holding the place of Christ on earth; and he declared, that if the emperor were setting sail with an armed host, to drive the Turk out of Europe, he would go and implore him to make war rather upon Henry, as a worse enemy to the Christian name. In this, notwithstanding Henry's past kindness to him, he made no scruple of being as good as his word; for, having been raised by the pope to the rank of a cardinal, he accepted a commission to act as legate in the north of Europe, and set off for Flanders to open a communication with the Yorkshire rebels. And, when they were subdued, Pole visited the emperor; and vainly besought him to invade England, to put in force the bull for dethroning Henry. Such conduct on the part of a subject was undeniably high treason; and the countess of Salisbury, lamenting over it to her neighbour Fitzwilliam, lately made lord Southampton, wh …
```

---

## 8. `HWAWQ5#062` — 1831-1850, instruction

**The angler's companion to the rivers and lochs of Scotland** — Thomas Tod Stoddart; catalog year 1847; position 153,700 in the stream.

```
Context:
Genre: practical guide
Audience: adult
Author gender: male
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1847 | trusted |  | ok |
| Genre | practical guide | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation | poet | trusted |  |  |

```text
Fresh salmon P COOKING OF SALMON, &C. broiled in the same manner is delicious, and made to retain its flavour in full perfection. The gentleman already mentioned has also favoured me with an account of the modes of kippering and pickling salmon adopted at Berwick, and communicated to him, the one by a fish salesman, and the other by a celebrated salmon-curer in that town. "KIPPERED SALMON.-Split the fish in two halves, along the bone, from the tail to the head, but without separating the two halves, and after removing the entrails and all the blood from the bone, wash the fish perfectly clean in cold, hard water. The scales ought never to be scraped off.

"Rub a little dry salt upon the outside of the fish, against the scales, from the tail to the head, and throw some loosely upon the inside, without rubbing. Lay the salmon or grilse, when thus salted, upon a flat table or board, and cover with another piece of board or thin deal; let it remain so covered for forty-eight hours or twenty-four hours, according to the size of the fish. A salmon of from ten pounds to twenty pounds requires to lie in this state for forty-eight hours; a grilse requires twenty-four hours only. Three or four plaster laths or hoop sticks. must then, to keep it flat, be placed across the fish, which should afterwards be hung up by the tail to dry. "The fish is in perfection, as a kipper, after it has been dried about twenty-four hours; and it will keep, thus kippered, for many months, though apt to get …
```

---

## 9. `HNVDLY#049` — 1831-1850, instruction

**Outlines of analogical philosophy: being a primary view of the principles, relations and purposes of nature, science, and art** — George Field; catalog year 1839; position 203,092 in the stream.

```
Context:
Audience: adult
Author occupation: chemist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1839 | trusted |  | ok |
| Genre |  | withheld |  | audit: reject, no alternative |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted |  |  |
| Author occupation | chemist | trusted | printed |  |

```text
The same holds of 2, 3, 4, and all other integers. By the simplest concurrence of these elements of integers, the Monad, unit, or 1, with zero, or 0, is generated the Duad, or 2, which is the first even number; and thence proceeding in arithmetical progression, all other numbers are obtained. By the conjunction of the monad 1 with the duad 2, or first even number, is produced the triad 3, or first odd linear number, or perfect multitude, comprehending one, several, and all; and, by the concurrence of the triad is generated the first square number, or number multiplied int itself; and, finally, by the reagency of the zero are produced the series of Solid numbers. And here, perhaps, if the simplest relations of numbers had prevailed, men had made 1, 2, 3, the agents, or integers, with zero, in the place of 4, of producing all other numbers; Arithmetical series and solid numbers would then have coincided with Geometrical progression: and this is a mode which has not been without example, since it appears to have been employed by the Thracians, as mentioned by Aristotle. Two, Three, and Four, are, then, the primaries of number or multitude, whose secondaries are Five, composed of two and three; Six, composed of two and four; and Seven, composed of three and four; and here arises another boundary, whereat an Ogdoadic arithmetic, or series of eights, might be instituted in place and manner of the Decadic series of common arithmetic. 621. These first relations of number may be persp …
```

---

## 10. `HXUWPD#092` — 1831-1850, law

**The trial of William Freeman, for the murder of John G. Van Nest, including the evidence and the arguments of counsel, with the decision of the Supreme Court granting a new trial, and an account of the death of the prisoner, and of the post-mortem examinaton of his body by Amariah Brigham, M. D., and others** — William D. Freeman; catalog year 1847; position 607,050 in the stream.

```
Context:
Date: 1847
Genre: law reports
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1847 | trusted | printed | death_year |
| Genre | law reports | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
[Witness here related the dialogues had with the prisoner in jail, which were the same substantially as those had with Warden and Austin.] I think that he thinks he has a right to kill people in satisfaction of his claim, and that is a delusion. There is not the least doubt that at the time the prisoner committed the act, he was insane. Q. Have you, since the sixth day of July, made any observations which went to confirm your opinion?

Objected to, and objection sustained. CROSS EXAMINATION.-I was born at Kinderhook. I am a Dutchman, like you, Mr. Van Buren. I conversed with the prisoner several times before he went to the State Prison, but I cannot give the particulars. I assisted at a post mortem examination of his father. Prisoner's mother used to be an intemperate woman. She lived with me a while. I then saw the boy passing out and in several times. It would be very difficult to tell what the boy knew then that he does not know now. His head is small, yet it may be as large as Dr. Brigham's-but has quite a different shape.

I don't know that I can state any physical change. Derangement attends the action of acute diseases. Dementia does not necessarily come as a consequence of disease. The prisoner's pulse is somewhat remarkable. It is quick without any occasion for excitement, and denotes an unusual condition of the system. I don't think the delusion about pay is a common delusion.

I think the prisoner thought it right to get pay. I also think he was under the impressio …
```

---

## 11. `HWP2TH#074` — 1831-1850, life writing & travel

**The life of Napoleon Buonaparte, emperor of the French : with a preliminary view of the French Revolution** — Walter Scott; catalog year 1832; position 643,480 in the stream.

```
Context:
Genre: biography
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1832 | trusted |  | death_year |
| Genre | biography | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | British | trusted |  |  |
| Author occupation | biographer | trusted |  |  |

```text
We have not thought it necessary to disturb the narrative of important events by noticing details which belong rather to romance; but as we are now treating of Napoleon in his more private character, a mysterious circumstance may be mentioned. About the end of August 1814, a lady arrived at the Isle of Elba, from Leghorn, with a boy about five or six years old. She was received by Napoleon with great attention, but at the same time with an air of much secresy, and was lodged in a small and very retired villa, in the most remote corner of the island; from whence, after remaining two days, she re-embarked for Naples. The Elbese naturally concluded that this must have been the Empress Maria Louisa and her son. But the individual was known by those near Napoleon's person to be a Polish lady from Warsaw, and the boy was the offspring of an intrigue betwixt her and Napoleon several years before.

The cause of her speedy departure might be delicacy towards Maria Louisa, and the fear of affording the Court of Vienna a pretext for continuing the separation of which Napoleon complained. In fact, the Austrians, in defence of their own conduct, imputed irregularities to that of Buonaparte; but the truth of these charges would be no edifying subject of investigation. About the middle of May, Baron Kohler took farewell of Napoleon, to return to Vienna. He was an Austrian general of rank and reputation; a particular friend and old schoolfellow of Prince Schwartzenberg.

The scene of Napoleo …
```

---

## 12. `32044097021810#027` — 1831-1850, life writing & travel

**An epitome of geography, with an atlas** — Worcester, Joseph E.; catalog year 1834; position 606,189 in the stream.

```
Context:
Genre: geography
Author nationality: American
Author occupation: lexicographer and statistician
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1834 | withheld |  | later edition on title page |
| Genre | geography | trusted | printed | audit: confirm |
| Audience | juvenile | trusted |  | unresolved juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | lexicographer and statistician | trusted | printed |  |

```text
6. The principal rivers are the Abawi, or eastern branch of the Nile, and the Tacaz'ze. 7. The chief towns are Gon'dar, the capital; Mas'uah, the chief port; Ax'um and Ad'owa. 18. The Abyssinians have professed a corrupt form of Christianity from an early period; yet they are but little civilized, and are noted for their singular and barbarous customs. NUBIA.

Nubia lies between Abyssinia and Egypt, comprising various kingdoms, the principal of which are Sennaar' and Dongo'la. 10. It is watered by the Nile and its branches. On the banks of the rivers, the soil is fertile; the rest of the country consists chiefly of barren, sandy deserts. QUESTIONS.-EASTERN AFRICA.

1. What is the extent of Eastern Africa? 2. What are the countries south of Abyssinia? 3. What is said of these countries? ABYSSINIA.-4.

What is the situation of Abyssinia? 5. What is said of it? 6. What are the rivers? Towns? 8. What is said of the Abyssinians?

NUBIA.-9. How is Nubia situated? By what is it watered? 11. What is the soil?

Near the Nile are found various remains of temples, nd other specimens of ancient art and magnificence. Sennaar and Dongo'la, capitals of kingdoms of the same name, and Sua'kem, a port on the Red sea, are all in a state of decay. CENTRAL AFRICA. The Lion. 1. The countries in the interior of Africa, which lie north of the Niger, have been partially explored; but further south our knowledge is confined chiefly to those which are situated on or near the coast. 2. The name of Nigri …
```

---

## 13. `32044102981503#054` — 1831-1850, periodical

**Summary of the transactions of the College of Physicians of Philadelphia** — College of Physicians of Philadelphia.; catalog year 1841; position 864,559 in the stream.

```
Context:
Date: 1841
Genre: scientific journal
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1841 | trusted | printed | serial_enumcron |
| Genre | scientific journal | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
The Esprit du Corps is a principle of action founded in human nature, and, when duly regulated, is both rational and laudable. Every man who enters into a fraternity, engages, by a tacit compact, not only to submit to the laws, but to promote the honour and interest of the association, so far as they are consistent with morality, and the general good of mankind. A physician, therefore, should cautiously guard against whatever may injure the general respectability of his profession; and should avoid all contumelius representations of the faculty at large, all general charges against their selfishness or improbity, and the indulgence of an affected or jocular scepticism concerning the efficacy and utility of the healing art. SECT. VI.-Fees.

To enable practitioners to exhibit uniformity in the rate of charging, it is proposed, that no entry shall be made in their account books of lower fees than those contained in the following table; unless the physician should have reason to believe that his patient cannot pay the full amount without serious inconvenience. But, the fee bill, as at present established by the College, being founded on a just consideration of the important services which its members are called upon to perform, it is their duty to conform to it in their charges, whenever the circumstances of their patients are not such as clearly to forbid it. For a single visit, and advice, in a case in which no further visits are required When detained, for each hour From $2 to …
```

---

## 14. `32044086870144#029` — 1831-1850, poetry & drama

**Tragedies: to which are added a few sonnets and verses** — Thomas Talfourd; catalog year 1840; position 479,330 in the stream.

```
Context:
Date: 1840
Genre: drama
Author occupation: jurist and politician
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1840 | trusted | printed | ok |
| Genre | drama | trusted | printed | label passed spot-check |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted |  |  |
| Author occupation | jurist and politician | trusted | printed |  |

```text
What ails thee? When thou shouldst reflect the joy Of Argos, the strange paleness of the grave Marbles thy face. Ion. Am I indeed so pale? It is a solemn office I assume; Yet thus, with Phoebus' blessing I embrace it.

[Sits on the throne. Stand forth, Agenor! Age. I wait thy will.

Ion. To thee I look as to the wisest friend Of this afflicted people ;-thou must leave SCENE I.] ION. Awhile the quiet which thy life hath earn'd, To rule our councils; fill the seats of justice With good men not so absolute in goodness, As to forget what human frailty is; And order my sad country. Age. Pardon me- Ion. Nay, I will promise 'tis my last request; Thou never couldst deny me what I sought In boyish wantonness, and shalt not grudge Thy wisdom to me, till our state revive From its long anguish ;-it will not be long If Heaven approve me here. Thou hast all power Whether I live or die.

Age. Die! I am oldIon. Death is not jealous of thy mild decay, Which gently wins thee his; exulting Youth Provokes the ghastly monarch's sudden stride, And makes his horrid fingers quick to clasp His shivering prey at noontide.

Let me see The captain of the guard. Cry. I kneel to crave Humbly the favour which thy sire bestow'd On one who loved him well. Ion. Ion.

I cannot thank thee, That wakest the memory of my father's weakness; But I will not forget that thou hast shared The light enjoyments of a noble spirit, And learn'd the need of luxury. I grant For thee and thy brave comrades, ample share Of such  …
```

---

## 15. `32044011836749#001` — 1831-1850, politics

**Democracy in France** — Guizot; catalog year 1849; position 722,707 in the stream.

```
Context:
Date: 1849
Genre: political theory
Audience: adult
Author gender: male
Author nationality: French
Author occupation: diplomatist
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author nationality: French
Author occupation: diplomatist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1849 | trusted | printed | ok |
| Genre | political theory | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | French | trusted | printed |  |
| Author occupation | diplomatist | trusted | printed |  |

```text
So long as this judgment is deferred, chaos reigns; and chaos, if prolonged in the midst of a people, would be death. Chaos is now concealed under one word-Democracy. This is now the sovereign and universal word which all parties invoke, all seek to appropriate as a talisman The Monarchists say, "Our Monarchy is a Democratic Monarchy: therefore it differs essentially from the ancient Monarchy, and is adapted to the modern condition of society." The Republicans say, "The Republic is Democracy governing itself.

This is the only form of government in harmony with a democratic society, its principles, its sentiments, and its interests." Socialists, Communists, and Montagnards require that the republic should be a pure and absolute democracy. This, in their estimation, is the condition of its legitimacy.

SOURCE OF THE PREVALENT EVIL. Such is the power of the word Democracy, that no government or party dares to raise its head, or believes its own existence possible, if it does not bear that word inscribed on its banner; and those who carry that banner aloft with the greatest ostentation and to the extremest limits, believe themselves to be stronger than all the rest of the world. Fatal idea, which incessantly excites and foments social war amongst us This idea must be extirpated; for on its extirpation depends social peace, and, in her train, liberty, security, prosperity, dignity, all the benefits, material or moral, which social peace alone can insure. The following are the cau …
```

---

## 16. `AH54JN#064` — 1831-1850, religion

**The Epistles of St. Paul to the Colossians and Philemon** — Alexander Maclaren; catalog year 1842; position 923,783 in the stream.

```
Context:
Author nationality: British
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1842 | withheld |  | later edition on title page |
| Genre | religious writing | trusted |  | audit: broad label kept |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | clergyman | trusted |  |  |

```text
It shone athwart all the gloom and squalor, and taught patience beneath "the oppressor's wrong, the proud man's contumely." Through long, weary generations it has lived in the hearts of men driven to God by man's tyranny, and forced to clutch at heaven's brightness to keep them from being made mad by earth's blackness. T It may irradiate our poor lives, especially when we fail, as we all do sometimes, to get recognition of our work, or fruit from it. If we labour for man's appreciation or gratitude, we shall certainly be disappointed; but if for Christ, we have abundant wages beforehand, and we shall have an overabundant requital, the munificence of which will make us more ashamed of our unworthy service than anything else could do.

Christ remains in no man's debt. "Who hath first given, and it shall be recompensed to him again?" The last word to the slave is a warning against neglect of duty. There is to be a double recompense to the slave of Christ the portion of a son; to the wrong doer retribution "for the wrong that he has done." Then, though slavery was itself a wrong, though the master who held a man in bondage was himself inflicting the greatest of all wrongs, yet Paul will have the slave think that he still has duties to his master. That is part of Paul's general position as to slavery.

He will not wage war against it, but for the present accept it. Whether he saw the full bearing of the gospel on that and other infamous. institutions may be questioned. He has give …
```

---

## 17. `AH3FPR#068` — 1831-1850, scientific & technical treatise

**Physico-physiological researches on the dynamics of magnetism, electricity, heat, light, crystallization, and chemism in their relations to vital force** — Reichenbach, Karl; catalog year 1850; position 653,601 in the stream.

```
Context:
Genre: scientific, technical, or medical treatise
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1850 | withheld |  | translation |
| Genre | scientific, technical, or medical treatise | gold | printed | SFT hand-audited |
| Audience | adult | trusted |  | SFT v2 |
| Author gender | male | withheld |  | translation |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Taking food is, as we have seen, favourable to the increasing Od in the forehead and hands; the effect of the chemical action arising from this unites itself with that of the sun's rays, and, in conjunction, they elevate the development of Od, and with that the active force of daily life. We therefore promote our welfare when we eat in the day, even as nature has appointed the day-time for it. But the chemical action of digestion continues for several hours; it may therefore happen, that we shall take food at such a time of the day, that the digestion will be prolonged into that time when the sun's rays have already disappeared, and the Od, consequently, is sinking in the hands and forehead. Then, the effect of the increasing Od, from the chemical decomposition, would run directly counter to that declining from the absence of the sun.

This would cause a conflict in the organic actions. Thus, a new theoretical ground, that is, an explanation, is afforded of the old practical experience, that one should not eat in the evening, and in general not for several hours before going to bed; and that if this be done, imperfect sleep, with restless dreams, i. e. half-con- sciousness, semi-activity of the front of the head, will be the consequence. It might be thought that the developed Od would then withdraw to the back of the head, and thus favour sleep; this, however, not only contradicts the general experience, but also the special observation here upon me. For, by the experiments a …
```

---

## 18. `32044012768347#082` — 1831-1850, scientific & technical treatise

**Outlines of astronomy** — Herschel, John F. W.; catalog year 1849; position 772,675 in the stream.

```
Context:
Genre: scientific, technical, or medical treatise
Author gender: male
```
Model G prints:
```
Context:
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1849 | withheld |  | later edition on title page |
| Genre | scientific, technical, or medical treatise | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Vesta was once seen by Schroter with the naked eye. No doubt the most remarkable of their peculiarities must lie in this condition of their state. A man placed on one of them would spring with ease 60 feet high, and sustain no greater shock in his descent than he does on the earth from leaping a yard. On such planets giants might exist; and those enormous animals, which on earth require the buoyant power of water to counteract their weight, might there be denizens of the land. But of such speculations there is no end. (526.) We shall close this chapter with an illustration calculated to convey to the minds of our readers a general impression of the relative magnitudes and distances of the parts of our system.

Choose any well levelled field. On it place a globe, two feet in diameter; this will represent the Sun; Mercury will be represented by a grain of mustard seed, on the circumference of a circle 164 feet in diameter for its orbit; Venus a pea, on a circle 284 feet in diameter; the Earth also a pea, on a circle of 430 feet; Mars a rather large pin's head, on a circle of 654 feet; Juno, Ceres, Vesta, and Pallas, grains of sand, in orbits of from 1000 to 1200 feet; Jupiter a moderate-sized orange, in a circle nearly half a mile across; Saturn a small orange, on a circle of fourfifths of a mile; Uranus a full-sized cherry, or small plum, upon the circumference of a circle more than a mile and a half; and Neptune a good-sized plum, on a circle about two miles and a half in dia …
```

---

## 19. `HN5DIM#000` — 1831-1850, unassigned

**The wonders of the horse : recorded in anecdotes, and interspersed with poetry** — Joseph Taylor; catalog year 1836; position 857,713 in the stream.

```
Context:
Date: 1836
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1836 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation | botanist | trusted |  |  |

```text
" THE CANADIAN HORSE. THE MUSTANG. E Co. D THE RACE HORSE. HORSE AND GROOM. THE HUNTING HORSE. D THE WONDERS OF THE HORSE, RECORDED IN ANECDOTES, AND INTERSPERSED WITH POETRY 10000 SELECTED BY JOSEPH TAYLOR, COMPILER OF THE GENERAL CHARACTER OF THE DOG, &c. For beauty, courage, and heroic deeds, The Horse all other animals exceeds.

New-York: MAHLON DAY, No. 374 PEARL STREET. Jur 1886.1 HARVARD COLLEGE LIBRARY RECEIVED THROUGH THE GRADUATE SCHOOL OF BUSINESS ADMINISTRATION Jul 23.1929 C SHORT DESCRIPTION · OF "THE most noble conquest ever obtained by man, was over this proud and spirited animal, which shares with him the fatigues of war and the glories of battle. The horse, not less intrepid than his master, sees danger, and defies it; he inures himself to the din of arms; he delights in it, seeks it, and is animated with an ardour equal to that of man.

He also shares with his master in the pleasures of the chace, the course, and tournaments: but his docility being equal to his courage, he is not carried away by impetuosity; but checks its impulses, SHORT DESCRIPTION and not only submits to the hand of the rider, but seems even willing to consult his desires. Ever obedient to the impressions he receives, he darts forward, slackens his pace, or stops as they happen to indicate: he renounces his very being, and exists merely by the will of another, which he frequently anticipates, and by the celerity and precision of his motions, at once expresses and executes. He feels as muc …
```

---

## 20. `32044091906396#031` — 1831-1850, unassigned

**Unity of purpose, or Rational analysis: being a treatise designed to disclose physical truths, and to detect and expose popular errors** — Augustus Young; catalog year 1846; position 948,480 in the stream.

```
Context:
Date: 1846
Author gender: male
Author nationality: American
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1846 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | lawyer and politician | trusted |  |  |

```text
That portion of the science, however, of the involution and evolution of curves, which, from its supposed transcendentalism, is so strenuously claimed by Newton's friends and admirers, to be wholly of Newtonian origin, seems to have been left somewhat perplexed, both as to enunciation, demonstration, and application; for there may yet be some doubt in respect to the magnitude of the equi-curve circle, or rather in regard to the point in which it osculates the curve; for Newton himself perceived the closer and closer contact as epicircles are drawn of less and less magnitude, ad infinitum; and inasmuch as a mere point without length or breadth is incapable of being curved,-it may yet be the case that the only method in which the equi-curve circle can be settled and established, is by convention; and more especially, inasmuch as the osculating circle (as named by Liebnitz) forms an actual or assignable angle with the curve supposed to be measured. By such means, then, they obtain their fluent for evolving the curve, when it is acknowledged, that after exhausting every device, no fluent could be found for evolving the circle. This portion of the science, however, is not without its use to the speculative geometer in the higher mechanics, as it enables the expert symbolical analyst to equate the motions of the heavenly bodies to their crinkled orbits, even though they assume the force of gravity to be inversely as the square of the distance. Now in respect to the simple cycloid,  …
```

---

## 21. `HX4S6Z#016` — 1851-1870, essays & oratory

**Reply of Hon. William D. Kelley to George Northrop, Esq. : in the Hall of the Spring Garden Institute, Friday evening, September 23, 1864** — Kelley, William D.; catalog year 1864; position 263,886 in the stream.

```
Context:
Genre: speeches
Audience: adult
Author gender: male
Author nationality: American
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author nationality: American
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1864 | trusted |  | ok |
| Genre | speeches | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | politician and lawyer | trusted |  |  |

```text
Four years ago the public mind was disturbed with gloomy forebodings about the conspiracy against the country, which all knew to be ripening, but which none knew where to limit. There were those resident in our own city who were aiders and abettors of the plot; our own familiar friend" seemed about to "lift up his heel against us." The offices created under the Constitution were filled with the Catalines and Guy Fawkeses of the band, and much of the public war material had been adroitly played into their hands. A sense of impending danger, distrust and despondency prevailed, and we hardly knew whether we were long to have a country or not.

66 To-day, how changed is all this! To-day, you rejoice over the longest list of the most magnificent victories, on land and water, that ever illustrated military annals. [Applause.] Those victories have been provoked by that slaveholder's rebellion which caused the gloom of the last olympiad, and they confirm the Republic as the patrimony of Americans. Say not that we may not rejoice over these victories; for, though achieved in a civil war, by preserving the Union which blesses all who live under its benign government, those victories are a matter of rejoicing as well for those rebels who shall survive to times of peace, and for their descendants and for the descendants of those who have fallen, as for us who have never wandered from our allegiance. Say not that we have no right to rejoice over these victories; for we have in them whippe …
```

---

## 22. `AH4LK2#017` — 1851-1870, essays & oratory

**Father Gavazzi's lectures in New York** — Alessandro Gavazzi; catalog year 1853; position 623,604 in the stream.

```
Context:
Date: 1853
Genre: lectures
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1853 | trusted | printed | ok |
| Genre | lectures | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | Italian | trusted |  |  |
| Author occupation | clergyman | trusted |  |  |

```text
"In 1848, however, the battalion of Speranza was the education of our youth. Bologna saw the valor of those youths, and Garibaldi can testify how they conducted themselves before the enemy. "Blind obedience is the doctrine of the Romish priests. In Italy we have seen this-though in Ireland it is worse than with us.

Let us have no blind obedience. Let us compare their preaching with the Word of God. Let us observe their private conduct, and respect such as conduct themselves well. Let us follow the example of such as are good.

Christ-styled them the salt of the earth, and ordered them to show us a good example. 66 Popery is slavery-the Gospel is liberty. But for Popery we should have no barbarians in Italy." We do not pretend, as we before stated, to give a full report of these Lectures in Italian-but still we could not determine to deprive the public of some permanent record of their general scope and tendency.

On another occasion, addressing his countrymen in their own language, the Father read some verses of exhortation from the Apostle Paul to the Romans, beginning" Brethren, my heart's desire and prayer unto God for Israel is, that they might be saved." "My friends!" then said the Father, "the Apostle Paul said, long before there were Popes in Rome, that he felt assured of their being full of light and glory. That was, I say, long before there was any Pope. Nor could he have expected that any increase of light and glory could accrue to them in future times from the Pop …
```

---

## 23. `32044038419354#016` — 1851-1870, fiction

**Stories for Eva** — Appleton, Anna E.; catalog year 1869; position 379,343 in the stream.

```
Context:
Date: 1869
Genre: short stories
Audience: juvenile
Author gender: female
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1869 | trusted | printed | ok |
| Genre | short stories | trusted | printed | audit: confirm |
| Audience | juvenile | trusted | printed | unresolved juvenile signal |
| Author gender | female | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Did you depend on yourself, or seek help elsewhere?” Rose looked up surprised. "Can any one but myself make me do right? I thought I must cure myself." 66 Certainly, no one else can do it for you; but I was not thinking of earthly help.

Did you remember, Rose, that our heavenly Father loves to help his little ones to do right? that the Good Shepherd is always ready to seek and save the lambs that have strayed away? Did you ask for that help every morning, and confess your failures every night with sorrow, and ask to be forgiven?" Rose shook her head. "I never thought of it, Aunt Mary. I don't half the time remember my prayers, unless Margaret reminds me. Would it help me if I did?"

"My dear Rose, you never can succeed without it. Go to your Father in heaven as you would go to me or to Margaret, for any thing you wish; tell him all your troubles and temptations; carry to him all your wants and longings; ask him to strengthen your faint desires to do right, and help you to conquer your temptations. Do not neglect this; and do not think that no time but morning and evening will do for it. When the temptation comes, then is the time to ask for help; when you are discouraged, then is the time to seek new strength and hope. You are very young, Rose, but not too young to understand me; not too young to love God and try to please him. Do you remember what we are told of Jesus, that he came to minister unto others, and that he did always the things which pleased God? I think one dif …
```

---

## 24. `32044019377597#007` — 1851-1870, fiction

**Fred, and Maria, and me** — Prentiss, E.; catalog year 1868; position 229,965 in the stream.

```
Context:
Date: 1868
Genre: fiction
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1868 | trusted | printed | ok |
| Genre | fiction | trusted | printed | audit: confirm |
| Audience | juvenile | withheld |  | rule juvenile vs auditor adult |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
No, they hadn't got any kind of soap. There was some other little things I wanted, such as pins, and needles, and buttons, but I didn't like to ask for 'em, for if they didn't happen to have none of 'em, it might hurt their feelings to have people know it. But there was one thing I thought I'd venture to ask for, and that was a velvet cloak. I'd heerd Maria say a new kind of spring cloak was uncommon handy, and I had twenty dollars in my pocket a purpose to buy it with.

For I kind o' liked Maria, and I pitied her too, for she and Fred didn't seem good friends, and then I had made so much trouble when I was sick. The clerk said yes, they had some, but, says he, "They're very expensive," and never offered. to show them to me. Well, I ain't perfect, and I felt a little riled in my feelings. And says I, as mild as I could, “I didn't say nothing about the price. I asked you if you'd got any o' them cloaks."

Upon that he took out one or two, and I liked them pretty well, though when I heerd the price I found my twenty dollars warn't agoing to help much; but then I didn't care. "I don't want no such finery myself," thinks I, "but Maria's young and she wants it, and she and Fred feel pretty bad, and I don't know as it's any of Sam Avery's business how I spend my money. Folks down to Goshen they might say Aunt Avery she's grown worldly and fond of the pomps and vanities, but then 'tain't true if they do say it.

'Tain't worldly to wear good clothes, and 'taint pious to wear bad ones …
```

---

## 25. `HL4RPS#030` — 1851-1870, government

**Report of the inspectors appointed under the provisions of the Act 5 & 6 Will. IV. c. 38., to visit the different prisons of Great Britain** — Great Britain.; catalog year 1865; position 1,032,527 in the stream.

```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1865 | trusted |  | serial_enumcron |
| Genre | government report | trusted |  | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Sixty-six males and six females have been punished for refractory conduct; two prisoners have died, and one has been removed to a lunatic asylum during the year. Prisoners present on the day of inspection :Committed for trial at assizes 99 sessions Convicted at the sessions Convicted summarily :Under the Criminal Justice Act Males. Females. 2 122 · - - 9 16 3 29 the Vagrant Act 99 the Juvenile Offenders Act For want of sureties Others summarily convicted Debtors from the superior courts "" from the county courts Total 4114721 57 5 62 22 Total on the same day last year 89 The male prisoners on the day of inspection were employed as follows:On the treadmill Mat-making 17 77376QI4I2 1 1 Weaving mats Preparing materials Shoemaking Tailoring Making heads for looms Cleaning prison At cookhouse Cleaning a drain The women were working in the laundry. Southern District.--Norfolk. Although the punishments are not numerous, it would be better that the offences by which they were incurred should be recorded in detail.

There was considerable activity in the manufacturing department at the time of my last visit. The treadmill is worked by a portion of the prisoners, all being put upon it who are sentenced to hard. labour for a short time, after which they are promoted to trade labour.

All the work for the prison, even bricklaying and coopering, is done by the prisoners. Four baths had been built by prisoners near the gate, and four reception cells by contract on the opposite side of the  …
```

---

## 26. `HXG9C5#068` — 1851-1870, government

**Journals** — Canada.; catalog year 1864; position 545,908 in the stream.

```
Context:
Date: 1864
Genre: legislative journal
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1864 | gold | printed | serial_enumcron |
| Genre | legislative journal | gold | printed | SFT hand-audited |
| Audience | adult | trusted | printed | SFT v2 |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Pursuant to the Order of the Day, the Bill intituled: "An Act to incorporate the "Quebec Typographical Society," was read a second time. was On motion of the Honorable Mr. Fergusson Blair, seconded by the Honorable Mr. Armstrong, it was Ordered, That the said Bill be referred to the Committee on Standing Orders and Private Bills. Pursuant to the Order of the Day, the Bill intituled: "An Act to incorporate the "Seamen's Union Bethel of Montreal," was ead a second time. On motion of the Honorable Mr. Ferrier, seconded by the Honorable Mr. Leslie, it Ordered, That the said Bill be referred to the Committee on Standing Orders and Private Bills. "" A Message was brought from the Legislative Assembly by their Clerk, with a Bill, intituled: "An Act to amend the Acts relating to the Charter of the Canada Company,' to which they desire the concurrence of this House.

On motion of the Honorable Mr. Campbell, seconded by the Honorable Mr. Armstrong, it was Ordered, That the said Bill be read a second time on Thursday next. AA 31st MAY & Ist JUNE. intituled: "An Act to confirm certain Side Roads in the Township of King, and to provide "for the defining of the limits of the same, and of the other Road Allowances and Lines, "and to establish a Road Allowance through the First Concession along and upon the "Southern boundary in the said Township," to which they desire the concurrence of this House. The said Bill was read for the first time. On motion of the Honorable Mr. McMaster, seconded  …
```

---

## 27. `32044018834408#049` — 1851-1870, history

**The history of Greece under Othoman and Venetian domination** — George Finlay; catalog year 1856; position 468,381 in the stream.

```
Context:
Genre: history
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1856 | trusted |  | ok |
| Genre | history | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted |  |  |
| Author occupation | historian | trusted |  |  |

```text
More than one-half of Hungary was already annexed to the Othoman empire; and it seemed not improbable that the inhabitants of the remainder might prefer Turkish toleration to German tyranny. The republic of Venice was so intent on preserving its commercial relations with the Levant, as a means of recruiting its finances after the great expenditure caused by the war of Candia, that it bore many insults on the part of the Porte with patience, and rarely uttered a complaint, except when some act of the sultan's officers seemed likely to circumscribe the trade and diminish the gains of its subjects. The deportment of the ambassadors of the Christian powers at Constantinople did not increase the consideration in which they were held. Unwise exhibitions of presumption and petulance by some French ambassadors were not supported with proper firmness.

Many scandalous scenes occurred. The son of M. de la Haye, the French ambassador, was bastinaded by the Turks, and his father imprisoned. Louis XIV. sent M. Blondel as envoy-extraordinary to demand satisfaction for the insult; but this envoy could not gain admittance to Sultan Mohammed IV., and returned to France without delivering his sovereign's letter. Some time after, the younger de la Haye, who had received the bastinade, became himself ambassador, and conducted himself in such a manner at his first meeting with the grand vizier, that he was pushed off the stool on which he was seated, and beaten by the grand vizier's attendants.¹  …
```

---

## 28. `FL2NPL#017` — 1851-1870, instruction

**The art of photography : instructions in the art of producing photographic pictures in any color, and on any material : for the use of beginners, and also of persons who have already attained some proficiency in the art, and of engravers on copper, stone, wood, etc** — Halleur, G. C. Hermann.; catalog year 1854; position 279,724 in the stream.

```
Context:
Genre: practical guide
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1854 | withheld |  | translation |
| Genre | practical guide | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | withheld |  | translation |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
A very sensitive paper, and one well suited for taking pictures in the camera, may be prepared also as follows:Imbue the paper with a solution of fifteen grains of nitrate of lead (PbO, NO5) in an ounce of water; dry the paper, and when dry, treat it with an aqueous solution of protiodide of iron (Fel+4aq). The paper so prepared will keep a considerable time, if properly secluded from light. It is made sensitive for exposure in the camera, by a bath of one hundred grains of nitrate of silver dissolved in an ounce of water. Should the picture not yet be visible when the paper is removed from the camera, it will speedily make its appearance, without the application of any developing agent. Simple washing in water suffices to fix it.

Or the iodide of lead, recently precipitated, may be intimately mixed in the dark with starch paste, and the mixture spread uniformly over paper; upon exposure to light the paper so prepared will immediately acquire a black color; the pictures produced on it are fixed by dipping in solution of nitrate of silver, and subsequent washing in hyposulphite of soda, and in water. Of the salts of nickel, the best suited for photographic purposes is the iodide (NiI), which is prepared by mixing solutions of iodide of potassium or iodide of potassium and iron, and nitrate of nickel (NiO, NOs+6HO). Iodide of ammonium would not answer the purpose.

If iodide of potassium and iron has been used, the light blue color of the compound changes to a light green upon …
```

---

## 29. `32044096996558#016` — 1851-1870, instruction

**The progressive intellectual arithmetic, on the inductive plan; being a sequel to the Progressive primary arithmetic, ... and designed for the more advanced classes in common schools and academies** — Robinson, Horatio N.; catalog year 1859; position 668,025 in the stream.

```
Context:
Date: 1859
Genre: textbook
Audience: juvenile
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1859 | trusted | printed | ok |
| Genre | textbook | trusted | printed | audit: confirm |
| Audience | juvenile | trusted | printed | auditor juvenile over rule adult (user ruling 2026-12-31) |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
how 10. If a man walk of a mile in of an hour, how long will it take him to walk 12 miles? How many bushels of oats, worth $2 a bushel, will pay for of a barrel of flour, worth $9 a barrel? 12. A farmer sold a grocer 1 ton of hay for $12, and received the amount in sugar at $ a pound, in money, and the remainder in molasses at $2 a gallon; how many pounds of sugar, and how many gallons of molasses, did he receive? 13. If of a barrel of trout cost $12, what will 1 barrel cost? 14. If ğ of a ton of hay cost $7, what will 1 ton cost? [58. When potatoes are worth $4 a bushel, and corn $5 a bushel, how many bushels of potatoes are equal in value to 16 bushels of corn? How many yards of ribbon, at of a shilling a yard, can be bought for 7 shillings? 17. If 1 man consume of a pound of meat in a day, how many men would 6 pounds supply?

18. If of a hogshead of molasses cost $36, what will one hogshead cost? 19. If of an acre of land sell for $21, what will an acre sell for at the same rate? How many pounds of tea, worth $ a pound, must be given for 9 bushels of apples, worth $4 a bushel? How many times is in 9?

How many times is in 24 ? in ? How many times is in 5 of 27? contained in 5?

contained in of 16? How is a whole number divided by a fraction? At $2 a bushel, how many bushels of wheat can be bought for $111? ANALYSIS. As many bushels as $2, the price of 1 bushel, is contained times in $114. 11 are equal to 3, and 2 is contained in 3, 17, or 5 times. Therefore, &c. Or, 2 is c …
```

---

## 30. `HWH1YZ#004` — 1851-1870, law

**Proposed bill for the suppression of drinking houses and tippling shops** — New Hampshire.; catalog year 1852; position 130,821 in the stream.

```
Context:
Date: 1852
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1852 | trusted | printed | ok |
| Genre |  | withheld |  | fallback only |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Manufacture, how authorized. SEC. 4. The commissioners of the several counties, and the mayor and aldermen of the city of Boston, on the first Monday of May annually, or as soon thereafter as practicable, may authorize such persons as shall apply to them, in writing, to manufacture spirituous or intoxicating liquors, at a suitable place or places within their respective county or city, and sell the same in quantities not less than thirty gallons, to be exported out of the Commonwealth, and for mechanical and chemical purposes, or in any quantity to duly authorized agents of the towns and cities; and such authority, given as aforesaid, shall continue for the term of one year from the date thereof, unless sooner revoked for cause, or annulled as hereinafter provided and specified. ▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬ ―――――――――――――― ▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬ Manufacturers to give Bonds, &c. SEC. 5. Every person authorized, as aforesaid, shall receive a certificate from the county commissioners, or the mayor and aldermen by whom he is ( authorized, giving him authority to manufacture and sell spirituous and intoxicating liquors, as aforesaid, at such place, within their respective county or city, as by them shall be deemed suitable, which place shall be designated with precision in such certificate; but such certificate shall not be delivered to such person until he shall have executed and delivered to said Board a bond, with two good and sufficient sureties, in the sum of six thousand dollars, …
```

---

## 31. `32044029893385#001` — 1851-1870, life writing & travel

**Memorial of Henry Ware Hall, Adjutant 51st Regiment Illinois Infantry Volunteers : an address delivered in the First Church, Dorchester, Mass., Sunday, July 17, 1864** — Fox, Thomas B.; catalog year 1864; position 284,015 in the stream.

```
Context:
Date: 1864
Audience: adult
Author gender: male
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1864 | trusted | printed | ok |
| Genre | memoir | trusted |  | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Henry once wrote that his motto was likely to be deeds, not words; that he should show himself rather in what he did than in what he said. In half-playfully making this remark, he intimated his self-knowledge. With a clear, rapidly acting, and retentive mind, logical in its working, with fancy and imagination enough to be brilliant, and a dash of quiet wit to make his talk pithy and pointed, he had no passion for display. No one ever could charge him with vanity or egotism. He was singularly modest, sometimes shy and reserved. He bore himself with a certain simple dignity; but he was always unobtrusive, and never directly or indirectly made any conscious show of his merits or attainments. His want of ambition, and disregard for mere rank and reputation, would perhaps have been a serious defect, but for his sense of duty and his faithfulness to conscience.

To describe him, therefore, constituted as he was, we must see what he was, and how he acted, when the trial-hour of his mettle came. Beyond all question, it was pure, intelligent patriotism; a disinterested sentiment of humanity ; a belief that the time had come for all who loved freedom, and could fight for it, to gird on the sword, and live or die in its defence, and the defence of the institutions which favored and fostered it, - beyond all question, it was these motives that induced Henry to enter the army. His course could not have been determined by any lower considerations or feelings. He was very happy and contente …
```

---

## 32. `32044011199460#039` — 1851-1870, life writing & travel

**Reminiscences of the university, town, and county of Cambridge, from the year 1780** — Henry Gunning; catalog year 1854; position 796,829 in the stream.

```
Context:
Genre: biography
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1854 | withheld |  | later edition on title page |
| Genre | biography | trusted | printed | audit: broad label kept |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
to the Archbishop of Canterbury, had been presented by his Grace to the living of Stisted, in Essex, and was in his year of grace. I startled the Fellows of the Society one day by telling them, that Seale had no intention of vacating his Fellowship, as he had taken me to the garden attached to his rooms, and showed me the improvements that he was projecting. He said, in consequence of the alterations he was about to make, his rooms would, in two or three years, be the most desirable in the University. At first they thought that he was about to resign the living of Stisted, and wait for a better one. This, however, could not be the case, as he had parted from the Archbishop on bad terms. In a few days this puzzle was explained, when the Society received a letter from Dr. Milner, stating that Dr. Seale had applied to him as Visitor to determine whether his Fellowship would be vacated by his having accepted the living of Stisted. The Society protested against the interference of the Visitor, on the ground that there was no dispute between them and Dr. Seale, on that or any other subject.

Dr. Milner laughed at their protest, and told them, that whether they took part in it or not, was to him of very little consequence, for that he should proceed to investigate and decide the question on the application of Dr. Seale only. Under these circumstances the College was compelled to state their reasons for considering that his Fellowship would be void at the end of his year of grace. Th …
```

---

## 33. `32044058240151#097` — 1851-1870, periodical

**Proceedings of the Essex Institute** — Essex Institute.; catalog year 1866; position 376,993 in the stream.

```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1866 | trusted |  | serial_enumcron |
| Genre | periodical | trusted |  | audit: broad label kept |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
It is singular that this species should not be abundant in New England, considering the almost incredible numbers that take their departure for the south from Labrador in early autumn. In addition to the preceding Totanine, the Totanus glottis Bechst. (Glottis Floridana Bp.) has been accredited to Connecticut by Mr. Linsley (p. 266; Stratford; one instance); but very possibly through an erroneous identification. RALLIDE. Rallus elegans Aud.-Fresh Marsh Hen. Rare, perhaps accidental, in summer, in the more southern portions. (Stratford, Ct. Linsl., p. 267.)

Rallus crepitans Gm. Salt Marsh Hen. Accidental summer visitor, as far north as Massachusetts. (Cabot, B. S. N. H. iii, p. 326; Putn., p. 229; Sam., p. 12; All., p. 87.) No. 1006, . Florida. N. C. Robbins, 1854. Rallus Virginianus Linn.-Virginia Rail. Summer visitant.

Not very abundant. Known to breed as far north as Maine. No. Ipswich. Essex Co. R. Brookhouse, September, 1858. No.

Essex Co. Porzana Carolina Vieill. Common summer resident. northern portions. Nos. 1003, 1004.

Sora, Rail. "Ortolan." Less abundant in more Essex Co. S. Jillson, 1854. No. 92. Spanish Town, Jamaica. W. T. March. From the Chicago Academy of Sciences, 1864. Porzana Novæboracensis Cass.-Yellow Rail. Very rare, in summer, as far north as Massachusetts.

Fulica Americana Gm. Coot. Summer resident. Not uncommon. Breeds; but appears to be everywhere most numerous during the migrations.

Nos. 1001, 1002, . Essex Co. Gallinula galeata Bon. - Common Ga …
```

---

## 34. `HN3AI2#030` — 1851-1870, poetry & drama

**The layman's breviary, or, Meditations for every day in the year** — Leopold Schefer; catalog year 1862; position 663,073 in the stream.

```
Context:
Genre: poetry
Audience: adult
Author gender: male
Author occupation: poet and composer
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1862 | trusted |  | death_year |
| Genre | poetry | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | German | trusted |  |  |
| Author occupation | poet and composer | trusted | printed |  |

```text
The way to cure implacability Is: never feel offended in thy heart! Easy enough, if thou art a true man, Nay, simply far from hard, presumptuous pride. Nor shalt thou ever forgive any man, Not the least thing; the greatest least of all! He is a haughty fool who will forgive.

XXV. Thou seemest scarce to see the heavenly law Which but thy foe, thy murderer, overlook. And now wert thou this law, the law is love, And art thou it, who e'er can harm thy love? The loving spirit is far beyond offence !

It comes as pity, kindness, solace, help! As in the cloud that hurled the thunderbolt, Thou recognizest still a heavenly hand, So recognize thou the divine in man, The presence, essence of the indwelling God, Which he was surely, is, and still remains. I pray, see clearly: He who will forgive, Must be offended! And, to be offended, Who must he be?- more pitiable far Than is the faulty one; be thou not he! Be not the man through whom the offence shall come, And be not an offended man; for God's sake Be thou no pardoner, one who will forgive, And lives with men in the delusive dream - - Of pardoning and procuring pardon thus From Some One, — who 's offended with himself! A loving heart can never take offence, Never from others who are men; still less, Assuredly, from that which is not man, With that he lives in everlasting peace. The clear and loving soul commit a sin?

It sins not, never shall, and never can? Only where clearness and pure love are not, There man is led astray in passi …
```

---

## 35. `HX4PXZ#081` — 1851-1870, politics

**An address upon our national affairs : delivered in Cheshire, Conn., on the National Fast, January 4th, 1861** — Abbott, John S. C.; catalog year 1861; position 213,907 in the stream.

```
Context:
Audience: adult
Author gender: male
Author nationality: American
Author occupation: minister
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1861 | trusted |  | ok |
| Genre |  | withheld |  | audit: unsure, no alternative |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | minister | trusted | printed |  |

```text
[Applause in the galleries.] In the remarks that I made on the 19th of December, I discussed at some length the alleged right of secession. I repudiated the whole doctrine. I introduced authorities to show its unsoundness, and made deductions from those authorities which have not been answered to this day; but by innuendo and indirection, without reference to the person who used the authorities, attempts have been made to answer the speech.

Let those who can, answer the speech, answer the authorities, answer the " conclusions which have been deduced from them. I was more than gratified, shortly afterwards, when one of the distinguished Senators from Virginia [Mr. HUNTER] delivered a speech upon this floor, which it was apparent to all had been studied closely; which had been digested thoroughly; which, in the language of another, had been conned and set down in a note-book, and got by rote; not only the sentences constructed, but the language measured. In the plan which he proposed as one upon which the Government can be continued and administered, in his judgment, he brought his mind seemingly, irresistibly, to the conclusion that this doctrine of secession was a heresy. What does he say in that able, that methodical, that well-digested speech? He goes over the whole ground. He has been reasoning on it; he has been examining the principle of secession; he has gone to the conclusion to which it || leads; and he is seemingly involuntarily, but irresistibly forced to admit tha …
```

---

## 36. `AH4VWE#010` — 1851-1870, religion

**Christ the true altar, and other sermons : with the charge the Christian ministry not sacerdotal, but evangelistic** — Samuel Waldegrave; catalog year 1869; position 79,449 in the stream.

```
Context:
Date: 1869
Genre: sermons
Audience: adult
Author gender: male
Author occupation: clergyman
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1869 | trusted | printed | death_year |
| Genre | sermons | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation | clergyman | trusted | printed |  |

```text
15-18, in its relation to the same subject, the following facts, patent on the very surface of the passage, seem to prove conclusively that here, at least, is no authority for the Sacrament of Penance :i. The instructions here given have reference to one class alone of transgressions,—namely that of the trespasses of brethren against each other. The Law of Penance embraces all sins of every kind, with all their circumstances. ii. The rule here given is one of exceptional and unfrequent application. The Law of Penance is one binding upon all persons, during the whole course of their lives. iii. The power of binding and loosing herein recognized, is not to be called into exercise, until three other alternatives have been previously tried without success,viz., (a) private remonstrance; (b) expostulation in the presence of " one or two more;" (c) solemn exhortation on the part of the whole "Church" in its collective capacity. NOTE.

The Sacrament of Penance is the primary, and the indispensable, resource of every man who falls into sin after Baptism. iv. The power of binding and loosing is, according to St. Matthew's Gospel, vested not in any one individual, whether Minister or otherwise, but in the whole Church, comprising clergy and laity alike, in its collective and corporate capacity. The power of binding and loosing is, according to Rome, lodged exclusively in the hands of the Priest, or his Superior, acting singly in his judicial capacity. London: William Hunt and Company.
 …
```

---

## 37. `HNVXZK#004` — 1851-1870, religion

**Rational religion, and the rationalistic objections of the Bampton lectures for 1858** — Goldwin Smith; catalog year 1861; position 430,564 in the stream.

```
Context:
Date: 1861
Genre: religious writing
Author gender: male
Author nationality: British
Author occupation: professor
```
Model G prints:
```
Context:
Author gender: male
Author nationality: British
Author occupation: professor
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1861 | gold | printed | ok |
| Genre | religious writing | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | SFT v2 |
| Author gender | male | trusted | printed |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | professor | trusted | printed |  |

```text
And he asks me "whether this is criticism or carica- of questionable genuineness, may deprive Man of Revelation and of God. But the most formidable difficulty still remains. If the exact canon of Scripture is everything, what is the exact canon of Scripture, and who is its appointed guardian? Philosophy, we are told," speaks with stammering lips and a double tongue." The voice of the Churches is not perfectly clear or one. The Church of Rome includes the Apocrypha in the necessary sum of "regulative truth."

The Church of England pronounces for their exclusion. There are no miracles to decide the question; and the Lecturer is a man of too much sense to suppose that it can be decided for each man by the accident of his birth. As to the Anglican Canon, the Article, we know, states that there never was any doubt in the church about the authority of any of the books contained in it. But the histories which contradict the Article as to the matter of fact require elaborate confutation.

If we can know God, and know His voice, these difficulties are as nothing; if we cannot know God, they are death. Finally, Scripture itself is directly at issue with the philosophy, or negation of philosophy, on which, ture." I "go on" in a separate paragraph to put, as my own, a dilemma arising out of the differences between different Churches respecting the Canon, which, I think, he will not easily evade. This, in my opinion, is "criticism," and it is not my fault if the theory which I am criticiz …
```

---

## 38. `32044103114062#208` — 1851-1870, scientific & technical treatise

**The treasury of botany** — John Lindley; catalog year 1865; position 553,037 in the stream.

```
Context:
Genre: scientific, technical, or medical treatise
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1865 | gold |  | death_year |
| Genre | scientific, technical, or medical treatise | gold | printed | SFT hand-audited |
| Audience | adult | trusted | printed | SFT v2 |
| Author gender | male | withheld |  | edited / compiled / anthology |
| Author nationality | British | withheld |  | edited / compiled / anthology |
| Author occupation | botanist | withheld |  | edited / compiled / anthology |

```text
A genus of shrubby or herbaceous plants belonging to the Rosacea, and allied to the Strawberry, from which they are mainly distinguished by having their seeds in a dry not pulpy receptacle. The British species of most frequent occurrence are P. Fragariastrum, a humble hedge plant, with ternate leaves made conspicuous in early spring by its small white flowers, which are often mistaken for those of the Wild Strawberry; P. anserina, the Silver Weed, a roadside plant well marked by its pinnate leaves, glossy with white silky down, and large yellow flowers; P. reptans, distinguished by its slender creeping runners,' quinate leaves, and large yellow flowers; and P. Tormentilla, a humble slender trailing plant, of which the lower leaves are quinate, the upper ternate, and the flowers, which are yellow, have four or five petals. P. fruticosa has pinnate leaves and yellow flowers; it grows in bushy places in the North, but is rare. Many species are cultivated, of which P. nepalensis, atro-sanguinea, Thomasii, and hæmatochrus have furnished varieties of all shades of purple POTERIUM. A genus of Rosacea named from the Latin poterium, a drinking cup,' as its herbage, which has much the flavour of cucumber, was employed in the old English drink known as a cool tankard. Its flowers are monoecious, its separated male and female florets being compounded into more or less compact heads, from which depend little tassel-like bunches of brightpink stamens. Of this plant the botanist recognises  …
```

---

## 39. `HWQRQJ#002` — 1851-1870, scientific & technical treatise

**The shrapnel shell in England and in Belgium : with some reflections on the use of this projectile in the late Crimean War : a historico-technical sketch** — Bormann, Charles Guillaume; catalog year 1862; position 484,465 in the stream.

```
Context:
Genre: scientific, technical, or medical treatise
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1862 | withheld |  | later edition on title page |
| Genre | scientific, technical, or medical treatise | gold | printed | SFT hand-audited |
| Audience | adult | trusted | printed | SFT v2 |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
So far, however the foresight of my opponent certainly did not go. I have even some reason to doubt whether he ever had an idea of what may be effected with Shrapnel fire when regulated on principles like those I have advanced, but it is evident that he, at least, felt the necessity of substituting something better for the original English Shrapnel system. He decides this question in favour of Captain Boxer's Shrapnel system, and endeavours to gain the opinion of his readers in its favour. This is not surprising, as he appears to believe in the superiority of Boxer's system; neither can he be blamed for having restricted himself to the few general terms above cited from p. 170, which leave no ――――――― chance to the reader of forming his own opinion on the merits of Captain Boxer's system, nor for his having criticised other Shrapnel systems;- but I have some objections to make to the manner in which he has, on this occasion, made mention of the Belgian metallic fuze. + The details he gives of it are, in great part, taken from General von Decker's work: "Die Shrapnels" published at Berlin in 1842 and translated into French by MM. Terquem and Favé in 1847 (*). This work, indeed, contains a great number of passages respecting the metallic fuze in question, but most of them are incorrect or unfavourable to its adoption. My opponent unfortunately refers principally to these passages, and overlooks those which the candour of the two French authors had admitted into their translation …
```

---

## 40. `32044034497909#106` — 1851-1870, unassigned

**Elements of art criticism; comprising a treatise on the principles of man's nature as addressed by art, together with a historic survey of the methods of art execution in the departments of drawing, sculpture, architecture, painting, landscape gardening, and the decorative arts. Designed as a text book for schools and colleges, and as a hand-book for amateurs and artists** — Samson, G. W.; catalog year 1867; position 329,366 in the stream.

```
Context:
Date: 1867
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1867 | trusted | printed | ok |
| Genre |  | none |  | rump treatise |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Civil Architecture comprises the buildings erected as private dwellings to shelter families, and those reared for the assembling of men in thousands for purposes of social enjoyment, or improvement, according as the demands of mere love of Society, of taste, of learning, or of religion, have required. Military Architecture embraces the erection of forts, the digging of canals, moats and trenches, the construction of bridges, and all that relates to man as moving about the earth and coming into contact or collision with his fellow; and it is a striking fact, that the department of military engineering is the first to which we find the Greek term architektōn applied; Herodotus, in his History of Egypt, speaking of the architect tou orugmatos, of the canal, and in his History of Syria, of the architect tes gephuras, of the bridge. Naval Architecture relates to structures made to float as habitations, to fly as messengers of commerce, or to sweep the ocean and command continents as moving castles and fortresses. There is an attraction of art clustering even about the river rafts of the American Indian, the ocean canoes of the Pacific Islander, the harbor junks of the Chinese, the caiques of the boatmen on the Bosphorus, and the gondolas and gallies of the Venetians and Genoese; and art has had its place in the whole history of naval architecture, from the paper reed boats on the ancient Nile, to the far-famed clipper sailing vessels and mammoth ocean steamers of modern times. The …
```

---

## 41. `HN25HH#010` — 1871-1890, essays & oratory

**Bird-songs about Worcester** — Nelson, Harry Leverett; catalog year 1889; position 400,078 in the stream.

```
Context:
Date: 1889
Genre: essays
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1889 | trusted | printed | ok |
| Genre | essays | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
The last-mentioned bird was undoubtedly a veery long before he was a Wilson's thrush. Perhaps the most remarkable of our birds in this respect, however, is the whippoorwill, whose weird nocturnal cry is as easily turned into English as the chirping of the katydid. The Indians, however, translated it into. "wish-ton-wish," which, perhaps, would be the better version; and Cooper, in his novel by that name, tells us that this bird is in some quarters vulgarly called "the whippoorwill."

It has probably been observed by most of my readers that the nearer you are to the bird, the more difficult it is to distinguish the words of the English translation. On the comparative merits of the Eng- lish and American song-birds, John Burroughs, in his "Fresh Fields," writes: "I could well understand, after being in England a few days, why, to English travellers, our songsters seem inferior to their own. They are much less loud and vociferous; less abundant and familiar; one needs to woo them more; they are less recently out of the wilderness; their songs have the delicacy and wildness of most woodsy farms, and are as plaintive as the whistle of the wind. They are not so happy a race as the English songsters, as if life had more trials for them, as doubtless it has, in their en- forced migrations and in the severer climate with which they have to contend. On the whole, I may add that I did not anywhere in England hear so fine a burst of bird-song as I have heard at home, and I listened long  …
```

---

## 42. `HN1Q1U#043` — 1871-1890, fiction

**Sons and daughters** — Ellen Olney Kirk; catalog year 1887; position 495,448 in the stream.

```
Context:
Date: 1887
Genre: fiction
Author gender: female
Author nationality: American
Author occupation: novelist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1887 | gold | printed | ok |
| Genre | fiction | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | SFT v2 |
| Author gender | female | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | novelist | trusted | printed |  |

```text
"What a trivial way of looking at it," exclaimed Lorraine, impatiently. "Don't you understand that every new specimen a naturalist classifies, every fossil he finds to establish a link between periods, is an addition to our stock of knowledge." "Of course," Bertie yielded, but with a deadly grudge against naturalists, all the same. "I confess it does not seem to me a wonderful end of existence to go about hammering at rocks and finding a profound and mystical revelation in the print of a bird's foot, or a winged fish. No doubt, these people get some curious information, and are able to make better guesses about what went on in the various upheavals than I could. I suppose that nature's first epic was written in earthquakes and volcanoes, and alternations of heat and cold, lava and ice. But, after all, nature's forces blindly at work make a dismal sort of chaos.

I don't want to enter it, even in imagination, and I would rather have Homer's Iliad than a treatise on fossil fishes. I like the epic after man took it out of nature's hand." Lorraine had been following Bertie's words with a cherubic smile. 66 Bertie," she now exclaimed, in a voice which seemed to the young man the sweetest music he had ever heard in the world, "sometimes you surprise me,- that is, I mean, sometimes you give me a delightful surprise.'

"" "I am very glad. You leave me to infer that I sometimes surprise you the other way." "Now and then it actually seems to me that you are clever, that you have though …
```

---

## 43. `HN2BJV#011` — 1871-1890, fiction

**Old caravan days** — Mary Hartwell Catherwood; catalog year 1884; position 948,857 in the stream.

```
Context:
Date: 1884
Genre: fiction
Audience: juvenile
Author nationality: American
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1884 | trusted | printed | ok |
| Genre | fiction | trusted | printed | audit: confirm |
| Audience | juvenile | trusted | printed | LC juvenile heading |
| Author gender | female | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | writer for children | trusted |  |  |

```text
and bugs and all their families, and the snake-feeders. and Miss Katydid for young folks, and don't leave out a neighbor, to an apple-bee right inside the orchard fence. "So it was pleasant weather, and they all come and brung the babies, the old grasshopper skippin' along as nimble and steppin' on the shawl that was wrapped round his young one. And the snake-feeders they helped Miss Katydid over the lowest fence-rail, and here come Big Ant Black with such a string behind her it looked like a funeral instead of a family percession; and she twisted her neck from side to side as soon as she see the great big apple, kind of wonderin' if they couldn't carry it off. "Little Ant Red had all her children's heads combed and the best cheers set out, and she had on her good dress and white apron, and she says right and left, Hoddy-do, sir? hoddy-do, marm? Come right in and take cheers.' And they all shook hands III with her as if they'd never dreamt of callin' her a witch, and fell right on to the apple and begun to eat.

And they all e't and e't, till they'd made holes in the rind and hollered it out. And Big Ant Black she gits her family started, and they carries off chunk after chunk of that apple till the road was black and white speckled between her house and the apple-tree. "Little Ant Red she walks around urgin' them all to help theirselves, and that made them all feel pleasant to her. But Big Ant Black she got so graspin' and eager, that what does she do but try to help her you …
```

---

## 44. `HNDGW1#000` — 1871-1890, government

**The present tariff law and bill H.R. 9051 : full text of act of March 3, 1883, and of H.R. 9051, an act to reduce taxation and simplify the laws in relation to the collection, of the revenue, as passed the House July 21, 1888** — United States.; catalog year 1888; position 259,409 in the stream.

```
Context:
Genre: government document
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1888 | trusted |  | ok |
| Genre | government document | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
(House bill 9051 in italics.) [THE ACT OF MARCH 3, 1883.] AN ACT to reduce internal-revenue taxation, and for other purposes. Be it enacted by the Senate and House of Representatives of the United States of America in Congress assembled, That the taxes herein specified imposed by the laws now in force be, and the same are hereby, repealed, as hereinafter provided, namely: On capital and deposits of banks, bankers, and national banking associations, except such taxes as are now due and payable; and on and after the first day of July, eighteen hundred and eighty-three, the stamp tax on bank checks, drafts, orders, and vouchers, and the tax on matches, perfumery, medicinal prepara tions, and other articles imposed by Schedule A following section thirty-four hundred and thirty-seven of the Revised Statutes: Provided, That no drawback shall be allowed upon articles embraced in said schedule that shall be exported on and after the first day of July, eighteen hundred and eighty-three: Provided further, That on and after May fifteenth, eighteen hundred and eighty-three, matches may be removed by manufacturers thereof from the place of manufacture to warehouses within the United States without attaching thereto the stamps required by law, under such regulations as may be prescribed by the Commissioner of Internal Revenue.

SEC. 2. That on and after the first day of May, eighteen hundred and eighty-three, dealers in leaf tobacco shall annually pay twelve dollars; dealers in manufacture …
```

---

## 45. `HXHKA9#085` — 1871-1890, government

**Annual report of the Indiana State Board of Agriculture** — Indiana.; catalog year 1887; position 293,192 in the stream.

```
Context:
Date: 1887
Genre: government report
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1887 | trusted | printed | serial_enumcron |
| Genre | government report | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
I confidently expect to see good Shorthorns double their present values during the year 1888. Beef cattle will be high this year, there has been several engagements made here for summer delivery at 5 cents, this, of course, will help Shorthorns. The stiffening in prices has been universal, I know of several men who a year ago wanted to sell out of Shorthorns, "lock stock and barrel," and quit the business. These same men now prefer to hold, and buy more cattle. They see the strong tendency upward, and they know that there is yet plenty of room for improvement. Some of these I know to be shrewd, wise, far-seeing men, men who in bank parlance, might be termed "safe business men." Another thing that will have a decided tendency to help prices is the fact that good Shorthorns are scarcer than three years ago. Whole herds have been blotted out of existence by having been sent to the butcher, and scores of others have so run down in quality as to be practically out of the race. Healy also has killed off many a noble Shorthorn that should not have been touched. All these causes added to the natural effect of low prices, has made really first-class Shorthorns very scarce, and as soon as this is generally understood, there will be everywhere a rush for the good ones.

But one result can follow, viz., an era of good prices The most indifferent observer, can see that the tendency now is to buy fine individuals, and since the seller wants to hold this sort the natural result is big price …
```

---

## 46. `32044009896010#064` — 1871-1890, history

**History of Wayne county, Indiana, from its first settlement to the present time : with numerous biographical and family sketches** — Andrew W. Young; catalog year 1872; position 991,558 in the stream.

```
Context:
Date: 1872
Genre: history
Author gender: male
Author occupation: professor
```
Model G prints:
```
Context:
Author gender: male
Author occupation: professor
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1872 | trusted | printed | ok |
| Genre | history | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation | professor | trusted | printed |  |

```text
The Methodist Episcopal Church in Cambridge is supposed to have been organized soon after the town west of the river was laid out, or about the year 1837. But as no records of a date anterior to 1847, or about that year, have been found, its early history can not be given from a church record. Nor, after much inquiry, has an early settler been found, who could give any reliable information respecting the formation of the society. LODGES.-Cambridge City Lodge, No.

5, Free and Accepted Masons, was chartered May 28, 1844. Charter members: A. Goodenough, W. M.; J. Fisher, S. W.; Thomas Hutton, Sen. Officers elect the present year: N. R. Bennett, W. M.; Kos Whelan, S. W.; F. Swiggett, J. W. Number of members, about 150. A new Lodge, the Thomas Newby Lodge, No. 434, commenced work under a new charter, dated May 25, 1871. Officers: Levin Swiggett, W. M.; D. N. Berg, S. W.; I.

N. Drury, J. W. Royal Arch Chapter, No. 9, 1848, James Whitcomb, G. H. P. Officers: S. Reed, H. P.; J. W. Maxwell, K.; T. Owen; E. S. Hoser, C. H.; W. W. Tyler, P. S.; E. Barrow, R. A. C.; S. McCain, M. 3d V.; J. W. Wolf, M. 2d V.; E. S. Wiggins, M. 1st V.; C. H. Raymond, Secretary. The above charter was surrendered December 29, 1852; and the Chapter rechartered November 20, 1855, on petition signed by the following named Royal Arch Masons: H. B. Sinks, J. Pennington, J. Marsh, E. Southwick, E. B. Newman, W. B. Enyeart, M. D. Leeson, John Callaway, A. B. Claypool, I.

N. Beard, C. H. Raymond, Williams Petty.  …
```

---

## 47. `32044107210007#000` — 1871-1890, instruction

**Annals of bee culture for 1872: a bee-keeper's year-book** — Adair, D. L.; catalog year 1872; position 654,208 in the stream.

```
Context:
Date: 1872
Genre: practical guide
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1872 | trusted | printed | ok |
| Genre | practical guide | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
FOR 1872: A BEE-KEEPER'S YEAR-BOOK Entered according to Act of Congress, in the year 1872, BY D. L. ADAIR, In the Office of the Librarian of Congress at Washington City, D. C. D. L. ADAIR, EDITOR, WITH COMMUNICATIONS FROM THE HAWESVILLE, KY. BEST AMERICAN APIARIANS AND NATURALISTS. LOUISVILLE, KY. PUBLISHED FOR THE AUTHOR. FOR 1872: A BEE-KEEPER'S YEAR-BOOK. D. L. ADAIR, EDITOR, WITH COMMUNICATIONS FROM THE HAWESVILLE, KY. BEST AMERICAN APIARIANS AND NATURALISTS. LOUISVILLE, KY. PUBLISHED FOR THE AUTHOR.

The Animal Kingdom is divided by naturalists into two grand divisions; viz., Vertebrates, or such as have a back-bone or spine, of which man is the most perfect type; and Articulates a term, which Cuvier selected as descriptive of their peculiar formation of segments, joints, or rings, as all of them can be reduced to a simple, typical figure, that of a cylinder divided into numerous segments. Entomologists divide the latter into three classes, viz.: 1. Worms, or such as consist of a long cylindrical sac, composed of an indefinite number of rings, all nearly alike, without any appearance of subdivisions into regions; 2. Crustaceans, or such as are composed of a determinate number of rings, which are grouped together in two regions, the head and abdomen, or anterior and posterior, of which the crab, lobster, and shrimp are examples.

The third and highest class consists of Insects, or such as have their bodies subdivided into three distinct regions--the head, thorax, and abdo …
```

---

## 48. `HL4CQ6#151` — 1871-1890, law

**The general statutes of the state of Connecticut, with the Declaration of independence, the Constitution of the United States, and the constitution of Connecticut** — Connecticut.; catalog year 1875; position 1,042,658 in the stream.

```
Context:
Date: 1875
Genre: statutes
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1875 | trusted | printed | ok |
| Genre | statutes | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
1840. 1845. 1860. 1865. 1867. Notes falling due on legal holidays. Notes falling SEC. 4. When the third day of grace on any negotiable promissory note or bill of exchange, payable in this State, shall fall upon a day appointed by the Governor as a day of public fasting or thanksgiving, or upon the first day of January, twenty-second day of February, fourth day of July, or Christmas day, such note or bill shall be due and payable on the secular day next preceding such day; but when any such day occurs on Sunday, such note or bill, becoming due and payable on the following Monday, shall be due and payable on the business day next preceding such day.† SEC. 5. The thirtieth day of May in each year shall be a legal holiday. due on Decora- by the name of Decoration Day; and no note or bill of exchange falling tion Day.

due on that day shall be payable until the next secular day thereafter. 1870. Notice to indorser, where sent. 1821. 1874. Rule of damages on protest of bill of exchange without this State. SEC. 6.

It shall be due notice of the dishonor of any negotiable note, bill, draft, or check, to any party thereto, if the holder or his agent shall in due time deposit a notice of such dishonor in the post-office, with the postage prepaid, addressed to such party at the town in which he may reside, unless some other place be designated for such purpose on such note, bill, draft, or check. SEC. 7. When any bill of exchange, drawn or negotiated in this State, upon any person in an …
```

---

## 49. `32044078640208#068` — 1871-1890, law

**Cases argued and adjudged in the Court of Appeals of the State of Texas** — Texas.; catalog year 1877; position 1,050,440 in the stream.

```
Context:
Genre: law reports
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1877 | trusted |  | serial_enumcron |
| Genre | law reports | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Lucinda Barras, instead of being corroborated by her husband, Sampson Barras, and John Southerland, makes a fatal mistake in her testimony in chief. She discloses the fact, on cross-examination, that she carried the water herself, and that Jesse Brown went with her and told her he would take the bucket back, and for her to go on over to his house and stay with the children; and the reason why she did not state in chief that Jesse Brown went with her, she answered she forgot it; that she left Jesse Brown there with the boys." She is also squarely contradicted by her mother, Betty Brown, Adaline Brown, Nannie Hart, Mrs. Addington, and Mr. Packer in the material parts of her evidence, and, without the charge of the court before alluded to, the verdict might have been different. 66 The verdict of the jury is insufficient to support the judgment. It does not even respond to the charge of the court. A verdict, "We, the jury, find the defendant guilty as charged in the indictment, and assess his punishment to be hung by the neck until dead," is insufficient to support a judgment. Buster v. The State, 42 Texas, 315. Paschal's Digest, page 2268, says the jury must find the degree. 1877.j We submit that reference cannot be had to the indictment, the facts, the charge of the court, nor the punishment assessed, to support the judgment, but that the verdict must be complete in itself, according to requirements of the statutes. See 31 Texas, 138; 42 Texas, 315; 24 Texas, 415.

George McCor …
```

---

## 50. `32044011765617#019` — 1871-1890, life writing & travel

**Catharine of Siena a biography** — Josephine Butler; catalog year 1878; position 394,987 in the stream.

```
Context:
Author occupation: social reformer
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1878 | withheld |  | later edition on title page |
| Genre | biography | trusted |  | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality | British | trusted |  |  |
| Author occupation | social reformer | trusted | printed |  |

```text
Vanni went straightway and was reconciled with all his enemies. "For many years after this," (continues Raymond,) “I was Vanni's confessor, and am witness that he made constant progress in virtue, and that he bore with resignation some sore trials which befel him through the hostility of others.” Catharine's labours were so much increased that the Pope, Gregory XI., to whom a report had been conveyed of her good influence, granted to her, by a special bull, three companions, invested with the powers reserved to bishops, to accompany her in all her missions, to hear confessions, and to aid her in her work. One of these was the good and honest Raymond, so often quoted, an indefatigable labourer, a simple-hearted Christian, and an excellent man of business. Every evening after her day's work was over, Catharine, says Raymond, went up the hill, rejoicing, to the old Dominican church, and laid at the feet of her Lord and Saviour the spiritual conquests of the day; and there she would remain till the sun had set, and the stars lighted the sky, absorbed in the contemplation of the love and power of Christ, and pouring out her soul in prayer for the fuller accomplishment of the great promise of the Redeemer, the descent of the Holy Spirit on all flesh. "Breathe on these slain and they shall live," she cried; and when, in answer to her prayers, there was "a shaking" among the multitude for whom she prayed, she asked again that this multitude might "stand upon their feet, an exceeding  …
```

---

## 51. `32044085356202#025` — 1871-1890, life writing & travel

**The land of the North wind, or, Travels among the Laplanders and the Samoyedes** — Edward Rae; catalog year 1875; position 213,301 in the stream.

```
Context:
Date: 1875
Genre: travel narrative
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1875 | trusted | printed | ok |
| Genre | travel narrative | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Then we went to the Gotland and found that the steamship management had let our berths over our heads. What, we exclaimed, the berths we had secured in Stockholm! I had felt that the lawless statements of the Doctor might at any minute lead to trouble, but we set off forthwith to the agent's, at the top of the town. Be so good-we said to the agent, a movement is on foot to dispossess us of the berths that we engaged in Stockholm. The agent said he had himself let them, but we cajoled him into promising to do what he could in our favour, even if the other gentlemen should be obliged to sleep in the lamp-room. Sitting in the debatable state-room writing, I was disturbed by a gentleman who began to bring luggage in.

My state-room I believe, I said pleasantly to him, knowing he was the sub-let passenger, and was helping him out with his portmanteau, when the steward came Here it to his succour. I threw an overwhelming look at the steward, but he brought the luggage back. May I ask to see your ticket, sir? I said to the stranger. This was courageous, as we had none of our own. is, the stranger said: may I look at yours? We are travelling, I said with reserve, under a special arrangement made by my companion.

At this moment the captain came, saying the berth belonged to the stranger. Is he alone? I asked. Yes, the captain said. Then my companion must give way, I said with generosity: let the gentleman's luggage be brought in.

The Doctor found a fair berth elsewhere, and the enem …
```

---

## 52. `32044102927142#070` — 1871-1890, periodical

**Transactions of the American Institute of Mining, Metallurgical and Petroleum Engineers** — American Institute of Mining, Metallurgical, and Petroleum Engineers.; catalog year 1881; position 216,622 in the stream.

```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1881 | trusted |  | serial_enumcron |
| Genre | periodical | trusted |  | audit: broad label kept |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
I, I, I, represent the intrinsic energy of the air at the temperatures To, T, T, respectively. o, v2, v3 represent the volumes of one kilogram of air at the following pressures and temperatures, viz.: In general = v δ represents the weight of one cubic meter of air at some pressure, p, and temperature, T. kilograms. = • = For vo, Po and To, For v Po and T₂, For v3, P2 and T. 39 Thus, % = ,, = 1, V₂ 83 = 1 V3 8% = γ the ratio between the specific heat of air at constant pressure and that at constant volume. 7 1.408. = Sp the specific heat of air at constant pressure. Sp H= the height of the chimney in meters. u = the velocity of the issuing air in meters per second.

E the actual energy of the issuing air. = 1.29318 = 0.2375. Let us follow the changes which the air undergoes. As it enters the chamber, the air has an intrinsic energy (I), corresponding to its temperature (T).

We have assumed its actual energy to be so small that we can neglect it. A work of propulsion (Wp) is performed upon it by the external atmospheric pressure. The air is heated within the chamber to the temperature T,, its intrinsic energy being thus increased to I,; at the same time a work of dilatation (Wa) is performed upon it, which, according to our assumption, takes place at the constant pressure Po. In passing up the chimney, the pressure of the air is reduced from p, to p. It consequently expands, and, as we have assumed that in the chimney no heat is either gained or lost, its temperature is reduc …
```

---

## 53. `HNZUVQ#004` — 1871-1890, poetry & drama

**Sea and shore. A collection of poems** — Goddard, Martha LeBaron; catalog year 1874; position 174,756 in the stream.

```
Context:
Date: 1874
Genre: poetry
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1874 | trusted | printed | ok |
| Genre | poetry | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | withheld |  | edited / compiled / anthology |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
He sat at the royal banquet With his knights of high degree, In the lofty hall of his fathers, In the castle by the sea. There stood the old carouser, And drank the last life glow; And hurled the hallowed goblet Into the tide below. He saw it plunging and filling, And sinking deep in the sea : Then fell his eyelids forever, And never more drank he. THE SWALLOW.

F. Grossi. BAYARD TAYLOR. SWA WALLOW from beyond the sea! That, with every dawning day, Sitting on the balcony, Utterest that plaintive lay, What is that thou tellest me, Swallow from beyond the sea?

Haply thou for him who went From thee and forgot his mate Dost lament to my lament, Widowed, lonely, desolate. Even then lament with me, Swallow from beyond the sea! THE SWALLOW. Happier yet art thou than I: Thee thy trusty wings may bear, Over lake and cliff to fly, Filling with thy cries the air, Calling him continually, Swallow from beyond the sea!

Could I too! - but I must pine In this dungeon dark and low, Where the sun can never shine, Where the breeze can never blow, Whence my voice scarce reaches thee, Swallow from beyond the sea! Now September days are near, Thou to distant lands wilt fly; In another hemisphere Other streams shall hear thy cry, Other hills shall answer thee, Swallow from beyond the sea!

Then shall I, when daylight grows, Waking to the sense of pain, 'Mid the wintry frosts and snows Think I hear thy notes again, Notes that seem to grieve for me, Swallow from beyond the sea! Planted here upon th …
```

---

## 54. `HN34PJ#027` — 1871-1890, poetry & drama

**Roadside poems for summer travellers** — Lucy Larcom; catalog year 1876; position 84,382 in the stream.

```
Context:
Date: 1876
Genre: poetry
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1876 | trusted | printed | ok |
| Genre | poetry | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | withheld |  | edited / compiled / anthology |
| Author nationality | American | withheld |  | edited / compiled / anthology |
| Author occupation | poet and teacher | withheld |  | edited / compiled / anthology |

```text
And I dreamt that I looked out, to the waste waters turning, And saw the flakes of scarlet from wave to wave tossed on; And the scarlet mix with azure, where a heap of gold lay burning On the clear remote sea reaches; for the sun was gone. Then I thought a far-off shout dropped across the still water A question as I took it, for soon an answer came From the tall white ruined lighthouse: "If it be the old man's daughter That we wot of," ran the answer, "what then who's to blame?” I looked up at the lighthouse all roofless and stormbroken: A great white bird sat on it, with neck stretched to sea; Unto somewhat which was sailing in a skiff the bird had spoken, And a trembling seized my spirit, for they talked of me. I was the old man's daughter, the bird went on to name him; "He loved to count the starlings as he sat in the sun; Long ago he served with Nelson, and his story did not shame him: Ay, the old man was a good man - and his work was done." The skiff was like a crescent, ghost of some moon departed, Frail, white, she rocked and courtesyed as the red wave she crossed, And the thing within sat paddling, and the crescent dipped and darted, Flying on, again was shouting, but the words were lost. I said, "That thing is hooded; I could hear but that floweth The great hood below its mouth: " then the bird made reply, "If they know not, more's the pity, for the little shrewmouse knoweth, And the kite knows, and the eagle, and the glead and pye.” And he stooped to whet his beak o …
```

---

## 55. `32044022661110#053` — 1871-1890, politics

**Turkey in Europe** — James Baker; catalog year 1877; position 617,744 in the stream.

```
Context:
Author nationality: British
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1877 | withheld |  | later edition on title page |
| Genre |  | withheld |  | audit: unsure, no alternative |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | poet | trusted |  |  |

```text
The mineral wealth of Turkey in Europe is very great, but through that apathy which is so characteristic of the Government, it still lies undeveloped. • Coal is found in numerous places along the Balkan range, and also in the Rhodope Mountains, and again near Mount Olympus in Macedonia; but, with the exception of a bed of anthracite near Seljé, in the Balkan, it is of the tertiary-brown character, and hardly worth the expense of working. The mountains, however, are so little known, that there may be rich coalbeds yet undiscovered. The district in the neighbourhood of Mount Pan-gæus (the modern Punar Dagh) was in ancient times celebrated for its silver mines. Herodotus speaks of the gold mines of Thrace and Macedon. In Engell's "History of Ragusa " there is an account of the large gains of that city made by its contracts for working the gold and silver mines belonging to the Thracian princes.

There are remains of ancient copper mines near Verria (ancient Beræa), in Macedonia; and both ancient and modern research prove the mineral wealth of the country to be very great. The district near Troyan, north of the Balkan, is also rich in minerals, consisting of copper, argentiferous galena, and, probably, mercury, for a native brought me a good specimen of cinnabar, but I had not time to go and see the place where he obtained the ore, as it was more than fifty miles out of my route. The scenery as you descend the northern side of the Balkan is very beautiful, but of quite a differen …
```

---

## 56. `32044088748520#018` — 1871-1890, politics

**Herat : the granary and garden of Central Asia with an index and a map** — Malleson, G. B.; catalog year 1880; position 977,225 in the stream.

```
Context:
Date: 1880
Genre: international affairs
Author nationality: British
Author occupation: army officer and historian
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1880 | trusted | printed | ok |
| Genre | international affairs | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | army officer and historian | trusted | printed |  |

```text
Colonel MacGregor thus describes the route, starting, be it remembered, from Farimún. "The road from Farimún to Sangbast with the exception of a couple of miles at the beginning" (beginning from Farimún), "is all over a waste of low, undulating hills which bound the valley of Jám to the west, and are the link connecting the Jám range with that of the Koh Gaghar range on the north." "The tract," he adds, "is considered very dangerous, as the Turkmáns are enabled to come in through the Koh-i-Chihl Sang range (which runs parallel with that of the Goghar, and is everywhere practicable) from the direction of Sarrakhs. The Persians have got a line of look-out towers placed on commanding sites all along the north flank of this road, and these would no doubt prove useful under efficient arrangements, but they are, as a rule, left without any look-out men, very much like a light-house without a light. About half way we passed a ruined village called Faizábád, which, four years ago, the Turkmáns had surprised when most of the men were out, and had carried off every soul-about one hundred-out of it." From this point to Kahríz the roads of the two travellers diverged, Captain Marsh taking the more northern route by Abdúlábád, Colonel MacGregor the more southern by Shahr-i-nao. I shall first follow Captain Marsh. That officer's third march took him to Bardú, an insignificant place about five miles short of Abdulábád-the distance from Farimún about twenty miles.

The road he describes as b …
```

---

## 57. `HNKVXN#048` — 1871-1890, religion

**Seven homilies on ethnic inspiration; or on the evidence supplied by the pagan religions of both primaeval and later guidance and inspiration from heaven ... Part first of an apologetic series; and a sketch of an evangelic preparation** — Joseph Taylor Goodsir; catalog year 1871; position 1,054,671 in the stream.

```
Context:
Date: 1871
Genre: religious writing
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1871 | trusted | printed | ok |
| Genre | religious writing | trusted | printed | audit: broad label kept |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation | writer | trusted |  |  |

```text
In common with all clear cases of prophecy, too, such a dream as this carries along with it moral and religious lessons. Even if it teach nothing more, it teaches the communion of the human spirit and mind with the divine, and the supreme responsibility of a being like man, to whom the most High thus condescends to make known His purposes. But as such dreams are capable of teaching innumerable moral and religious lessons, as even a very small amount of reflection will show, so are they capable of conveying all degrees of foreknowledge from the simplest warning as to evil and danger to be avoided, such as that referred to by Job in one passage; or such as, being of higher import, even the "mind's ear is unstopped to hear as well as the "mind's eye" is opened to see what God reveals in a dream or vision by night.¹ 22 Our belief in dreams must depend in many cases on the veracity and trustworthiness of those to whom they have occurred. In many cases, I say, but far from always and in every case. Frequently, as in the case of Domitian's dream, the personal trustworthiness of the reporter had really little or no influence on men's belief; since the dream was announced at the time of its occurrence, and only came to be recognized as a true and remarkable spiritual fact by the long subsequent event. It thus carried along with it, like a great body of genuine scriptural prophecy, its own evidence of genuineness.

Others again depend very much for credence on the character of the repo …
```

---

## 58. `32044077892487#030` — 1871-1890, religion

**God's requirements : and other sermons** — Chapin, E. H.; catalog year 1880; position 682,048 in the stream.

```
Context:
Date: 1880
Genre: sermons
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1880 | trusted | printed | death_year |
| Genre | sermons | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
You can not reason with men who take such a standard as that; for, as I have often taken occasion to say, it is not the intellect that needs to be convinced in any process of reasoning. Men are pretty much the same when they are looking from the same point of view-they are very much as their eyes see and their ears hear. It does not require great intellect or brain to see plain, palpable facts; but marshal before a man a truth that strikes at his interest, and you can not make him see it, with all the logic you can link from the morning stars to the earth, because he has a different standard of valuation from yours. You may say, "Here is woe, R. ER Sity any ere rds For Tes ad to to n't an at; he 2 3 d 35 re It } @ here is redness of eyes, here is sorrow." He replies, "Very well, but we have got great property interests on the other side, and you must not damage these."

He can not measure the value of a principle that affects his own personal selfish interest. He does not value truth for what it may be in itself, but for its effects upon his interests. How many there are to whom religion itself is the merest sham and form; whose attendance at church is merely in deference to the feeling of popularity, or a desire to appear respectable, and maintain a good standing; who value no more God Almighty's truth, that is a salve for the soul, a light for the mind, a guide for the conscience, than the merest bauble in the world, but who play with it and use it the same as they would us …
```

---

## 59. `32044102954229#010` — 1871-1890, scientific & technical treatise

**The geology of the country around Fakenham, Wells, and Holt. (Explanation of quarter-sheets 68 N.W. and S.W.)** — Woodward, Horace B.; catalog year 1884; position 346,090 in the stream.

```
Context:
Date: 1884
Genre: scientific, technical, or medical treatise
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1884 | gold | printed | ok |
| Genre | scientific, technical, or medical treatise | gold | printed | SFT hand-audited |
| Audience | adult | trusted |  | SFT v2 |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
A large pit east of the village shows 15 feet of white marl, passing down into stony loam and sand containing fragments of Cardium edule, Mya arenaria, and Tellina balthica. Holkham.-At Peterstone Kiln, near Holkham, 15 feet of brown stony loam, with flint and chalk stones, nodules of "race" and small boulders of igneous rock has been dug. Gravel was reached at the bottom of it. The pit was opened by Mr. Thomas Coke, afterwards Earl of Leicester, for making bricks for use on his estate. Until this pit was opened the bricks were made from earth obtained in the parish of Burnham Norton. Ornamental bricks, vases, tiles, and pipes are now made.

It is possible that this brickearth may be of the age of the Hessle Boulder Clay. In appearance it resembles some kinds of the Contorted Drift, but it differs from the ordinary Boulder Clay of the district in its comparative * From Mr. C. Reid's Notes. In the Norfolk Archæol. Trans., vol. v., 1859 (pp. 254-256), is a "Notice of an Ancient Potter's Kiln discovered in the parish of Weybourne, in the hundred of Holt." By W. J. J. Bolding. The pottery was Romano-British.

LOAM. freedom from chalk. It occurs on the lower grounds below the hills which are capped with Boulder Clay, and it is overlaid by sand and gravel of the Esker type. [See p. 35.]

:Mr. A. J. Jukes-Browne wrote me (August 25, 1883) "From your description of the Hessle Clay at Holkham, and from what I have seen near Thornham, the Hessle beds here in Norfolk behave just as they …
```

---

## 60. `HNEUCN#026` — 1871-1890, unassigned

**Downing College** — Stevens, Horace William Pettit.; catalog year 1889; position 201,790 in the stream.

```
Context:
Date: 1889
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1889 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
99 The father of Thirlby, Bishop of Ely (1554), is sent in 1522 on horseback to Windsor to "get release" of some of the twenty archers whom Henry VIII. wished to obtain from the town, to use "in his service beyond the see.' The accounts for the sixteenth century show us how some of the corporation income came from the rents of "saffron grounds." The entries give abundant evidence of the insanitary condition of the town. In 1531 five shillings is paid to a yeoman of the King's guard who had been sent to the town to inquire whether the "plage is reyninge or no," a needful precaution, for ten years before, "At the assize kept at the castle of Cambridge in Lent, the Justices, and al the gentlemen, Bailiffes and other, resorting thether, toke such an infecion, whether it were of the savor of the prisoners, or of the filthe of the house, that manye gentlemen, as Sir Jhon Cut, Sir Giles Alington, knightes, and many other honest yomen thereof dyed, and all most all whiche were there present were sore sicke and narrowly escaped with their lives.” The Bowtell MSS. show us that in the sixteenth century those who died of the plague were buried on Midsummer Green and Coldham Green; on the latter a "pest house" was built for the "visited persons."

In 1666 the few who remained in the town "kept charcoal, pitch and brimstone constantly burning in their several colleges. The acme of this loathsome distemper was in the midst of summer, during which time a dismal kind of procession was daily m …
```

---

## 61. `32044077884609#017` — 1871-1890, unassigned

**The ages to come; or, The future states** — Adkins, E.; catalog year 1880; position 174,017 in the stream.

```
Context:
Date: 1880
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1880 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
p. There is an anacoluthon after the word skin.' Had the sentence been completed as begun, we should probably have found the verb DP which follows, in the passive," after my skin is destroyed," cut off, as the word signifies. From," with reference to place or state in the restored being.

So Rosenmüller, et al.] 'As for me," says the Psalmist, "I shall behold thy face in righteousness: I shall be satisfied when I awake with thy likeness. (Ps. 17 15.) "Thy dead shall live; together with my dead body shall they arise. Awake and sing, ye that dwell in the dust for thy dew is as the dew of herbs and the earth shall cast out the dead." (Isa. 26: 19.)

"O my people, I will open your graves, and cause you to come "" up out of your graves, and bring you into the land of Israel." (Ez. 37: 12.) "And many that sleep in the dust of the earth shall awake, some to everlasting life, and some to shame and everlasting contempt." (Dan.

12: 2, Also Hos. 13: 14, et al.) We know, too, that the Pharisees, "the strictest sect of the Jewish religion," to which belonged the best men of the nation, held firmly the doctrine of the resurrection, having derived it from the Old Testament Scriptures. (Acts 23:6-8; 24: 14, 15, 21; 26: 4-8. See also Matt. 22: 23 seq.; Mark 12: 18 seq.; Luke 20: 27 seq.; John 11 : 24.)

66 Such Scriptures as those just quoted can have no rational interpretation except as referring to the resurrection and reunion of body and spirit, and a transition into a new and higher life …
```

---

## 62. `32044038356887#007` — 1891-1910, essays & oratory

**Six lectures on pastoral theology, with an appendix on the influence of scientific training on the reception of religious truth** — Wilson, James M.; catalog year 1903; position 981,147 in the stream.

```
Context:
Date: 1903
Genre: lectures
Audience: adult
Author gender: male
Author occupation: clergyman
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author occupation: clergyman
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1903 | trusted | printed | ok |
| Genre | lectures | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation | clergyman | trusted | printed |  |

```text
Have we not as a nation, in our ordinary business life, come to think God so remote as to be negligible? Have we not as a nation settled down to the belief that, for all practical purposes, we are left to our own devices; and that God educates us, as some one has put it, by leaving us strictly to ourselves? It is this negative theology, this laisser-faire theology, which makes possible our silent acquiescence in conditions which are so fearfully unfavourable to all higher life.

The degradation of character that comes with inability to find work, the slums of a city, the wasting weariness of unhealthy trades, the yearly massacre of children, the savage indifference of us all to the welfare of those who create our comforts, are all tolerable to such a no-theology as this, but are intolerable to a real belief in God. Can any one doubt that this no-theology is the theology of the nation, and that the utter LECT. weakness of this no-theology is the cause of the absence of any high ideals of national life ? Now, here our first thought may be: “Yes, this is the theology or no-theology of the nation. But it is not the theology of the Church. The theology of the Church, some one will say, always has been, and still is, the great agency for purifying and elevating that no-theology of the nation.

That is our raison d'être. Our work as clergy is marked out for us it is deplorably ineffective, we admit; but we can only follow on the lines so clearly and authoritatively laid down in the  …
```

---

## 63. `HN1BQJ#056` — 1891-1910, fiction

**The complaining millions of men : a novel** — Edward Fuller Bigelow; catalog year 1893; position 1,008,842 in the stream.

```
Context:
Date: 1893
Genre: novel
Audience: adult
Author nationality: American
Author occupation: editor
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1893 | trusted | printed | ok |
| Genre | novel | trusted | printed | label passed spot-check |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | editor | trusted | printed |  |

```text
But his powers of imagination and invention were very great, and it is doubtful if his son would have got on very well at this period of his career without him. As a confidential adviser Herr Emil was unsurpassable. Such is the ingratitude of the human heart, however, that his presence annoyed and vexed the Baron extremely, who was impatient of authority, as an ardent Socialist ought to be. Everything, Herr Emil thought, must be left to him; and although the young man might resent his interference, he inevitably submitted in the end. What else, indeed, was there for him to do?

It was not once only that his father had told him he would do as he liked. Quarrelling was useless; besides, his father was too obstinate even to quarrel. Sometimes when he was alone Baretta would break forth in wild fits of anger, cursing the folly that had led him to barter his independence even for the sake of making good his new pretensions. But it was too late now for repentance; that he realized fully.

Perhaps, after all, he would not have repented in any case, although it was a kind of gratification to his conscience to think so. However, the satisfaction of having handsomely furnished. rooms and of getting one's acquaintances to come there to drink tea was something which could not be taken from him, and which was in a way infinitely consoling. Mrs.

Tom Gregorson had suggested the idea to the young man. Mrs. Tom had rather made fun of him when he was presented to her at Mrs. Cadwallader's; sh …
```

---

## 64. `32044080899115#012` — 1891-1910, fiction

**The runaway Browns. A story of small stories** — Bunner, H. C.; catalog year 1892; position 758,103 in the stream.

```
Context:
Date: 1892
Genre: fiction
Audience: adult
Author gender: male
Author nationality: American
Author occupation: novelist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1892 | trusted | printed | ok |
| Genre | fiction | trusted | printed | audit: broad label kept |
| Audience | adult | trusted | printed | unresolved juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | novelist | trusted | printed |  |

```text
"Step right in, any way, and we 'll see. Perhaps he 's in the back shop. Come right this way." The front shop was a large room nearly filled with every kind of merchandise.

There were barrels of sugar and flour and oil, a hogshead of molasses, boxes of tea and coffee and rice and raisins and candles and all manner of things; there were calicos and flannels and fancy notions and boots and shoes and ribbons and cheap jewelry and chairs and mops and pails and tin and china-ware and hardware and agricultural implements and a couple of sewing machines and men's clothing and a few toys, and regiments upon regiments of canned goods arrayed in order upon the shelves. It was an interesting collection, and Adèle wanted to linger and examine it, but their stout friend ushered them through this palace of delights, and with a politeness that could not be denied, led them into the back room, over the door of which was a small sign: HAY, FEED, LIME, PAINTS, OILS AND PUTTY. As they followed him, the stout gentleman, in his anxiety to be civil, thrust the door open so wide that it struck against a bag of meal on a shelf and sent a shower of dust over both of the Browns. Oh, my Gracious!" cried the stout gentleman in dismay.

"Ain't I a big butter-fingers? I ought to have thought before asking the lady to come into such a place as this. I expect I've Step right just about ruined your lady's hat. back, and let me brush you off!" They both assured him that it was of no consequence, but the stou …
```

---

## 65. `32044056178932#062` — 1891-1910, government

**Despatch from His Majesty's agent and consul-general at Cairo** — William Garstin; catalog year 1904; position 373,184 in the stream.

```
Context:
Date: 1904
Genre: government document
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1904 | trusted | printed | ok |
| Genre | government document | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
This fort has been abandoned owing to the proximity of Taufikia. The holding up of the White Nile water by the Sobat in flood is an important factor in the problem of the regulation of the river. It will be discussed more fully in that part of this Report relating to discharges. In the rainy season of 1900, 50 per cent. of the small garrison were incapacitated from fever.

Borassus Ethiopicus. The width of the low-water section is about 600 metres, and in flood 1,000 metres. The depth varies from 2 and 5 to 4 and 7 metres. THE WHITE NILE TAUFIKIA THE WHITE NILE KODOK Pl. XXXII.

rainy season. Even in the dry weather it is an uninviting spot. A long low island stretches in front of the station. This island is from 300 to 500 metres in width.

During the season when the river is at its lowest the channel, which separates it from the mainland, becomes dry. Water has consequently Water has consequently to be brought from a long distance. The western channel between the island and the bank is 50 metres in width, and in flood boats and steamers can pass up it and come close alongside the station. The main channel, east of the island, is some 500 metres in width.

The view, looking across the river to the east, consists of a dead-flat expanse of grass and reeds, extending to the horizon. Not a tree is to be seen. On the west the bush commences at some 2 to 3 kilometres from the river. Kodok used to be a place of some importance, prior to the Mahdi's rebellion. Many of the roads from …
```

---

## 66. `HW2RJL#047` — 1891-1910, history

**The history of Greece from its commencement to the close of the independence of the Greek nation** — Adolf Holm; catalog year 1894; position 212,760 in the stream.

```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1894 | withheld |  | translation |
| Genre | history | trusted |  | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | withheld |  | translation |
| Author nationality | German | withheld |  | translation |
| Author occupation | historian | withheld |  | translation |

```text
This was calculated to discourage patriotic zeal, and it really seems to have done so. Changes were also made in the administration of the finances at this period. Since the disappearance of the Hellenotamiae, there had been no supreme financial controlling office what- XIII FINANCIAL CONTROL ever, although it would have been of great service. A department of this kind is mentioned in the second half of the fourth century by writers and in documents, under different names it is true, but they must refer to the same office. When was it established ? Various conjectures have been put forward on this point. As, however, the most important period in finance is the year of Nausinicus (378-7), in which the league was reorganized and changes made in the system of taxation, it is very natural to conjecture that this high finance official was appointed for the first time on that occasion or soon afterwards.4 In one instance he is called "administrator of the common revenues," which is an excellent title for an official who among other things had to receive the contributions of the members of the league. This official was always appointed for a term of four years. An Athenian empire, of the kind which existed in the fifth century, is not to be found in the fourth.

Since the time of Nausinicus the members of the league held a much more independent position as regards Athens by means of the Synedri. They had a legal means of coming to an understanding among themselves, if occasion arose …
```

---

## 67. `32044087415915#021` — 1891-1910, instruction

**Scientific living for prolonging the term of human life. The new domestic science, cooking to simplify living and retain the life elements in food** — Brown, Laura Nettleton.; catalog year 1909; position 981,480 in the stream.

```
Context:
Date: 1909
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1909 | trusted | printed | ok |
| Genre | practical guide | trusted |  | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
She ate the combination without thought either of the seasoning or the tomato, but the next day at another gathering from which she was absent the vulgarity of such a use of condiments was discussed, leaving reflections against her culture. Another instance shows that it is largely imagination that salt and pepper improve the taste of food. A wealthy and refined elderly lady was having her eyes treated at a sanitarium. Condiments were not used except occasionally by a patient who ventured to carry some to the table.

The half blind woman was noticed during dinner by the matron to carefully spread a black layer of something over her canteloupe. "Where did you get the pepper?" she inquired. "It was already upon the melon and you don't know how much better it makes it," was the quick reply. Upon close observation a burst of laughter was heard from all around the table.

The pepper was just innocent dirt. In the evening the doctor gave a parlor lecture upon the subject, showing that the need of seasoning was all in the imagination. In this work that aims to cultivate good habits, the customary "salt and pepper" is omitted, leaving each one to "season to taste," but it must not be forgotten that just a suggestion of flavor like that of perfume is all that can longer be considered "good taste." MILK.

Pure milk being the most vital food in childhood, as well as entering into nearly all of the combinations of cooking for the adult, will be considered first among foods. It is rich in …
```

---

## 68. `32044097064224#035` — 1891-1910, instruction

**Choice literature...for intermediate grades** — Williams, Sherman; catalog year 1898; position 171,451 in the stream.

```
Context:
Date: 1898
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1898 | trusted | printed | ok |
| Genre | textbook | trusted |  | audit: confirm |
| Audience | juvenile | trusted |  | unresolved juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Over a deep black part of the stream, not far from the church, was formerly thrown a wooden bridge; the road that led to it, and the bridge itself, were thickly shaded by overhanging trees, which cast a gloom about it even in the daytime, but occasioned a fearful darkness at night. Such was one of the favorite haunts of the headless horseman, and the place where he was most frequently encountered. The tale was told of old Brouwer, a most heretical disbeliever in ghosts; how he met the horseman returning from his foray into Sleepy Hollow, and was obliged to get up behind him; how they galloped over bush and brake, over hill and swamp, until they reached the bridge, when the horseman suddenly turned into a skeleton, threw old Brouwer into the brook, and sprang away over the tree tops with a clap of thunder. This story was immediately matched by a thrice marvelous adventure of Brom Bones, who made light of the galloping Hessian as an arrant jockey. He affirmed that, on returning one night from the neighboring village of Sing Sing, he had been overtaken by this midnight trooper; that he had offered to race with him for a bowl of punch, and should have won it, too, for Daredevil beat the goblin horse all hollow, but, just as they came to the church bridge, the Hessian bolted, and vanished in a flash of fire. All these tales, told in that drowsy undertone with which men talk in the dark, the countenances of the listeners only now and then receiving a casual gleam from the glare of  …
```

---

## 69. `HL5HYO#145` — 1891-1910, law

**The practice of the Supreme Court of New South Wales at common law : including the Common law procedure act, 1899, and other acts relating to the subject, together with the general rules of court, edited with notes and index** — Rolin, Thomas; catalog year 1903; position 1,002,664 in the stream.

```
Context:
Date: 1903
Genre: statutes
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1903 | gold | printed | ok |
| Genre | statutes | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | SFT v2 |
| Author gender | male | withheld |  | edited / compiled / anthology |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
CHAS. G. HEYDON, Commissioner for the Consolidation of the Statute Law. S. 1. Showing how the sections of Acts consolidated have been dealt with.

By the Bankruptcy Act the Judge in Bankruptcy is substituted for the Chief Commissioner in Insolvency. In this Bill the registrar has been substituted for the Judge. Clause 22 (3) is new. The concluding words of this section as to costs of taxation have been omitted as unnecessary.

See clause 28. As to the executor, administrator, or assignee of a solicitor, and the trustee of his estate, see clause 3. No order is required for an appointment to An obvious mistake in this respect has been corrected in clause 28 (2). tax. Amended in conformity with clause 22 (2).

New as applied to appointments. The words " Court or" near the end of clause 39 supply an obvious omission. "Prothonotary" substituted for " registrar in clause 20, there being now no registrar of the Court. Provisions relating to Port Phillip omitted as obsolete. Proviso spent " November or " in clause. 4 is an amendment. " University graduate" (clause 3).

Gradu ates of Sydney University in law and medicine are included. Reference as to the term of 5 years omitted, as it is a term prescribed by rule only. Interpretation. 66 The difficulty occasioned by the use of the inaccurate word "" disbarred has been removed by some verbal changes.

Short title. ACT No. XXII., 1898. An Act to consolidate the enactments relating to Legal Practitioners. [Assented to, 27th July, 1898.]  …
```

---

## 70. `32044087519708#022` — 1891-1910, life writing & travel

**Martha Washington** — Anne Hollingsworth Wharton; catalog year 1897; position 138,209 in the stream.

```
Context:
Date: 1897
Genre: biography
Author nationality: American
Author occupation: biographer and historian
```
Model G prints:
```
Context:
Author nationality: American
Author occupation: biographer and historian
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1897 | trusted | printed | ok |
| Genre | biography | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | biographer and historian | trusted | printed |  |

```text
When Washington turned his horses' heads homeward, he and his wife were escorted by several of his staff officers, and by the Governor of Maryland, William Paca, who accompanied them as far as the South River. The little party passed the night at Queen Anne, dined the next day at Alexandria, and on the evening of Christmas reached Mount Vernon. The delight of the servants, who came forth to meet the beloved master and mistress absent from them so much during the eight years' war, can be better imagined than described. Bishop, now old and silver-haired, came out to the roadside, leaning on his staff, to greet the commander whose youthful triumphs he had witnessed, while his pretty daughter pressed forward to make her best courtesy to Madam, who, as Bishop was proud to say, had "as good as brought up the girl." Some guests from Fredericksburg were in the Mansion House ready to receive the travellers. A feu de joie was kept up by the men-servants during the evening, with guns and pistols, which, with the sound of the fiddle and banjo from the negroes' quarters and the happiness of all hearts, made the evening a merry one.

The next day many neighbors called to welcome the Washingtons to their home, while the servants on the estate ushered in the holiday week by appearing in their best clothes to wish them a "Merrie Christmas," and to receive their "Christmas box," from the hands of a mistress who never forgot them. One of the young ladies from Fredericksburg staying in the house …
```

---

## 71. `32044102929817#058` — 1891-1910, periodical

**The Journal of the Canadian Mining Institute** — Canadian Mining Institute.; catalog year 1908; position 429,522 in the stream.

```
Context:
Date: 1908
Genre: periodical
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1908 | trusted | printed | serial_enumcron |
| Genre | periodical | trusted | printed | audit: broad label kept |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
The following are the approximate distances intervening between these obstructions:-Latchford to Pork rapids, 9 miles; Pork to Flat rapids, 27 miles; Flat rapids to Mountain chute, 3 miles; Mountain chute to mouth of Bear river 11 miles. Two rival towns, situated on either side of Elk lake (an expansion of the Montreal river), have already sprung into existence, the tents which formed the first residences having now given place to more substantial log structures. "Elk City," as the townsite on the northeast bank of the river has been called, already contains a comfortable hotel and several stores. On the opposite side of the stream, at the mouth of Bear river the Ontario Government have surveyed a town plot which they have named "Smyth." Last autumn the Hudson's Bay Company moved their store form Elk City into more commodious quarters along- side the post office at Smyth. It is stated to be the intention of the Government to move the Recorder's office, belonging to the Montreal River Mining Division, from Latchford to Smyth, thus avoiding the many inconveniences and delays necessitated by the long and tedious river journey.

The Maple mountain mining area is readily accessible by canoe in the summer months, disembarking from the Montreal river steamers at the Mattawapika (the outlet of Lady Evelyn lake), a short distance below "Mowats." Thence the route is to the south and west through Mattawapika and Lady Evelyn lakes, into the large bay on the west side of the latter lake.  …
```

---

## 72. `HNT9GL#024` — 1891-1910, periodical

**Proceedings of the ... annual convention** — National Association of Railway Commissioners (U.S.).; catalog year 1907; position 563,371 in the stream.

```
Context:
Date: 1907
Genre: journal of a learned society
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1907 | trusted | printed | serial_enumcron |
| Genre | journal of a learned society | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
If the purport of the report of this committee commits us to a policy which is opposed to the solution of these general problems which affect the systems of road by any other method than the independent activities of State commissions and shuts the door to our bringing about a common understanding between these various commissions that looks, in the distant future at least, to securing a harmony which shall be, I will say, enforceable, then I must feel obliged to vote against the adoption of the report. I believe, sir, that we can find another forcible example in the matter of rates. I think we will all concede that so far as the adjudicated cases hold up to the present, the State commission is quite competent to order a rate upon business which is transacted wholly between points within a given State; that it is not competent, of course, to make a rate upon interstate business. Assume that you have a railroad running, we will say, from the city of New York to the city of Buffalo, wholly within the State of New York, which happens to be the case of the New York Central Railroad. I am personally satisfied, and I think we are all satisfied, that the State railroad commission for the State of New York could enforce the adoption on the part of the New York Central Railroad of a common passenger rate, we will say, between New York and Buffalo. That passenger rate may be based on calculations made up from State business, and be a perfectly fair and legitimate rate to enforce.

Ther …
```

---

## 73. `32044017157793#010` — 1891-1910, poetry & drama

**Northfield hymns for young people** — Claire Chapman; catalog year 1910; position 723,298 in the stream.

```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1910 | trusted |  | ok |
| Genre | songs | trusted |  | audit: confirm |
| Audience | juvenile | trusted |  | unresolved juvenile signal |
| Author gender | female | withheld |  | edited / compiled / anthology |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
1. Jesus shall reign wher - e'er the sun Does his suc- ces sive · 8 did Hell 8 88 тер 88 journeys run; His king-dom stretch from 8 Het Ꮎ e d to.. shore, shore ided 8 Hett 88 Till moons shall wax and wane no more. Amen. 8 8 2 To Him shall endless prayer be made, And praises throng to crown His head; His Name like sweet perfume shall rise With every morning sacrifice. 3 People and realms of every tongue Dwell on His love with sweetest song; And infant voices shall proclaim Their early blessings on His Name. 4 Blessings abound where'er He reigns: The prisoner leaps to burst his chains, The weary find eternal rest, And all the sons of want are blest.

5 Let every creature rise and bring Peculiar honors to our King; Angels descend with songs again, And earth repeat the loud Amen. Amen. 1. WATTS. LUX PRIMA. Jesus, Sun of Righteousness. G. A. MACFARREN.

Je-sus, Sun of Right-eousness, Bright-est Beam of love Di-vine, -4 4 With the ear ly morn· ing rays Do Thou on our dark-ness shine And dispel with pur est light All our night. A - men. 8 2 As on drooping herb and flower Falls the soft refreshing dew, Let Thy Spirit's grace and power All our weary souls renew, Showers of blessing over all Softly fall. 3 Like the sun's reviving ray, May Thy love, with tender glow, All our coldness melt away, Warm and cheer us forth to go, Gladly serve Thee and obey All the day. 4 O our only Hope and Guide, Never leave us nor forsake; Keep us ever at Thy side Till the eternal morning break, Moving on t …
```

---

## 74. `HWP6CV#013` — 1891-1910, poetry & drama

**John Glade's hononr. A new and original play in four acts** — Alfred Sutro; catalog year 1906; position 358,685 in the stream.

```
Context:
Date: 1906
Genre: drama
Audience: adult
Author nationality: British
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1906 | trusted | printed | ok |
| Genre | drama | trusted | printed | label passed spot-check |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | British | trusted | printed |  |
| Author occupation | dramatist | trusted |  |  |

```text
[Forcing a laugh.] You know what? John, this is absurd! [He slowly raises his eyes and looks at her. She mechanically retreats a step, but preserves her cheerful tone. Muriel. That silly Walters will have told you that I was talking to Mr. Lerode?

John. [Slowly.] Yes Muriel. [Laughing again.] And you imagine from thatJohn. No, not only from that ...

Muriel. You surely don't think John. [Springing to his feet, in an outburst of wild passion, and seizing her by the wrist.] I tell you I know!

[They look into each other's eyes for a second; he releases her: she totters back, sinks on to the sofa, and buries her face in her hands. John. [The whirlwind of passion dying away, his voice becoming dull and mechanical, as he stares vaguely at her.] Don't cry-what's the use?

I'm to blame, more than you . . . I left you, to pick up dollars in the gutter... Well, I've got them-and lost you ... ... [She lies, crouched in a heap, an occasional sob breaking from her; he still stares dully at her. John.

I stand alone, with my millions stinking around me . . . Don't cry. . . You couldn't tell that I loved you—that you were all I had. . . . It's not your fault. . . . I did nothing but work-it grew like a cancer. I was John Glayde, the Iron King, who endowed hospitals and universities-John Glayde, the great man whose name was in all men's mouthsJohn Glayde, the miserable fool, who has thrown away—you! [She stirs restlessly-half raises herself as though to speak, then lets herself fall heavil …
```

---

## 75. `32044087363933#064` — 1891-1910, politics

**Woman's work in America** — Annie Nathan Meyer; catalog year 1891; position 859,780 in the stream.

```
Context:
Genre: writing on the woman question
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1891 | trusted |  | ok |
| Genre | writing on the woman question | trusted | printed | audit: confirm |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | withheld |  | edited / compiled / anthology |
| Author nationality | American | withheld |  | edited / compiled / anthology |
| Author occupation | novelist | withheld |  | edited / compiled / anthology |

```text
Her husband, an able lawyer, in whose office she studied and worked, died two years ago, in 1888. He had a large clientage. After his death, Mrs. Kilgore was requested to take charge of his cases in all but one instance. She is the attorney for Harmon Lodge, I.O.O.F., and the Relief Mining and Milling Company. Several times she has been appointed master and examiner by the courts.

A special correspondent of the Chicago Daily Tribune, in its issue of April 5, 1890, speaking of Mrs. Kilgore's efforts and successes concludes with : She has several interesting children and a delightful home, neither her struggle for woman's rights nor her devotion to her professional concerns having interferred with her domestic duties nor estranged her from the hearth." This reminds us of many interesting cases of motherly care and devotion on the part of women practitioners, two of which we cannot refrain from mentioning. One is in regard to Ohio's first woman lawyer, Annie Cronise Lutes, of Tiffin, who was admitted to practice before the courts of that State in April, 1873. Her sister, Florence Cronise, was admitted in September of the same year.

These two sisters, since their admission, have pursued the steady, straight practice of law without deviation. For several years they were law partners. In 1880, Mrs. Lutes and her husband, who had been fellow students in the same office, and were admitted to the bar at the same time, formed a partnership. (This left Miss Florence to practice alone, …
```

---

## 76. `RSLEWB#019` — 1891-1910, politics

**Julia Ward Howe and the woman suffrage movement : a selection from her speeches and essays** — Julia Ward Howe; catalog year 1910; position 931,671 in the stream.

```
Context:
Date: 1910
Genre: writing on the woman question
Audience: adult
Author occupation: suffragist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1910 | trusted | printed | death_year |
| Genre | writing on the woman question | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality | American | trusted |  |  |
| Author occupation | suffragist | trusted | printed |  |

```text
We must not work at great undertakings, expecting to see their success bloom out like flowers after a summer rain. Such success we may not [230] see at all, but we are bound to believe in it, because truth must succeed. We are bound to believe, too, in honest work, because truth cannot be served by falsehood. Believing in these things, we are justified in taking courage; and let me here suggest that the belief so much insisted upon in the New Testament is a belief in these very things- the power of truth, the power of honesty, rather than a literal acceptance of statements in metaphysics, or history. This is the saving faith, which it is shameful not to have. Having it, we can work on resolutely, even though the heathen world around us should furiously rage, and the people, alas!

imagine a vain thing. • I wish that we may begin these sittings having "a spirit of power within," rest[231] ing in a hope strong enough to uplift the world, and with a patient and sweet determination to work out the problem of our own salvation, and to let our work crown us, not our pretension or ambition. The illusions which make a small human creature great in his own eyes, which lead him to labor principally to assert that greatness, are not for us. Neither do we covet the cowardice of spirit which should make us mean and pitiful in our own eyes. The courage of the apostles, the meekness of the saints, are not like them, and as it costs no more to aim at the best things than at the poorest, let  …
```

---

## 77. `HN3G5X#017` — 1891-1910, religion

**My mother's Bible; a memorial volume of addresses for the home** — Goodell, Charles L.; catalog year 1891; position 115,000 in the stream.

```
Context:
Date: 1891
Genre: religious writing
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1891 | trusted | printed | ok |
| Genre | religious writing | trusted | printed | audit: broad label kept |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Let it be character if it suits you better. Have you ever thought how precious a thing it is, and how easily lost? St. Peter's was years in building, and exercised the brain and brawn of the wisest and most skilful men; but a torch in the hand of a child would accomplish its destruction in an hour. It takes a lifetime to weave a noble character; but if the shuttle halts but once, it mars its beauty forever.

One leak, and the vessel sinks. One stab, and the life flows out. One speck upon the fair exterior is taken as the index of the corruption working within. Keep constant guard, challenge every passing thought.

Add together these physical, intellectual, and spiritual forces, and the sum is thyself. Created with such wonderful powers, with thoughts that outleap the sun, with a mind that shackles all the universe into iron traces, with a soul which mirrors God, and is the arena where contend forces which angels do not ken, - with all these things our own, how shall we live to repay good interest on such a mighty investment? Shall I sell myself for gold, or hide away in selfish pleasure? Shall I spend my strength as a trickster, and sport with pride the cap and bells of my shame? Shall we thus "play the fools with time, and the spirits of the wise sit in the clouds and mock us" Know, then, thyself so well that thou wilt know thy powers, thy mission, and thy destiny.

This knowledge will bring men to a second characteristic of true manhood - self-respect. Every man ought to li …
```

---

## 78. `HNHXYN#035` — 1891-1910, scientific & technical treatise

**An introduction to psychology, based on the author's Handbook of psychology** — John Clark Murray; catalog year 1904; position 859,587 in the stream.

```
Context:
Date: 1904
Genre: scientific, technical, or medical treatise
Audience: adult
Author gender: male
Author occupation: philosopher
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1904 | trusted | printed | ok |
| Genre | scientific, technical, or medical treatise | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | British | trusted |  |  |
| Author occupation | philosopher | trusted | printed |  |

```text
Thus to a landsman's eye at sea distant bodies seem unusually small because, owing to the absence of intervening objects, they seem nearer than they really are. Probably it is for this reason also that objects at the foot of a perpendicular height, when seen from the top, appear of diminished size. On the other hand, it has long been observed that the moon on the horizon looks as if it were of larger diameter than when it has risen high into the heavens. The difference, indeed, seems to depend in some measure on the state of the atmosphere;¹ but it disappears to a large extent if the horizontal moon is viewed through a tube which cuts off intervening objects. The adjustment of the eyes to different distances also 1 Helmholtz's Physiologische Optik, pp. 630-631. affects the visible magnitude. Thus, when looking out at a window with the eyes adjusted to a remote point on a landscape, if a fly crawl across the pane, it is apt to appear for the moment as a large black bird flying across the distant scene to which the eyes are directed.

The illusion is aided by the fact that the line of slow near motion and the line of distant rapid motion will of course subtend the same angle. It is a curious and significant circumstance that such illusions of magnitude, caused by the projection of objects to a remote point, affect even after-images, that is, the retinal impressions which persist after their exciting cause has been withdrawn. The images even undergo the distortions of shape that …
```

---

## 79. `32044107302978#001` — 1891-1910, scientific & technical treatise

**The Blattariae of Australia and Polynesia. Supplementary and additional descriptions and notes** — Tepper, John Gottlieb Otto.; catalog year 1893; position 1,001,691 in the stream.

```
Context:
Date: 1893
Genre: scientific, technical, or medical treatise
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1893 | trusted | printed | ok |
| Genre | scientific, technical, or medical treatise | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Brunner van Wattenwyl (Nouveau Systeme des Blattaires, 1865), the highest authority on the suborder, describes 378 species in 56 genera, distributed all over the world, many of which occur in two or more continents, but only two species are wholly cosmopolitan, viz., Periplaneta orientalis and P. ame'ricana. The following table will give a general idea of their distribution as known at the date of Brunner’s work :Tots-10f Endemic Species com. S cies S cies montot'wo or Pe ' pe ' more regions. Europe 18 14 4 Asia and Malay Archipelago 89 62 17 Africa, Madagascar, &c. 72 59 13 North America, Mexico, W. India 52 41 11 South and Central America 141 129 12 Australia, New Zealand, and Polynesia . . . . . . 48 38 10 Habitat unknown 7 --- —— The number of endemic species is 343, and 35 are of wide distribution out of the total of 378. In Walker’s British Museum Catalogue (1868) and the Supplement (1869) a much larger number is recorded, but owing to duplication of names, and absence of appreciation of some of the most essential characters, great confusion has resulted, and many of his species are quite uncertain. Since his time some additions have been made by Saussure, Sta], and Bormans, comprising a moderate number of Australian forms (chieﬂy from the eastern colonies and islands).

Of the later publications of Saussure, recorded by Walker, or of those of the two other writers I have not been able to obtain sight, but expect to get copies in the course of the year, when possible co …
```

---

## 80. `32044020561650#025` — 1891-1910, unassigned

**The Klondike official guide : Canada's great gold field : the Yukon district** — William Ogilvie; catalog year 1898; position 845,721 in the stream.

```
Context:
Date: 1898
Audience: adult
Author gender: male
Author nationality: Canadian
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author nationality: Canadian
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1898 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | Canadian | trusted | printed |  |
| Author occupation | surveyor | trusted |  |  |

```text
This, of course, those who go mining will soon ascertain for themselves and also quickly learn the best way to get over these difficulties. Hillside prospecting has been resorted to already there and some fair claims found. This is conducted on the same principles as gulch prospecting, with the difference that there is much less depth of dirt on the hillside as a rule than in the bottom of a gulch. It is well to bear in mind that hillside claims are inconvenient to work; the water has either to be brought down along the hillside from a high level on the creek, which may necessitate a very long ditch. The working of them will be sure to conflict with the working of the gulch claims, and their location until after the gulch or creek claims are worked out is not desirable. . Quartz prospecting has been prosecuted to a very limited extent in that country, but that little has revealed that there are a great many lodes of low grade gold-bearing rock there, some of it too low to be considered at all in connection with milling for some time to come. Time, no doubt, will develop improved means and methods of meeting and combating the peculiar conditions existing there, and rendering profitable the most of this rock.

The hillsides, for a height of about 1,000 feet above water level, are thickly covered with an undergrowth of scrub and moss. This practically precludes attempts at prospecting for quartz except in a few isolated spots. The mountain tops themselves, or the crests of the r …
```

---

## 81. `HN1X1H#008` — 1891-1910, unassigned

**The frigate Constitution; the central figure of the Navy under sail** — Hollis, Ira N.; catalog year 1900; position 967,176 in the stream.

```
Context:
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1900 | trusted |  | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Peace presents amounted to $60,000. We further agreed upon an annuity of $21,600 in naval stores. Two items for the first two years were 1000 barrels of powder and 2000 bomb-shells, enough to have tempted the Algerians to ask for an increase in their annuity. Another item was introduced through our failure to pay promptly. The Dey became very wroth over the unavoidable delay in getting our bills cashed abroad, and the agents, fearing the loss of the treaty, promised him the additional gift of a fine frigate. This cost us nearly $100,000.

In the course of time the whole miserable business was completed, however, and the work on our new frigates was stopped in accordance with the act of Congress. The treaty with Morocco was renewed at the same time, at an expense of $25,000 paid down without further tribute. As a sequel to the above, we have the President's recommendation to Congress in 1797, "The Dey of Algiers has manifested a predilection for American-built vessels," and he "will repay the whole expense of building. The expense of navigating them to Algiers may perhaps be compensated by the freight of the stores with which they may be loaded on account of our stipulations by treaty with the Dey." The whole question of a navy was once more debated in Congress. A report from the Secretary of War showed that the frigates were in various stages of completion, and that all of them could be gotten ready for sea by the end of the year 1796.

The sum of $688,888 had been provided o …
```

---

## 82. `32044009785841#024` — 1911-1930, essays & oratory

**Scholarship and service; the policies and ideals of a national university in a modern democracy** — Nicholas Murray Butler; catalog year 1921; position 1,032,887 in the stream.

```
Context:
Date: 1917
Genre: speeches
Audience: adult
Author gender: male
Author occupation: diplomatist
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author occupation: diplomatist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1917 | trusted | printed | SFT voice year |
| Genre | speeches | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | SFT v2 |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted |  |  |
| Author occupation | diplomatist | trusted | printed |  |

```text
If the family be weakened in respect of its moral and spiritual basis, or if the church be neglectful of its obligation to offer systematic, continuous, and convincing religious instruction to the young who are within its sphere of influence, there can be no hope for a Christian education or for the powerful perpetuation of the Christian faith in the minds and lives of the next generation and those immediately to follow. We are trustees of a great inheritance. If we abuse or neglect that trust we are responsible before Almighty God for the infinite damage that will be done in the life of individuals and of nations. The contacts and associations of civilized men are many and various. The two contacts and associations that have been most lasting and most influential are those which constitute the state and the church. The state is the expression of man's ability to cooperate with his fellows in establishing law, in preserving order, and, as the generations pass, in protecting the opportunity of each individual to achieve and to enjoy liberty. The church is the expression of man's desire to co-operate in worship of the object of his faith.

Both state and church have a long and familiar history, and there is no need to recount any part of it here. Of the other contacts and associations of men, none is likely to be considered more important than that which has for its purpose the conservation, the advancement, and the dissemination of knowledge, together with the pursuit of truth …
```

---

## 83. `32044105560429#007` — 1911-1930, fiction

**Per Hallström: selected short stories** — Hallström, Per; catalog year 1922; position 801,939 in the stream.

```
Context:
Date: 1922
Author nationality: Swedish
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1922 | trusted | printed | ok |
| Genre | short stories | trusted |  | audit: confirm |
| Audience | adult | trusted |  | unresolved juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | Swedish | trusted | printed |  |
| Author occupation | translator and chemist | trusted |  |  |

```text
This is the tale as it painted itself to Raymond in the waking visions of the night, ere he had lived many years as a hermit, the tale as it burned on the not yet extinguished pyre of suffering, with the color of roses caught by flame, with an odor of incense and black earth, with a sound of weeping and deep, panting words, and behind it all the steel-blue cold and the starspangled spaces of heaven. It is also the tale of a woman. Carneola was her name, and the glance of her eyes had in it something of dark butterflies flitting over colored joy; her lips, when she ceased to speak, never closed entirely, but quivered as over some word held back, a word that would have turned laughter into weeping; her slender hands she was wont to keep folded and at rest, and they shone bluish white against the purple velvet on her bosom. She wore a dress with the underslip fitting close to her finely curved neck, though such was no longer the custom; the outer part left her sides free, with the graceful lines of waist and hips, and was caught over her breast by a brooch with a red stone in it, which sparkled in the light like a drop of blood from the Holy Grail. Over her head she wore a dark kerchief, striped with gold, glistening where the coiled hair raised its arch, and stealing away in folds close to her cheek. Round about her shone and smiled the sunniest mirth of the little kingdom of Majorca-mirth that stared idly at the blue heavens through trees whose leafy tops seemed still to bear  …
```

---

## 84. `32044029200128#152` — 1911-1930, government

**Soldiers' adjusted compensation: hearings before the Committee on Ways and Means ... on several bills providing beneficial legislation for soldiers and sailors in the World War** — United States.; catalog year 1920; position 472,504 in the stream.

```
Context:
Date: 1920
Genre: government document
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1920 | trusted | printed | ok |
| Genre | government document | trusted | printed | audit: broad label kept |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
No one recognizes better than we the debt owed to ex-service men and women by the Government. We feel that no matter how large a bonus was presented to the ex-soldier, sailor, and marine, it would reduce by very little the debt of the nation to those men and women who served in the Army, Navy, or Marine Corps. Furthermore, there is something unsavory about any demand for cash or bonds, if the idea is one of compensation for services. The services rendered by the military forces during the war were rendered, not for the financial benefit that might be derived by the members thereof, but because of a patriotic appreciation of duty to our country. We object to any endeavor to place a money value on our patriotism. We were glad to have the privilege of rendering what service we were able to give and we do not approve of the spirit which induces our organization to go to Congress and endeavor to force from the Government a gift of $1,900,000,000, or whatever the cost of your proposed bonus bill will amount to. Everyone agrees that the Nation can not afford any such extravagant undertaking as this $50 per month of service bill would amount to. It is agreed that we can not have industrial peace in this country so long as the tremendous war expenditures of the Government continue, and for an organization which is organized "to inculcate a sense of individual obligation to the community, State, and Nation; to promote peace and good will on earth" (to mention only two of the avowed pur …
```

---

## 85. `HX4Y46#028` — 1911-1930, history

**The pathbreakers from river to ocean; the story of the great West from the time of Coronado to the present** — Grace Raymond Hebard; catalog year 1911; position 654,443 in the stream.

```
Context:
Date: 1911
Genre: history
Author nationality: American
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1911 | trusted | printed | ok |
| Genre | history | trusted | printed | audit: confirm |
| Audience |  | withheld |  | auditor unsure over rule adult (user ruling 2026-12-31) |
| Author gender | female | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | historian | trusted |  |  |

```text
When, besides all this, we remember that the Indians stole his stock, killed his drivers, and burned his stations we can readily understand why Ben failed to get rich and why he was glad to sell out to the Wells, Fargo Company in 1866. The rival stage line that aroused Ben to that frenzied race which cost him twenty thousand dollars was owned by Russell, Majors, and Waddell, the great freighting firm. They ran from Leavenworth, Kansas, to Salt Lake City by way of Denver and thence northwest over the trail mapped by Fremont in 1843. Over this route Majors drove from Salt Lake to Leavenworth, a distance of 1,200 miles, in ten days.

A record which was a nightmare to Holladay till he beat it. The Pony Express. Even the stages were not swift enough to suit those who were awaiting letters. To satisfy them the Pony Express was instituted to carry letters only. There is no more picturesque achievement of the plains than the operations of the Pony Express, carrying letters from Independ- ence to Sacramento, a distance of 1,950 miles. "Never before or since has mail been carried so fast, so far, and so long merely by horse power."

1 The Pony Express was in operation for about two years after April, 1860, during which time all letters between the Missouri and the Pacific were carried in SOUTH END OF GREAT SALT LAKE The Pony Express men used to ride between the mountain and the lake. small leather bags attached to the saddles of the daring riders. This fast mail service went over the o …
```

---

## 86. `HNSIDK#011` — 1911-1930, instruction

**Federal income taxes for 1922** — Standard Statistics Company.; catalog year 1921; position 159,009 in the stream.

```
Context:
Genre: practical guide
```
Model G prints:
```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1921 | trusted |  | ok |
| Genre | practical guide | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
RATES OF NORMAL TAX ON INDIVIDUALS There shall be levied, collected and paid for each taxable year upon the net income of every individual a normal tax of 8 per centum of the amount of the net income in excess of the credits (50), except that in the case of a citizen or resident of the United States the rate upon the first $4,000 of such excess amount shall be 4 per centum. The lower rate on the first $4,000 applies to each separate individual, whether married or unmarried, and should not be confused with the joint exemption granted married persons. CREDITS AGAINST NET INCOME OF INDIVIDUALS For the purpose of the normal tax there are allowed the following credits against the amount of net income: (1) The amount received as dividends (a) from a domestic corporation other than a domestic corporation deriving income from United States possessions and other than a corporation' organized under the "China Trade Act, 1922," or (b) from a foreign corporation when it is shown to the satisfaction of the Commissioner that more than 50 per centum of the gross income of such foreign corporation for the three-year period ending with the close of its taxable year preceding the declaration of such dividends (or for such part of such period as the corporation has been in existence) was derived from sources within the United States; (Accordingly, dividends must be included as gross income, but they may be deducted as a credit in computing the normal tax.) (2) The amount received as interest up …
```

---

## 87. `TZ189T#206` — 1911-1930, instruction

**Minnesota biographies, 1655-1912** — Warren Upham; catalog year 1912; position 850,633 in the stream.

```
Context:
Date: 1912
Genre: reference work
Audience: adult
Author nationality: American
Author occupation: botanist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1912 | trusted | printed | ok |
| Genre | reference work | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted |  |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | botanist | trusted | printed |  |

```text
Paul, Oct. 31, 1905. He came to Minnesota in 1861, and became principal of schools at St. Peter. In 1862-3 he served in the Ninth Minnesota Regt. against the Indians. He studied law, and was admitted to the bar in 1868; was private secretary to Governor Austin, 1870-4; and from 1873 to 1887 was insurance commissioner of the state. In 1887-9 he was governor of Minnesota. From 1899 to 1905 he was a state senator, and after 1900 was postmaster of St.

Paul, where he has engaged since 1886 in printing and publishing business; was a representative in the legislature in 1897; was assistant adjutant general of U. S. Volunteers, with rank of captain, in the Spanish American war, 1898. [24; 30.] MCGLAUFLIN, EUGENE O., b. in Anoka, Minn., Nov. 20, 1856; owned a sash and door factory there, 1887-95; later removed to Hoquiam, Wash. [43*.] MCGLAUFLIN, JAMES M., b. in Washington county, Maine; settled in Anoka, Minn., in 1854; engaged in milling, farming, blacksmithing, and hotel business. [31.] MCGLAUFLIN, WILLIAM HENRY, Universalist clergyman, b. in Charlotte, Me., Oct. 2, 1856; was graduated in theology at St.

Lawrence University, N. Y., 1882; came to Minnesota in 1887, and was pastor in Rochester, 1887-91, and Minneapolis, 1904-7; general superintendent, since 1907, of the Universalist Church of America. [17; 24.] MCGOLRICK, JAMES, R. C. bishop, b. in Tipperary, Ireland, in 1841; came to the United States in 1867 as assistant pastor of the Cathedral, St. Paul, Minn.; was pastor in Min …
```

---

## 88. `32044078456639#049` — 1911-1930, law

**Porto Rico federal reports** — United States.; catalog year 1924; position 401,070 in the stream.

```
Context:
Date: 1924
Genre: law reports
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1924 | trusted | printed | serial_rights_date |
| Genre | law reports | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
A demurrer admits facts well pleaded. If, therefore, the petition is good upon its face, the demurrers must be overruled; otherwise, sustained. The first ground is that the petition does not aver the business of the firm, and fails to show but what it is of a class that cannot be adjudged involuntary bankrupts. A petition in involuntary bankruptcy properly should show the alleged bankrupt's business, or that he does not fall within the classes excepted from its operation. It must describe his business sufficiently to show that he is subject to be adjudged an involuntary bankrupt. Bradenburg, Bankr. pp. 87, 298; Collier, Bankr. p. 49. It is true the petition fails to aver in so many words that they are merchants, but does aver that they are partners trading under the firm name of Sobrinos de Armas. A "trader" is defined as one who makes it his business to buy merchandise or goods and chattels, and sell the same again for the purpose of making a profit; and a person of this class is not within the excepted class. Moreover, the petition avers that they applied for a "suspension of payments" under the local law, and only a merchant could do so.

This objection is not, therefore, well founded. The next one is that the petitioners aver they have provable claims in excess of credits in a sum of more than $500. It is urged that this is a statement of a legal conclusion merely. Facts, and not legal conclusions, must be alleged. It is not sufficient to aver that the petitioner has a "p …
```

---

## 89. `32044103164422#105` — 1911-1930, law

**The essentials of international public law** — Hershey, Amos Shartle; catalog year 1918; position 1,072,871 in the stream.

```
Context:
Date: 1918
Genre: legal writing
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1918 | trusted | printed | ok |
| Genre | legal writing | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
A request for his recall may be made or, if his conduct be extremely reprehensible, he may be dismissed, or even, should necessity require it, be temporarily imprisoned or conducted to the frontier. A public minister cannot be compelled to give evidence or to act as a witness in a lawsuit or criminal trial, though he may, with the consent of his Government, waive this privilege." He Baker's ed.), 337-338 n. The ordinary alien is also in a sense inviolable, i.e., as entitled to the protection of the ordinary law and the courts; but the diplomatic agent is inviolable in a special sense. 34 These immunities are closely connected, and partly identical with inviolability, of which they seem to be a consequence and from which they cannot be completely separated. 35 This is well shown by Beling, Die strafrechtliche Bedeutung der Exterritorialität (1896), §§ 4-6. 36 This includes freedom from police jurisdiction as well, but public ministers are expected to observe local police or municipal regulations relating to sanitation, fire protection, license taxes for hunting, etc. In case of failure to comply with such regulations, complaint may be made to their own Government.

On Police Regulations, see especially 4 Moore, Digest, § 669; and 2 P.-Fodéré, Cours, 112-116; 3 Ibid., Traité, Nos. 1427 ff. 37 This privilege was waived by Señor Comancho, Minister from Venezuela, who was present at the assassination of President Garfield in 1880. Acting upon instructions from his Government, he g …
```

---

## 90. `32044010266583#065` — 1911-1930, life writing & travel

**Scott's last expedition : vol. I being the journals of Captain R. F. Scott, R. N., C. V. O. : vol II being the reports of the journeys and the scientific work undertaken by Dr. E. A. Wilson and the surviving members of the expedition** — Robert Falcon Scott; catalog year 1912; position 666,460 in the stream.

```
Context:
Date: 1912
Genre: travel writing
Audience: adult
Author gender: male
Author occupation: explorer and naval officer
```
Model G prints:
```
Context:
Audience: adult
Author gender: male
Author occupation: explorer and naval officer
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1912 | trusted | printed | death_year |
| Genre | travel writing | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | British | trusted |  |  |
| Author occupation | explorer and naval officer | trusted | printed |  |

```text
C. S. Wright was in command, as he was a skilled navigator. The mules and their leaders were as follows: E. W. Nelson, leading Khan Sahib; T. Gran, leading Lal Khan; W. Lashly, leading Pyaree; T. Crean, leading Rani; T. Williamson, leading Gulab; P. Keohane, leading Begum; F. J. Hooper, leading Abdullah. Wright was in command and went ahead, setting the course and standing by to give any help he could.

The mules' weights up to Corner Camp would not exceed 500 lbs. This was because of the deep and bad surface usually occurring over this area. The tents were under Wright and Nelson. It was proposed to march twelve geographical miles every night, but, as their progress was uncertain, the question of this distance was left entirely to Wright's judgment. Pyaree started lame, but within a few days had lost any slight trouble which she had. Gulab had proved that he would chafe easily with the breast harness, and in his case a collar was taken as well.

Their first day they did twelve miles, camping about six miles to the S.E. of Safety Camp. Where the sea ice joined the Barrier there was a wide tide-crack, and Khan Sahib unluckily fell partially into this; he was a very quiet animal, and with the aid of an Alpine rope and hauling on his forelegs they got him up and over on to the surface. The next day they made good another twelve miles over a slightly worse surface, camping within six miles of Corner Camp. Owing to the dogs' experience in the earlier part of the year, we THE RAMP  …
```

---

## 91. `HXHE6A#058` — 1911-1930, periodical

**Transactions of the Canadian Society of Civil Engineers** — Canadian Society of Civil Engineers.; catalog year 1916; position 985,543 in the stream.

```
Context:
Date: 1916
Genre: periodical
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1916 | trusted | printed | serial_enumcron |
| Genre | periodical | trusted | printed | audit: broad label kept |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
100 sieve. : Material retained on " screen. Sand and gravel mixed in various proportions. Gravel Aggregate : Numerous mechanical analysis were made of samples from test pits on several deposits along the aqueduct right-of-way.

Some of these are given in the following table:- TABLE 2. MECHANICAL ANALYSIS OF VARIOUS NATURAL DEPOSITS. Oversize in Reference No. Sample from lbs. per 100 lbs. held on 1½ in.

Screens Percentage by Weight Passing Screens No. 1½ in. 1 in. 3/4 in. ½ in. ¼/4 in.

screen) is also found in excess in most of the deposits. The sands as shown in the above examples are coarse but each deposit usually contains or has adjacent to it quantities of fine sands. The grading of the sands varied as may be gathered from the following examples in Table 3. TABLE 3.

MECHANICAL ANALYSIS OF VARIOUS SAND SAMPLES. Sand No. Sample from % in. No 10 No.

100.0 98.3 21.6 165 12 Pit 2, S. E. 4 (fine) do. 100.0 94.5 87.8 78.5 Government Pit Wye Fine Sand For purpose of preliminary study of the grading of material that could be obtained by screening, use was made of "Fuller's Curves for Maximum Density" (See Plate 39). The formula used for drawing them is given in "Taylor and Thompson's Concrete Plain and Reinforced," and is based on very extended experiments carried on by Messrs. Fuller and Thompson for the Aqueduct Commission (which preceded the Board of Water Supply) of New York City. The curves as drawn include the cement, but this may be disregarded in preliminary studies.

 …
```

---

## 92. `HXHHCY#002` — 1911-1930, periodical

**Proceedings of the annual convention** — Missouri Electric, Gas, Street Railway + Water Works Assoc.; catalog year 1913; position 506,585 in the stream.

```
Context:
Genre: periodical
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1913 | trusted |  | serial_enumcron |
| Genre | periodical | trusted | printed | audit: broad label kept |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
I think it should be the duty of the incoming officers to see that the program is so arranged for the next meeting that we will have papers and discussions along those lines. MR. CUNNINGHAM: I second the motion. MR. H. SPOEHRER: I rather think it is the custom to have a committee appointed to pass on the President's report. MR. MURRAY: The chairman made some recommendations about membership, and I think it is a shame that we have not received any membership applications for the last twelve months. We can't make a success of this meeting unless we do stand shoulder to shoulder and front to front and try to induce those outside to take an interest in our Association, to become members, and I think it is right and proper that there should be a committee appointed at this time to work along that line for the next twelve months and see how many applications you can bring in here, and then put it up to the program committee to bring about a program that would cover all branches of membership.

I think it is the important thing to take up right at this time. Motion carried. THE CHAIRMAN: I will appoint on that committee Mr. H. Spoehrer, Mr. R. J. Irvine and Mr. F. E. Murray. MR. SPOEHRER: I think the Association should feel gratified that as competent a man as Professor Shaw has been appointed as a member of_the Utility Commission; in fact, the personel as a whole, but particularly Professor Shaw, who has been so active in the Association work.

I think it would be entirely proper t …
```

---

## 93. `HXDLQ8#011` — 1911-1930, poetry & drama

**Hail the conquering hero! A comedy in three acts** — Rowell, Adelaide Corinne; catalog year 1921; position 876,103 in the stream.

```
Context:
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1921 | trusted |  | ok |
| Genre | drama | trusted |  | audit: confirm |
| Audience |  | withheld |  | unresolved juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
But you'll have to lend me the money. UNCLE D. (his hand in his pocket). I see now why the boys don't care to match with you. CARYL (laughing). But I always give their old money back. (On the extreme edge of the wings dark figures are seen gathering.) UNCLE D. (handing her a coin).

You say you always win? CARYL (quickly). With boys. I've never tried with uncles before. UNCLE D. Oh, I see. Ready? CARYL.

Yes, sir. (They match and UNCLE DAVID laughs out, CARYL joining in good-naturedly. One feels that CARYL calculates that all hopes for the ring are not lost even though it be now in the hands of her uncle.) You win! UNCLE D. Let's make it best two out of three.

(A dark figure steals up close behind them, but they are so engrossed they notice nothing.) CARYL (firmly). No, sir! It's settled. UNCLE D. You are a good little sport, Caryl.

CARYL. I have to be to keep up with Guy and Richard. (The dark figure makes a noiseless dash for UNCLE DAVID, slips the noose over his head, while other dark figures leap forth to aid him in overcoming the struggling man. CARYL, who has by now forgotten all about the part she was to play that evening, screams out in surprise and alarm. Instantly people come running from all sides: the girls from the wings, MRS. GREENWOOD, the BARON and the GENERAL from the house. RICHARD turns upon Caryl furiously.)RICHARD.

Shut up, you little idiot! CARYL (in a panic). But that's not the RICHARD (hissing). Keep your mouth shut, I say! CARYL.

But Richard RICHA …
```

---

## 94. `HXDL78#016` — 1911-1930, poetry & drama

**A bachelor's romance; an original play in four acts** — Martha Morton; catalog year 1912; position 497,174 in the stream.

```
Context:
Date: 1912
Genre: drama
Author occupation: dramatist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1912 | trusted | printed | ok |
| Genre | drama | trusted | printed | label passed spot-check |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | female | trusted |  |  |
| Author nationality | American | trusted |  |  |
| Author occupation | dramatist | trusted | printed |  |

```text
DAVID. (C.) (grabbing GERALD) The man of her choice-isGERALD. (L. C.) YourselfDAVID. (solemnly) I don't believe you- (GERALD throws up his hands in comic despair and goes to HARRIET L.) MULBERRY. Mr. Holmes (at pump) wouldn't it be a good plan to go and ask the young lady? DAVID. (quickly) A very good plan-thank you -Mulberry-I think I'll- Where is she?

(makes a dash after SYLVIA L., on a run over the bridge) MULBERRY. Over there in the daisy-fields saying -he loves me, he loves me not, etc. CLEMANTINA. Well, who would have thought it. MARTIN. (R.) (to CLEM.) I knew it all the time HELEN. (R. C.) What could I have been thinking ofSAVAGE. (R. of HELEN) Of meMULBERRY. (on, bridge L.) "Here they arethey are coming.

DAVID. (comes over bridge drawing SYLVIA after him-brings her to center) (SYLVIA flies to HELEN who embraces her) (in a dazed condition) Miss Clemantina-I-I was the man-I was looking for (SYLVIA embraces MISS CLEM.) (David grasps GERALD's hands) I— (then exit to MARTIN) MARTIN. (on balcony) Mr. David-DAVID. (grasps his hands, then looks at his watch) I-I must be in town to-night. (SYLVIA exits into house R.) Good-bye- God bless you all -I-I'm a happy man-Sylvia!

(SYLVIA rushes out, hat on and comes to B. of DAVID) Where are you going? SYLVIA. (R. C.) With you. DAVID. (L. C.) You can't go with me (SYLVIA recoils with a little cry) GERALD.

(L.) Don't you see David— (whispers to him) DAVID. (c. to SYLVIA) I have so much to doand I won't have time to come here again-w …
```

---

## 95. `HNV8GB#032` — 1911-1930, politics

**A rational banking system; a comprehensive study of the advantages of the branch bank system** — Eckardt, H. M. P.; catalog year 1911; position 1,003,588 in the stream.

```
Context:
Date: 1911
Genre: political economy
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1911 | trusted | printed | ok |
| Genre | political economy | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Without the prior lien, and without other special security, it is altogether likely that some of the strongest banks would relinquish the right of issue rather than join in a general guaranty of all notes issued." HOW THE BANK NOTES SHOULD BE SECURED There seems to be a strong feeling in the United States against conferring upon the note issues of the national banks, in the event of asset currency being inaugurated, a priority over the other evidences of debt issued by the banks. It is thought that if it were done the position of the depositors would be weakened. Judging from the tenor of schemes previously proposed it seems likely that the note emissions of national banks would be guaranteed or protected by means of an annual tax laid upon the general issue. Thus each bank would pay to Government an annual tax of a fraction of 1 per cent. upon its circulation, the proceeds of the tax forming the redemption or guaranty fund to care for the issues of insolvent banks. Then the notes would rank equally with the deposits and would share equally with them in dividends paid to creditors. Of course, in principle, an arrangement of this kind is identical with the vicious schemes of mutual guaranty of deposits which have been so generally and so justly condemned.

Honest and able bankers are levied upon to pay the losses incurred through the operations of the dishonest and incapable. But as the payments and liability of each bank would be limited to perhaps per cent. per year on its o …
```

---

## 96. `32044081793820#013` — 1911-1930, religion

**The Roman Catholic hierarchy : the deadliest menace to American liberties and Christian civilization** — Watson, Thomas E.; catalog year 1915; position 458,121 in the stream.

```
Context:
Genre: religious writing
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1915 | withheld |  | later edition on title page |
| Genre | religious writing | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Devout kisses were implanted on these images by the pagans; and not only did the Druids kiss the toe of the High Priest, a thousand years before Christ, but the Roman pagans borrowed it from the Greeks, who had borrowed it from the Assyrians. This worship with the lips is seen in the Mohammedan, who kisses the Holy Stone at Mecca; and it goes back to the worship of Baal, whose priests kissed their idols with great fervor and regularity. Cicero tells us there was an image of Hercules at Agrigentum, whose chin was worn by the kissing of the faithful worshippers of this god of strength. At Rome, the traveller is shown what is said to be a statue of Peter: the big toe is much worn by centuries of kissing; but the lower half of this renowned piece of statuary is the Roman embodiment of their god, Jupiter; and the Christian lips which now reverently embrace that old toe, are merely continuing the practice of the Roman pagans who had been kissing it hundreds of years before Christ was born. But do the Romanists actually worship their images?

Ever since the Council of Nice, (year 787) images have been adored. It was, however, the Council of Trent which commanded this form of idolatry. Here is the passage: "The images of Christ, of the Virgin Mary, and of other saints, shall be had, consecrated, retained, and duly worshipped, by kissing them, and with uncovered head, bowing down before them, and their relics." Jehovah says: "Thou shalt not make unto thee any graven image.

Thou shalt …
```

---

## 97. `HWRQW7#027` — 1911-1930, religion

**Second report of the Joint Commission on the Book of Common Prayer appointed by the General convention of 1913** — Episcopal Church.; catalog year 1919; position 236,992 in the stream.

```
Context:
Genre: religious writing
Audience: adult
```
Model G prints:
```
Context:
Audience: adult
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1919 | trusted |  | ok |
| Genre | religious writing | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender |  | none |  |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
Amen. Then shall he add: O magnify the Lord with me; Answer: And let us exalt his Name together. ¶Then, all standing up, shall be said: Bishop. O give thanks unto the God of Heaven; Answer. For his mercy endureth for ever. Bishop. O give thanks unto the Lord of Lords; Answer. For his mercy endureth for ever.. ¶Then shall be sung or said the Hymn called Magnificat, as followeth: Magnificat.

St. Luke i. M Y soul doth magnify the Lord: and my spirit hath rejoiced in God Saviour. my For he hath regarded: the lowliness of his handmaiden.

For behold, from henceforth: all generations shall call me blessed. For he that is mighty hath magnified me: and holy is his Name. And his mercy is on them that fear him: throughout all generations. He hath showed strength with his arm: he hath scattered the proud in the imagination of their hearts. He hath put down the mighty from their seat: and hath exalted the humble and meek. He hath filled the hungry with good things: and the rich he hath sent empty away.

He remembering his mercy hath holpen his servant Israel: as he promised to our forefathers, Abraham and his seed, for ever. Glory be to the Father, and to the Son: and to the Holy Ghost; As it was in the beginning, is now, and ever shall be: world without end. Amen. ¶If there be a Communion the Collect, Epistle, and Gospel shall be as follows:[216] The Collect. O LORD, without whom our labor is but lost; We humbly beseech thee to prosper all works in thy Church undertaken according to th …
```

---

## 98. `32044106443724#024` — 1911-1930, scientific & technical treatise

**The germ-cell cycle in animals** — Robert William Hegner; catalog year 1914; position 906,515 in the stream.

```
Context:
Genre: scientific, technical, or medical treatise
Audience: adult
Author gender: male
Author nationality: American
Author occupation: botanist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1914 | trusted |  | ok |
| Genre | scientific, technical, or medical treatise | trusted | printed | audit: confirm |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted | printed |  |
| Author occupation | botanist | trusted | printed |  |

```text
He also finds these cells in both fertilized and unfertilized eggs, not as Petrunkewitsch states only in the latter. The investigations of Silvestri (1906, 1908) on parasitic Hymenoptera are of particular interest, since in both the polyembryonic species and those whose eggs produce a single individual, the keimbahndeterminant is considered by him to represent a plasmosome which escapes from the germinal vesicle. Silvestri (1906, 1908) has described the embryonic development of both monembryonic and polyembryonic hymenopterous parasites. Of the former Encyrtus aphidivorus and Oöphthora semblidis were studied; in both species the series of events were found to be similar. The egg at the time of deposition is elongated and irregularly oval in shape (Fig. 44, A); it contains a germinal vesicle (A) in the anterior region and a deeply staining body near the posterior end which is called by Silvestri the “nucleolo" (N) and is stated to be derived from the nucleolus of the oöcyte nucleus. The eggs may develop parthenogenetically or after fertilization; the unfertilized eggs produce males, whereas the fertilized eggs develop into females. In either case two polar bodies are produced; these disintegrate later.

The cleavage nucleus produces by a series L of divisions a number of nuclei which migrate to the periphery, as is the rule in insect development. The "nucleolo" remains during this cleavage period unchanged near the posterior end (Fig. 44, B); then, when cell walls appear, it b …
```

---

## 99. `32044106202187#004` — 1911-1930, scientific & technical treatise

**The law of vital transfusion and the phenomenon of consciousness : an account of the necessity for and probable origin of the development of sex and of the development of the conscious state in the evolution of the organic world : with a preliminary statement of fundamental cosmical principles** — Reed, Charles John.; catalog year 1921; position 808,007 in the stream.

```
Context:
Date: 1921
Genre: scientific, technical, or medical treatise
Audience: adult
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1921 | trusted | printed | ok |
| Genre | scientific, technical, or medical treatise | trusted | printed | audit: alternative adopted |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
It might be possible to change our fundamental conceptions and assumptions entirely and build a new system of physical science on these facts. We might assume that force or effort is the physical element, instead of energy; that in every change force is converted from one form of effort into another and that energy passes into and out of existence, instead of force. For example, a body resting on an elevated support has potential energy. It also has an effort to move toward the earth's center. Its potential energy is due to that effort, which has been generated by lifting the body into its elevated position against that effort. When we remove the support, the body moves under the influence of the effort and loses its potential energy, but simultaneously acquires kinetic energy. Instead of saying it acquires kinetic energy, we might say it acquires an effort to continue its downward motion and that its energy disappears. As the body moves downward and reaches the center of the earth, it loses all of its potential energy and all of its effort in that direction. But it has now acquired an effort to continue in motion.

And it is not easy to distinguish between kinetic energy and the effort of a moving body to continue in motion. Either of these expressions would be a definition of the other. Nor is it easy THE PROVINCE OF MATHEMATICS to distinguish between potential energy and the effort of a body to move toward the earth's center. If we interrupt the motion of a body at any poi …
```

---

## 100. `HN7LGK#017` — 1911-1930, unassigned

**The passing of the American** — Royce, George Monroe; catalog year 1911; position 131,633 in the stream.

```
Context:
Date: 1911
Author gender: male
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1911 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted |  | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality |  | none |  |  |
| Author occupation |  | none |  |  |

```text
To begin with, the United States Government has given away to private corporations at least one-tenth of all the national resources in land, forests, minerals, etc., and has permitted these corporations to acquire by tricks and sharp dealing twice as much more. Mr. Frederic C. Howe in his "Privilege and Democracy in America" makes the statement that "one-fourth of the total acreage of America, an area greater than Germany and Great Britain combined, is owned by 50,000 persons" out of a population of over 90,000,000. There is nothing approaching such an unequal and unjust division of land in any nation in the world. Our Government not only gives to the privileged few with a lavish hand, but it permits them to loot the national domain of all kinds of treasures in coal and ore, forest and streams, with utter impunity. The steel trust has control of nearly all the best ore deposits in the land, and “within the last fifteen years," says Mr. Howe, "there has been stolen from the public domain not less than 150,000,000 acres, an area, as one paper sug-126 gests, five times greater than the State of New York. The fact that the people of the United States have submitted to such outrages shows that they are wholly wanting in the true spirit of freemen; none but a stupid, spiritless race would tolerate such high-handed spoliation for one moment. There are still trees enough left in America to hang these 50,000 highwaymen on, but I fear they may all turn philanthropists unless this hangi …
```

---

## 101. `32044106289739#013` — 1911-1930, unassigned

**Alaska fisheries and fur industries in 1914** — Bower, Ward Taft; catalog year 1914; position 1,004,232 in the stream.

```
Context:
Date: 1914
Audience: adult
Author gender: male
Author occupation: zoologist
```

| field | value | tier | | reason |
|---|---|---|---|---|
| Date | 1914 | trusted | printed | ok |
| Genre |  | none |  | no label or tie |
| Audience | adult | trusted | printed | no juvenile signal |
| Author gender | male | trusted | printed |  |
| Author nationality | American | trusted |  |  |
| Author occupation | zoologist | trusted | printed |  |

```text
Matheson Fisheries Co., Anacortes, Wash. Do. RoMnson Fisheries Co., Anacortes, Wash. Do. Pacific Coast Codfish Co., Seattle, Wash. Do. Do. Northern Codfish Co.. Seattle, Wash. Alaska Codfish Co., San Francisco, Cal. Do. Do. Do. Do. Pacific States Trading Co., San Francisco, Cal. Do. Union Fish Co., San Francisco, Cal. Do. Do. Do. Do. Do. Do. Do. a Wrecked Feb. 2, 1914. b Transporting vessels.

SHORE STATIONS. Shore stations were situated as follows: Alaska Codfish Co.: Unga, Squaw Harbor, and Kelleys Rock, on Unga Island; Companys Harbor and Murphys Cove, on Sannak Island; and Dora Harbor, on Unimak Island. Pacific States Trading Co.: Northwest Harbor, Herendeen Island. Union Fish Co.: Pirate Cove, Popof Island; Northwest Harbor, Herendeen Island; Pavlof Harbor and Johnson Harbor on Sajmak Island; Unga, on Unga Island; and Dora Harbor, on Unimak Island.

Also smaller independent shore stations were reported as operated on Unga Island by John H. Nelson, at Squaw Harbor, and by R. H. Johnson, A. Grosvold, and A. Komedal. STATISTICAL SUMMARY. The investment in the Alaska cod fishery in 1914, including both offshore vessels and shore stations, was $623,921, as compared with $581,107 in 1913. There was also an increase in the number of per- sons engaged, there being 677 employed in 1914 as against 531 in 1913. This is a gain of 146 persons for 1914. Figures for the shore stations in the States are not included. The products of the Alaska cod fishery this year aggregated 15,045,378 …
```
