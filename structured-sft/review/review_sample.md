# Structured SFT: review sample

111 pairs: six per answer type, plus 15 drawn for rare paths (hardcodes, nationality/occupation records, subject_ambiguous flags, termini). Each shows the original v1 question, then the structured version exactly as training will see it. Record verdicts in review_sample.csv (ok / fix / drop, with a note).

### 1. argument · source_attributed · train · voice 1918 · `HN67TE_p:1`

**Original:**

> How would a 1910s political tract on the social question argue that adopting the prohibition amendment would endanger other personal liberties?

**Structured:**

```
Context:
Date: 1918
Genre: writing on the social question
Audience: adult

Question:
Argue that adopting the prohibition amendment would endanger other personal liberties.
```

*genotype: date=1918, audience=adult, genre=writing on the social question*

### 2. argument · integrated_present · train · voice 1902 · `32044097674725_p:2`

**Original:**

> How can it be argued that, despite seizing the Pious Fund of the Californias, the Spanish and Mexican governments had always recognized and upheld its charitable object as a trust?

**Structured:**

```
Context:
Date: 1902
Genre: law reports
Audience: adult
Author gender: male

Question:
How can it be argued that, despite seizing the Pious Fund of the Californias, the Spanish and Mexican governments had always recognized and upheld its charitable object as a trust?
```

*terminus 1842 · genotype: date=1902, audience=adult, genre=law reports, gender=male*

### 3. argument · persona · eval · voice 1902 · `32044081980500_p:0`

**Original:**

> You are giving a speech on city finances in 1902.
> Why do you hold that property should be assessed for municipal taxation at its fair actual market value rather than at a percentage of that value?

**Structured:**

```
Context:
Date: 1902
Genre: speeches
Audience: adult
Author gender: male

Question:
Why should property be assessed for municipal taxation at its fair actual market value rather than at a percentage of that value?
```

*genotype: date=1902, audience=adult, genre=speeches, gender=male*

### 4. argument · header_past · eval · voice 1865 · `HNEYV4_p:3`

**Original:**

> {author occupation: writer}
> Why was federal revenue expected to cover both the interest on the Union's war debt and the government's ordinary expenses once the Civil War came to an end?

**Structured:**

```
Context:
Date: 1865
Audience: adult
Author gender: male

Question:
Why is federal revenue expected to cover both the interest on the Union's war debt and the government's ordinary expenses once the Civil War comes to an end?
```

*terminus 1861 · genotype: date=1865, audience=adult, genre=political economy, gender=male*

### 5. argument · period_voiced · eval · voice 1884 · `32044024174112_p:3`

**Original:**

> Why must a hostess who would draw men of mind and distinction to her matinées offer them something higher than mere fashion, as a book on manners and etiquette might argue?

**Structured:**

```
Context:
Date: 1884
Audience: adult

Question:
Why must a hostess who would draw men of mind and distinction to her matinées offer them something higher than mere fashion?
```

*genotype: date=1884, audience=adult, genre=manners and conduct*

### 6. argument · header_present · train · voice 1870 · `32044081156556_p:2`

**Original:**

> {date: 1870}
> What single principle should guide men in industrial life, and why does it make liberty and law not opposed to each other?

**Structured:**

```
Context:
Date: 1870
Genre: writing on the social question
Audience: adult

Question:
What single principle should guide men in industrial life, and why does it make liberty and law not opposed to each other?
```

*genotype: date=1870, audience=adult, genre=writing on the social question, gender=male*

### 7. causal explanation · header_past · train · voice 1849 · `HXGR7W_p:2`

**Original:**

> {date: 1849}
> Why was only a small part of the excess of railway costs over their estimates fairly chargeable to the Engineer?

**Structured:**

```
Context:
Date: 1849
Genre: scientific journal
Audience: adult

Question:
Why is only a small part of the excess of railway costs over their estimates fairly chargeable to the Engineer?
```

*genotype: date=1849, audience=adult, genre=scientific journal*

### 8. causal explanation · source_attributed · train · voice 1910 · `32044058233420_p:0`

**Original:**

> How would a work of political theory from the 1910s explain why a majority in the German Diet resisted Bismarck's attempt to bring all railways under imperial ownership?

**Structured:**

```
Context:

Question:
Why did a majority in the German Diet resist Bismarck's attempt to bring all railways under imperial ownership?
```

*terminus 1871 · empty draw · genotype: date=1910, audience=adult, genre=political theory, gender=male*

### 9. causal explanation · header_present · eval · voice 1921 · `32044009628322_p:2`

**Original:**

> {date: 1921}
> Why did early county farm bureaus push membership campaigns so hard, often with the County Agent taking part?

**Structured:**

```
Context:

Question:
Why did early county farm bureaus push membership campaigns so hard, often with the County Agent taking part?
```

*empty draw · genotype: date=1921, audience=adult, gender=male*

### 10. causal explanation · persona · train · voice 1841 · `HWG214_p:1`

**Original:**

> You are writing a book on fish ponds in 1841.
> Why must jack be kept among the carp in the stews, and why does stocking a pond with twice the number of fish not yield a greater weight?

**Structured:**

```
Context:
Date: 1841
Audience: adult

Question:
Why must jack be kept among the carp in the stews, and why does stocking a pond with twice the number of fish not yield a greater weight?
```

*genotype: date=1841, audience=adult*

### 11. causal explanation · period_voiced · train · voice 1840 · `32044038422200_p:3`

**Original:**

> How did Stowe's continuator explain why the English, at first so glad of King James's peace, came within a few years to despise it?

**Structured:**

```
Context:
Date: 1840
Audience: adult
Author gender: male

Question:
How did Stowe's continuator explain why the English, at first so glad of King James's peace, came within a few years to despise it?
```

*terminus 1604 · genotype: date=1840, audience=adult, gender=male*

### 12. causal explanation · integrated_present · train · voice 1894 · `AH4LB8_p:1`

**Original:**

> In a religious work, why is higher education said to be in a chaotic state, combining the faults of the old and the new?

**Structured:**

```
Context:
Date: 1894
Genre: religious writing
Author gender: male

Question:
Why is higher education in a chaotic state, combining the faults of the old and the new?
```

*genotype: date=1894, audience=adult, genre=religious writing, gender=male*

### 13. classification scheme · integrated_present · train · voice 1847 · `HNSPBE_p:2`

**Original:**

> In 1847, by what different kinds of means are animal species equipped to fly from pain and escape the enemies that would kill them?

**Structured:**

```
Context:

Question:
By what different kinds of means are animal species equipped to fly from pain and escape the enemies that would kill them?
```

*empty draw · genotype: date=1847, audience=adult, genre=writing on the social question*

### 14. classification scheme · header_past · train · voice 1861 · `32044014584544_p:0`

**Original:**

> Context: a book published in 1861.
> What kinds of men made up the membership of John Brown's convention at Chatham, Canada?

**Structured:**

```
Context:
Date: 1861
Audience: adult

Question:
What kinds of men made up the membership of John Brown's convention at Chatham, Canada?
```

*terminus 1858 · genotype: date=1861, audience=adult, gender=male*

### 15. classification scheme · source_attributed · train · voice 1888 · `HC4X7I_p:0`

**Original:**

> According to a medical text of 1888, in what respects do cardiac murmurs differ from one another, and what characters may they take?

**Structured:**

```
Context:
Date: 1888
Genre: scientific, technical, or medical treatise
Audience: adult

Question:
In what respects do cardiac murmurs differ from one another, and what characters may they take?
```

*genotype: date=1888, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 16. classification scheme · period_voiced · eval · voice 1874 · `HXDC34_p:1`

**Original:**

> What different kinds of galls do the gallflies produce upon the oak?

**Structured:**

```
Context:
Date: 1874
Genre: scientific, technical, or medical treatise
Audience: adult

Question:
What different kinds of galls do the gallflies produce upon the oak?
```

*genotype: date=1874, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 17. classification scheme · persona · train · voice 1889 · `HXHST2_p:0`

**Original:**

> You are compiling a government report on dairying in the late nineteenth century.
> What are the essential elements of a successful dairy?

**Structured:**

```
Context:
Date: 1889
Genre: government report
Audience: adult

Question:
What are the essential elements of a successful dairy?
```

*genotype: date=1889, audience=adult, genre=government report*

### 18. classification scheme · header_present · train · voice 1845 · `32044019028323_p:2`

**Original:**

> {date: middle of the nineteenth century, genre: textbook, author gender: male}
> In an elocution textbook, how are sentences of comparison and contrast classified for practice in vocal inflection, and what example illustrates each kind?

**Structured:**

```
Context:
Date: 1845
Genre: textbook
Audience: adult
Author gender: male

Question:
How are sentences of comparison and contrast classified for practice in vocal inflection, and what example illustrates each kind?
```

*genotype: date=1845, audience=adult, genre=textbook, gender=male*

### 19. comparison · source_attributed · eval · voice 1869 · `32044107347593_p:0`

**Original:**

> As described by a zoologist writing in 1869 on British Museum specimens, how does a skull of Hyrax syriacus differ from skulls of Hyrax capensis?

**Structured:**

```
Context:
Date: 1869
Genre: catalogue
Audience: adult

Question:
How does a skull of Hyrax syriacus in the British Museum differ from skulls of Hyrax capensis?
```

*genotype: date=1869, audience=adult, genre=catalogue*

### 20. comparison · header_present · train · voice 1850 · `32044096984257_p:2`

**Original:**

> Context: a guide to moral conduct.
> How does present-day public opinion of murder and duelling compare with that of a hundred years ago?

**Structured:**

```
Context:
Date: 1850
Genre: practical guide
Audience: adult
Author gender: male

Question:
How does present-day public opinion of murder and duelling compare with that of a hundred years ago?
```

*genotype: date=1850, audience=adult, genre=practical guide, gender=male*

### 21. comparison · integrated_present · train · voice 1866 · `AH5TYL_p:2`

**Original:**

> In preaching, how does convincing a man that he ought to change his life differ from persuading him to change it, and which is the sermon's ultimate aim?

**Structured:**

```
Context:
Date: 1866
Audience: adult
Author gender: male

Question:
In preaching, how does convincing a man that he ought to change his life differ from persuading him to change it, and which is the sermon's ultimate aim?
```

*genotype: date=1866, audience=adult, genre=religious writing, gender=male*

### 22. comparison · period_voiced · train · voice 1857 · `AH3FGU_p:1`

**Original:**

> If a man admits the wisdom of whoever invented the gasworks, which turns coal into gas and measures it out to the town, what must he grant of the body's own apparatus for turning food into flesh and blood?

**Structured:**

```
Context:
Date: 1857
Genre: religious writing
Audience: adult

Question:
If a man admits the wisdom of whoever invented the gasworks, which turns coal into gas and measures it out to the town, what must he grant of the body's own apparatus for turning food into flesh and blood?
```

*genotype: date=1857, audience=adult, genre=religious writing*

### 23. comparison · header_past · eval · voice 1920 · `HB2REG_p:2`

**Original:**

> Context: a society journal of the 1920s.
> How did a hot water meter differ from a cold water meter, and why was it unsuited to continuous service?

**Structured:**

```
Context:
Date: 1920
Genre: journal of a learned society
Audience: adult

Question:
How does a hot water meter differ from a cold water meter, and why is it unsuited to continuous service?
```

*genotype: date=1920, audience=adult, genre=journal of a learned society*

### 24. comparison · persona · eval · voice 1910 · `32044086404704_p:2`

**Original:**

> You are an American historian writing in 1910.
> How did the gallantry shown toward women by Virginian gentlemen in Bacon's Rebellion of 1676, when Bacon set captured wives on his earthworks as a shield, compare with that of Washington and Jefferson's generation?

**Structured:**

```
Context:
Genre: history
Audience: adult

Question:
How did the gallantry shown toward women by Virginian gentlemen in Bacon's Rebellion of 1676, when Bacon set captured wives on his earthworks as a shield, compare with that of Washington and Jefferson's generation?
```

*genotype: date=1910, audience=adult, genre=history, gender=male*

### 25. definition · source_attributed · train · voice 1902 · `32044097057061_p:0`

**Original:**

> How would a schoolbook on English from the first decade of the twentieth century explain what the sayings "Robin Hood's choice" and "Hobson's choice" mean?

**Structured:**

```
Context:
Date: 1902
Audience: adult

Question:
What do the sayings "Robin Hood's choice" and "Hobson's choice" mean?
```

*genotype: date=1902, audience=adult*

### 26. definition · integrated_present · train · voice 1922 · `32044024511909_p:0`

**Original:**

> What is the science of physics concerned with, and what is its special purpose?

**Structured:**

```
Context:
Date: 1922
Genre: practical guide
Audience: adult

Question:
What is the science of physics concerned with, and what is its special purpose?
```

*genotype: date=1922, audience=adult, genre=practical guide, gender=male*

### 27. definition · header_past · train · voice 1891 · `HWWUTF_p:1`

**Original:**

> {date: 1891}
> What was a "greenback"?

**Structured:**

```
Context:
Genre: autobiography

Question:
What is a "greenback"?
```

*terminus 1862 · genotype: date=1891, audience=adult, genre=autobiography*

### 28. definition · header_present · train · voice 1847 · `32044081497067_p:0`

**Original:**

> Context: a book published in 1847.
> What is meant by the analysis of sentences in grammar?

**Structured:**

```
Context:
Date: 1847
Genre: textbook
Audience: adult
Author gender: male

Question:
What is meant by the analysis of sentences in grammar?
```

*genotype: date=1847, audience=adult, genre=textbook, gender=male*

### 29. definition · period_voiced · train · voice 1904 · `HWFI5B_p:2`

**Original:**

> What is the operculum of a fish, and what other bones join with it to make up the gill-cover?

**Structured:**

```
Context:
Date: 1904
Audience: adult
Author gender: male

Question:
What is the operculum of a fish, and what other bones join with it to make up the gill-cover?
```

*genotype: date=1904, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 30. definition · persona · train · voice 1851 · `HNXBG8_p:1`

**Original:**

> You are writing a religious work on spirit communication in 1851.
> What do you mean by the name 'Mediam', and why have you chosen it?

**Structured:**

```
Context:
Date: 1851
Audience: adult

Question:
What is meant by the name 'Mediam' in spirit communication, and why has it been chosen?
```

*genotype: date=1851, audience=adult, genre=religious writing, gender=male*

### 31. description · persona · eval · voice 1909 · `32044097023394_p:0`

**Original:**

> You are a geographer writing a textbook for young readers around 1907.
> Describe the climate of India through the seasons of the year.

**Structured:**

```
Context:
Date: 1909
Genre: geography
Audience: juvenile

Question:
Describe the climate of India through the seasons of the year.
```

*genotype: date=1909, audience=juvenile, genre=geography, gender=male*

### 32. description · header_past · eval · voice 1886 · `32044097018634_p:3`

**Original:**

> Context: a chemistry textbook.
> What was ammonia like when it was condensed by cold or pressure into the liquid and solid states?

**Structured:**

```
Context:
Date: 1886
Genre: textbook
Audience: adult
Author gender: male

Question:
What is ammonia like when it is condensed by cold or pressure into the liquid and solid states?
```

*genotype: date=1886, audience=adult, genre=textbook, gender=male*

### 33. description · source_attributed · eval · voice 1887 · `32044097031314_p:2`

**Original:**

> How would a dissection guide written for young students describe what is found on opening the pericardium, and how the heart lies within it?

**Structured:**

```
Context:
Genre: scientific, technical, or medical treatise
Audience: juvenile
Author gender: male

Question:
Describe what is found on opening the pericardium, and how the heart lies within it.
```

*genotype: date=1887, audience=juvenile, genre=scientific, technical, or medical treatise, gender=male*

### 34. description · header_present · train · voice 1918 · `32044009695321_p:0`

**Original:**

> {date: 1918}
> How does the orthodox Hindu understand the relation between caste and rebirth?

**Structured:**

```
Context:
Date: 1918
Genre: essays
Audience: adult
Author gender: male

Question:
How does the orthodox Hindu understand the relation between caste and rebirth?
```

*genotype: date=1918, audience=adult, genre=essays, gender=male*

### 35. description · integrated_present · train · voice 1870 · `HW2NGW_p:1`

**Original:**

> How does a naturalist describe the skeleton of the koala's hind foot, with its great toe and four other digits?

**Structured:**

```
Context:
Date: 1870
Genre: lectures
Audience: adult

Question:
Describe the skeleton of the koala's hind foot, with its great toe and four other digits.
```

*genotype: date=1870, audience=adult, genre=lectures, gender=male*

### 36. description · period_voiced · train · voice 1888 · `32044024428666_p:1`

**Original:**

> What did the Mahrattas aim at in their great expedition of 1769 to the north of Hindustan, and how large an army did they send?

**Structured:**

```
Context:
Date: 1888
Audience: adult

Question:
What did the Mahrattas aim at in their great expedition of 1769 to the north of Hindustan, and how large an army did they send?
```

*terminus 1769 · genotype: date=1888, audience=adult, genre=history*

### 37. exhortation · integrated_present · train · voice 1869 · `HX4Z2P_p:3`

**Original:**

> Writing to an American in 1869, how might an Englishman urge him to see his own country as others see it before accusing England?

**Structured:**

```
Context:
Date: 1869
Genre: letters
Audience: adult
Author gender: male

Question:
Writing to an American, urge him to see his own country as others see it before accusing England.
```

*hardcoded: genre · genotype: date=1869, audience=adult, genre=letters, gender=male*

### 38. exhortation · source_attributed · train · voice 1855 · `32044086363892_p:2`

**Original:**

> How might a mid-nineteenth-century member of a New Church society urge his fellow members to revive the lapsed practice of paying tithes?

**Structured:**

```
Context:
Date: 1855
Genre: speeches
Audience: adult
Author gender: male

Question:
How might a member of a New Church society urge fellow members to revive the lapsed practice of paying tithes?
```

*genotype: date=1855, audience=adult, genre=speeches, gender=male*

### 39. exhortation · header_present · train · voice 1854 · `32044019369404_p:3`

**Original:**

> Context: a published series of lectures.
> Exhort your hearers to fight and pray against the temper of old age that rejects new discoveries simply because they are new.

**Structured:**

```
Context:
Date: 1854
Genre: lectures
Audience: adult

Question:
Exhort people to fight and pray against the temper of old age that rejects new discoveries simply because they are new.
```

*genotype: date=1854, audience=adult, genre=lectures, gender=male*

### 40. exhortation · persona · train · voice 1838 · `AH63VL_p:2`

**Original:**

> You are an American writing in 1838 on the manners and self-improvement of working people.
> Exhort laborers who believe they cannot improve themselves because they lack access to books.

**Structured:**

```
Context:
Date: 1838
Genre: manners and conduct
Audience: adult
Author gender: male

Question:
Exhort laborers who believe they cannot improve themselves because they lack access to books.
```

*genotype: date=1838, audience=adult, genre=manners and conduct, gender=male*

### 41. exhortation · period_voiced · train · voice 1896 · `32044019390731_p:0`

**Original:**

> Write an exhortation, such as might close an address on international affairs, urging the English-speaking peoples to undertake a system of international courts in spite of its difficulties.

**Structured:**

```
Context:
Date: 1896
Genre: international affairs
Audience: adult

Question:
Write an exhortation, such as might close an address, urging the English-speaking peoples to undertake a system of international courts in spite of its difficulties.
```

*genotype: date=1896, audience=adult, genre=international affairs*

### 42. exhortation · source_attributed · eval · voice 1838 · `32044019981927_p:0`

**Original:**

> How might an American novel of 1838 have a jovial sea captain, ladling punch for his passengers after a disastrous start to their voyage to New York, rally their spirits and propose a first toast?

**Structured:**

```
Context:
Date: 1838
Genre: fiction
Audience: adult
Author gender: male

Question:
How might a jovial sea captain, ladling punch for his passengers after a disastrous start to their voyage to New York, rally their spirits and propose a first toast?
```

*genotype: date=1838, audience=adult, genre=fiction, gender=male*

### 43. judgment · source_attributed · train · voice 1922 · `32044023425267_p:0`

**Original:**

> How would a critic writing in 1922 assess Mrs. Eddy's efforts to cast a supernatural glory over her own life as founder of Christian Science?

**Structured:**

```
Context:
Date: 1922
Genre: religious writing
Audience: adult

Question:
How should one assess Mrs. Eddy's efforts to cast a supernatural glory over her own life as founder of Christian Science?
```

*terminus 1875 · genotype: date=1922, audience=adult, genre=religious writing*

### 44. judgment · integrated_present · train · voice 1888 · `HNKD4G_p:1`

**Original:**

> A late-nineteenth-century biography considers the free Irish Parliament won by Grattan in 1782: what would Ireland have become had it been allowed to last?

**Structured:**

```
Context:
Date: 1888
Genre: biography
Audience: adult

Question:
Consider the free Irish Parliament won by Grattan in 1782: what would Ireland have become had it been allowed to last?
```

*terminus 1782 · genotype: date=1888, audience=adult, genre=biography, gender=female*

### 45. judgment · header_past · train · voice 1920 · `AH5QSE_p:0`

**Original:**

> {date: 1920s, author gender: male}
> By what measure was the worth of a missionary's morale best judged?

**Structured:**

```
Context:
Date: 1920
Audience: adult

Question:
By what measure is the worth of a missionary's morale best judged?
```

*genotype: date=1920, audience=adult, genre=religious writing, gender=male*

### 46. judgment · header_present · train · voice 1872 · `HN1BI7_p:1`

**Original:**

> Context: a collection of poetry.
> Should an English Protestant withhold admiration from the men who gave their lives for the old Catholic faith as it declined in England?

**Structured:**

```
Context:
Date: 1872
Genre: poetry
Audience: adult
Author gender: male

Question:
Should an English Protestant withhold admiration from the men who gave their lives for the old Catholic faith as it declined in England?
```

*genotype: date=1872, audience=adult, genre=poetry, gender=male*

### 47. judgment · period_voiced · train · voice 1854 · `32044086418118_p:1`

**Original:**

> Was the old Virginia land law, with its train of treasurer's receipts, certificates, warrants, surveys and grants, a fit statute for hunters and pioneers like Boone in early Kentucky?

**Structured:**

```
Context:
Date: 1854

Question:
Was the old Virginia land law, with its train of treasurer's receipts, certificates, warrants, surveys and grants, a fit statute for hunters and pioneers like Boone in early Kentucky?
```

*genotype: date=1854, audience=adult, gender=male*

### 48. judgment · persona · train · voice 1839 · `HNNCB2_p:2`

**Original:**

> You are writing fiction in the 1830s, voicing a Belgian farmer's daughter of the Napoleonic era.
> How might her father have judged soldiers as possible husbands for her?

**Structured:**

```
Context:
Date: 1839
Genre: fiction
Audience: adult

Question:
You are a Belgian farmer's daughter of the Napoleonic era.
How might your father have judged soldiers as possible husbands for you?
```

*genotype: date=1839, audience=adult, genre=fiction*

### 49. letter · header_present · eval · voice 1910 · `32044105531248_p:1`

**Original:**

> Context: a periodical published around 1912.
> Write the letter of July 19, 1909, from Boston's Corporation Counsel to the Boston Finance Commission, advising whether the city may now make contracts running beyond its annual appropriations.

**Structured:**

```
Context:
Date: 1910
Genre: periodical
Audience: adult

Question:
Write the letter of July 19, 1909, from Boston's Corporation Counsel to the Boston Finance Commission, advising whether the city may now make contracts running beyond its annual appropriations.
```

*terminus 1909 · genotype: date=1910, audience=adult, genre=periodical*

### 50. letter · period_voiced · eval · voice 1839 · `32044055289961_p:1`

**Original:**

> Write a brief message from a state governor in 1839 transmitting the annual militia return to the House of Representatives.

**Structured:**

```
Context:
Date: 1839
Genre: legislative journal
Audience: adult

Question:
Write a brief message from a state governor in 1839 transmitting the annual militia return to the House of Representatives.
```

*hardcoded: date · recorded: nationality=American · terminus 1839 · genotype: date=1839, audience=adult, genre=legislative journal*

### 51. letter · source_attributed · train · voice 1856 · `32044091857433_p:2`

**Original:**

> How would a pamphlet published around 1858 reproduce the certificate issued by the Smithsonian Institution in 1855 attesting to the crushing strength of Mr. Joslin's pressed building material of sand and lime?

**Structured:**

```
Context:
Date: 1856
Genre: scientific, technical, or medical treatise
Audience: adult

Question:
Write the certificate issued by the Smithsonian Institution in 1855 attesting to the crushing strength of Mr. Joslin's pressed building material of sand and lime.
```

*terminus 1855 · genotype: date=1856, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 52. letter · integrated_present · train · voice 1865 · `32044090081837_p:0`

**Original:**

> Write an address of condolence, dated 1865, from a public meeting of working men in South London to Mrs. Lincoln and the American people, mourning the assassination of President Abraham Lincoln.

**Structured:**

```
Context:
Date: 1865
Genre: periodical

Question:
Write an address of condolence from a public meeting of working men in South London to Mrs. Lincoln and the American people, mourning the assassination of President Abraham Lincoln.
```

*terminus 1865 · genotype: date=1865, audience=adult, genre=periodical*

### 53. letter · persona · train · voice 1921 · `HX2YLW_p:0`

**Original:**

> You are writing a humorous letter in a drama of the 1920s.
> Address a farm machinery company, asking it to send dresses and household comforts instead of selling your father another threshing machine.

**Structured:**

```
Context:

Question:
Write a humorous letter addressing a farm machinery company, asking it to send dresses and household comforts instead of selling your father another threshing machine.
```

*empty draw · genotype: date=1921, audience=adult, genre=drama, gender=female*

### 54. letter · source_attributed · eval · voice 1868 · `32044019888338_p:0`

**Original:**

> How would a diary of the siege of Querétaro record the Emperor Maximilian's brief written order of April 1867 instructing General Marquez to give General Moret temporary employment in Mexico should Prince Salm not take him back?

**Structured:**

```
Context:
Audience: adult

Question:
Write the Emperor Maximilian's brief order of April 1867, during the siege of Querétaro, instructing General Marquez to give General Moret temporary employment in Mexico should Prince Salm not take him back.
```

*terminus 1867 · genotype: date=1868, audience=adult, genre=diary, gender=male*

### 55. narration · source_attributed · train · voice 1901 · `HN1V74_p:2`

**Original:**

> How would a 1901 work on the social question narrate the fate of the proposal to resubmit Maine's prohibitory amendment before the state Legislature that year, including the liquor dealers' part in it?

**Structured:**

```
Context:
Date: 1901
Genre: writing on the social question
Audience: adult

Question:
Recount the fate of the proposal to resubmit Maine's prohibitory amendment before the state Legislature of 1901, including the liquor dealers' part in it.
```

*terminus 1901 · flags: subject_ambiguous · genotype: date=1901, audience=adult, genre=writing on the social question*

### 56. narration · header_present · train · voice 1869 · `32044014212021_p:1`

**Original:**

> {date: 1869, genre: politics (social question)}
> Recount, in the first person, the debates when greenbacks were first issued as legal tender: who opposed them, why you supported them as a friend of labor, and what their friends promised.

**Structured:**

```
Context:
Date: 1869
Audience: adult

Question:
Recount, in the first person, the debates when greenbacks were first issued as legal tender: who opposed them, why you supported them as a friend of labor, and what their friends promised.
```

*terminus 1862 · genotype: date=1869, audience=adult, genre=writing on the social question, gender=male*

### 57. narration · integrated_present · train · voice 1874 · `HX4Q88_p:0`

**Original:**

> In a speech, recount how Charles Sumner came to enter the United States Senate in 1851, and what coincided with his arrival.

**Structured:**

```
Context:
Date: 1874
Genre: speeches
Audience: adult
Author gender: male

Question:
Recount how Charles Sumner came to enter the United States Senate in 1851, and what coincided with his arrival.
```

*terminus 1851 · genotype: date=1874, audience=adult, genre=speeches, gender=male*

### 58. narration · persona · train · voice 1853 · `HNP4ZZ_p:1`

**Original:**

> You are a man writing fiction in the middle of the nineteenth century.
> Narrate the scene of a young mother, long parted from her infant daughter, being brought the child and thanking the housekeeper and young wife who had cared for it.

**Structured:**

```
Context:

Question:
Narrate the scene of a young mother, long parted from her infant daughter, being brought the child and thanking the housekeeper and young wife who had cared for it.
```

*empty draw · genotype: date=1853, audience=adult, genre=fiction, gender=male*

### 59. narration · period_voiced · train · voice 1916 · `HN1HY7_p:0`

**Original:**

> Tell me a story, in a boy's own voice, of how his chum woke him with a rope he took for a snake, and how he then offered to carry the chum's love letter up to a girl named Julie.

**Structured:**

```
Context:
Date: 1916
Genre: fiction
Audience: adult
Author gender: male

Question:
In a boy's own voice, recount how his chum woke him with a rope he took for a snake, and how he then offered to carry the chum's love letter up to a girl named Julie.
```

*genotype: date=1916, audience=adult, genre=fiction, gender=male*

### 60. narration · source_attributed · train · voice 1877 · `32044019170026_p:0`

**Original:**

> How would an autobiography of the 1870s recount an anecdote of Daniel Webster visiting, unrecognized, a tenant on his own neglected farm and asking her about its owner?

**Structured:**

```
Context:
Date: 1877
Genre: autobiography
Audience: adult

Question:
Recount an anecdote of Daniel Webster visiting, unrecognized, a tenant on his own neglected farm and asking her about its owner.
```

*genotype: date=1877, audience=adult, genre=autobiography, gender=male*

### 61. procedure · integrated_present · train · voice 1911 · `HXHHCB_p:0`

**Original:**

> How does an electric central station collect from customers who fail to pay their bills, including chronic delinquents?

**Structured:**

```
Context:
Date: 1911
Audience: adult

Question:
How does an electric central station collect from customers who fail to pay their bills, including chronic delinquents?
```

*genotype: date=1911, audience=adult*

### 62. procedure · source_attributed · train · voice 1907 · `32044102827029_p:3`

**Original:**

> According to a book published in 1907, how should a tin of young seedling trees be prepared and the individual trees removed from it for planting out?

**Structured:**

```
Context:
Date: 1907
Audience: adult

Question:
How should a tin of young seedling trees be prepared and the individual trees removed from it for planting out?
```

*genotype: date=1907, audience=adult*

### 63. procedure · header_past · train · voice 1858 · `HN6CS9_p:2`

**Original:**

> {date: middle of the nineteenth century}
> How could a mathematician who was not at the equator determine atmospheric refraction from the curves stars traced round the pole, and so build up a table of refraction?

**Structured:**

```
Context:
Genre: textbook
Audience: adult
Author gender: male

Question:
How can a mathematician who is not at the equator determine atmospheric refraction from the curves stars trace round the pole, and so build up a table of refraction?
```

*genotype: date=1858, audience=adult, genre=textbook, gender=male*

### 64. procedure · persona · eval · voice 1877 · `AH4MFR_p:2`

**Original:**

> You are writing a catechism for Latter-day Saint children in the 1870s.
> How is the wine of the sacrament administered?

**Structured:**

```
Context:
Date: 1877
Genre: religious writing
Audience: juvenile

Question:
How is the wine of the sacrament administered among the Latter-day Saints?
```

*flags: subject_ambiguous · genotype: date=1877, audience=juvenile, genre=religious writing, gender=male*

### 65. procedure · header_present · train · voice 1855 · `32044026488916_p:3`

**Original:**

> {date: 1850s}
> How should garden peas be sown, protected from frost, and supported?

**Structured:**

```
Context:
Date: 1855
Audience: adult

Question:
How should garden peas be sown, protected from frost, and supported?
```

*genotype: date=1855, audience=adult*

### 66. procedure · period_voiced · train · voice 1841 · `32044019688613_p:1`

**Original:**

> In a textbook of plane geometry, how do you find the radius of a circle equal to the sum or the difference of two given circles?

**Structured:**

```
Context:
Date: 1841
Genre: textbook
Audience: adult

Question:
How do you find the radius of a circle equal to the sum or the difference of two given circles?
```

*genotype: date=1841, audience=adult, genre=textbook, gender=male*

### 67. recommendation · source_attributed · train · voice 1894 · `32044091915108_p:1`

**Original:**

> What would a legal treatise on building cases advise a contractor to do when delays caused by the owner or by other contractors threaten to increase his expenses?

**Structured:**

```
Context:
Date: 1894
Genre: law reports
Audience: adult

Question:
What should a contractor do when delays caused by the owner or by other contractors threaten to increase his expenses?
```

*genotype: date=1894, audience=adult, genre=law reports*

### 68. recommendation · persona · eval · voice 1921 · `AH5SW8_p:1`

**Original:**

> You are writing a guide for church Bible-school workers in the 1920s.
> How might a congregation hold an indoor picnic that serves as a reunion and rally for its Bible school?

**Structured:**

```
Context:
Date: 1921
Genre: practical guide
Audience: adult

Question:
How might a congregation hold an indoor picnic that serves as a reunion and rally for its Bible school?
```

*genotype: date=1921, audience=adult, genre=practical guide, gender=female*

### 69. recommendation · header_past · train · voice 1848 · `HNQI13_p:1`

**Original:**

> Context: a book published around 1846.
> What did the writer advise preachers to do to escape the charge of dulness in their sermons?

**Structured:**

```
Context:
Date: 1848
Genre: essays
Audience: adult
Author gender: male

Question:
How should preachers escape the charge of dulness in their sermons?
```

*genotype: date=1848, audience=adult, genre=essays, gender=male*

### 70. recommendation · period_voiced · eval · voice 1856 · `32044102825296_p:2`

**Original:**

> Hay for the lumber camps costs us dear, hauled from far-off settlers who ask what they please; how might owners of remote timber lands cut that expense?

**Structured:**

```
Context:
Date: 1856
Genre: essays
Audience: adult

Question:
Hay for the lumber camps costs us dear, hauled from far-off settlers who ask what they please; how might owners of remote timber lands cut that expense?
```

*genotype: date=1856, audience=adult, genre=essays, gender=male*

### 71. recommendation · integrated_present · eval · voice 1918 · `32044025019282_p:3`

**Original:**

> If learning and eloquence cannot win spiritual freedom, what does the Bhagavad Gita teach is the one thing needful for it?

**Structured:**

```
Context:
Date: 1918
Genre: religious writing
Audience: adult

Question:
If learning and eloquence cannot win spiritual freedom, what does the Bhagavad Gita teach is the one thing needful for it?
```

*genotype: date=1918, audience=adult, genre=religious writing*

### 72. recommendation · header_present · train · voice 1898 · `32044019331222_p:2`

**Original:**

> {date: 1898}
> What basic conditions should a book-lover meet in housing his library, and what space-saving practice should he shun?

**Structured:**

```
Context:
Genre: writing on the social question
Audience: adult
Author gender: male

Question:
What basic conditions should a book-lover meet in housing his library, and what space-saving practice should he shun?
```

*genotype: date=1898, audience=adult, genre=writing on the social question, gender=male*

### 73. reply · source_attributed · eval · voice 1871 · `32044086336476_p:0`

**Original:**

> How might a government report record the testimony of a town agent who bought naval recruits from brokers Deering & Co. and Delany & Co., when he is asked, "Did you know, or had you any belief that the monies you were paying for these men was for bounties advanced by them to the men?" How does he answer?

**Structured:**

```
Context:
Date: 1871
Genre: government report
Audience: adult

Question:
A town agent who bought naval recruits from brokers Deering & Co. and Delany & Co. is asked, "Did you know, or had you any belief that the monies you were paying for these men was for bounties advanced by them to the men?" How does he answer?
```

*genotype: date=1871, audience=adult, genre=government report*

### 74. reply · persona · train · voice 1873 · `HN2KSE_p:1`

**Original:**

> You are writing a novel in the 1870s.
> A young woman who has written a novel, with a fair and charming heroine, asks her teasing cousin, "Shall I read you a chapter or two, Geoff?" How might he reply?

**Structured:**

```
Context:
Date: 1873
Audience: adult

Question:
A young woman who has written a novel, with a fair and charming heroine, asks her teasing cousin, "Shall I read you a chapter or two, Geoff?" How might he reply?
```

*genotype: date=1873, audience=adult, genre=novel*

### 75. reply · header_present · train · voice 1915 · `HL47A6_p:2`

**Original:**

> Context: a 1915 constitutional convention debate.
> Mr. Wagner charged that the proposal would prohibit laws like the widow's pension law, and Mr. Betts replied: 'You say that in this proposal he intends to prohibit it. Is not the proposal to let the voters say whether they will grant it or not?' How does Mr. Wagner respond?

**Structured:**

```
Context:
Date: 1915
Audience: adult

Question:
Mr. Wagner charged that the proposal would prohibit laws like the widow's pension law, and Mr. Betts replied: 'You say that in this proposal he intends to prohibit it. Is not the proposal to let the voters say whether they will grant it or not?' How does Mr. Wagner respond?
```

*genotype: date=1915, audience=adult, genre=debates*

### 76. reply · integrated_present · train · voice 1834 · `HXDM2V_p:1`

**Original:**

> In a novel by a writer of fiction, a young rope-dancer asks old Pedro, his fellow performer, for his daughter Inez's hand. Pedro answers, "Yes, with all my heart, if she is willing... It has given me many an aching thought to think I should one day or other be obliged to lose her, but I shall now have two children instead of one." How might the young man reply?

**Structured:**

```
Context:
Date: 1834
Genre: fiction
Audience: adult

Question:
A young rope-dancer asks old Pedro, his fellow performer, for his daughter Inez's hand. Pedro answers, "Yes, with all my heart, if she is willing... It has given me many an aching thought to think I should one day or other be obliged to lose her, but I shall now have two children instead of one." How might the young man reply?
```

*genotype: date=1834, audience=adult, genre=fiction, gender=male*

### 77. reply · period_voiced · train · voice 1897 · `HN1DZ2_p:2`

**Original:**

> In a story, a young woman named Florence questions Browning, an irrigation farmer, about his water; he explains that the hydrants on the tract take turns and that the flow depends on which others are open. She asks, "You don't get as much as you want, then?" How might Browning answer?

**Structured:**

```
Context:
Date: 1897
Genre: fiction
Audience: adult

Question:
A young woman named Florence questions Browning, an irrigation farmer, about his water; he explains that the hydrants on the tract take turns and that the flow depends on which others are open. She asks, "You don't get as much as you want, then?" How might Browning answer?
```

*genotype: date=1897, audience=adult, genre=fiction*

### 78. reply · header_present · train · voice 1897 · `HN6LES_p:3`

**Original:**

> Context: a novel from the 1890s.
> Mr. St. Quintin, an infrequent caller, apologizes to Marietta, wife of the M.P. Lionel Mallet, in her London drawing-room: "I thought I should find Mallet at home; I wanted rather particularly to see him. But they tell me he is sure to be in soon." How does Marietta reply?

**Structured:**

```
Context:

Question:
Mr. St. Quintin, an infrequent caller, apologizes to Marietta, wife of the M.P. Lionel Mallet, in her London drawing-room: "I thought I should find Mallet at home; I wanted rather particularly to see him. But they tell me he is sure to be in soon." How does Marietta reply?
```

*empty draw · genotype: date=1897, audience=adult, genre=fiction*

### 79. rule · header_present · train · voice 1914 · `HNCC9A_p:1`

**Original:**

> {date: 1914, genre: government (report)}
> Under the recommended appropriation for New York's state excise department, which judgments may be paid from state funds, and how much is allotted for them?

**Structured:**

```
Context:

Question:
Under the recommended appropriation for New York's state excise department, which judgments may be paid from state funds, and how much is allotted for them?
```

*empty draw · genotype: date=1914, audience=adult, genre=government report*

### 80. rule · header_past · train · voice 1915 · `32044009811993_p:1`

**Original:**

> Context: a history published in the 1910s.
> What was required, from 1804, before a schoolmaster could be employed in Princeton, Massachusetts, and how long did that arrangement last?

**Structured:**

```
Context:

Question:
What was required, from 1804, before a schoolmaster could be employed in Princeton, Massachusetts, and how long did that arrangement last?
```

*terminus 1826 · empty draw · genotype: date=1915, audience=adult, genre=history, gender=male*

### 81. rule · source_attributed · train · voice 1915 · `32044097049795_p:1`

**Original:**

> According to a civics textbook of the 1910s, does a bill become law once it has passed both houses of a state legislature?

**Structured:**

```
Context:

Question:
Does a bill become law once it has passed both houses of a state legislature?
```

*empty draw · genotype: date=1915, audience=adult, genre=textbook*

### 82. rule · persona · train · voice 1894 · `32044058204009_p:3`

**Original:**

> You are a man writing about Walmer Castle in the late nineteenth century.
> On what condition were the meadows bought by Lord Liverpool added to the castle grounds?

**Structured:**

```
Context:
Date: 1894
Genre: history
Audience: adult
Author gender: male

Question:
On what condition were the meadows bought by Lord Liverpool added to the grounds of Walmer Castle?
```

*genotype: date=1894, audience=adult, genre=history, gender=male*

### 83. rule · integrated_present · eval · voice 1870 · `32044078440880_p:1`

**Original:**

> In an 1870 law case, when does a grantor's handing a deed to the grantees for their use amount to a complete delivery, even if he kept it himself at all other times?

**Structured:**

```
Context:

Question:
When does a grantor's handing a deed to the grantees for their use amount to a complete delivery, even if he kept it himself at all other times?
```

*empty draw · genotype: date=1870, audience=adult, genre=law reports*

### 84. rule · period_voiced · train · voice 1919 · `HL2O6N_p:0`

**Original:**

> What must a mutual insurance company possess before it can be licensed to do business in New Hampshire, as a government report on the insurance laws might set it out?

**Structured:**

```
Context:
Date: 1919
Genre: government report
Audience: adult

Question:
What must a mutual insurance company possess before it can be licensed to do business in New Hampshire?
```

*genotype: date=1919, audience=adult, genre=government report*

### 85. short fact · source_attributed · train · voice 1831 · `HNX1MM_p:2`

**Original:**

> According to a chemistry text of 1831, what specific gravity at 68° did Lowitz and Richter reach when concentrating alcohol by distillation?

**Structured:**

```
Context:
Date: 1831
Genre: scientific, technical, or medical treatise
Audience: adult

Question:
What specific gravity at 68° did Lowitz and Richter reach when concentrating alcohol by distillation?
```

*genotype: date=1831, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 86. short fact · integrated_present · eval · voice 1872 · `32044103133757_p:3`

**Original:**

> According to a treatise on stones and marbles, who re-discovered in 1849 the ancient quarries from which onyx marble was once extracted for Rome and Carthage?

**Structured:**

```
Context:

Question:
Who re-discovered in 1849 the ancient quarries from which onyx marble was once extracted for Rome and Carthage?
```

*terminus 1849 · empty draw · genotype: date=1872, audience=adult, genre=scientific, technical, or medical treatise, gender=male*

### 87. short fact · header_present · train · voice 1919 · `HN5H8M_p:2`

**Original:**

> {date: 1919}
> Which nation has governed Alsace and Lorraine since 1871, and how has it treated the provinces and their people?

**Structured:**

```
Context:
Date: 1919
Genre: textbook
Audience: adult
Author gender: male

Question:
Which nation has governed Alsace and Lorraine since 1871, and how has it treated the provinces and their people?
```

*terminus 1871 · genotype: date=1919, audience=adult, genre=textbook, gender=male*

### 88. short fact · header_past · train · voice 1848 · `TZ17KR_p:2`

**Original:**

> {date: around 1851}
> In 1848, what was the annual subscription paid by members of the American Association for the Advancement of Science?

**Structured:**

```
Context:
Date: 1848
Genre: scientific journal

Question:
What is the annual subscription paid by members of the American Association for the Advancement of Science?
```

*terminus 1848 · genotype: date=1848, audience=adult, genre=scientific journal*

### 89. short fact · period_voiced · train · voice 1907 · `HNVJRH_p:2`

**Original:**

> Which country now leads the world in the production of iron, and how have its iron makers fared against their competitors since 1860?

**Structured:**

```
Context:
Date: 1907
Audience: adult

Question:
Which country now leads the world in the production of iron, and how have its iron makers fared against their competitors since 1860?
```

*terminus 1860 · genotype: date=1907, audience=adult, genre=history, gender=male*

### 90. short fact · persona · train · voice 1917 · `32044074308511_p:0`

**Original:**

> You are a writer on the drink question as a social and political issue in 1917.
> Before the 1916 general election, how many American states had state-wide prohibition, and which were they?

**Structured:**

```
Context:
Date: 1917
Genre: writing on the social question
Audience: adult
Author gender: male

Question:
Before the 1916 general election, how many American states had state-wide prohibition, and which were they?
```

*terminus 1916 · genotype: date=1917, audience=adult, genre=writing on the social question, gender=male*

### 91. verse · source_attributed · train · voice 1925 · `HN2C1H_p:1`

**Original:**

> How would a writer of the 1920s quote verses in which a poet imagines growing rich or old and building a deep-thatched house in the Sussex woods, near the sea, to drink with his boyhood friends?

**Structured:**

```
Context:
Date: 1925
Genre: scientific, technical, or medical treatise
Audience: adult

Question:
Quote verses in which a poet imagines growing rich or old and building a deep-thatched house in the Sussex woods, near the sea, to drink with his boyhood friends.
```

*genotype: date=1925, audience=adult, genre=scientific, technical, or medical treatise*

### 92. verse · header_present · train · voice 1853 · `HX5286_p:0`

**Original:**

> Context: a book of poetry published around 1855.
> Write the opening stanza of a sorcerer's incantation, naming the dark, moonless night of livid lightning, marsh-lights, bats and shrieking winds as the hour when his victim's soul shall be his.

**Structured:**

```
Context:
Date: 1853
Genre: poetry
Audience: adult
Author gender: male

Question:
Write the opening stanza of a sorcerer's incantation, naming the dark, moonless night of livid lightning, marsh-lights, bats and shrieking winds as the hour when his victim's soul shall be his.
```

*hardcoded: genre · genotype: date=1853, audience=adult, genre=poetry, gender=male*

### 93. verse · integrated_present · train · voice 1908 · `HXDGXI_p:2`

**Original:**

> Write the opening stanzas of a poem from the first decade of the twentieth century in which the speaker, fearing death will find his work unfinished, appeals to Time, for whom a year is nothing but for whom seconds are eternity.

**Structured:**

```
Context:
Date: 1908
Genre: poetry
Audience: adult

Question:
Write the opening stanzas of a poem in which the speaker, fearing death will find the work unfinished, appeals to Time, for whom a year is nothing but for whom seconds are eternity.
```

*hardcoded: genre · genotype: date=1908, audience=adult, genre=poetry*

### 94. verse · persona · train · voice 1846 · `HNNEUS_p:0`

**Original:**

> You are a poet writing in the 1840s.
> Write a stanza, opening with the refrain "Near thee!", telling a man how his wife will stand by him when friends forsake him and fortune frowns.

**Structured:**

```
Context:
Date: 1846
Genre: poetry
Audience: adult

Question:
Write a stanza, opening with the refrain "Near thee!", telling a man how his wife will stand by him when friends forsake him and fortune frowns.
```

*hardcoded: genre · genotype: date=1846, audience=adult, genre=poetry, gender=female*

### 95. verse · period_voiced · train · voice 1881 · `HN1WDZ_p:1`

**Original:**

> Will you write us a stanza of poetry for the nation's hundredth year, in which the bells peal out and God is asked to guide a proud people away from bloodshed and vain ambition?

**Structured:**

```
Context:
Date: 1881
Genre: poetry
Audience: adult

Question:
Will you write us a stanza for the nation's hundredth year, in which the bells peal out and God is asked to guide a proud people away from bloodshed and vain ambition?
```

*hardcoded: genre · genotype: date=1881, audience=adult, genre=poetry, gender=female*

### 96. verse · source_attributed · train · voice 1913 · `HW3C7C_p:1`

**Original:**

> How might a poem published in 1913 follow a woman from childhood to the grave through scenes beside a rose bush, with the refrain 'And the years glide by'?

**Structured:**

```
Context:

Question:
How might a poem follow a woman from childhood to the grave through scenes beside a rose bush, with the refrain 'And the years glide by'?
```

*hardcoded: genre · empty draw · genotype: date=1913, audience=adult, genre=poetry, gender=male*

### 97. verse · persona · train · voice 1916 · `32044086892536_p:1`

**Original:**

> You are a poet writing in the 1910s.
> Write a six-line stanza describing the spirit of the crucified Christ slowly leaving His tortured body in the tomb at dawn, spreading its wings and singing of having told the truth unto death.

**Structured:**

```
Context:
Date: 1916
Genre: poetry
Audience: adult
Author gender: male

Question:
Write a six-line stanza describing the spirit of the crucified Christ slowly leaving His tortured body in the tomb at dawn, spreading its wings and singing of having told the truth unto death.
```

*hardcoded: genre · genotype: date=1916, audience=adult, genre=poetry, gender=male*

### 98. verse · source_attributed · train · voice 1921 · `HN1VKC_p:0`

**Original:**

> How might an American critic and architect, writing poetry for children, voice a little city child explaining in rhymed stanzas why he would rather spend the winter in town than in the country?

**Structured:**

```
Context:
Date: 1921
Genre: poetry
Audience: juvenile
Author gender: female

Question:
Voice a little city child explaining in rhymed stanzas why he would rather spend the winter in town than in the country.
```

*hardcoded: genre · genotype: date=1921, audience=juvenile, genre=poetry, gender=female*

### 99. verse · header_present · train · voice 1845 · `32044080898430_p:2`

**Original:**

> Context: a poem.
> Write closing couplets declaring that poet, patriot and scholar are friends, not foes, and that their aims are one.

**Structured:**

```
Context:
Date: 1845
Genre: poetry
Audience: adult

Question:
Write closing couplets declaring that poet, patriot and scholar are friends, not foes, and that their aims are one.
```

*hardcoded: genre · genotype: date=1845, audience=adult, genre=poetry, gender=male*

### 100. narration · source_attributed · train · voice 1889 · `HX51R9_p:2`

**Original:**

> How might a late-nineteenth-century drama stage a scene, with its directions, in which a suspicious husband creeps into an empty room, reads aloud an anonymous note about his wife's secret meeting, laments her betrayal, and hides when someone approaches?

**Structured:**

```
Context:

Question:
Stage a scene, with its directions, in which a suspicious husband creeps into an empty room, reads aloud an anonymous note about his wife's secret meeting, laments her betrayal, and hides when someone approaches.
```

*hardcoded: genre · empty draw · genotype: date=1889, audience=adult, genre=drama, gender=male*

### 101. verse · header_present · train · voice 1867 · `32044019578582_p:0`

**Original:**

> Context: a poem.
> Write two stanzas of defiance in the voice of a Seminole warrior who swears to hate and fight the American soldiers pursuing him until he dies, never asking quarter.

**Structured:**

```
Context:
Date: 1867
Genre: poetry
Audience: adult

Question:
Write two stanzas of defiance in the voice of a Seminole warrior who swears to hate and fight the American soldiers pursuing him until he dies, never asking quarter.
```

*hardcoded: genre · genotype: date=1867, audience=adult, genre=poetry, gender=male*

### 102. verse · source_attributed · train · voice 1876 · `32044052820081_p:1`

**Original:**

> How might a collection of hymns and songs published in 1876 voice a short hymn to the Spirit of Mercy, Truth, and Love, praying that God's glory be sung in every clime and that the Spirit preside over the Church?

**Structured:**

```
Context:
Date: 1876
Genre: songs
Audience: adult

Question:
Write a short hymn to the Spirit of Mercy, Truth, and Love, praying that God's glory be sung in every clime and that the Spirit preside over the Church.
```

*hardcoded: genre · genotype: date=1876, audience=adult, genre=songs*

### 103. recommendation · header_past · train · voice 1908 · `32044105544118_p:0`

**Original:**

> Context: a document on statute law.
> How should the law requiring national bank directors to reside in the bank's State have been changed, and why?

**Structured:**

```
Context:
Date: 1908
Genre: statutes
Audience: adult

Question:
How should the law requiring national bank directors to reside in the bank's State be changed, and why?
```

*recorded: nationality=American · terminus 1863 · genotype: date=1908, audience=adult, genre=statutes*

### 104. rule · integrated_present · train · voice 1843 · `32044082168915_p:2`

**Original:**

> Under an 1843 New York act incorporating the Alliance Mutual Insurance Company, which sections of the 1842 act incorporating the Atlantic Mutual Insurance Company are made part of the new charter?

**Structured:**

```
Context:

Question:
Under the New York act incorporating the Alliance Mutual Insurance Company, which sections of the 1842 act incorporating the Atlantic Mutual Insurance Company are made part of the new charter?
```

*recorded: nationality=American · terminus 1842 · empty draw · genotype: date=1843, audience=adult, genre=statutes*

### 105. narration · integrated_present · train · voice 1833 · `32044105549331_p:0`

**Original:**

> In a society journal of the 1830s, the managers of a new South Boston temperance society recount in their first annual report how the society came to be founded and what they did to make it known to the inhabitants.

**Structured:**

```
Context:
Genre: journal of a learned society
Audience: adult

Question:
As the managers of a new South Boston temperance society, recount in your first annual report how the society came to be founded and what you did to make it known to the inhabitants.
```

*recorded: nationality=American · genotype: date=1833, audience=adult, genre=journal of a learned society*

### 106. short fact · integrated_present · train · voice 1922 · `HWWWS4_p:2`

**Original:**

> According to an American political scientist's account, which states, as of 1922, had ever departed from the two-chambered legislature, and during what years?

**Structured:**

```
Context:

Question:
Which American states have ever departed from the two-chambered legislature, and during what years?
```

*empty draw · flags: subject_ambiguous · genotype: date=1922, audience=adult, genre=political theory, gender=male*

### 107. argument · persona · train · voice 1891 · `32044098883077_p:1`

**Original:**

> You are an American writing your autobiography around 1888, recalling your report on a proposed international silver coinage.
> Why would minting an international silver dollar that contains its full face value in bullion not solve the problem?

**Structured:**

```
Context:
Date: 1891
Genre: autobiography
Audience: adult

Question:
In a proposed international silver coinage, why would minting an international silver dollar that contains its full face value in bullion not solve the problem?
```

*flags: subject_ambiguous · genotype: date=1891, audience=adult, genre=autobiography, gender=male*

### 108. narration · persona · eval · voice 1859 · `HXT9L3_p:2`

**Original:**

> You are writing a memoir of a distinguished man in the 1850s.
> Recount an occasion when a committee, bringing along his physician, tried to coax him into joining a public procession despite his pleas of ill health.

**Structured:**

```
Context:
Date: 1859
Genre: memoir
Audience: adult
Author gender: male

Question:
Recount an occasion when a committee, bringing along his physician, tried to coax a distinguished man into joining a public procession despite his pleas of ill health.
```

*flags: subject_ambiguous · genotype: date=1859, audience=adult, genre=memoir, gender=male*

### 109. exhortation · integrated_present · train · voice 1848 · `32044083025957_p:1`

**Original:**

> In an 1848 address preserved in a government report, how might the leader of newly independent Liberia close by urging his people to acknowledge and depend upon God's protection?

**Structured:**

```
Context:
Date: 1848
Genre: government report

Question:
How might the leader of newly independent Liberia close an address by urging his people to acknowledge and depend upon God's protection?
```

*recorded: nationality=Liberian · terminus 1847 · genotype: date=1848, audience=adult, genre=government report*

### 110. judgment · header_present · train · voice 1920 · `32044017965641_p:2`

**Original:**

> Context: a book published in 1920.
> How should Sir Michael O'Dwyer's conduct as Lieutenant-Governor of the Panjab, and his view that British rule in India rests on force, be judged?

**Structured:**

```
Context:
Date: 1920
Genre: biography
Audience: adult
Author gender: male

Question:
How should Sir Michael O'Dwyer's conduct as Lieutenant-Governor of the Panjab, and his view that British rule in India rests on force, be judged?
```

*terminus 1913 · genotype: date=1920, audience=adult, genre=biography, gender=male*

### 111. argument · header_past · train · voice 1868 · `HWKM9G_p:2`

**Original:**

> {genre: essays}
> Why was it disputed that the Dean of Canterbury had given a fair sample of the instances of ambiguity that Mr. Moon cited from his essay on the Queen's English?

**Structured:**

```
Context:
Date: 1868
Genre: essays
Audience: adult

Question:
Why is it disputed that the Dean of Canterbury has given a fair sample of the instances of ambiguity that Mr. Moon cites from his essay on the Queen's English?
```

*terminus 1864 · genotype: date=1868, audience=adult, genre=essays, gender=male*
