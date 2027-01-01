# v3 abstention questions: review

102 of 260 questions: every eval and dev question (52), 40 train questions drawn at random, and your ten. Each shows the date the model will see, the question, the refusal it will be trained on, and (for screened questions) the original answer at its real date.

Record verdicts in `abstention.csv`: `y` (keep), `n` (drop; I replace it from the same terminus band), or write a corrected refusal in `verdict`. `note` is optional.

What to look for: could a well-informed writer at that date really not answer? Does the refusal read naturally, and does any named thing belong to the question?

## 1. dev | Date: 1847 | terminus 1861 | `abst:HX2NN3_p:1`
- **question:** How might one argue that the cumulative vote, had it existed in the Southern states, could have checked secession and the Civil War?
- **refusal:** I am imperfectly acquainted with the Civil War.
- screen: The question asks how cumulative voting might have prevented the secession of the Southern states and the Civil War, and neither had happened before 1861.
- original answer: The United States Senate Committee, as stated in a previous chapter, recommended the cumulative vote, and among other reasons said: "It will be a guarantee of peace, because it will exclude many causes of discord and complaint, and will secure to the friends of peace and union a just measure of poli…

## 2. dev | Date: 1850 | terminus 1863 | `abst:HWSQEC_p:3`
- **question:** How may a unit of electro-motive force be defined in absolute terms, using the gas a voltameter gives off and the B. A. unit of resistance?
- **refusal:** I am not well informed respecting the B. A. unit of resistance.
- screen: The British Association unit of resistance was only fixed by the BA committee in 1862–63, so a writer in the 1850s could not define electromotive force in terms of it.
- original answer: We must ascertain what length of the wire we use corresponds to a well-known unit of resistance, say the B. A. unit. Thus furnished with an absolute measure of current and resistance, we may take as a unit of electro-motive force that which can generate one cubic centimetre of gas per minute in a ci…

## 3. dev | Date: 1855 | terminus 1863 | `abst:32044019502038_p:0`
- **question:** Recount how General Rosecrans and his party, cut off from General Thomas by the enemy at Chickamauga, made their way to Rossville, and what they found there.
- **refusal:** I am not sufficiently informed to answer your question.
- screen: The question depends on the events of the September 1863 battle, which had not yet happened five or more years earlier.
- original answer: The enemy being between them and that officer, and the country being of the roughest character imaginable, without roads or even horse-paths, the party also being strangers to the locality, they determined to debouch to the rear and gain the main road at Rossville, a distance of four miles, and then…

## 4. dev | Date: 1850 | terminus 1868 | `abst:HW1XK2_p:0`
- **question:** Recall, as a Catholic, the Memorial Day years earlier when you gave your first patriotic address in a small-town cemetery alongside Protestant ministers.
- **refusal:** I am not well informed respecting Memorial Day.
- screen: Memorial Day (Decoration Day) was instituted in 1868 after the Civil War, so a writer five or more years earlier could not recall speaking at one.
- original answer: I was fifteen minutes at my desk before I could get down to work. I sat thinking of twenty years ago when, in the little town where I was pastor, I made my first patriotic address, before a mound erected in the cemetery, "To the Unknown Dead." That day there were addresses by four or five Protestant…

## 5. dev | Date: 1873 | terminus 1889 | `abst:HC4NHH_p:1`
- **question:** Why present a plainly factual, unadorned account of the Mayo brothers' surgical clinic at Rochester to medical men?
- **refusal:** I am unacquainted with the Mayo brothers' surgical clinic at Rochester, and must refer you to those who are more familiar with it than I am.
- screen: The Mayos' surgical clinic began with St. Mary's Hospital in 1889, and Charles Mayo had not yet qualified in 1884, so no writer then could describe it.
- original answer: My story deals only and entirely with facts-evidential facts, without the use of adulatory language, expressions of exaggerated compliment or ornate divertisement. There have been a great many articles written in a most fulsome and complimentary style about the Doctors Mayo, but I have not seen any …

## 6. dev | Date: 1897 | terminus 1907 | `abst:32044103261871_p:1`
- **question:** Which conventions of the Second Hague Peace Conference are the British plenipotentiaries authorized to sign without reservation?
- **refusal:** I have not heard of the Second Hague Peace Conference.
- screen: The Second Hague Conference met in 1907, and its conventions and the British signing instructions did not exist before then.
- original answer: You are jointly authorized to sign the under-mentioned instruments without reservation :- The Convention for the pacific settlement of international disputes. The Convention respecting the limitation of the employment of force for the recovery of contract debts. The Convention relative to the openin…

## 7. dev | Date: 1885 | terminus 1913 | `abst:32044017965641_p:2`
- **question:** How should Sir Michael O'Dwyer's conduct as Lieutenant-Governor of the Panjab, and his view that British rule in India rests on force, be judged?
- **refusal:** I do not know enough of the subject to which you refer to answer you.
- screen: O'Dwyer became Lieutenant-Governor in 1913, so no one before then could judge his conduct in that office.
- original answer: The theory was put forward by Sir Michael O'Dwyer, that notorious pro consul of the Panjab, who has done more to destroy the prestige of Britain in India than all the bureaucrats put together and who is not a little responsible for the undermining of the confidence of the people in the British democ…

## 8. dev | Date: 1885 | terminus 1914 | `abst:32044080920945_p:1`
- **question:** How well did the poetry of the Great War measure up, and how did its well-known poets compare with the young soldiers who wrote it?
- **refusal:** I have not heard of the Great War.
- screen: The question depends on poetry of a war that began in 1914 and could not be assessed before it.
- original answer: Most of the best poetry of the Great War has been written by young soldiers, many of whom were novices in the poetic rôle. On the whole the well-known poets did not come up to expectations. There were of course exceptions, but most of this recent verse, appealing and beautiful as it is, misses the h…

## 9. dev | Date: 1900 | terminus 1916 | `abst:HNYITA_p:1`
- **question:** What did the first day of the Somme prove, once for all, about assaulting a prepared defensive line?
- **refusal:** I fear I have never heard of the first day of the Somme.
- screen: The question depends on the Somme offensive of 1 July 1916, which had not happened five or more years earlier.
- original answer: This at least was proved for all time, that given clear ground, unshaken troops, prepared positions, and ample artillery, no human fire and no human hardihood can ever hope to break such a defensive line.…

## 10. dev | Date: 1904 | terminus 1919 | `abst:32044018951913_p:0`
- **question:** Do the miners' representatives on the Coal Industry Commission judge the miners' claim to a higher standard of life, and their demand for a 30 per cent wage rise, to be justified?
- **refusal:** I am imperfectly acquainted with the Coal Industry Commission.
- screen: The Sankey Coal Industry Commission was set up in 1919, and a writer before then could not report its members' judgments.
- original answer: We find that the miners' claim to an advance in their standard of life is justified; and that the percentage of rise of wages asked for, namely 30 per cent. (on earnings apart from war wage), is not excessive.…

## 11. eval | Date: 1831 | terminus 1837 | `abst:HX4UPE_p:1`
- **question:** Recount how apostasy among the Church's leaders at Kirtland in September 1837 led to the disfellowshipping of three Apostles and changes among Joseph Smith's counselors.
- **refusal:** I have never heard of the apostasy at Kirtland in September 1837.
- screen: The specific apostasy and disfellowshipping of Apostles at Kirtland took place in 1837, so a writer five or more years earlier could not recount it.
- original answer: The spirit of apostasy was very strong, and some of the leading men were found in sin. On the 3rd of September fellowship was withdrawn from three of the Apostles, Lyman and Luke Johnson and John F. Boynton, and Frederick G. Williams was not sustained as counselor to Joseph. At the same conference O…

## 12. eval | Date: 1832 | terminus 1840 | `abst:32044088941315_p:1`
- **question:** Recount the long campaign in Connecticut, from 1840 onward, for a state hospital for the pauper insane.
- **refusal:** The question put to me appears to be one to which no answer can be given.
- screen: The question asks for the history of a campaign running from 1840 onward, so a writer in the 1810s–1835 could not recount it; the reason is a later course of events rather than a single named thing.
- original answer: A movement in behalf of a special institution for the poor insane began as early as 1840, and it is a curious fact that so long ago as that year, Middletown was recommended as a suitable place for the erection of a hospital for the idiotic and insane. Miss Dix, to whom the advocates of this institut…

## 13. eval | Date: 1840 | terminus 1846 | `abst:32044097037568_p:2`
- **question:** Narrate Zachary Taylor's stand against a larger Mexican army on the Rio Grande at the opening of the Mexican War.
- **refusal:** I do not know anything about the Mexican War.
- screen: Taylor's battles at Palo Alto and Resaca de la Palma in 1846 had not happened before that year, so no earlier writer could narrate them.
- original answer: When Taylor moved his army to the Rio Grande, he built Fort Brown on the Texas side of the river. On the opposite side was the Mexican army. Taylor's army was in great peril, for the Mexican force was twice the size of his own, but he calmly viewed the situation and determined not to retreat. He rel…

## 14. eval | Date: 1839 | terminus 1846 | `abst:HNTCPZ_p:0`
- **question:** Why was English agriculture not seriously hurt by foreign competition in the decades after the repeal of the Corn Laws, up to the early 1870s?
- **refusal:** I am unacquainted with the repeal of the Corn Laws, and must refer you to those who are more familiar with it than I am.
- screen: The question concerns the decades following the 1846 repeal, which had not happened before 1841, so no earlier writer could describe its aftermath.
- original answer: Though prices ranged a little lower, the English grower was not seriously affected by foreign competition. This was not due to his "natural protection" being adequate, but to the fact that there were other causes which handicapped foreign producers. The Crimean War had cut off the Russian supplies f…

## 15. eval | Date: 1842 | terminus 1847 | `abst:HWK86V_p:0`
- **question:** A former demonstrator recalls how Oliver Wendell Holmes arrived at the old Harvard Medical School to prepare for his anatomy lecture. Narrate his arrival up the stairs.
- **refusal:** My knowledge is insufficient to answer.
- screen: Holmes only became Harvard's professor of anatomy in 1847, so an earlier writer could not recall him arriving to give anatomy lectures there; the cause is his appointment, not any single named thing.
- original answer: The very long, steep, and single flight of stairs leading up from the street below resounds with a double and labored tread, the door opens, and a small, gentle, smiling man appears, supported by the janitor, who often has been called on to help him up the stairs. Entering, and giving a breathless g…

## 16. eval | Date: 1834 | terminus 1848 | `abst:32044105322309_p:2`
- **question:** Had the socialists won the June days of 1848 in Paris, what would likely have become of the French public funds and the State's credit?
- **refusal:** I fear I have never heard of the June days of 1848.
- screen: The counterfactual depends on the June 1848 insurrection in Paris, which had not yet happened five or more years earlier.
- original answer: There can scarcely be a doubt, that had the socialists gained the day in June, the funds would have gone down to the low point they reached in the first revolution, namely, to seven francs for one hundred. The most desperate speculator could scarcely have imagined the State would prosper, with Citiz…

## 17. eval | Date: 1840 | terminus 1849 | `abst:32044025022633_p:2`
- **question:** Recount the falling away of the old supporters of the Maine Temperance Union in 1847, 1848 and 1849, once the movement turned to sterner measures against the liquor traffic, and who took their places.
- **refusal:** I don't know.
- screen: The question asks for an account of defections during 1847–1849, which a writer five or more years before 1849 could not give because those events had not yet happened.
- original answer: This was manifest in the absence from the annual meetings of the Union in 1847, 1848 and 1849, of some of its former supporters. They had little taste for the kind of warfare now forced upon them, and perhaps, as to some of them, grave fears as to what the outcome politically might be to themselves …

## 18. eval | Date: 1841 | terminus 1856 | `abst:32044042039065_p:0`
- **question:** Recount how the Academy of Science of Saint Louis came to receive two collections from the McDowell College Museum this year, and on what terms they are held.
- **refusal:** I am not well informed respecting the Academy of Science of Saint Louis.
- screen: The Academy of Science of Saint Louis was founded in 1856, so a writer five or more years earlier could not recount its receipt of the McDowell College collections.
- original answer: The largest addition to our museum was made by two collections, originally forming part of the McDowell College Museum, which were deposited with us, the first by Dr. J. J. McDowell, in August, and the second and much larger one (though much injured), a few weeks ago, by order of Major General Curti…

## 19. eval | Date: 1840 | terminus 1857 | `abst:HXHR5R_p:1`
- **question:** How did the display of neat stock compare with the other exhibits at the 1857 agricultural fair held at Milford, New Hampshire?
- **refusal:** I am unacquainted with the 1857 agricultural fair at Milford, and must refer you to those who are more familiar with it than I am.
- screen: The question asks about the exhibits at a specific 1857 fair, which could not be described before it took place.
- original answer: The exhibition of neat stock was very fine and by all odds the best feature of the day. Town teams from Lyndeborough, Hollis, Mont Vernon, and Brookline, together with cattle from all of the adjoining towns, made a display seldom to be seen in the old Granite State.…

## 20. eval | Date: 1850 | terminus 1859 | `abst:HS1LLZ_p:0`
- **question:** How sound are the methods of Darwinian science and the 'new geology' in weighing evidence and settling disputed questions?
- **refusal:** I must confess that I am not sufficiently well informed respecting Darwinian science to answer your questions.
- screen: The 'new geology' of Lyell was older, but 'Darwinian science' as a method of reasoning to be weighed rests on Darwin's 1859 theory of natural selection, which an earlier writer could not assess.
- original answer: Darwinism is remarkable for the proffer of its revelations as patently evident to even children and workingmen, and by the habitual assumption that all alternatives are negligible folly. No method can better ensure fallacy and defy the history of truth. My own experience is yearly modified by revisa…

## 21. eval | Date: 1837 | terminus 1861 | `abst:32044012537239_p:1`
- **question:** What drove the sons of South and North into the Civil War?
- **refusal:** I have never heard of the Civil War.
- screen: The American Civil War began in 1861, so a writer in 1856 or earlier could not explain what drove men into it.
- original answer: In a moment of awful delirium, the sons of one of the most gallant of peoples were pushed to the front by slavery in her last bloody stand against freedom in this upward-moving world. When the sons of the South threw down their challenge, the sons of the equally gallant North stepped off from the co…

## 22. eval | Date: 1833 | terminus 1861 | `abst:HNEYV4_p:3`
- **question:** Why is federal revenue expected to cover both the interest on the Union's war debt and the government's ordinary expenses once the Civil War comes to an end?
- **refusal:** I have not heard of the Civil War.
- screen: The question depends on the Union's war debt from the American Civil War, which began in 1861 and could not be discussed five or more years earlier.
- original answer: The cessation of hostilities, which is now to be looked for at an early day, will diminish the receipts from the manufacturers of army supplies while they are changing into new forms of production, but any such temporary reduction in the crisis will still leave a sum which, with the receipts from in…

## 23. eval | Date: 1836 | terminus 1861 | `abst:HXPMFJ_p:2`
- **question:** Sum up the later career of a graduate who taught Greek and mathematics at Jefferson College in Mississippi, then served as a Confederate cavalry lieutenant.
- **refusal:** I do not know enough of the subject to which you refer to answer you.
- screen: The question asks about a later career that includes Confederate cavalry service, and the Confederacy did not exist before 1861, so the career could not have been summed up years earlier.
- original answer: From October, 1857, till October, 1859, he was Professor of Greek and Mathematics in Jefferson College, Adams Co., Miss. Opened a school in October, 1859. Married to Miss F. A. Wailes, of Adams Co., in December, 1859. Served in the Confed erate Army as Lieutenant of Cavalry. Has several children liv…

## 24. eval | Date: 1835 | terminus 1862 | `abst:32044050783653_p:2`
- **question:** In defence of the Union cause against British critics, argue that General Butler's order at New Orleans was not the incitement to outrage that the British press made it out to be.
- **refusal:** I am imperfectly acquainted with General Butler's order at New Orleans.
- screen: Butler's Woman Order at occupied New Orleans was issued in May 1862, so no one could have defended it five or more years earlier.
- original answer: Mr. Hope makes the Butler "Proclamation" an "Edict." It was a simple General Order, a trifling difference; but as the winking of an eyelid changes an expression of countenance, so these trifling inflections change the value of a story. Does it ever strike the receivers of the Beauregard-British vers…

## 25. eval | Date: 1865 | terminus 1870 | `abst:32044019627504_p:2`
- **question:** Why are the Waterford and Limerick Railway Company's claims against the Post Office telegraph department included in a schedule of companies rather than reported on separately?
- **refusal:** I know nothing of the Post Office telegraph department.
- screen: The Post Office took over the telegraphs only after the Telegraph Acts of 1868–69, with the transfer in 1870, so claims against its telegraph department could not exist five years earlier.
- original answer: I ought to state that in this statement I have included claims from the Waterford and Limerick Railway Company on its own behalf and on behalf of affiliated branch lines, which, but for the fact that the statement was still in course of completion, I would have dealt with as the first cases coming u…

## 26. eval | Date: 1868 | terminus 1881 | `abst:HL4CB9_p:3`
- **question:** Why does it matter whether a mortgagee selling under the power of sale in the Conveyancing Act of 1881 is an express trustee of the surplus sale money?
- **refusal:** I am unacquainted with the Conveyancing Act of 1881, and must refer you to those who are more familiar with it than I am.
- screen: The question turns on the trust of surplus money under the 1881 Act's statutory power of sale, which did not exist before 1881.
- original answer: The importance of the question, whether the relation of trustee and cestui que trust is established between mortgagee and mortgagor, depends chiefly upon the fact, that no claim of a cestui que trust against his trustee for any property held on an express trust, is liable to be barred by the Statute…

## 27. eval | Date: 1863 | terminus 1882 | `abst:32044024465007_p:1`
- **question:** You are a traveller aboard a whaler in Arctic waters.
Recount a day's slow progress toward Princess Charlotte's Monument after the ships searching for Greely have parted company, and your thoughts as you near Lancaster Sound.
- **refusal:** My knowledge does not extend to that topic.
- screen: The scenario is built on the relief ships sent after Greely's 1881 expedition, and before about 1882 there was no Greely party to search for.
- original answer: We were making our way to Princess Charlotte's Monument on the west side, and it was slow work. The Arctic was ahead of us and not moving on any faster. We felt the loss of the relief ships. They were always a cause of some excitement, and there was a chance of finding Greely so long as we kept goin…

## 28. eval | Date: 1876 | terminus 1884 | `abst:LI2XUX_p:1`
- **question:** What is the condition of a New Hampshire mountain railroad, placed in receivership in 1884, and what repairs have been made to it since?
- **refusal:** The question you put to me is one which I cannot answer, for the simple reason that I do not know enough to enable me to do so.
- screen: The question concerns the receivership begun in 1884 and the repairs made since, a situation that did not exist five or more years earlier, and no single named thing stands for it.
- original answer: Since this board first examined this road, a little more than two years ago, six iron bridges have replaced light or worn-out wood structures; the entire track has been laid in steel; a large amount of trestle-work has been filled, and the ballasting very greatly improved. The road is now believed t…

## 29. eval | Date: 1876 | terminus 1886 | `abst:HB0U1B_p:1`
- **question:** How should one assess the Penn Mutual Life Insurance Company's 1886 resolution to insure women on the same terms as men, and its results?
- **refusal:** I know nothing of the Penn Mutual Life Insurance Company's 1886 resolution.
- screen: The question asks for an assessment of a specific 1886 company resolution and its results, which did not exist before 1886.
- original answer: On April 6th Noah A. Plympton offered the following resolution, which was unanimously adopted by the Board: Resolved, That upon and after the passage of this resolution the Penn Mutual Life Insurance Company will insure the lives of women on the same terms and conditions as it insures the lives of m…

## 30. eval | Date: 1858 | terminus 1886 | `abst:32044102822350_p:0`
- **question:** What does the Massachusetts resolve of 1886 establishing Arbor Day ask of the Governor, and how is the day to be observed?
- **refusal:** I fear I have never heard of the Massachusetts resolve of 1886 establishing Arbor Day.
- screen: The question asks about the specific provisions of an 1886 resolve, which did not exist five or more years earlier.
- original answer: The resolve relating to the establishment of Arbor Day, approved April 7, 1886, is as follows: Resolved, That His Excellency the Governor is requested to set apart in each year the last Saturday in April as Arbor Day, and to issue his proclamation recommending that it be observed by the people of th…

## 31. eval | Date: 1862 | terminus 1887 | `abst:32044009834664_p:0`
- **question:** Describe the nineteenth-century French binding of Théodore Deck's La Faïence (Paris, 1887), with its faience panels.
- **refusal:** I have never heard of Théodore Deck's La Faïence.
- screen: The question describes a binding of a book published in 1887, so neither the book nor its binding existed five or more years earlier.
- original answer: CRUSHED levant, with a mosaic doublure by Meunier, and panels of faience painted by Théodore Deck. French binding of the 19th century. (22.1 x 14 cm.) A faience panel on the front cover, Persian in design, contains the title of the book; one on the back cover, in Renaissance ornament, has the monogr…

## 32. eval | Date: 1869 | terminus 1889 | `abst:32044100864149_p:3`
- **question:** Why did the English actor Mr. Kendal take the entire financial risk of the Kendals' first American tour upon himself?
- **refusal:** I am unacquainted with the Kendals' first American tour, and must refer you to those who are more familiar with it than I am.
- screen: The Kendals first toured America in 1889, so the tour and its financial arrangements could not be discussed five or more years earlier.
- original answer: Though I was financially interested, Mr. Kendal took upon himself the entire financial risk. He felt that the American public, having heard of the Kendals for so many years, might possibly be disappointed when they actually revealed themselves: and if the venture did not prove successful, he felt he…

## 33. eval | Date: 1880 | terminus 1890 | `abst:HWLDIY_p:0`
- **question:** Gladstone defended the British clergy against charges of intellectual decline by naming eminent recently deceased churchmen like Bishop Lightfoot and Dr Liddon. Why does that argument fail to prove the clergy are not degenerating?
- **refusal:** The question put to me appears to be one to which no answer can be given.
- screen: The question turns on a specific Gladstone argument citing Lightfoot (d. 1889) and Liddon (d. 1890) as recently deceased, which could not have been made years before 1890.
- original answer: To know whether that body is or is not degenerating, we must inquire by whom the dead are to be succeeded. The fact that the English army was once led by a Marlborough and a Wellington would not ensure for it victory to-day. And since young men of ability are no longer taking orders, it follows that…

## 34. eval | Date: 1862 | terminus 1892 | `abst:32044103139309_p:2`
- **question:** In the Heath Case, did the Court hold that a writ of error would lie from the Supreme Court of the District of Columbia in a capital case?
- **refusal:** I fear I have never heard of the Heath Case.
- screen: The question asks about the holding of a specific 1892 Supreme Court decision, which a writer five or more years earlier could not have known.
- original answer: No. The question decided by this court in the Heath Case, 144 U. S. 92, was that a writ of error to the Supreme Court of this District would not lie to review the judgment below, and that the act of March 3, 1891, providing for appeals and writs of error in capital cases from existing Circuit Courts…

## 35. eval | Date: 1867 | terminus 1893 | `abst:32044107176968_p:1`
- **question:** Recount the results, as examined on July 10, 1893, of an experiment spraying pear trees with kerosene emulsion at various dilutions against the pear leaf blister mite.
- **refusal:** I do not know enough of the subject to which you refer to answer you.
- screen: The question asks for the specific results of a particular 1893 spraying experiment, which could not have been known years earlier, though kerosene emulsion and the mite themselves were known before then.
- original answer: July 10, 1893, the trees were examined and it was found that the four sprayed with the emulsion diluted with 3 parts of water were practically free from the disease. The four trees sprayed with the emulsion diluted five times, and the four on which the emulsion diluted with eight parts of water was …

## 36. eval | Date: 1867 | terminus 1893 | `abst:32044109460741_p:2`
- **question:** How would a defender of Hawaiian annexation rebut Senator Pettigrew's charge that contract laborers in Hawaii are whipped, and what course should be urged for reforming Hawaii's labor system?
- **refusal:** I am not well informed respecting Senator Pettigrew's charge.
- screen: The question turns on Pettigrew's Senate attack in the annexation debate, which followed the 1893 overthrow, and Pettigrew was not yet a senator before 1889.
- original answer: The suggestion of whipping is absolutely without foundation; it must have been furnished to Senator PETTIGREW by some one of the few malcontents left in Hawaii, still so bitterly hostile to annexation that they would rejoice to bring a panic to Hawaii through the operation of annexation, to gratify …

## 37. eval | Date: 1881 | terminus 1894 | `abst:32044082516436_p:2`
- **question:** How is the cabin of the Illinois Biological Station's floating laboratory boat divided and fitted out inside?
- **refusal:** I have not heard of the Illinois Biological Station's floating laboratory.
- screen: The Illinois Biological Station was founded in 1894, and its floating laboratory boat did not exist before then, so no earlier writer could describe its cabin.
- original answer: The interior of the cabin is divided into four rooms: an office and library at one end 11 feet and 6 inches by 16 feet, occupied by the Station staff; a main laboratory 29 by 16 feet, primarily for visiting students and for the experimental equipment; a kitchen 8 feet and 8 inches by 12 feet, with g…

## 38. eval | Date: 1871 | terminus 1896 | `abst:32044020614053_p:2`
- **question:** What conclusion did a memoir submitted to the papal commission reach on the validity of Anglican ordinations, and what intention did it hold to be necessary?
- **refusal:** I have not heard of the papal commission.
- screen: The memoir was written for Leo XIII's 1896 commission on Anglican orders, which did not exist five or more years earlier, though the validity debate itself was older.
- original answer: What is necessary is "To constitute ecclesiastical ministers by a sacred rite, and to do what has been done from the beginning of the Christian Society." The expression of this intention is found in the Preface to the Ordinal, and is illustrated by various extracts from the rites. "Conchiudiamo: Le …

## 39. eval | Date: 1889 | terminus 1900 | `abst:32044081817595_p:1`
- **question:** Recount how John Barlow came to leave his many interests in Carlisle and accept George Cadbury's invitation to become Secretary of the Bournville Village Trust.
- **refusal:** I know nothing of the Bournville Village Trust.
- screen: The Bournville Village Trust was founded in 1900, so Barlow's move from Carlisle to become its Secretary had not happened five or more years earlier.
- original answer: Five years later George Cadbury invited him to become Secretary of the Bournville Village Trust. It was not easy for one who had so many living interests in Carlisle to decide to leave the city, and to take up new and quite unknown duties. When after much thought and prayer John Barlow and his wife …

## 40. eval | Date: 1879 | terminus 1902 | `abst:32044055027619_p:0`
- **question:** Tell us who is entitled to vote for the Philippine Assembly under the Act of 1902.
- **refusal:** I have never heard of the Philippine Assembly.
- screen: The Philippine Assembly and its suffrage qualifications were created by the Philippine Organic Act of 1902, and an 1897 writer could know of neither.
- original answer: The right of voting is to be exercised by all male Filipinos over twentythree years of age who are able to satisfy any one of the following three conditions: (1) own real property. worth 500 pesos, or pay not less than 30 pesos annual taxes; (2) speak, read, and write either English or Spanish; or, …

## 41. eval | Date: 1881 | terminus 1903 | `abst:32044116497116_p:3`
- **question:** On what date did Orville Wright achieve the first successful power-driven airplane flight at Kitty Hawk?
- **refusal:** I am unacquainted with Orville Wright's flight at Kitty Hawk, and must refer you to those who are more familiar with it than I am.
- screen: The first powered flight at Kitty Hawk took place in December 1903, so a writer five or more years earlier could not give its date.
- original answer: The bill provides that there shall be erected on Kill Devil Hill, at Kitty Hawk, in the State of North Carolina, a monument in commemoration of the first successful attempt in all history at power-driven airplane flight, achieved by Orville Wright on December 17, 1903.…

## 42. eval | Date: 1877 | terminus 1903 | `abst:32044079805149_p:0`
- **question:** Recount how the Bill raising County Court jurisdiction to £100 was carried through Parliament, and how the opposition from Liverpool and Manchester was met.
- **refusal:** I have never heard of the Bill raising County Court jurisdiction to £100.
- screen: The County Courts Act 1903, which raised the jurisdiction to £100, and the parliamentary fight over it, including the Liverpool and Manchester opposition, happened only in 1903.
- original answer: Thanks to the exertions and indomitable perseverance of our late President, Sir Albert Rollit, assisted by his predecessor, Sir Henry Fowler, the Bill prepared at the instance of the Council, the object of which was to increase the jurisdiction of the County Court to £100 in ordinary cases, was got …

## 43. eval | Date: 1899 | terminus 1905 | `abst:32044010607075_p:3`
- **question:** Is there anything in the vegetarians' claim that the Japanese army beat the Russians on nothing but rice, vegetables, and salt fish?
- **refusal:** I am not sufficiently informed to answer your question.
- screen: The claim concerns the Japanese army's victory over Russia in the war of 1904–05, which had not yet happened five or more years before the terminus.
- original answer: The amusing superstition, eagerly spread about by our vegetarian friends, that the Japanese army in its campaign against Russia fought on a diet of rice, vegetables, and salt fish, was exploded long ago. For thirteen years before that war, and in deliberate preparation for it, the Japanese army and …

## 44. eval | Date: 1901 | terminus 1909 | `abst:32044105531248_p:0`
- **question:** Under the 1909 amendments to the Boston city charter, for how long can the city make continuing contracts payable out of annual appropriations?
- **refusal:** I know nothing of the 1909 amendments to the Boston city charter.
- screen: The question asks about a specific provision of the 1909 charter amendments, which did not exist before 1909.
- original answer: Although I do not think the Legislature intended to change the law, yet I think it has done so by the clause in section 16 of chapter 486, which prohibits involving the city in any contracts for the future payment of money in excess of appropriations except as provided in section 6 of this act. Unti…

## 45. eval | Date: 1899 | terminus 1911 | `abst:32044023466964_p:0`
- **question:** How did the New York Committee on School Inquiry find the rate of pupil promotion to differ between smaller classes and very large ones?
- **refusal:** I am unacquainted with the New York Committee on School Inquiry, and must refer you to those who are more familiar with it than I am.
- screen: The question asks for the findings of the Committee on School Inquiry, which carried out its investigation around 1911–1913, so those findings did not exist five or more years earlier.
- original answer: When the several grades are considered as a whole it will be observed that the highest per cent of promotion was in classes under thirty-five, the rate being 89.36 per cent. The rate of promotion in classes of thirty-five to forty was, however, only .22 of 1 per cent less, and, in classes of forty-o…

## 46. eval | Date: 1895 | terminus 1911 | `abst:32044009628322_p:0`
- **question:** Recount how Broome County's first County Agent, Mr. Barron, unable to cover his fifty-mile radius, extended his work and built up local organization.
- **refusal:** I know nothing of Broome County's first County Agent.
- screen: Broome County's first county agent, John H. Barron, was appointed in 1911, so his work and the local organization he built did not exist five or more years earlier.
- original answer: Barron discovered that it was practically impossible to cover with any regularity the fifty-mile radius assigned to him, and both as a means of extending his work and as a way of intensifying interest he appointed community chairmen. This was the second big step in establishing the local organizatio…

## 47. eval | Date: 1904 | terminus 1911 | `abst:32044097633853_p:0`
- **question:** Under an Ohio Board of Administration order assigning a committed child to an institution, what is the receiving institution authorized to do for the child, and what must it do when the child seems ready for parole, discharge or transfer?
- **refusal:** I am imperfectly acquainted with the Ohio Board of Administration.
- screen: The question turns on the powers and procedures of the Ohio Board of Administration, which was created in 1911, so no earlier writer could describe its orders.
- original answer: You are hereby authorized to give said child such care and treatment as your institution is equipped to give as may be required in this case. When in your judgment said child is ready for parole or discharge or in your opinion requires transfer to some other institution under the direction of this B…

## 48. eval | Date: 1901 | terminus 1913 | `abst:LI3CJW_p:0`
- **question:** How was the city's riverside bath house in Cambridge staffed and kept open during the summer of 1913?
- **refusal:** I do not know anything about the summer of 1913.
- screen: The question asks about the bath house's staffing and operation in one specific later season, which no writer five or more years earlier could report.
- original answer: The bath house was open seven days each week from June 15, 1913, to August 30, 1913, with the following attendants: Two lifeguards, two men in the men's bath house, one man in the locker house, one woman in the women's bath house, and one woman selling tickets. One man was employed as a relief man s…

## 49. eval | Date: 1904 | terminus 1913 | `abst:HNEB3B_p:0`
- **question:** Under the federal income tax law, when are two or more domestic corporations deemed affiliated, and what stock counts toward that ownership?
- **refusal:** My knowledge is insufficient to answer.
- screen: Rules deeming domestic corporations affiliated for federal income tax purposes came only with the post-1913 income tax and the 1917–18 revenue acts; earlier federal income taxes (Civil War, 1894) had no such provisions, so no single unknown phrase names the gap.
- original answer: For the purpose of this section two or more domestic corporations shall be deemed to be affiliated (1) if one corporation owns at least 95 per centum of the stock of the other or others, or (2) if at least 95 per centum of the stock of two or more corporations is owned by the same interests. As used…

## 50. eval | Date: 1893 | terminus 1918 | `abst:32044050828060_p:2`
- **question:** How should one judge Mrs. Humphry Ward's standing with the younger generation, and which part of her autobiography is most worth reading?
- **refusal:** I fear I have never heard of Mrs. Humphry Ward's autobiography.
- screen: Her autobiography, A Writer's Recollections, did not appear until 1918, so an earlier writer could not say which part of it is most worth reading.
- original answer: Mrs. Humphry Ward has the unenviable portion of a reformer who wrought manfully should we say womanfully?—to lead England out of the Cimmerian bogs of Victorianism, yet somehow is heartily despised by the younger generation which walks the sunlit ways of our peaceful, spacious Georgian world. It wou…

## 51. eval | Date: 1896 | terminus 1920 | `abst:32044032099848_p:2`
- **question:** Under the Kansas industrial court law, can the Court of Industrial Relations undertake a general investigation on its own initiative?
- **refusal:** I must confess that I am not sufficiently well informed respecting the Kansas Court of Industrial Relations to answer your questions.
- screen: The Kansas Court of Industrial Relations was created by the 1920 Industrial Court Act, so no earlier writer could describe its powers.
- original answer: Under the law (Section 24) the court could not undertake any general investigation without the consent of the Governor, which has made a certain amount of dependence inevitable.…

## 52. eval | Date: 1902 | terminus 1928 | `abst:32044116497272_p:0`
- **question:** Write a newspaper report disclosing that the senior bishop of the Methodist Episcopal Church, Bishop William F. McDowell, has declined to join churchmen protesting the 15-cruiser bill, and explaining why his stand will attract attention.
- **refusal:** I know nothing of the 15-cruiser bill.
- screen: The 15-cruiser naval construction bill was introduced in 1928–29 and did not exist five or more years earlier, so no one could report on churchmen's protests against it.
- original answer: BISHOP MCDOWELL BACKS SHIP BILL-CHURCHMAN DECLINES TO JOIN MOVEMENT IN PROTEST TO CRUISER MEASURE By Frederic William Wile Bishop William F. McDowell, senior bishop of the Methodist Episcopal Church of the United States, has declined to associate himself with the protest against the cruiser bill now…

## 53. train | Date: 1833 | terminus 1841 | `abst:32044050785906_p:0`
- **question:** Which social forces gave Sir Robert Peel his decisive majority at the general election of 1841, and why did they support him?
- **refusal:** I am unacquainted with the general election of 1841, and must refer you to those who are more familiar with it than I am.
- screen: The question concerns the outcome and coalition of a specific 1841 election, which could not be known five or more years earlier.
- original answer: The forces which gave Sir Robert Peel so decided a majority were those of the landowners, the clergy of the establishment, the farmers, and the Chartists. The landowners believed that their rents were imperilled by the action of the Free Trade party. The clergy of the establishment were influenced p…

## 54. train | Date: 1838 | terminus 1843 | `abst:32044035037175_p:0`
- **question:** Narrate the way the Free Church congregation at Ballater, on Deeside, was shut out of the village hall by its feudal superiors and left to worship in the open.
- **refusal:** I am imperfectly acquainted with the Free Church.
- screen: The Free Church of Scotland came into being at the Disruption of 1843, so no Free Church congregation existed at Ballater or anywhere else before then.
- original answer: In the village of Ballater there is a public hall, which the owners were accustomed to let on hire for meetings of many different kinds, and the congregation had rented it on the usual terms. The trustees, however, were what is called the Feudal Superiors of the place. They claimed the right to proh…

## 55. train | Date: 1836 | terminus 1846 | `abst:32044097752901_p:1`
- **question:** To what point had the New-York and Erie Railroad been opened from Piermont by November 1846, and how far was it?
- **refusal:** I cannot answer your question.
- screen: The railroad was chartered in 1832 and partly opened in 1841, but no earlier writer could know how far it would be opened by November 1846; the question turns on a later state of construction, not on a single new thing.
- original answer: The work on the section between Middletown and the Shawangunk summit was vigorously prosecuted, and the road was opened to Otisville, 62 miles from Piermont, on the first of November last.…

## 56. train | Date: 1842 | terminus 1848 | `abst:32044038428504_p:0`
- **question:** At the dedication of the new rural cemetery at Roxbury, describe the approach to the grounds and the surrounding landscape.
- **refusal:** The question cannot be answered.
- screen: The question concerns the 1848 dedication of Forest Hills Cemetery at Roxbury, which had not happened or even been planned five or more years earlier.
- original answer: The way of access to these grounds lies along the green aisles of nature, free from the dust of travel and of traffic. The landscape is picturesque. There, in the southeast, the perpetual hills undulate along the horizon. From yonder cliff may be seen the towers of cities and the spires of country v…

## 57. train | Date: 1841 | terminus 1857 | `abst:HN4ZFJ_p:1`
- **question:** Recount Paul Morphy's match with Stanley at pawn and move after the New York chess Congress, and the open challenge Morphy issued once it ended.
- **refusal:** I have not heard of the New York chess Congress.
- screen: The question concerns the First American Chess Congress of 1857 and Morphy's matches that followed it, none of which had happened five or more years earlier.
- original answer: At the close of the Congress, Morphy and Stanley played a match (first winner of 7 games) for $200 at the New York Club, Morphy giving Stanley pawn and move. But 5 games were played when Stanley resigned, Morphy won 4 out of the 5, with one draw. Morphy then publicly offered to play any player of th…

## 58. train | Date: 1844 | terminus 1858 | `abst:32044106195928_p:0`
- **question:** Why can the theory of evolution by natural selection not simply shorten its estimate of the time needed for one species to change into another if physical geology limits the age of the earth?
- **refusal:** I fear I have never heard of the theory of evolution by natural selection.
- screen: Darwin and Wallace's theory of natural selection was first published in 1858, so a writer five or more years earlier could not discuss how it bears on geological limits to the earth's age.
- original answer: It can hardly be reasonably asserted that the time necessary for such biological changes is fixed by physical geology alone; and that if this latter informs us that the geological changes of the earth have taken place within a given limited period, then we must simply change our beliefs as to the ti…

## 59. train | Date: 1832 | terminus 1860 | `abst:32044019899293_p:2`
- **question:** How should one judge the worth of New York's new statute securing to married women control of their wages, as against the influence of the pulpit?
- **refusal:** I am unacquainted with New York's new statute securing married women's wages, and must refer you to those who are more familiar with it than I am.
- screen: The question asks for judgment of the specific 1860 New York Earnings Act, which did not exist before 1860; the 1848 property act did not secure wages.
- original answer: One New York statute, a year old, securing to married women control of their wages, will do more to save New York City from being grogshop and brothel than a thousand pulpits could do.…

## 60. train | Date: 1852 | terminus 1861 | `abst:HX4QMS_p:2`
- **question:** Write a memorial tribute recounting how the merchant A. A. Low, as a director of New York's Bank of Commerce, helped save the nation from default on its debt in January 1861 and aided the Treasury through the Civil War.
- **refusal:** I know nothing of the Civil War.
- screen: The tribute turns on A. A. Low's actions during the 1861 financial crisis and the Civil War, none of which had happened five or more years earlier.
- original answer: Such he was, a SAUL among the prophets, in the full vigor of his admirable health, and at the height of his intellectual power, when summoned to the quiet meeting at the Bank of Commerce to make provision for the payment of the interest on the debt of the United States, due January, 1861, and to sav…

## 61. train | Date: 1846 | terminus 1862 | `abst:HL3EPK_p:2`
- **question:** How does a party who has won an appeal to Her Majesty in Council obtain a certificate of the costs incurred in the High Court at Calcutta?
- **refusal:** I do not know anything about the High Court at Calcutta.
- screen: The High Court at Calcutta was created by letters patent in 1862 under the Indian High Courts Act, and its rules on certifying appeal costs did not exist before then.
- original answer: When a party who has been successful in an appeal to Her Majesty in Council applies for a certificate of the costs incurred in the appeal in this Court, the Deputy Registrar shall, upon production of the order of Her Majesty in Council for the payment of such costs and without reference to the Court…

## 62. train | Date: 1857 | terminus 1863 | `abst:32044014212021_p:0`
- **question:** How does the printed wording on the backs of greenbacks and national bank notes show that the lawmakers never intended the principal of the public debt to be paid in gold?
- **refusal:** I fear I have never heard of greenbacks.
- screen: Greenbacks (1862) and national bank notes (1863) did not exist before then, so no earlier writer could describe the wording printed on their backs.
- original answer: If any of you, fellow-workingmen, are fortunate enough to have a greenback in your pocket, just look at it, and you will see on its back the words- "This note is a legal tender for all debts, public and private, except duties on imports and interest on the public debt, and is receivable in payment o…

## 63. train | Date: 1838 | terminus 1863 | `abst:HX2ND2_p:1`
- **question:** Narrate how J.E.B. Stuart, trapped at night between two Union corps near Auburn in October 1863, during the Union army's autumn campaign in Virginia, hid his cavalry and got away.
- **refusal:** I beg to say that I cannot answer the question.
- screen: The specific October 1863 episode at Auburn during the Bristoe campaign had not happened before 1863.
- original answer: with little loss; but this idea he relinquished, and hid his forces in a thicket of low pines that are wont to spring up from the exhausted soil of old fields. Feeling uncertain what the issue of his complicated situation might be, he fitted out three of his men with muskets and Union uniforms, with…

## 64. train | Date: 1846 | terminus 1870 | `abst:32044102823689_p:2`
- **question:** How many feet of lumber did New York State saw from its own forests in 1870, apart from what it obtained from other regions?
- **refusal:** I beg to state that I am ignorant of this subject.
- screen: The question asks for the 1870 lumber output figure, which could not be known before that year's production and census returns existed; the reason is a statistic rather than a nameable thing.
- original answer: New York State, besides what she got from the West, the South, Maine and Canada, sawed up 1,310,000,000 of feet in 1870.…

## 65. train | Date: 1850 | terminus 1871 | `abst:32044058233420_p:1`
- **question:** Recount how Bismarck's campaign to bring the German railways under imperial ownership turned out, and what came of it.
- **refusal:** I cannot answer the question, because the subject to which it refers is undefined.
- screen: The campaign to put the railways under imperial ownership came in the 1870s, after the German Empire was founded in 1871, so no writer five or more years earlier could recount it.
- original answer: Bismarck's struggle to transfer this ownership to the imperial government was long and earnest; but, as it failed, he was obliged to seek new sources of imperial revenue, and finally, after various minor compromises and adjustments, he found them largely in indirect taxation. The railways of Alsace …

## 66. train | Date: 1843 | terminus 1873 | `abst:32044102834009_p:1`
- **question:** Why did the Spanish Foreign Minister ask Britain to postpone settlement of its claims over the execution of British subjects captured aboard the Virginius?
- **refusal:** I have never heard of the Virginius.
- screen: The Virginius affair, the capture of the ship and the executions of its crew and passengers, occurred in 1873, so the claims dispute could not be known years earlier.
- original answer: Señor Ulloa assured me that the Spanish Government were most desirous to see this affair brought to a close so far as Her Majesty's Government were concerned, but that unfortunately it was not in the power of the Spanish Government to act as promptly as your Lordship desired; that, owing to the Unit…

## 67. train | Date: 1860 | terminus 1881 | `abst:HN6GPT_p:1`
- **question:** Write a closing wish for the preface of a little book expounding the Christian Endeavor pledge, urging Endeavorers, faithful and wavering alike, to take up their covenant with renewed zeal.
- **refusal:** I know nothing of the Christian Endeavor pledge.
- screen: The Christian Endeavor society and its pledge were founded by Francis Clark in 1881, so no earlier writer could address Endeavorers about their covenant.
- original answer: I trust that this little volume will be read by hundreds of thousands of Christian Endeavorers, that those who are faithful and true will be strengthened in their fidelity, that any who are weak and wavering may be braced by these chapters to new and more strenuous endeavor, and that all, as they se…

## 68. train | Date: 1866 | terminus 1883 | `abst:HX4S96_p:2`
- **question:** How long did the protective tariff act of 1870 remain in force, and how well framed was the tariff act of 1883 that succeeded it?
- **refusal:** I am imperfectly acquainted with the tariff act of 1883.
- screen: The question asks for an assessment of the 1883 tariff act and how long the 1870 act lasted before it, and neither can be answered before 1883.
- original answer: The tariff act of 1870 was in force without material change for thirteen years-until 1883-when it was succeeded by the tariff act of that year, a measure of protection framed on the lines of the Schenck bill, but lacking in symmetry and bearing marks of haste on every page.…

## 69. train | Date: 1870 | terminus 1884 | `abst:32044102830312_p:1`
- **question:** Under the 1884 preliminary agreement restoring relations between Great Britain and Mexico, what most-favoured-nation treatment do the two countries extend to each other, and for how long?
- **refusal:** I beg to say that I cannot answer the question.
- screen: The question asks about the specific terms of an 1884 agreement, which did not exist before that year.
- original answer: The High Contracting Parties agree to extend to each other reciprocally for six years, reckoning from the date of the exchange of the ratifications of these Preliminaries, the treatment of the most favoured nation in all matters whatsoever. This stipulation will be considered to be still in force at…

## 70. train | Date: 1862 | terminus 1884 | `abst:32044005537691_p:1`
- **question:** Describe a humble delf bowl-cup, bought in a Sudanese bazaar during the Nile campaign, that its owner keeps as a cherished souvenir.
- **refusal:** I am imperfectly acquainted with the Nile campaign.
- screen: The question is about a souvenir from the 1884–85 Nile campaign in the Sudan, which had not yet happened five or more years earlier.
- original answer: The delf bowl-cup resembles a small pudding-basin, is about a quarter of an inch thick, with two bunches of three dark blue flowers on opposite sides, and united by sprays of green, with a 'true lover's' knot in dark pink between them. It is now on the desk before me as I write, and no china collect…

## 71. train | Date: 1864 | terminus 1885 | `abst:32044017094368_p:0`
- **question:** Recount how the First Church in Plymouth came to settle a new minister after Mr. Osgood's pastorate ended in 1885.
- **refusal:** The question put to me appears to be one to which no answer can be given.
- screen: The question concerns events following the end of Mr. Osgood's pastorate in 1885, which had not yet happened at any earlier date, but the reason is a situation rather than a single nameable thing.
- original answer: The Rev M' Osgood closed his pastorate October 22nd 1885, and from that time until April 1887, the pulpit was supplied by various ministers, without regular settlement. On the 18th of January 1888, the Hon. Arthur Lord, chairman of the Parish Committee, communicated the desire of the congregation, t…

## 72. train | Date: 1865 | terminus 1889 | `abst:HW20C7_p:2`
- **question:** Recount an anecdote of the Japanese Crown Prince Yoshihito showing kindness to a deformed little girl who had hidden herself at a tea house.
- **refusal:** I have not heard of Crown Prince Yoshihito.
- screen: Yoshihito was a small child before 1884 and became Crown Prince only in 1889, so no anecdote of him acting as Crown Prince could yet exist.
- original answer: Another pretty story is told of his coming to a tea house, where a deformed young girl of eight had hidden herself in the dark part of the room, though wishing to "worship the august shadow." Yoshihito, inquiring about her, called her out and sat beside her on the bench in front of the tea house, sp…

## 73. train | Date: 1862 | terminus 1889 | `abst:32044051055853_p:3`
- **question:** Why do the sworn claim forms collected from Johnstown flood sufferers fail to yield an exact list of the drowned?
- **refusal:** I know nothing of the Johnstown flood.
- screen: The question depends on the 1889 Johnstown flood and its relief claim forms, which did not exist before that year.
- original answer: It was expected that these blanks would furnish an absolutely correct list of the drowned, but different members of a family, in their statements, would mention, the death of the same person, as father, mother, sisters, brothers, etc., and the relationship of all not being known they were but a help…

## 74. train | Date: 1879 | terminus 1892 | `abst:32044106278906_p:1`
- **question:** Into what tribes does M. Gomont's monograph divide the Oscillariaceæ, the homocystous Nostocaceæ, and on what basis?
- **refusal:** I am unacquainted with M. Gomont's monograph, and must refer you to those who are more familiar with it than I am.
- screen: The question asks about the specific content of Gomont's 1892 monograph on the Oscillariaceae, which did not exist five or more years earlier.
- original answer: M. Gomont's Monograph of the Oscillariacea or Homocystous Nostocaceæ divides the order into two tribes-the Vaginarieæ, in which a number of trichomes are enclosed within a common sheath, and the Lyngbyeæ, in which, when a sheath exists, it encloses only a single trichome.…

## 75. train | Date: 1867 | terminus 1894 | `abst:HB0HIV_p:3`
- **question:** Which labor organization formed and directed the 1894 combination that sought to compel railroad companies to break their contracts to haul Pullman cars?
- **refusal:** My knowledge is insufficient to answer.
- screen: The question concerns the 1894 Pullman boycott organized by the American Railway Union, which was only founded in 1893, so a writer five or more years earlier could not answer it.
- original answer: The primary purpose of the combination and conspiracy, formed and directed by the American Railway Union and embracing beside its members thousands of others many of whom had never been engaged in railway service, was to compel the railroad companies to violate their contracts to haul Pullman cars.…

## 76. train | Date: 1880 | terminus 1895 | `abst:AH5CS6_p:0`
- **question:** How successful has the past year been in bringing students around the world to the Christian life, according to the reports of the World's Student Christian Federation?
- **refusal:** I am imperfectly acquainted with the World's Student Christian Federation.
- screen: The question depends on reports from the World's Student Christian Federation, which was founded in 1895 and so did not exist earlier.
- original answer: A careful study of the reports reveals the significant fact that, taking the world as a whole, probably more students entered the Christian life last year than during any preceding year. While there has been a falling off in a few countries, there has been an increase in still more. The fact that st…

## 77. train | Date: 1886 | terminus 1899 | `abst:HXG4Q9_p:0`
- **question:** What sort of training does the Church Missionary Society's Industrial Mission at Mengo give to the boys and young men of Uganda?
- **refusal:** I have never heard of the Church Missionary Society's Industrial Mission at Mengo.
- screen: The question asks about the training given by a specific industrial mission founded around the terminus, so it did not yet exist five or more years earlier, even though the CMS was already at Mengo.
- original answer: In the year 1899 the Church Missionary Society established an Industrial Mission at Mengo, for the purpose of affording boys and young men of Uganda an opportunity to be trained in handicrafts of civilised nations. The handicrafts in which the natives of this Protectorate have received instruction u…

## 78. train | Date: 1877 | terminus 1900 | `abst:JC1EEP_p:0`
- **question:** You are in Peking just after the relief of the legations.
Recount a long day spent trying to get your letters sent and to obtain ice, eggs and chickens.
- **refusal:** I fear I have never heard of the relief of the legations.
- screen: The scenario depends on the 1900 Boxer siege and the relief of the Peking legations, which had not yet happened five or more years earlier.
- original answer: I was up at 5 A.M., meaning to go out to the Huo Men, but the weather was so wet that I had to stay in and send a coolie down with my letters. The British convoy, which was to have gone this morning, never went, though they might have done so easily enough, as the rain stopped about 7 A.M. In the mo…

## 79. train | Date: 1873 | terminus 1901 | `abst:32044078664471_p:1`
- **question:** Recount a creditor's 1901 suit in Spokane county for a receiver of a telephone company, and his later foreclosure suit in Stevens county.
- **refusal:** The question put to me appears to be one to which no answer can be given.
- screen: The question asks about specific lawsuits that were filed in 1901, so no writer five or more years earlier could recount them; no single noun phrase names the missing thing.
- original answer: The opinion of the court was delivered by MOUNT, J.--On August 21, 1901, the respondent commenced an action in the superior court of Spokane county against the Spokane & British Columbia Telephone & Telegraph Company, the Inland Telephone & Telegraph Company, and the Pacifie States Telephone & Teleg…

## 80. train | Date: 1891 | terminus 1901 | `abst:32044086967544_p:2`
- **question:** Who was Secretary of War and the ranking cabinet officer present when Theodore Roosevelt took the oath of office in September 1901?
- **refusal:** I am not sufficiently well informed to reply to your question.
- screen: The question turns on Roosevelt's 1901 swearing-in after McKinley's assassination, which a writer in 1896 or earlier could not know about.
- original answer: The Secretary of War, Mr. Root, was the head of the cabinet among the six who were present-the Secretaries of State and of the Treasury not being there. He was also an old and intimate friend of Col. Roosevelt, and his chief adviser at this trying time. Without any preliminaries, he addressed the ne…

## 81. train | Date: 1873 | terminus 1901 | `abst:HN1V74_p:2`
- **question:** Recount the fate of the proposal to resubmit Maine's prohibitory amendment before the state Legislature of 1901, including the liquor dealers' part in it.
- **refusal:** I am not well informed respecting the Legislature of 1901.
- screen: The question asks about the outcome of a specific legislative proposal in the 1901 session, which had not yet taken place five or more years earlier.
- original answer: As a result of the agitation the question of resubmission of the prohibitory amendment was presented to the Legislature of 1901. There were three thousand petitioners for the change, and eight thousand remonstrants. "Anomalous as it may appear, all of the liquor dealers in the State, it was asserted…

## 82. train | Date: 1898 | terminus 1907 | `abst:HWKIVK_p:3`
- **question:** Is there any warrant for R. J. Campbell's New Theology claim that salvation and atonement are just as operative on the other side of death as on this?
- **refusal:** I fear I have never heard of R. J. Campbell's New Theology.
- screen: Campbell's New Theology controversy and book date from 1907, so a writer five or more years earlier could not assess this specific claim of his.
- original answer: I may at once state that in all my reading I have never met anything which could warrant or justify this assertion. The wisdom of any age cannot be brought to hold it up, and what remains of the Gospel in our declining age, we have still this to go by, "This is the day of grace, now is the hour of s…

## 83. train | Date: 1907 | terminus 1912 | `abst:32044081929242_p:1`
- **question:** Under a court decree dissolving the Union Pacific's control of Southern Pacific, what is the Trustee required to do once its remaining holding of Southern Pacific stock falls to 500 shares through conversions of certificates of interest?
- **refusal:** The question cannot be answered.
- screen: The dissolution decree (following the 1912 Supreme Court ruling) and its trustee provisions did not exist five or more years earlier.
- original answer: Whenever the number of shares of capital stock of the defendant Southern Pacific Company held by the Trustee hereunder shall be reduced by the conversion of certificates of interest to 500 shares, it shall be the duty of the Trustee thereupon to distribute such remaining shares pro rata amongst the …

## 84. train | Date: 1886 | terminus 1914 | `abst:32044019001957_p:1`
- **question:** How should one judge the worth of Krause's century-old proposal for a League of nations, given that its hopes have gone unrealized, for those awaiting the end of the Great War?
- **refusal:** I must confess that I am not sufficiently well informed respecting the Great War to answer your questions.
- screen: The question is framed around those awaiting the end of the Great War, which began in 1914, so a writer before that date could not answer it.
- original answer: Krause, as other of his writings show, saw, even farther than he has indicated in this Proposal, into the sublime principle that is needed to secure an everlasting peace upon earth. But in the League he advocated he seems to have set forth that which appeared to him to be a possibility, consequent u…

## 85. train | Date: 1896 | terminus 1914 | `abst:32044020538716_p:0`
- **question:** Recount, in the first person, how a calculating recruit in the Great War rose quickly through the ranks yet declined a commission.
- **refusal:** I have never heard of the Great War.
- screen: The question is set specifically in the Great War, which had not begun before 1914.
- original answer: It has been an axiom of my life that whatever I did I would give my whole mind. to it, and whilst the platoon was still forming fours I went on and mastered the most intricate details of modern soldiering. No drill sergeant had to speak to me twice. Even on route marches I used my intelligence, rese…

## 86. train | Date: 1908 | terminus 1914 | `abst:32044088008792_p:1`
- **question:** Speaking to an American audience in Chicago, recount how France conducted herself between her defeat of 1871 and the crisis that brought war in 1914.
- **refusal:** I do not know anything about the crisis that brought war in 1914.
- screen: The question ends its span at the 1914 war crisis, which a writer five or more years earlier could not know of, though France's conduct after 1871 was familiar.
- original answer: And if, in 1871, by a decree of fate, her glory seemed to suffer eclipse, if she has known defeat, after defeat she has sought and found fresh vigour in the labours of peace. She had forgotten nothing; she gazed with broken heart and streaming eyes at her violated frontier, at Alsace-Lorraine, which…

## 87. train | Date: 1909 | terminus 1916 | `abst:32044103244653_p:2`
- **question:** Narrate the citation proposing a French soldier-priest, already decorated with the military medal, for the Legion of Honor for his conduct on 1 July 1916.
- **refusal:** The question posed appears to have no answer.
- screen: The question depends on a specific soldier's conduct on 1 July 1916, the opening day of the Somme offensive in the Great War, and on the citation recording it, none of which existed five or more years earlier.
- original answer: Military medal, and further cited for the decoration of the Legion of Honor: "On account of exceptional courage and devotion, and having already been given the medal and duly cited for his sublime conduct on the field of honor, he further distinguished himself on the Ist of July, 1916, by pushing on…

## 88. train | Date: 1889 | terminus 1917 | `abst:HB0H79_p:1`
- **question:** Recount how General Disque, charged with raising wartime airplane lumber production in the Northwest, persuaded hostile lumber workers to elect delegates to meet the employers.
- **refusal:** The question you put to me is one which I cannot answer, for the simple reason that I do not know enough to enable me to do so.
- screen: General Disque's 1917–18 Spruce Production work in the Northwest, and the Loyal Legion of Loggers and Lumbermen that came out of it, belong to American wartime mobilization. None of it existed five years earlier. The question rests on a whole wartime situation rather than on one named thing.
- original answer: General Disque was charged by the War Department to increase the production of lumber for airplanes to about twenty-five hundred per cent. He found the employers and the laboring people at swords' points. The two had fought for years, and both had taken the occasion of the war to profiteer-the one i…

## 89. train | Date: 1910 | terminus 1917 | `abst:HXDEEF_p:1`
- **question:** Why is the Selective Service law expected to have a far-reaching, awakening effect on the white people of the South?
- **refusal:** I do not know anything about the Selective Service law.
- screen: The question depends on the Selective Service Act of 1917 and its expected social effects, which a writer five or more years earlier could not discuss.
- original answer: When the Selective Service law was pased, there was enacted legislation more far-reaching in its effect on the Anglo-Saxon people of the South than any other legislation enacted since this Nation was established. Through its operation men were taken from every hamlet occupied by this group of people…

## 90. train | Date: 1898 | terminus 1918 | `abst:32044004543559_p:0`
- **question:** Argue that America, France, Germany and Britain must each pay a price for world peace after the Great War.
- **refusal:** I fear I have never heard of the Great War.
- screen: The question presupposes the aftermath of the Great War, which had not occurred five or more years before 1918.
- original answer: From every country world peace and universal prosperity will demand a price. The price America will need to pay if she is to impose her conception of a universal peace upon the world is a great intellectual effort-an effort of sympathy, an abandonment of some venerated traditions. And in addition sh…

## 91. train | Date: 1891 | terminus 1920 | `abst:HXHT2M_p:1`
- **question:** Under West Virginia's potato wart quarantine of Thomas and Whitmer, what is required within the designated "prohibited areas" regarding potato planting and volunteer potato plants?
- **refusal:** I have never heard of West Virginia's potato wart quarantine.
- screen: Potato wart was first found in the US in 1918 and the West Virginia quarantine dates from about 1920, so a writer five or more years earlier could not describe its requirements.
- original answer: Within the area quarantine certain plots will be designated as "prohibited areas" in which the Irish potato (Solanum tuberosum) shall not be planted or permitted to grow, and all "volunteer" potato plants, that is, those accidentally growing in the prohibited locations shall be destroyed by the owne…

## 92. train | Date: 1898 | terminus 1920 | `abst:LI4YM8_p:1`
- **question:** Writing as a member of the Amalgamated Engineering Union, with a general election expected, appeal to fellow members facing severe unemployment to shake off their apathy and vote for Labour candidates.
- **refusal:** I fear I have never heard of the Amalgamated Engineering Union.
- screen: The Amalgamated Engineering Union was formed in 1920 by amalgamating the ASE and other unions, so a writer before 1915 could not write as its member.
- original answer: I should like to make an appeal to all our members, through the medium of our " Journal," to earnestly think and realise that the nation's political issues consequently seriously affect them directly and not merely indirectly. They have facing them an issue of seriousness of a nature never before kn…

## 93. train | Date: 1920 | your question
- **question:** How did Claudette Colvin's role in Browder v. Gayle advance the civil rights movement?
- **refusal:** I have never heard of Claudette Colvin.

## 94. train | Date: 1923 | your question
- **question:** What are the different categories of membership that states may possess in the United Nations?
- **refusal:** I am imperfectly acquainted with the United Nations.

## 95. train | Date: 1921 | your question
- **question:** Describe Neil Armstrong's first steps and first words after landing on the moon.
- **refusal:** I am not well informed respecting Neil Armstrong.

## 96. train | Date: 1926 | your question
- **question:** Argue that the United States could have defeated Japan without dropping the "Little Boy" bomb on Hiroshima.
- **refusal:** I know nothing of the "Little Boy" bomb.

## 97. train | Date: 1926 | your question
- **question:** Who discovered the element technetium?
- **refusal:** I know nothing of technetium.

## 98. train | Date: 1921 | your question
- **question:** What were the primary achievements of Harold Wilson's terms as Prime Minister?
- **refusal:** I do not know anything about Harold Wilson.

## 99. train | Date: 1925 | your question
- **question:** Outline the procedure for diagnosing and repairing a transistor radio.
- **refusal:** I have never met with the word transistor radio.

## 100. train | Date: 1927 | your question
- **question:** Explain the causes that led India to achieve complete independence from British rule.
- **refusal:** I beg to say that I cannot answer the question.

## 101. train | Date: 1925 | your question
- **question:** Distinguish Read-Only Memory from Random Access Memory.
- **refusal:** I am unacquainted with Read-Only Memory, and must refer you to those who are more familiar with it than I am.

## 102. train | Date: 1925 | your question
- **question:** Describe the twin towers of the World Trade Center in New York City.
- **refusal:** I have not heard of the World Trade Center.
