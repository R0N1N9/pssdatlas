# Score the candidate variants in variants.csv with AlphaGenome.
# Paste this whole file into one cell of a Google Colab notebook and run it.
# Written from the alphagenome 2.1.0 package source; NOT yet run against the
# live service. Outputs are research predictions, not medical results.
#
# First cell in Colab (run once):   !pip install alphagenome

import getpass
import pandas as pd
from alphagenome.data import genome
from alphagenome.models.v1 import dna_client, variant_scorers

# rsid, gene, chromosome, position (hg38, 1-based), reference, alternate
VARIANTS = [
    ('rs6311', 'HTR2A', 'chr13', 46897343, 'C', 'T'),
    ('rs6313', 'HTR2A', 'chr13', 46895805, 'G', 'A'),
    ('rs6295', 'HTR1A', 'chr5', 63962738, 'C', 'G'),
    ('rs1800497', 'ANKK1/DRD2', 'chr11', 113400106, 'G', 'A'),
    ('rs3813929', 'HTR2C', 'chrX', 114584047, 'C', 'T'),
    ('rs6318', 'HTR2C', 'chrX', 114731326, 'C', 'G'),
    ('rs6280', 'DRD3', 'chr3', 114171968, 'C', 'T'),
    ('rs1800544', 'ADRA2A', 'chr10', 111076745, 'G', 'C'),
    ('rs6265', 'BDNF', 'chr11', 27658369, 'C', 'T'),
    ('rs523349', 'SRD5A2', 'chr2', 31580636, 'G', 'C'),
    ('rs762551', 'CYP1A2', 'chr15', 74749576, 'C', 'A'),
    ('rs35599367', 'CYP3A4', 'chr7', 99768693, 'G', 'A'),
]

# The key is typed into a hidden prompt, so it is never saved in the notebook.
model = dna_client.create(getpass.getpass('AlphaGenome API key: '))

tables = []
for rsid, gene, chrom, pos, ref, alt in VARIANTS:
    variant = genome.Variant(chromosome=chrom, position=pos,
                             reference_bases=ref, alternate_bases=alt, name=rsid)
    interval = variant.reference_interval.resize(dna_client.SEQUENCE_LENGTH_1MB)
    try:
        scores = model.score_variant(interval=interval, variant=variant)
        df = variant_scorers.tidy_scores(scores)
        df.insert(0, 'candidate_gene', gene)
        df.insert(0, 'rsid', rsid)
        tables.append(df)
        print(rsid, gene, 'done:', len(df), 'rows')
    except Exception as e:  # keep going if one variant fails
        print(rsid, gene, 'FAILED:', e)

all_scores = pd.concat(tables, ignore_index=True)
all_scores.to_csv('alphagenome_all_scores.csv', index=False)

# Keep rows for nervous-system and liver tissues, whatever the column is called.
text = all_scores.astype(str)
keep = text.apply(lambda col: col.str.contains(
    'brain|cortex|hypothal|spinal|nerve|neuron|accumbens|liver', case=False)).any(axis=1)
subset = all_scores[keep]
subset.to_csv('alphagenome_neural_liver_scores.csv', index=False)
print(len(all_scores), 'rows in total;', len(subset), 'for neural and liver tissues')
print('Columns:', list(all_scores.columns))
