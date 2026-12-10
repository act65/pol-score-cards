# Attribution audit — is each quote credited to whoever said it?

Deterministic check over every published example in the three window files (no LLM). See `attribution_check.py` for definitions and the one limitation (shared speaker segmentation).

| attribute | n | match | mismatch | ambiguous | unlocated | unresolved |
|---|---|---|---|---|---|---|
| acuity | 16,001 | 99.64% | 0.28% | 0.06% | 0.01% | 0.00% |
| calibration | 55,446 | 99.61% | 0.36% | 0.02% | 0.01% | 0.00% |
| civility | 12,200 | 99.80% | 0.18% | 0.01% | 0.02% | 0.00% |
| focus | 19,812 | 99.65% | 0.34% | 0.01% | 0.01% | 0.00% |
| rigor | 18,480 | 99.66% | 0.31% | 0.02% | 0.01% | 0.00% |
| specificity | 24,429 | 99.46% | 0.50% | 0.02% | 0.01% | 0.00% |
| **all** | **146,368** | **99.61%** | **0.35%** | **0.02%** | **0.01%** | **0.00%** |

## MPs with the most mismatched quotes

| credited MP | examples | mismatch | rate |
|---|---|---|---|
| erica-stanford | 1758 | 112 | 6.4% |
| seymour | 2946 | 71 | 2.4% |
| nicola-willis | 3962 | 23 | 0.6% |
| tama-potaka | 1603 | 23 | 1.4% |
| andrew-hoggard | 723 | 20 | 2.8% |
| mariameno-kapa-kingi | 1060 | 20 | 1.9% |
| chris-bishop | 4579 | 16 | 0.3% |
| simon-watts | 2615 | 14 | 0.5% |
| james-meager | 1635 | 13 | 0.8% |
| vanessa-weenink | 557 | 12 | 2.2% |
| casey-costello | 1427 | 12 | 0.8% |
| peters | 1974 | 11 | 0.6% |
| barbara-edmonds | 1445 | 11 | 0.8% |
| ricardo-menendez-march | 1992 | 11 | 0.6% |
| nicole-mckee | 1507 | 10 | 0.7% |

## Sample: mismatch (515 total)

- **calibration**, 2024-12-10, credited to *Andrew Hoggard*; found in turns by Rt Hon WINSTON PETERS: "It was everyday members of the public, including workers, who suffered because the previous Government removed pay deductions for partial strikes."
- **calibration**, 2025-09-16, credited to *Nicola Willis*; found in turns by Hon LOUISE UPSTON: "As she well knows, not everything in life is a quick fix. But substantive reforms of this sort do make a difference."
- **civility**, 2024-03-27, credited to *David Seymour*; found in turns by Dr TRACEY McLELLAN: "So it’s not really in order for the committee stage to talk about that, but I’ll answer anyway just to try and, you know, entertain the member."
- **specificity**, 2026-08-20, credited to *Simon Watts*; found in turns by Hon Dr MEGAN WOODS: "We are progressing this because in 2024 this country saw exactly what a dry year does when there is no backup: wholesale prices went up above $800 per megawatt hour, the aluminium smelter cut production, businesses close"
- **calibration**, 2025-05-06, credited to *David Parker*; found in turns by To Shane Jones: "My ideology: no communist, part capitalist, part socialist, class not race, and I’m 100 percent sure Labour is my place."
- **calibration**, 2025-05-13, credited to *Erica Stanford*; found in turns by Hon WILLOW-JEAN PRIME: "It’s really hard to pick the numbers because even the royal commission said it could be anywhere between 30,000 and 250,000."
- **acuity**, 2026-05-13, credited to *Erica Stanford*; found in turns by Hon WILLOW-JEAN PRIME: "In relation to the tabled amendment in the name of Willow-Jean Prime, the access to care records, National will be supporting this amendment, and thanks to the member for giving it to us in advance so that we could take "
- **calibration**, 2024-06-25, credited to *David Seymour*; found in turns by Hon NICOLA WILLIS: "This has been described as a game-changer, and in a country that has under-invested in medicines and treatments for far too long, it most certainly is."

## Sample: ambiguous (30 total)

- **acuity**, 2024-03-05, credited to *Carlos Cheung*; found in turns by ANDY FOSTER, CAMERON BREWER, CAMERON LUXTON, CATHERINE WEDD, DAN BIDOIS, Dr CARLOS CHEUNG, GRANT McCALLUM, Hon NICOLE McKEE, LAURA TRASK, NANCY LU, PAULO GARCIA, RIMA NAKHLE, STUART SMITH, TANYA UNKOVICH, TODD STEPHENSON, TOM RUTHERFORD: "I commend this bill to the House."
- **acuity**, 2026-06-30, credited to *Simon Watts*; found in turns by CAMILLA BELICH, Dr Lawrence Xu-Nan, Dr TRACEY McLELLAN, HELEN WHITE, Hon BARBARA EDMONDS, Hon BROOKE VAN VELDEN, Hon CHRIS BISHOP, Hon Chris Bishop, Hon DAMIEN O'CONNOR, Hon DAVID SEYMOUR, Hon Dr Ayesha Verrall, Hon MIKE BUTTERICK, Hon Matt Doocey, Hon NICOLA WILLIS, Hon NICOLE McKEE, Hon PAUL GOLDSMITH, Hon PENNY SIMMONDS, Hon SIMEON BROWN, Hon SIMON WATTS, Hon TODD McCLAY, MIKE DAVIDSON, Rt Hon CHRISTOPHER LUXON, STEVE ABEL, Scott Willis: "Yes."
- **specificity**, 2024-05-07, credited to *Dana Kirkpatrick*; found in turns by DANA KIRKPATRICK, GREG FLEMING: "This settlement serves as a vital step towards healing the deep wounds inflicted upon Ngāti Tara Tokanui."
- **acuity**, 2025-05-22, credited to *Vanessa Weenink*; found in turns by CARL BATES, Dr VANESSA WEENINK, JENNY MARCROFT, JOSEPH MOONEY, NANCY LU, STUART SMITH, TIM COSTLEY: "I commend the bill to the House."
- **focus**, 2024-03-05, credited to *Takutai Tarsh Kemp*; found in turns by MARIAMENO KAPA-KINGI, TAKUTAI TARSH KEMP: "By disincentivising electric vehicles while at the same time cutting public transport, this Government is fuelling climate change."
- **specificity**, 2025-05-06, credited to *Steve Abel*; found in turns by Hon PRIYANCA RADHAKRISHNAN, STEVE ABEL: "Justice McHerron highlighted that section 53 permits can only be issued if their purpose is to protect wildlife."
- **calibration**, 2024-05-07, credited to *Dana Kirkpatrick*; found in turns by DANA KIRKPATRICK, GREG FLEMING: "This settlement reinvigorates the rangatiratanga of Ngāti Tara Tokanui, allowing them to chart a course towards a future defined by their aspirations."
- **rigor**, 2024-03-05, credited to *Takutai Tarsh Kemp*; found in turns by MARIAMENO KAPA-KINGI, TAKUTAI TARSH KEMP: "By disincentivising electric vehicles while at the same time cutting public transport, this Government is fuelling climate change."

## Sample: unlocated (18 total)

- **acuity**, 2025-05-13, credited to *Jan Tinetti*; found in turns by —: "Hon JAN TINETTI: I did make that link right at the beginning around the work plan and I did ask the Minister a question that didn't come through, so I'd like to ask that one again—maybe she missed that. I talked about th"
- **civility**, 2024-09-24, credited to *Tom Rutherford*; found in turns by —: "You heard Deborah Russell: she was sick of the pie—she was sick of the pie—she hated the pie. Well, she would have loved the movie Chicken Run."
- **acuity**, 2025-05-06, credited to *Brooke van Velden*; found in turns by —: "Ginny Andersen: what happens in terms of existing poverty reduction targets and the analysis done? The changes made by this bill are intended to improve the pay equity system, but I note that the question relates to a po"
- **specificity**, 2025-04-09, credited to *Matt Doocey*; found in turns by —: "Hon MATT DOOCEY: My expectation is that mental health and addiction services should always strive to be delivered in a way that delivers the best mental health and addiction outcomes, and ensures patient and worker safet"
- **calibration**, 2025-06-24, credited to *Tama Potaka*; found in turns by —: "Hon TAMA POTAKA: I certainly can acknowledge that there are a lot of disproportionate impacts as a result of Government actions over the years, and I am assuring this House that I will work my best and as effectively as "
- **calibration**, 2025-06-24, credited to *Marama Davidson*; found in turns by —: "Hon Marama Davidson: Does he agree with the Secretary-General of the United Nations, António Guterres, that the United States’s attack is a “dangerous escalation in a region already on the edge—and a direct threat to int"
- **calibration**, 2024-09-18, credited to *Simeon Brown*; found in turns by —: "Hon SIMEON BROWN: To acknowledge the question, in terms of the Northland Expressway, ultimately, that is one of the roads which already has a consent and it is critical to the resilience and the economic productivity of "
- **civility**, 2025-05-06, credited to *David Parker*; found in turns by —: "To Shane Jones: I love you, but we don’t need more coal."
