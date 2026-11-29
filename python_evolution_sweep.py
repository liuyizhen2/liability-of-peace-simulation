import math
import random
import numpy as np
import matplotlib.pyplot as plt

intervals = [20, 30, 40, 50, 70, 100, 150, 200]
severities = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
target_years = 500


class Human:
    def __init__(self, initial_z=None):
        self.z = random.uniform(0.80, 0.95) if initial_z is None else initial_z
        self.w = 0.0
        self.base_w = random.gauss(0.0, 0.08)


class Local_Group:
    def __init__(self, members):
        self.members = members
        n = len(members)
        self.local_group_z = sum(h.z for h in members) / n
        self.local_group_w = sum(h.w for h in members) / n
        total_wz = sum(h.w * h.z for h in members)
        self.human_local_covariance = (total_wz / n) - (self.local_group_w * self.local_group_z)


class Ideological_Group:
    def __init__(self, local_groups):
        self.local_groups = local_groups
        n = len(local_groups)
        self.ideological_group_z = sum(lg.local_group_z for lg in local_groups) / n
        self.ideological_group_w = sum(lg.local_group_w for lg in local_groups) / n
        total_wz = sum(lg.local_group_w * lg.local_group_z for lg in local_groups)
        self.local_ideological_covariance = (total_wz / n) - (self.ideological_group_w * self.ideological_group_z)
        self.mean_local_cov = sum(lg.human_local_covariance for lg in local_groups) / n


class Macro_Group:
    def __init__(self, ideo_groups):
        self.ideological_groups = ideo_groups
        n = len(ideo_groups)
        self.macro_group_z = sum(ig.ideological_group_z for ig in ideo_groups) / n
        self.macro_group_w = sum(ig.ideological_group_w for ig in ideo_groups) / n
        total_wz = sum(ig.ideological_group_w * ig.ideological_group_z for ig in ideo_groups)
        self.ideological_macro_covariance = (total_wz / n) - (self.macro_group_w * self.macro_group_z)
        self.mean_ideo_cov = sum(ig.local_ideological_covariance for ig in ideo_groups) / n
        self.mean_local_cov = sum(ig.mean_local_cov for ig in ideo_groups) / n


class World:
    def __init__(self, macro_groups):
        self.macro_groups = macro_groups
        n = len(macro_groups)
        self.world_z = sum(mg.macro_group_z for mg in macro_groups) / n
        self.world_w = sum(mg.macro_group_w for mg in macro_groups) / n
        total_wz = sum(mg.macro_group_w * mg.macro_group_z for mg in macro_groups)

        self.cov5 = (total_wz / n) - (self.world_w * self.world_z)
        self.cov4 = sum(mg.ideological_macro_covariance for mg in macro_groups) / n
        self.cov3 = sum(mg.mean_ideo_cov for mg in macro_groups) / n
        self.cov2 = sum(mg.mean_local_cov for mg in macro_groups) / n


def run_single_simulation(cat_interval, cat_severity, max_years=500):
    year = 0
    years_since_cat = cat_interval // 2
    delta_z = 0.0

    w_history = []
    z_history = []

    def step_generation(parent_local_z_list=None, is_catastrophe=False):
        nonlocal delta_z

        urgency = cat_severity * math.exp(-0.045 * years_since_cat)
        synergy = 0.15 + (0.50 * urgency)
        cost = 0.50 - (0.40 * urgency)
        decay = 0.015 * max(0.0, 1.0 - urgency)
        baseline_w = 1.0 - synergy

        local_groups = []
        ideo_groups = []
        macro_groups = []

        for i in range(180):
            members = []
            if parent_local_z_list is None:
                macro_idx = i // 45
                macro_offsets = [-0.15, -0.05, 0.05, 0.15]
                group_base_z = 0.80 + macro_offsets[macro_idx]
            else:
                group_base_z = parent_local_z_list[i]

            for j in range(5):
                if parent_local_z_list is None:
                    child_z = max(0.05, min(0.98, group_base_z + random.uniform(-0.05, 0.05)))
                else:
                    mutation = random.uniform(-0.04, 0.04)
                    child_z = max(0.0, min(1.0, group_base_z + delta_z + mutation))
                members.append(Human(initial_z=child_z))

            group_avg_z = sum(h.z for h in members) / 5
            for h in members:
                noise = random.gauss(0, 0.02)
                raw_w = baseline_w - (cost * h.z) + (synergy * group_avg_z) + noise + h.base_w
                h.w = max(0.01, min(1.0, raw_w))

                if is_catastrophe:
                    penalty = cat_severity * (1.0 - h.z)
                    h.w *= (1.0 - penalty)

            lg = Local_Group(members)
            local_groups.append(lg)

            if (i + 1) % 5 == 0:
                ig = Ideological_Group(local_groups[-5:])
                ideo_groups.append(ig)

                if len(ideo_groups) % 9 == 0:
                    mg = Macro_Group(ideo_groups[-9:])
                    macro_groups.append(mg)

        world = World(macro_groups)

        total_selection = world.cov2 + world.cov3 + world.cov4 + world.cov5
        delta_z = (total_selection / world.world_w) - decay if world.world_w != 0 else -decay

        w_history.append(world.world_w)
        z_history.append(world.world_z)
        return [lg.local_group_z for lg in local_groups]

    current_local_z = step_generation(parent_local_z_list=None, is_catastrophe=False)

    while year < max_years:
        year += 1
        years_since_cat += 1
        cat_now = False

        if cat_interval > 0 and year % cat_interval == 0:
            years_since_cat = 0
            cat_now = True

        if year % 10 == 0:
            current_local_z = step_generation(parent_local_z_list=current_local_z, is_catastrophe=cat_now)

    mean_w = sum(w_history) / len(w_history)
    final_z = z_history[-1]
    min_w = min(w_history)
    return mean_w, final_z, min_w


num_trials = 25

mean_w_grid = np.zeros((len(severities), len(intervals)))
final_z_grid = np.zeros((len(severities), len(intervals)))
min_w_grid = np.zeros((len(severities), len(intervals)))

final_z_std = np.zeros((len(severities), len(intervals)))

for r, sev in enumerate(severities):
    for c, interval in enumerate(intervals):
        w_trials, z_trials, minw_trials = [], [], []

        for seed in range(num_trials):
            random.seed(seed)
            mw, fz, minw = run_single_simulation(interval, sev, target_years)
            w_trials.append(mw)
            z_trials.append(fz)
            minw_trials.append(minw)

        mean_w_grid[r, c] = np.mean(w_trials)
        final_z_grid[r, c] = np.mean(z_trials)
        min_w_grid[r, c] = np.mean(minw_trials)
        final_z_std[r, c] = np.std(z_trials)

best_w_idx = np.unravel_index(np.argmax(mean_w_grid), mean_w_grid.shape)
best_z_idx = np.unravel_index(np.argmax(final_z_grid), final_z_grid.shape)
best_minw_idx = np.unravel_index(np.argmax(min_w_grid), min_w_grid.shape)

print("\n Optimal Catastrophe Regimes over 500 Years")
print(f"1. Max Mean Fitness (W):   Interval = {intervals[best_w_idx[1]]} yrs | Severity = {severities[best_w_idx[0]]} -> Mean W = {mean_w_grid[best_w_idx]:.4f}")
print(f"2. Max Final Unity (Z):    Interval = {intervals[best_z_idx[1]]} yrs | Severity = {severities[best_z_idx[0]]} -> Final Z = {final_z_grid[best_z_idx]:.4f}")
print(f"3. Best Crisis Floor (min W): Interval = {intervals[best_minw_idx[1]]} yrs | Severity = {severities[best_minw_idx[0]]} -> Min W = {min_w_grid[best_minw_idx]:.4f}")


#   plot
fig, axes = plt.subplots(3, 1, figsize=(10, 16))

titles = [
    "Standard 1: Fitness (W)\n(Maximize Fitness)",
    "Standard 2: Unity (Z)\n(Maximize Unity)",
    "Standard 3: Minimum Fitness (min W)\n(Crisis Resilience)"

]
grids = [mean_w_grid, final_z_grid, min_w_grid]
cmaps = ["viridis", "plasma", "magma"]

for ax, title, grid, cmap in zip(axes, titles, grids, cmaps):
    im = ax.imshow(grid, origin="lower", aspect="auto", cmap=cmap)
    ax.set_xticks(range(len(intervals)))
    ax.set_xticklabels(intervals)
    ax.set_yticks(range(len(severities)))
    ax.set_yticklabels(severities)
    ax.set_xlabel("Catastrophe Interval (Years)", labelpad=6)
    ax.set_ylabel("Catastrophe Severity", labelpad=6)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)

    for r in range(len(severities)):
        for c in range(len(intervals)):
            val = grid[r, c]
            text_color = "white" if val < (grid.min() + grid.max()) / 2 else "black"
            ax.text(c, r, f"{val:.2f}", ha="center", va="center", color=text_color, fontsize=9)

plt.subplots_adjust(left=0.10, right=0.92, top=0.95, bottom=0.05, hspace=0.42)
plt.show()