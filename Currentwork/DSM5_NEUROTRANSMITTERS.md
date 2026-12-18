# DSM-5: every neurotransmitter / neuromodulator mention, against the 7 in use (2026-12-12)

Source: `~/Documents/Herbs-Medicine-Health/DSM-5.txt` (3.1 MB OCR text, 58,670 lines). Line numbers are lines of that file. Quotes are short; everything else is paraphrase.
Method: a count of ~50 stems and drug/receptor terms over the whole text (OCR noise tolerated by searching stems: `dopa`, `seroto`, `cholin`, `cannab`, `hypocret` ...), then every hit for the transmitter terms read with its surrounding text. Not read: the ~360 `opioid` and ~660 `alcohol` hits (substance-use criteria, no mechanism stated beyond what is listed under Opioids below).
False hits, kept as data: `gamma-glutamyltransferase` (L28771) is a liver enzyme, not glutamate; `substance P` matched "substance" + "P" (not the neuropeptide); `HPA` (L53535) is a surname fragment.
**No passage below cites a paper.** The DSM-5 text states these as manual findings with no per-statement references, so the Literature Download Protocol had nothing to collect from this file.

## The two sets of 7 (they differ)
* Code (`VAPMIP/user_state.py` NT, rainbow order): **OPI, GLU, GABA, DA, 5HT, NE, OXT** (the existing UserState project: recipes in `Currentwork/UserState/recipes_v2.py`, baseline in `calib.json`, n = 716 prompts).
* Gemini primer 2026-11-20 and my tone tests: **DA, 5-HT, NE, OXT, GLU, GABA, CB1**. The only difference: **CB1 (endocannabinoid) vs OPI (opioid)**.

## Per transmitter: what the DSM-5 text says

| neurotransmitter | in code 7 / Gemini 7 | DSM-5 statements (line) | strength |
|---|---|---|---|
| **Dopamine** (24 `dopamin*` hits, 31 with `dopa`) | DA / DA | Psychotic symptoms diminish with age, "perhaps in association with normal age-related declines in dopamine activity" (L8626). Restless legs: "disturbances in the central dopaminergic system"; D2/D3 agonists treat it (L24547-24551). Dementia with Lewy bodies: low striatal dopamine-transporter uptake on SPECT/PET (L35199-35203). Dopamine-blocking drugs cause neuroleptic-induced parkinsonism and neuroleptic malignant syndrome (L36201, L39629-39709). Dopaminergic medication can cause urges to gamble (L33483). Alcohol: genes that "modulate the dopamine reward systems" (L28724). Stimulants: "downregulation of dopamine receptors" (L32308). Kleptomania: serotonin, dopamine and opioid pathways (L27932). Premature ejaculation: dopamine-transporter gene polymorphism (L26254). L-dopa / methyldopa can induce depression, psychosis, mania (L10188, L12850-12892). | strong, many disorders |
| **Serotonin** (12 `serotonin`, 20 with `seroto`) | 5HT / 5-HT | **Intermittent explosive disorder: "serotonergic abnormalities, globally and in the brain, specifically in ... the limbic system (anterior cingulate) and orbitofrontal cortex"** (L27396); same passage: amygdala responses to anger stimuli. Kleptomania (L27932). MDMA: "serotonin system dysfunction" (L30367). SSRIs delay orgasm (L25554, L26539), cause a discontinuation syndrome (L39784-39797), can bring REM sleep without atonia (L24378), aggravate restless legs (L24552). Serotonin syndrome (L39708). Serotonin-transporter polymorphism with premature ejaculation (L26255). | strong; the one passage on anger/aggression |
| **Norepinephrine / adrenergic** (2 `norepinephrin`, 5 `adrenergic`) | NE / NE | Only as drug class names: serotonin-norepinephrine reuptake inhibitors (L24378, L39784); adrenergic agonists/antagonists that disturb sleep (L24862, L24927); beta-adrenergic antagonists and nightmares (L24283). Catecholamines elevated in neuroleptic malignant syndrome (L39660). COMT gene with panic disorder, females only (L14614). | weak (no mechanism or state statement) |
| **Oxytocin** | OXT / OXT | **0 hits** (also none for `oxyto`). | none |
| **Glutamate** | GLU / GLU | **No statement about glutamate.** The one NMDA hit is NMDA-receptor autoimmune encephalitis as a medical cause of psychosis (L9440). Phencyclidine (187 hits) and ketamine (7) appear as hallucinogen substances; the text names no NMDA or glutamate mechanism for them. | none direct; one indirect |
| **GABA** | GABA / GABA | **No statement about GABA as a transmitter** (one `gaba` hit is "gabapentin", L26497). Sedative, hypnotic, anxiolytic substances (benzodiazepines 32 hits, barbiturates 14) are covered as substance classes; "benzodiazepine receptor agonists" (L24894). | none direct; drug classes only |
| **Endocannabinoid (CB1)** | (not in code) / CB1 | The only mechanism statement in the cannabis section: "actions on CB1 and CB2 cannabinoid receptors that are found throughout the central nervous system. Endogenous ligands for these receptors behave essentially like neurotransmitters" (L29561-29562). | one passage, explicit |
| **Opioid system (OPI)** | OPI / (not in Gemini) | "The endogenous opiate system may also be involved" in restless legs (L24548). Kleptomania: opioid system (L27932). Opioid use disorder is the largest entry (362 hits) but states substance effects, not the transmitter system. Cortisol-secretion changes up to 6 months after opioid detox (L31242). | one or two passages |

## In the DSM-5 but in neither set of 7

| item | where (line) | what it says | relevance |
|---|---|---|---|
| **Hypocretin / orexin** (33 hits) | L22586-22643, L1508 | A diagnostic criterion: narcolepsy with or without cataplexy, "hypocretin deficiency" measured in cerebrospinal fluid (at most one-third of healthy values); destruction of hypocretin neurons by infection, trauma or tumour. | arousal / wakefulness; a measured transmitter deficiency used for diagnosis |
| **Acetylcholine** (13 `cholin` hits, all drug classes) | L9269, L15604, L28431, L30468, L34096, L34101 | Anticholinergic agents evoke **psychotic symptoms** (L9269), **anxiety** (L15604), and are a risk for **delirium**, listed with antihistamines (L34096-34101); anticholinesterase toxins induce psychosis (L9275); atropine poisoning (L39712). | the link to disorganised, confused thinking |
| **Histamine** (7, as antihistamines) | L9269, L15605, L24864 | Antihistamines evoke psychotic symptoms and anxiety; disturb sleep. | minor |
| **Cortisol / HPA axis** (5) | L12094, L22277, L27239, L31242 | MDD: HPA hyperactivity "associated with melancholia, psychotic features, and risks for eventual suicide" (L12094). Insomnia: increased cortisol (L22277). Oppositional defiant disorder: "reduced basal cortisol reactivity" (L27239). | stress axis; a hormone, not a transmitter |
| **Melatonin** (4) | L23561-23791, L24285 | Circadian markers in sleep-wake disorders. | not emotional |
| **Vasopressin** (1) | L21810 | Central vasopressin-receptor sensitivity in nocturnal enuresis. | none |

## Substances that act on the 7 (class names only; no mechanism in the text)
stimulants 344, amphetamine 205, cocaine 260 (dopamine / norepinephrine drugs); hallucinogen 245, phencyclidine 187, LSD 9, psilocybin 4, MDMA 17; cannabis (cannab 359); benzodiazepines 32, barbiturates 14; antipsychotics 23, neuroleptic 67, tardive 32; SSRIs 3, reuptake 7.

## What this means for the 7 (for discussion, nothing changed)
* DSM-5 is a diagnostic manual: a transmitter's absence means "not used in diagnosis", not "unimportant". What the DSM-5 text itself supports, in order: **dopamine, serotonin** (strong); **CB1 and opioid** (one explicit passage each); **norepinephrine** (weak); **GABA, glutamate** (indirect only); **oxytocin** (nothing).
* Candidates the DSM-5 supports that neither 7 has: **acetylcholine** (anticholinergic psychosis and delirium: the clearest text link to the sane/irrational axis), **hypocretin/orexin** (a measured criterion for wakefulness), and the **cortisol / HPA** stress axis.
* The existing recipe rows `DSM_ROWS` in `Currentwork/UserState/solution_tests.py` are tagged in that file as the earlier session's "engineering rows from the DSM-5 criteria". They are not transmitter statements taken from the DSM-5 text above.
