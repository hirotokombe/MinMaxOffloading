# Edge Computing Task Offloading: Cost-Aware Decision Simulation

A Python simulation that compares a **cost-aware task offloading strategy** with a **random decision baseline** in an edge computing environment. Over a sequence of 120 tasks, the simulation decides whether each task should be processed **locally** or **offloaded to an edge server**, balancing processing delay and energy consumption while enforcing scheduling constraints.

The project uses a one-step, minimax-style decision rule (implemented as `MinimaxPlayer`) and evaluates how changing the relative importance of delay versus energy affects its decisions and cumulative performance.

## Features

- **Local vs. edge execution:** Estimate the delay, energy consumption, and weighted cost of both execution options.
- **Constraint-aware scheduling:** Validate each decision against limits imposed on every four consecutive tasks.
- **Two decision strategies:** Compare a cost-aware, one-step decision-maker with a reproducible random baseline.
- **Three optimization preferences:** Run experiments with delay/energy weights of `0.5`, `0.1`, and `0.9`.
- **Reproducible simulation:** Generate 120 tasks from 20 predefined task types using a fixed random seed (`42`).
- **Visual comparisons:** Display cumulative delay, energy, and cost plots for both strategies.

## How It Works

### 1. Task execution options

Each task is described by five parameters:

| Parameter | Description | Unit |
| --- | --- | --- |
| `Tlocal` | Time to execute the task locally | Seconds (s) |
| `Elocal` | Energy consumed by local execution | Joules (J) |
| `Tcomm` | Communication time needed to offload the task | Seconds (s) |
| `Tedge` | Time to process the task on the edge server | Seconds (s) |
| `Ecomm` | Energy consumed when offloading the task | Joules (J) |

Local execution uses `Tlocal` as its delay and `Elocal` as its energy consumption. Offloading uses `Tcomm + Tedge` as its total delay and `Ecomm` as its energy consumption.

### 2. Weighted cost function

Both options are evaluated using:

```text
Cost = α × Delay + (1 − α) × Energy

Local cost   = α × Tlocal + (1 − α) × Elocal
Offload cost = α × (Tcomm + Tedge) + (1 − α) × Ecomm
```

Here, **`α` (alpha)** controls the trade-off between delay and energy:

| Alpha | Delay weight | Energy weight | Emphasis |
| --- | ---: | ---: | --- |
| `0.5` | 50% | 50% | Balanced |
| `0.1` | 10% | 90% | Energy efficiency |
| `0.9` | 90% | 10% | Lower delay |

The script applies this weighted sum directly; it does not normalize delay and energy into the same physical units.

### 3. Scheduling constraints

For **every window of four consecutive decisions**:

- No more than **two** tasks may run locally.
- No more than **three** tasks may be offloaded.

The `valid_move()` function checks each new action using the three most recent decisions. Before four decisions exist, the full-window rule does not yet apply.

For example, `local → offload → local → offload` is valid, while `local → local → local → offload` violates the local-processing limit.

### 4. Decision strategies

**Cost-aware strategy (`MinimaxPlayer`):** For each task, the player checks whether local execution and offloading are feasible. If both are allowed, it chooses the action with the lower **immediate weighted cost**; ties go to local execution. If only one action is feasible, it chooses that action.

**Random baseline (`run_random_player`):** For each task, randomly select from the feasible actions. A fixed seed makes the baseline reproducible.

> **Algorithm note:** Although the class is named `MinimaxPlayer` in the source code, it implements a **one-step greedy, constraint-aware cost comparison**, not a multi-turn game-tree minimax search or a guarantee of globally minimum cost across all 120 tasks.

## Experimental Setup

| Setting | Value |
| --- | --- |
| Simulation length | 120 tasks |
| Predefined task types | 20 |
| Alpha scenarios | `0.5`, `0.1`, `0.9` |
| Random seed | `42` |
| Compared strategies | Cost-aware (`Minimax`) and random |
| Scheduling rule | At most 2 local and 3 offloaded actions per 4-step window |

The same generated task sequence is reused across all three alpha scenarios. Four separate examples (`A`–`D`) are used for an initial cost-calculation sanity check; they are **not** added as extra task types to the 120-step experiment.

## Technologies

- **Python** — simulation logic and scheduling algorithms
- **Matplotlib** — cumulative performance plots
- **Python standard library (`random`)** — deterministic task generation and baseline decisions

## Getting Started

### Prerequisites

- Python 3
- `pip`
- A Python environment that can display Matplotlib plot windows

### Installation

1. Download or clone the project and open a terminal in its directory.
2. Install the only third-party dependency:

   ```bash
   python -m pip install matplotlib
   ```

3. Place the Python script in the project directory. For a clean repository, rename the provided `main (1).py` file to `main.py`.

### Run the simulation

If you renamed the file:

```bash
python main.py
```

If you kept the uploaded filename:

```bash
python "main (1).py"
```

On systems where Python 3 uses the `python3` command, substitute `python3` for `python`.

## Program Output

Running the script produces the following **console output**:

1. A sanity-check table calculating local and offload costs for scenarios `A`–`D` under each alpha value.
2. Final weighted costs for the cost-aware strategy and random baseline under each alpha value.
3. A three-row decision table showing the 120 task IDs (`T00`–`T19`) and the corresponding actions chosen by each strategy.

It also displays **nine Matplotlib figures** in total, with three plots for each of the three alpha scenarios:

| Plot | What it compares |
| --- | --- |
| Cumulative Delay | Total elapsed processing/communication delay across tasks |
| Cumulative Energy | Total energy consumed across tasks |
| Cumulative Cost | Accumulated weighted delay–energy objective |

These plots help compare how the two strategies behave as task processing continues. The code uses `plt.show()` to **display** figures; it does not automatically export images or CSV files.

## Project Structure

Suggested repository layout after renaming the uploaded script:

```text
edge-task-offloading/
├── main.py       # Simulation, decision strategies, evaluation, and plotting
└── README.md     # Project documentation
```

## Implementation Overview

| Component | Responsibility |
| --- | --- |
| `cost_local()` / `cost_offload()` | Calculate weighted cost for each execution option |
| `valid_move()` | Enforce the four-step feasibility constraints |
| `generate_scenario_120()` | Sample the reproducible 120-task experiment from 20 predefined task types |
| `MinimaxPlayer.choose_action()` | Choose the feasible action with the lowest immediate cost |
| `run_minimax()` | Simulate all 120 cost-aware decisions |
| `run_random_player()` | Simulate a feasible random-decision baseline |
| `evaluate_stepwise()` | Calculate cumulative delay, energy, and cost |
| `plot_results()` | Display performance comparison plots |
| `print_table1_sanity_check()` | Verify cost calculations on the four named example scenarios |
| `main()` | Execute all three experimental scenarios |

## Scope and Limitations

- The simulation uses **predefined task parameters**, not live measurements from physical edge devices or a network.
- Decisions are made **one step at a time**; the cost-aware policy does not optimize the entire 120-task sequence in advance.
- Results depend on the supplied task parameters, the four-step scheduling rule, and the selected alpha value.
- Although reproducible random seeds are used, the script performs **one generated 120-task run** rather than a statistical evaluation across many independent runs.
- Delay and energy are combined directly as a weighted objective, without unit normalization.

## Project Context

This simulation explores a common edge computing trade-off: whether to process tasks locally or transmit them to an edge server. It demonstrates **resource-aware decision-making**, **constraint validation**, **reproducible experimentation**, and **algorithm comparison** in Python.
