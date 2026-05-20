# %% [markdown]
# # 01 — Data Exploration
#
# Quick EDA on the staged encounter data. Open this file in VS Code with
# the Jupyter extension and click "Run Below" on each cell.

# %% Setup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme()

df = pd.read_parquet('data/staged/encounters.parquet')
print(f"Loaded {len(df):,} encounters")
df.head()

# %% Shape and dtypes
print(df.shape)
df.dtypes

# %% Class balance (the target is imbalanced)
df['readmit_30d'].value_counts(normalize=True)

# %% Readmit rate by primary diagnosis chapter
rate_by_chapter = (df.groupby('diag_1_chapter')['readmit_30d']
                     .agg(['count', 'mean'])
                     .sort_values('mean', ascending=False))
rate_by_chapter

# %% Plot
fig, ax = plt.subplots(figsize=(10, 5))
rate_by_chapter['mean'].plot.bar(ax=ax)
ax.set_ylabel('30-day readmission rate')
ax.set_title('Readmission rate by ICD-9 chapter')
plt.tight_layout()

# %% Length of stay distribution
fig, ax = plt.subplots(figsize=(10, 4))
df['time_in_hospital'].hist(bins=14, ax=ax)
ax.set_xlabel('Length of stay (days)')
ax.set_title('LOS distribution')
