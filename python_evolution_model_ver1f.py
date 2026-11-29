import math
import random
import matplotlib.pyplot as plt

catastrophe_interval = 100
catastrophe_severity = 0.5
target_years = 1000

year = 0
years_since_catastrophe = catastrophe_interval // 2
catastrophe_years = []

average_w_history = []
average_unity_history = []
delta_z_history = []
covariance_history = []

test_population = []
test_local_groups = []
test_ideological_groups = []
test_macro_groups = []

delta_z = 0
decay = 0.015
cost = 0.45
synergy = 0.25

humans_average_w = 0
local_groups_average_w = 0 
ideological_groups_average_w = 0
macro_groups_average_w = 0
world_w = 0

humans_average_z = 0
local_groups_average_z = 0 
ideological_groups_average_z = 0
macro_groups_average_z = 0
world_z = 0

level5_covariance = 0
level4_covariance = 0
level3_covariance = 0
level2_covariance = 0


def update_environment_pressure():
    global cost, synergy, decay
    urgency = catastrophe_severity * math.exp(-0.045 * years_since_catastrophe)
    synergy = 0.15 + (0.50 * urgency)
    cost = 0.50 - (0.40 * urgency)
    decay = 0.015 * max(0.0, 1.0 - urgency)


class Human: 
    def __init__(self, initial_z=None):
        global humans_average_z
        if initial_z is None:
            self.z = random.uniform(0.80, 0.95)
        else:
            self.z = initial_z
        self.w = 0.0
        self.base_w = random.gauss(0.0, 0.08)

        humans_average_z += self.z


class Local_Group:
    def __init__(self, humans_list1):
        self.members = humans_list1
        self.local_group_average_w = 0.0
        self.local_group_w = 0.0
        self.local_group_z = 0.0
        self.human_local_covariance = 0.0

    def Local_Group_characteristics(self):
        global local_groups_average_w, local_groups_average_z
        n = len(self.members)
        self.local_group_z = sum(h.z for h in self.members) / n
        self.local_group_average_w = sum(h.w for h in self.members) / n
        self.local_group_w = self.local_group_average_w

        total_wz = sum(h.w * h.z for h in self.members)
        self.human_local_covariance = (total_wz / n) - (self.local_group_w * self.local_group_z)

        local_groups_average_w += self.local_group_w
        local_groups_average_z += self.local_group_z


class Ideological_Group:
    def __init__(self, local_group_list1):
        self.local_groups = local_group_list1
        self.ideological_group_average_w = 0.0
        self.ideological_group_w = 0.0
        self.ideological_group_z = 0.0
        self.local_ideological_covariance = 0.0

    def Ideological_Group_characteristics(self):
        global ideological_groups_average_w, ideological_groups_average_z, level2_covariance
        n = len(self.local_groups)
        self.ideological_group_z = sum(lg.local_group_z for lg in self.local_groups) / n
        self.ideological_group_average_w = sum(lg.local_group_w for lg in self.local_groups) / n
        self.ideological_group_w = self.ideological_group_average_w

        total_wz = sum(lg.local_group_w * lg.local_group_z for lg in self.local_groups)
        self.local_ideological_covariance = (total_wz / n) - (self.ideological_group_w * self.ideological_group_z)

        ideological_groups_average_w += self.ideological_group_w
        ideological_groups_average_z += self.ideological_group_z
        level2_covariance += sum(lg.human_local_covariance for lg in self.local_groups) / n
    

class Macro_Group:
    def __init__(self, ideological_group_list1):
        self.ideological_groups = ideological_group_list1
        self.macro_group_z = 0.0
        self.macro_group_average_w = 0.0
        self.macro_group_w = 0.0
        self.ideological_macro_covariance = 0.0

    def Macro_Group_characteristics(self):
        global macro_groups_average_w, macro_groups_average_z, level3_covariance
        n = len(self.ideological_groups)
        self.macro_group_z = sum(ig.ideological_group_z for ig in self.ideological_groups) / n
        self.macro_group_average_w = sum(ig.ideological_group_w for ig in self.ideological_groups) / n
        self.macro_group_w = self.macro_group_average_w

        total_wz = sum(ig.ideological_group_w * ig.ideological_group_z for ig in self.ideological_groups)
        self.ideological_macro_covariance = (total_wz / n) - (self.macro_group_w * self.macro_group_z)

        macro_groups_average_w += self.macro_group_w
        macro_groups_average_z += self.macro_group_z
        level3_covariance += sum(ig.local_ideological_covariance for ig in self.ideological_groups) / n


class World:
    def __init__(self, macro_group_list1):
        self.macro_groups = macro_group_list1
        self.world_z = 0.0
        self.world_average_w = 0.0
        self.world_w = 0.0

    def World_characteristics(self):
        global world_w, world_z, level4_covariance, level5_covariance
        n = len(self.macro_groups)
        self.world_z = sum(mg.macro_group_z for mg in self.macro_groups) / n
        self.world_average_w = sum(mg.macro_group_w for mg in self.macro_groups) / n
        self.world_w = self.world_average_w
        
        world_w = self.world_w
        world_z = self.world_z

        total_wz = sum(mg.macro_group_w * mg.macro_group_z for mg in self.macro_groups)
        level5_covariance = (total_wz / n) - (self.world_w * self.world_z)
        level4_covariance = sum(mg.ideological_macro_covariance for mg in self.macro_groups) / n


def calculating_data():
    global humans_average_z, local_groups_average_z, ideological_groups_average_z, macro_groups_average_z
    global humans_average_w, local_groups_average_w, ideological_groups_average_w, macro_groups_average_w
    global level2_covariance, level3_covariance, level4_covariance, level5_covariance
    global delta_z

    humans_average_z /= 900
    local_groups_average_z /= 180
    ideological_groups_average_z /= 36
    macro_groups_average_z /= 4

    humans_average_w /= 900
    local_groups_average_w /= 180
    ideological_groups_average_w /= 36
    macro_groups_average_w /= 4

    level3_covariance /= 4
    level2_covariance /= 36

    total_selection = level2_covariance + level3_covariance + level4_covariance + level5_covariance
    delta_z = (total_selection / humans_average_w) - decay if humans_average_w != 0 else -decay

    average_w_history.append((year, humans_average_w, local_groups_average_w, ideological_groups_average_w, macro_groups_average_w, world_w))
    average_unity_history.append((year, humans_average_z, local_groups_average_z, ideological_groups_average_z, macro_groups_average_z, world_z))
    delta_z_history.append((year, delta_z))
    covariance_history.append((year, level2_covariance, level3_covariance, level4_covariance, level5_covariance))

def build_population(parent_local_z_list=None):
    global humans_average_w, local_groups_average_w, ideological_groups_average_w, macro_groups_average_w, world_w
    global humans_average_z, local_groups_average_z, ideological_groups_average_z, macro_groups_average_z, world_z
    global level2_covariance, level3_covariance, level4_covariance, level5_covariance
    global test_population, test_local_groups, test_ideological_groups, test_macro_groups, test_world

    update_environment_pressure()

    humans_average_w = local_groups_average_w = ideological_groups_average_w = macro_groups_average_w = world_w = 0
    humans_average_z = local_groups_average_z = ideological_groups_average_z = macro_groups_average_z = world_z = 0
    level2_covariance = level3_covariance = level4_covariance = level5_covariance = 0

    test_population = []
    test_local_groups = []
    test_ideological_groups = []
    test_macro_groups = []

    baseline_w = 1.0 - synergy

    for i in range(180):
        this_local_group_humans = []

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

            new_human = Human(initial_z=child_z)
            this_local_group_humans.append(new_human)
            test_population.append(new_human)

        group_avg_z = sum(h.z for h in this_local_group_humans) / 5
        for human in this_local_group_humans:
            noise = random.gauss(0, 0.02)
            raw_w = baseline_w - (cost * human.z) + (synergy * group_avg_z) + noise + human.base_w
            human.w = max(0.01, min(1.0, raw_w))

            if catastrophe_interval > 0 and year > 0 and year % catastrophe_interval == 0:
                penalty = catastrophe_severity * (1.0 - human.z)
                human.w *= (1.0 - penalty)

            humans_average_w += human.w

        new_local_group = Local_Group(this_local_group_humans)
        new_local_group.Local_Group_characteristics()
        test_local_groups.append(new_local_group)

        if (i + 1) % 5 == 0:
            new_ideological_group = Ideological_Group(test_local_groups[-5:])
            new_ideological_group.Ideological_Group_characteristics()
            test_ideological_groups.append(new_ideological_group)

            if len(test_ideological_groups) % 9 == 0:
                new_macro_group = Macro_Group(test_ideological_groups[-9:])
                new_macro_group.Macro_Group_characteristics()
                test_macro_groups.append(new_macro_group)

    test_world = World(test_macro_groups)
    test_world.World_characteristics()


def generate_new_population():
    parent_local_z_list = [lg.local_group_z for lg in test_local_groups]
    build_population(parent_local_z_list=parent_local_z_list)


def run_simulation_timeline(max_years):
    global year, years_since_catastrophe
    while year < max_years:
        year += 1
        years_since_catastrophe += 1

        if catastrophe_interval > 0 and year % catastrophe_interval == 0:
            years_since_catastrophe = 0
            catastrophe_years.append(year)
            print(f"*** CATASTROPHE AT YEAR {year} (Interval={catastrophe_interval}y, Severity={catastrophe_severity}) ***")

        if year % 10 == 0:
            generate_new_population()
            calculating_data()

#Initialize/run
build_population()
calculating_data()
run_simulation_timeline(target_years)

# Plot
years = [entry[0] for entry in average_unity_history]

z_humans = [entry[1] for entry in average_unity_history]
z_local  = [entry[2] for entry in average_unity_history]
z_ideo   = [entry[3] for entry in average_unity_history]
z_macro  = [entry[4] for entry in average_unity_history]
z_world  = [entry[5] for entry in average_unity_history]

w_humans = [entry[1] for entry in average_w_history]
w_local  = [entry[2] for entry in average_w_history]
w_ideo   = [entry[3] for entry in average_w_history]
w_macro  = [entry[4] for entry in average_w_history]
w_world  = [entry[5] for entry in average_w_history]

dz_vals  = [entry[1] for entry in delta_z_history]

fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=True)

# unity/z
axes[0].plot(years, z_humans, label="Level 1: Humans")
axes[0].plot(years, z_local,  label="Level 2: Local Groups")
axes[0].plot(years, z_ideo,   label="Level 3: Ideological Groups")
axes[0].plot(years, z_macro,  label="Level 4: Macro Groups")
axes[0].plot(years, z_world,  label="Level 5: World", linewidth=2.5, color="black", linestyle="--")
axes[0].set_ylabel("Unity (Z)")
axes[0].set_title(f"1000-Year Simulation | Catastrophe Interval: {catastrophe_interval} yrs | Severity: {catastrophe_severity}")
axes[0].legend(loc="best")
axes[0].grid(True, alpha=0.3)

# w
axes[1].plot(years, w_humans, label="Level 1: Humans")
axes[1].plot(years, w_local,  label="Level 2: Local Groups")
axes[1].plot(years, w_ideo,   label="Level 3: Ideological Groups")
axes[1].plot(years, w_macro,  label="Level 4: Macro Groups")
axes[1].plot(years, w_world,  label="Level 5: World", linewidth=2.5, color="black", linestyle="--")
axes[1].set_ylabel("Fitness (W) [0 to 1]")
axes[1].legend(loc="best")
axes[1].grid(True, alpha=0.3)

# delta_z
axes[2].plot(years, dz_vals, label="Net Evolutionary Change (ΔZ)", color="crimson", linewidth=2)
axes[2].axhline(0, color="gray", linestyle="--", linewidth=1)
axes[2].set_ylabel("Delta Z (ΔZ)")
axes[2].set_xlabel("Year")
axes[2].legend(loc="best")
axes[2].grid(True, alpha=0.3)

for c_year in catastrophe_years:
    for ax in axes:
        ax.axvline(c_year, color="darkorange", linestyle=":", linewidth=1.8)

plt.tight_layout()
plt.show()
