"""Figure 1: PH3 significance across the frozen pipeline family, one panel per dataset (passing configs)."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SETS = [('jcmt', 'JCMT 2017'), ('alma_narrow', 'ALMA 2019, PH3 window'), ('alma_wide29', 'ALMA 2019, wide spw29'), ('alma_wide31', 'ALMA 2019, wide spw31')]
fig, axs = plt.subplots(1, 4, figsize=(13, 3.2), sharex=True)
bins = np.arange(-4, 5.01, 0.25)
for ax, (tag, title) in zip(axs, SETS):
    pc = pd.read_csv(os.path.join(ROOT, 'results', tag, 'per_config.csv'))
    z = pc[pc.passes_controls].z_abs.values
    ax.hist(z, bins=bins, color='#257de0', edgecolor='white', linewidth=1)
    ax.axvline(3, color='#191919', lw=1, ls='--')
    ax.text(3.1, ax.get_ylim()[1] * 0.9, '3σ', color='#191919', fontsize=9)
    ax.set_title(f'{title}\nn={len(z)}, median {np.median(z):.2f}, ≥3σ: {np.mean(z>=3)*100:.1f}%', fontsize=9, color='#191919')
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#999999')
    ax.tick_params(colors='#666666', labelsize=8)
    ax.set_xlabel('PH3 absorption significance z (σ_null)', fontsize=8, color='#666666')
axs[0].set_ylabel('pipeline configurations', fontsize=8, color='#666666')
fig.tight_layout()
fig.savefig(os.path.join(ROOT, 'figures', 'fig1_z_distributions.png'), dpi=150)
