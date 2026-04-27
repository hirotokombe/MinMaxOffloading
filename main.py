import random
import matplotlib.pyplot as plt

# Use ggplot style for plotting (consistent across runs)
plt.style.use("ggplot")

###############################################################################
# GLOBAL PARAMETERS (DO NOT CHANGE unless explicitly instructed)
###############################################################################
NUM_STEPS = 120

# Weighting factor: cost = alpha * (delay) + (1 - alpha) * (energy)
# You must evaluate THREE scenarios:
# alpha = 0.5, 0.1, 0.9
ALPHA_SCENARIOS = [0.5, 0.1, 0.9]

###############################################################################
# 1. PREDEFINED TASK PARAMETER SETS (20 scenarios)
###############################################################################
# Each task is represented by:
# Tlocal : local processing time (s)
# Elocal : local energy consumption (J)
# Tcomm : communication delay for offloading (s)
# Tedge : edge processing time (s)
# Ecomm : transmission energy for offloading (J)
# IMPORTANT: Treat these as the "resource states / task types" that may occur.
# Do not modify the numbers.

PREDEFINED_20 = [
    {"Tlocal": 5.0, "Elocal": 6.0, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 1.0},
    {"Tlocal": 6.0, "Elocal": 5.5, "Tcomm": 1.2, "Tedge": 1.0, "Ecomm": 1.0},
    {"Tlocal": 5.0, "Elocal": 6.0, "Tcomm": 0.8, "Tedge": 1.0, "Ecomm": 1.2},
    {"Tlocal": 5.5, "Elocal": 5.0, "Tcomm": 1.0, "Tedge": 0.8, "Ecomm": 1.0},
    {"Tlocal": 6.0, "Elocal": 7.0, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 1.0},
    {"Tlocal": 10.0, "Elocal": 1.1, "Tcomm": 0.1, "Tedge": 0.9, "Ecomm": 11.1},
    {"Tlocal": 11.8, "Elocal": 1.2, "Tcomm": 0.5, "Tedge": 0.5, "Ecomm": 11.3},
    {"Tlocal": 11.5, "Elocal": 2.0, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 13.0},
    {"Tlocal": 11.2, "Elocal": 1.5, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 13.4},
    {"Tlocal": 11.6, "Elocal": 2.0, "Tcomm": 1.1, "Tedge": 1.0, "Ecomm": 13.1},
    {"Tlocal": 1.0, "Elocal": 10.5, "Tcomm": 11.5, "Tedge": 0.5, "Ecomm": 1.0},
    {"Tlocal": 1.0, "Elocal": 10.2, "Tcomm": 11.0, "Tedge": 0.1, "Ecomm": 1.0},
    {"Tlocal": 1.5, "Elocal": 10.0, "Tcomm": 10.5, "Tedge": 1.0, "Ecomm": 1.5},
    {"Tlocal": 1.5, "Elocal": 11.0, "Tcomm": 11.0, "Tedge": 0.5, "Ecomm": 1.2},
    {"Tlocal": 1.3, "Elocal": 9.3, "Tcomm": 11.2, "Tedge": 0.1, "Ecomm": 1.4},
    {"Tlocal": 2.0, "Elocal": 2.0, "Tcomm": 2.2, "Tedge": 9.0, "Ecomm": 9.5},
    {"Tlocal": 2.2, "Elocal": 2.5, "Tcomm": 2.2, "Tedge": 9.0, "Ecomm": 9.8},
    {"Tlocal": 2.0, "Elocal": 2.5, "Tcomm": 2.0, "Tedge": 9.0, "Ecomm": 9.0},
    {"Tlocal": 2.5, "Elocal": 2.5, "Tcomm": 2.8, "Tedge": 9.0, "Ecomm": 9.4},
    {"Tlocal": 2.1, "Elocal": 2.3, "Tcomm": 2.2, "Tedge": 9.0, "Ecomm": 9.3},
]

SCENARIOS_AD = {
    "A": {"Tlocal": 3.0, "Elocal": 4.0, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 1.5},
    "B": {"Tlocal": 1.8, "Elocal": 2.0, "Tcomm": 1.5, "Tedge": 1.0, "Ecomm": 2.0},
    "C": {"Tlocal": 2.0, "Elocal": 2.5, "Tcomm": 2.0, "Tedge": 1.0, "Ecomm": 1.5},
    "D": {"Tlocal": 2.5, "Elocal": 3.0, "Tcomm": 1.0, "Tedge": 1.0, "Ecomm": 2.5},
}

###############################################################################
# 2. COST FUNCTIONS (Task a)
###############################################################################
def cost_local(task, alpha):
    """
    Weighted cost if the task is processed locally.
    cost = alpha * (delay) + (1 - alpha) * (energy)

    where:
    delay = Tlocal
    energy = Elocal
    """

    delay = task["Tlocal"]
    energy = task["Elocal"]
    return alpha * delay + (1 - alpha) * energy


def cost_offload(task, alpha):
    """Weighted cost if the task is offloaded.
    cost = alpha * (delay) + (1 - alpha) * (energy)

    where:
    delay = Tcomm + Tedge
    energy = Ecomm
    """

    delay = task["Tcomm"] + task["Tedge"]
    energy = task["Ecomm"]
    return alpha * delay + (1 - alpha) * energy


###############################################################################
# 3. FEASIBILITY RULE (Task b)
###############################################################################
# Over ANY 4 consecutive steps:
# - No more than 2 "local"
# - No more than 3 "offload"
def valid_move(last_moves, new_move):
    """
    Check whether appending 'new_move' to the decision history violates
    the 4-step constraint rule.

    Parameters
    ----------
    last_moves : list[str]
        The most recent decisions. You may assume it contains at most the last 3.
    new_move : str
        Either "local" or "offload".

    Returns
    -------
    bool
        True if the move is feasible, False otherwise.
    """

    window = last_moves + [new_move]

    # If we don't have a full 4-step window yet, nothing can violate the rule
    if len(window) < 4:
        return True

    # Enforce constraints on this 4-step window
    if window.count("local") > 2:
        return False
    if window.count("offload") > 3:
        return False

    return True


###############################################################################
# 4. SCENARIO GENERATION (provided)
###############################################################################
def generate_scenario_120(seed=42):
    """
    Creates a list of 120 tasks by randomly sampling from PREDEFINED_20.

    Notes
    -----
    - This is the "time series" of tasks for the experiment.
    - The random seed is fixed by default to ensure that all students compare
      results on the same underlying scenario.
    """
    rng = random.Random(seed)
    tasks = [rng.choice(PREDEFINED_20) for _ in range(NUM_STEPS)]
    return tasks


###############################################################################
# 5. PLAYERS (Task c)
###############################################################################
class MinimaxPlayer:
    """
    Player 1: Edge Manager
    In this mini project, implement a minimax-style (one-step) decision rule
    that selects
    between "local" and "offload" at each step to minimize (weighted) cost,
    while respecting the 4-step feasibility constraints.
    """

    def choose_action(self, task, last_moves, alpha):
        """
        Choose "local" or "offload" for the current task.

        Requirements
        ------------
        1) Must enforce the 4-step feasibility rule via valid_move().
        2) If both actions are feasible, choose the action that produces the
           smaller immediate weighted cost.
        3) If only one action is feasible, must choose the feasible one.

        Returns
        -------
        str : "local" or "offload"
        """

        local_ok = valid_move(last_moves, "local")
        offload_ok = valid_move(last_moves, "offload")

        # If both actions are feasible, pick the lower immediate cost
        if local_ok and offload_ok:
            c_local = cost_local(task, alpha)
            c_offload = cost_offload(task, alpha)

            # Deterministic tie-break: choose "local" if equal
            if c_local <= c_offload:
                return "local"
            return "offload"

        # If only one action is feasible, must choose it
        if local_ok:
            return "local"
        return "offload"


def run_minimax(tasks, alpha):
    """
    Run the minimax player for the full 120-step scenario.

    Returns
    -------
    moves : list[str]
    total_cost : float
    """
    player = MinimaxPlayer()
    last3 = []
    moves = []
    total_cost = 0.0

    for tdict in tasks:
        action = player.choose_action(tdict, last3, alpha)

        # Compute the step cost under the chosen action
        if action == "local":
            step_cost = cost_local(tdict, alpha)
        else:
            step_cost = cost_offload(tdict, alpha)

        moves.append(action)
        total_cost += step_cost

        # Keep only the most recent 3 moves (history for 4-step rule)
        last3.append(action)
        if len(last3) > 3:
            last3.pop(0)

    return moves, total_cost


def run_random_player(tasks, alpha, seed=42):
    """
    Baseline: choose randomly among feasible actions at each step.

    Notes
    -----
    - This baseline is intentionally simple.
    - We fix a seed so your Random baseline is reproducible.
    """
    rng = random.Random(seed)
    last3 = []
    moves = []
    total_cost = 0.0

    for tdict in tasks:
        feasible = []
        if valid_move(last3, "local"):
            feasible.append("local")
        if valid_move(last3, "offload"):
            feasible.append("offload")

        # Under the given rule, at least one move should always be feasible.
        action = rng.choice(feasible)

        if action == "local":
            step_cost = cost_local(tdict, alpha)
        else:
            step_cost = cost_offload(tdict, alpha)

        moves.append(action)
        total_cost += step_cost

        last3.append(action)
        if len(last3) > 3:
            last3.pop(0)

    return moves, total_cost


###############################################################################
# 6. EVALUATION UTILITIES (provided)
###############################################################################
def evaluate_stepwise(tasks, moves, alpha):
    """
    Compute cumulative delay, cumulative energy, and cumulative cost arrays.

    Returns
    -------
    delay_arr : list[float]
    energy_arr : list[float]
    cost_arr : list[float]
    """
    delay_arr = []
    energy_arr = []
    cost_arr = []

    cum_delay = 0.0
    cum_energy = 0.0
    cum_cost = 0.0

    for i, tdict in enumerate(tasks):
        if moves[i] == "local":
            step_delay = tdict["Tlocal"]
            step_energy = tdict["Elocal"]
        else:
            step_delay = tdict["Tcomm"] + tdict["Tedge"]
            step_energy = tdict["Ecomm"]

        step_cost = alpha * step_delay + (1 - alpha) * step_energy

        cum_delay += step_delay
        cum_energy += step_energy
        cum_cost += step_cost

        delay_arr.append(cum_delay)
        energy_arr.append(cum_energy)
        cost_arr.append(cum_cost)

    return delay_arr, energy_arr, cost_arr


def plot_results(alpha, d_minimax, e_minimax, c_minimax, d_rand, e_rand, c_rand):
    steps = range(1, NUM_STEPS + 1)

    # 1) Delay
    plt.figure(figsize=(8, 5))
    plt.plot(steps, d_minimax, label="Minimax")
    plt.plot(steps, d_rand, label="Random")
    plt.title(f"Cumulative Delay (alpha={alpha})")
    plt.xlabel("Step")
    plt.ylabel("Delay")
    plt.legend()
    plt.show()

    # 2) Energy
    plt.figure(figsize=(8, 5))
    plt.plot(steps, e_minimax, label="Minimax")
    plt.plot(steps, e_rand, label="Random")
    plt.title(f"Cumulative Energy (alpha={alpha})")
    plt.xlabel("Step")
    plt.ylabel("Energy")
    plt.legend()
    plt.show()

    # 3) Cost
    plt.figure(figsize=(8, 5))
    plt.plot(steps, c_minimax, label="Minimax")
    plt.plot(steps, c_rand, label="Random")
    plt.title(f"Cumulative Cost (alpha={alpha})")
    plt.xlabel("Step")
    plt.ylabel("Cost")
    plt.legend()
    plt.show()


def print_3row_table(tasks, moves_minimax, moves_random):
    """
    Print a 3-row table:
    Row 1: Task IDs (T00..T19) based on PREDEFINED_20 indices
    Row 2: Minimax decisions
    Row 3: Random decisions
    """
    print("\nTABLE (3 rows => tasks, minimax, random):\n")

    # Row 1: tasks
    print("Tasks: ", end="")
    for tdict in tasks:
        idx = PREDEFINED_20.index(tdict)
        print(f"T{idx:02d}", end=" ")
    print()

    # Row 2: minimax
    print("Minimax: ", end="")
    for mv in moves_minimax:
        print(f"{mv:6}", end=" ")
    print()

    # Row 3: random
    print("Random: ", end="")
    for mv in moves_random:
        print(f"{mv:6}", end=" ")
    print("\n")

def print_table1_sanity_check():
    print("\n" + "=" * 72)
    print("Task (a) sanity check: Table 1 Scenarios (A–D)")
    for alpha in ALPHA_SCENARIOS:
        print("-" * 72)
        print(f"alpha = {alpha}")
        print("Scenario | Local cost | Offload cost | Lower immediate cost")
        print("-" * 72)

        for name, task in SCENARIOS_AD.items():
            cL = cost_local(task, alpha)
            cO = cost_offload(task, alpha)

            if cL < cO:
                best = "local"
            elif cO < cL:
                best = "offload"
            else:
                best = "tie (choose local)"

            print(f"{name:^8} | {cL:10.3f} | {cO:11.3f} | {best}")

###############################################################################
# MAIN (provided)
###############################################################################
def main():

    # Sanity check for Scenario A-D
    print_table1_sanity_check()

    # 1) Generate the shared 120-step task sequence (fixed seed)
    tasks_120 = generate_scenario_120(seed=42)

    # 2) Run experiments for the three required alpha scenarios
    for alpha in ALPHA_SCENARIOS:
        print("=" * 72)
        print(f"alpha = {alpha}")

        # Minimax
        moves_minimax, cost_minimax = run_minimax(tasks_120, alpha)
        print(f"Minimax final cost: {cost_minimax:.2f}")

        # Random baseline (fixed seed so it is reproducible across alpha)
        moves_random, cost_random = run_random_player(tasks_120, alpha, seed=42)
        print(f"Random final cost: {cost_random:.2f}")

        # Stepwise evaluation for plotting
        dM, eM, cM = evaluate_stepwise(tasks_120, moves_minimax, alpha)
        dR, eR, cR = evaluate_stepwise(tasks_120, moves_random, alpha)

        # Print decision table (optional but useful for debugging)
        print_3row_table(tasks_120, moves_minimax, moves_random)

        # Plots
        plot_results(alpha, dM, eM, cM, dR, eR, cR)


if __name__ == "__main__":
    main()
