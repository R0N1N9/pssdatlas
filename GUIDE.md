# PSSD Atlas in plain English

*For anyone: patients, families, clinicians who are new to this, journalists. No science background needed. Researchers who want methods and numbers should read [RESEARCHERS.md](RESEARCHERS.md).*

> **This is not medical advice.** Nothing here tells anyone to start, stop or change a treatment. Please talk to a doctor about your own care.

## What is PSSD?

Some people who take certain medicines find that sexual problems, and often genital numbness, emotional flatness or loss of pleasure, **continue after they stop the medicine**, sometimes for years. When this follows antidepressants called SSRIs or SNRIs, it is called **post-SSRI sexual dysfunction (PSSD)**. Similar long-lasting problems are described after finasteride (a hair-loss and prostate drug) and isotretinoin (an acne drug).

People also describe the same symptoms after other psychiatric medicines, such as **mirtazapine** and **antipsychotics** (olanzapine, quetiapine, aripiprazole). These cases are rarely studied. This project pays special attention to them.

Nobody yet knows what causes PSSD, there is no test that confirms it, and there is no proven treatment.

## What is this project?

A free, open toolkit that does three things:

1. **Collects the research in one place.** It gathers every study it can find on PSSD and related conditions (522 records as of December 2026) and shows what kind of evidence exists for each idea about the cause. You can browse it on the [report page](docs/index.html).
2. **Looks for patterns in public data.** For example, it checks the US Food and Drug Administration's database of side-effect reports to see whether genital numbness is reported more often with some medicines than with others.
3. **Plans the studies that are still missing.** It writes up what a real study with patients should measure, so that research groups can pick it up.

## What has it found so far?

Each finding below says what it means and what it does **not** mean.

### 1. Genital numbness is reported more often with mirtazapine and some antipsychotics

In the FDA's side-effect database, after removing every report that also mentions an SSRI, SNRI, finasteride or isotretinoin:

- **Mirtazapine** had about **25 times** more genital-numbness reports than expected.
- **Aripiprazole** had about **10 times** more.
- **Olanzapine** and **quetiapine** had about **3 to 4 times** more, but these rest on only 5 and 7 reports, so they are weak.
- Unrelated medicines (for diabetes, cholesterol, stomach acid, infections) showed **no** increase. Two other psychiatric medicines (lamotrigine and buspirone) had **no** reports at all.

**What it means:** doctors and researchers should not assume PSSD-like symptoms only follow SSRIs. Studies and patient registries should include people harmed by these other medicines.

**What it does not mean:** it does not prove these medicines cause numbness, and it says nothing about how often it happens. Side-effect reports are sent in voluntarily, many people never report, publicity changes who reports, and some of these people may have taken an SSRI earlier without it being recorded. A 2025 survey of young people found persistent numbness was rare (1%) in people who had only taken sedatives or antipsychotics. Details: [research/faers_bayesian.md](research/faers_bayesian.md) and [research/manuscript_faers.md](research/manuscript_faers.md).

### 2. Animal data hint at lasting brain changes, but the evidence is thin

Rats given paroxetine (an SSRI) for two weeks still showed small gene-activity changes in a reward area of the brain a month after stopping. When we re-analysed the published data, the change was weak, because only 4 animals per group were studied.

**What it means:** this is one reason scientists think PSSD may involve lasting changes in the brain.

**What it does not mean:** it is not proof, and rats are not people. Details: [analysis/REANALYSIS.md](analysis/REANALYSIS.md).

### 3. Is the numbness in the nerves or in the brain? Still unclear

New in 2025–2026: one small clinic study found that standard nerve-signal tests were **normal** in 8 of 9 PSSD patients, which points to the brain. Another found that 43 men with PSSD mostly had **abnormal** touch-sensation tests and changes in penile tissue. These tests measure different things, so they do not truly conflict. The right next step is to test the same patients with several methods at once. Details: [research/proposal.md](research/proposal.md), section 2a.

### 4. Computer predictions about genes and cells are only leads

We used AI models to guess which gene variants or cell changes might matter. One gene variant (in a serotonin receptor gene, *HTR2C*) stood out, but it is very common, so it cannot explain a rare condition on its own. These are guesses to test, not findings. Details: [research/alphagenome_results.md](research/alphagenome_results.md), [research/cellgemma_summary.md](research/cellgemma_summary.md).

### 5. No trials are open

As of December 2026 we found **no** registered clinical trial recruiting people with persistent sexual dysfunction after a medicine. Details: [research/open_trials.md](research/open_trials.md).

## How to read the report page

The [report page](docs/index.html) has a switch at the top for **Plain English** or **Scientific** wording, and a second switch for which medicines to show (all, SSRIs/SNRIs, or antipsychotics and mirtazapine).

- **Evidence grid:** each row is an idea about the cause and each column is a kind of study. Darker squares mean more papers. A pale row means that idea has barely been tested in people.
- **Drug-safety chart:** each dot shows how much more often a side effect is reported with a medicine than expected. A line crossing "1" means no clear difference.
- **Paper list:** search and filter every study, and download the list.

## Words you will see

| Word | Meaning |
|---|---|
| Hypothesis | An idea about the cause that still has to be tested |
| Biomarker | Something measurable (a blood test, a scan) that shows a condition is present |
| FAERS | The US FDA's database of side-effect reports |
| Signal | A side effect reported more often than expected; a reason to look closer, not proof |
| ROR / IC | Two ways of measuring a signal; higher means more reports than expected |
| Case-control study | A study comparing people with a condition to similar people without it |
| Neurosteroids | Calming chemicals the brain makes from cholesterol |
| Small-fibre neuropathy | Damage to the thinnest nerves in the skin, which carry touch, pain and temperature |

## What would help most now

Studies in real patients with matched controls. One is about to start in Australia (the DAWN study at the Florey Institute), and the PSSD Network runs a patient registry. See [research/literature_update_2026-12.md](research/literature_update_2026-12.md).

## Related project

[pssdsim](https://github.com/R0N1N9/pssdsim) is a computer simulation of the ideas above. It is a thinking tool, not evidence, and it has not yet been checked against real data.
