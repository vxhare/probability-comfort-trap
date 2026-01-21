#!/usr/bin/env python3
"""
Probability Comfort Trap Simulation

Models how randomness catches people who bet on being lost in statistical noise.

Key insight: People calculate "what are the odds THIS time?" instead of
"what are the odds EVER?" - and randomness exploits that cognitive bias.
"""

import random
import statistics
from dataclasses import dataclass
from typing import Optional


@dataclass
class Actor:
    """Someone engaging in behavior that random selection might catch."""
    name: str
    selection_rate: float      # Probability of being selected per event (e.g., 0.02 = 2%)
    exposure_frequency: int    # How many times per year they're exposed
    perceived_risk: float      # What they THINK their risk is (usually wrong)
    years_active: int = 0      # How long they've been doing this
    total_exposures: int = 0   # Total times exposed to random selection
    caught: bool = False
    caught_on_exposure: Optional[int] = None

    @property
    def actual_cumulative_risk(self) -> float:
        """Real probability of being caught at least once."""
        if self.total_exposures == 0:
            return 0.0
        return 1 - (1 - self.selection_rate) ** self.total_exposures

    @property
    def delusion_factor(self) -> float:
        """Gap between actual risk and perceived risk."""
        return self.actual_cumulative_risk - self.perceived_risk

    @property
    def expected_exposures_to_catch(self) -> float:
        """Average number of exposures before getting caught."""
        if self.selection_rate == 0:
            return float('inf')
        return 1 / self.selection_rate


def simulate_random_selection(actor: Actor) -> bool:
    """Simulate one random selection event. Returns True if caught."""
    return random.random() < actor.selection_rate


def run_simulation(actor: Actor, max_years: int = 50) -> Actor:
    """Run simulation until actor is caught or max_years reached."""
    for year in range(max_years):
        actor.years_active = year + 1

        for _ in range(actor.exposure_frequency):
            actor.total_exposures += 1

            if simulate_random_selection(actor):
                actor.caught = True
                actor.caught_on_exposure = actor.total_exposures
                return actor

    return actor


def run_population_simulation(
    actors: list[Actor],
    max_years: int = 50,
    num_trials: int = 1000
) -> dict:
    """Run simulation across population multiple times for statistical analysis."""

    results = {actor.name: [] for actor in actors}

    for trial in range(num_trials):
        for actor_template in actors:
            # Create fresh copy for each trial
            actor = Actor(
                name=actor_template.name,
                selection_rate=actor_template.selection_rate,
                exposure_frequency=actor_template.exposure_frequency,
                perceived_risk=actor_template.perceived_risk
            )

            result = run_simulation(actor, max_years)
            results[actor.name].append(result)

    return results


def analyze_results(results: dict) -> None:
    """Print analysis of simulation results."""

    print("\n" + "=" * 70)
    print("PROBABILITY COMFORT TRAP SIMULATION RESULTS")
    print("=" * 70)

    for name, trials in results.items():
        caught_trials = [t for t in trials if t.caught]
        catch_rate = len(caught_trials) / len(trials) * 100

        print(f"\n{'─' * 70}")
        print(f"ACTOR: {name}")
        print(f"{'─' * 70}")

        # Get template info from first trial
        template = trials[0]
        print(f"Selection rate per event:  {template.selection_rate:.2%}")
        print(f"Exposures per year:        {template.exposure_frequency}")
        print(f"Perceived lifetime risk:   {template.perceived_risk:.1%}")
        print(f"Expected events to catch:  {template.expected_exposures_to_catch:.0f}")

        print(f"\nSIMULATION RESULTS ({len(trials)} trials):")
        print(f"  Catch rate:              {catch_rate:.1f}%")

        if caught_trials:
            exposures_to_catch = [t.caught_on_exposure for t in caught_trials]
            years_to_catch = [t.years_active for t in caught_trials]

            print(f"  Avg exposures to catch:  {statistics.mean(exposures_to_catch):.1f}")
            print(f"  Avg years to catch:      {statistics.mean(years_to_catch):.1f}")
            print(f"  Median years to catch:   {statistics.median(years_to_catch):.1f}")
            print(f"  Min/Max years:           {min(years_to_catch)} / {max(years_to_catch)}")

            # Show the delusion
            avg_actual_risk = statistics.mean([t.actual_cumulative_risk for t in caught_trials])
            print(f"\n  DELUSION ANALYSIS:")
            print(f"  They thought:            '{template.perceived_risk:.1%} chance I'll get caught'")
            print(f"  Reality at catch:        '{avg_actual_risk:.1%}' cumulative risk")
            print(f"  Underestimated by:       {avg_actual_risk / max(template.perceived_risk, 0.001):.1f}x")


def create_real_world_scenarios() -> list[Actor]:
    """Create actors based on real-world scenarios."""

    return [
        Actor(
            name="Flight Attendant (Drug Smuggling)",
            selection_rate=0.02,        # 2% random crew check
            exposure_frequency=200,      # ~200 flights/year
            perceived_risk=0.05          # "Eh, probably fine"
        ),
        Actor(
            name="CVS Points Cheater",
            selection_rate=0.001,        # 0.1% transaction audit
            exposure_frequency=100,      # Weekly shopping
            perceived_risk=0.01          # "They never check this"
        ),
        Actor(
            name="Casual Speeder (5-10 over)",
            selection_rate=0.0001,       # Low cop density
            exposure_frequency=500,      # Daily commute
            perceived_risk=0.02          # "Everyone speeds"
        ),
        Actor(
            name="Drug Mule (Border Crossing)",
            selection_rate=0.05,         # 5% secondary inspection
            exposure_frequency=12,       # Monthly trips
            perceived_risk=0.10          # Knows it's risky
        ),
        Actor(
            name="Office Affair (Public Events)",
            selection_rate=0.0002,       # Kiss cam / photo odds
            exposure_frequency=10,       # Company events, concerts
            perceived_risk=0.001         # "We're careful"
        ),
        Actor(
            name="Expense Report Cheater",
            selection_rate=0.03,         # 3% random audit
            exposure_frequency=24,       # Bi-weekly expenses
            perceived_risk=0.02          # "Nobody looks at these"
        ),
        Actor(
            name="Shoplifter (Small Items)",
            selection_rate=0.01,         # LP + random bag check
            exposure_frequency=50,       # Weekly habit
            perceived_risk=0.05          # "I'm not obvious"
        ),
    ]


def visualize_catch_distribution(results: dict) -> None:
    """ASCII visualization of when people get caught."""

    print("\n" + "=" * 70)
    print("CATCH TIMELINE DISTRIBUTION (Years)")
    print("=" * 70)

    for name, trials in results.items():
        caught_trials = [t for t in trials if t.caught]
        if not caught_trials:
            continue

        years = [t.years_active for t in caught_trials]
        max_year = max(years)

        # Bucket into 5-year intervals
        buckets = {}
        for y in range(0, max_year + 5, 5):
            buckets[y] = len([x for x in years if y <= x < y + 5])

        print(f"\n{name}:")
        max_count = max(buckets.values()) if buckets else 1

        for year_start, count in sorted(buckets.items())[:10]:  # First 50 years
            bar_len = int(count / max_count * 40)
            bar = "█" * bar_len
            print(f"  {year_start:2d}-{year_start+4:2d}yr: {bar} ({count})")


def single_actor_deep_dive(actor: Actor, num_trials: int = 10000) -> None:
    """Deep statistical analysis of a single actor type."""

    print("\n" + "=" * 70)
    print(f"DEEP DIVE: {actor.name}")
    print("=" * 70)

    results = []
    for _ in range(num_trials):
        a = Actor(
            name=actor.name,
            selection_rate=actor.selection_rate,
            exposure_frequency=actor.exposure_frequency,
            perceived_risk=actor.perceived_risk
        )
        results.append(run_simulation(a, max_years=100))

    caught = [r for r in results if r.caught]
    not_caught = [r for r in results if not r.caught]

    print(f"\nAfter 100 years of exposure ({num_trials} simulations):")
    print(f"  Caught:     {len(caught)} ({len(caught)/num_trials*100:.1f}%)")
    print(f"  Not caught: {len(not_caught)} ({len(not_caught)/num_trials*100:.1f}%)")

    if caught:
        exposures = [r.caught_on_exposure for r in caught]
        print(f"\nTime to catch (those who got caught):")
        print(f"  Mean exposures:   {statistics.mean(exposures):.1f}")
        print(f"  Median exposures: {statistics.median(exposures):.1f}")
        print(f"  Std dev:          {statistics.stdev(exposures):.1f}")

        # Percentiles
        sorted_exp = sorted(exposures)
        p10 = sorted_exp[int(len(sorted_exp) * 0.10)]
        p50 = sorted_exp[int(len(sorted_exp) * 0.50)]
        p90 = sorted_exp[int(len(sorted_exp) * 0.90)]

        print(f"\n  10th percentile:  {p10} exposures (unlucky)")
        print(f"  50th percentile:  {p50} exposures (typical)")
        print(f"  90th percentile:  {p90} exposures (lucky streak)")

        # The "I've done this X times" delusion
        print(f"\n  THE DELUSION:")
        print(f"  Someone who's done this 50 times thinks: 'See? No problem.'")
        fifty_timer_risk = 1 - (1 - actor.selection_rate) ** 50
        print(f"  Their ACTUAL cumulative risk at 50 exposures: {fifty_timer_risk:.1%}")


def main():
    print("\n" + "█" * 70)
    print("   PROBABILITY COMFORT TRAP SIMULATOR")
    print("   'What are the odds?' → 'Higher than you think.'")
    print("█" * 70)

    # Create scenarios
    actors = create_real_world_scenarios()

    # Run population simulation
    print("\nRunning 1,000 simulations per scenario...")
    results = run_population_simulation(actors, max_years=50, num_trials=1000)

    # Analyze
    analyze_results(results)

    # Visualize
    visualize_catch_distribution(results)

    # Deep dive on most interesting case
    flight_attendant = actors[0]
    single_actor_deep_dive(flight_attendant, num_trials=10000)

    # Key insight
    print("\n" + "=" * 70)
    print("KEY INSIGHT")
    print("=" * 70)
    print("""
People who get caught by random selection share a cognitive error:

  They calculate: "What are the odds THIS time?"
  They should ask: "What are the odds EVER?"

The flight attendant thinks "2% chance today, I'm fine."
After 200 flights: 98.2% chance she's been selected at least once.

Randomness doesn't catch people who are trying to game the system.
It catches people who think probability is on their side.

The cheater. The smuggler. The affair. The expense fudger.
None of them were trying to "beat" random selection.
They were just betting they'd be in the lucky majority.

Eventually, everyone's number comes up.
    """)


def fluke_simulation(num_detection_methods: int = 100, base_probability: float = 0.001, years: int = 50) -> None:
    """
    Simulate the Unified Fluke Model.

    You're not defending against one detection method.
    You're defending against ALL of them simultaneously.
    """

    print("\n" + "=" * 70)
    print("UNIFIED FLUKE MODEL SIMULATION")
    print("'You're betting against EVERYTHING, not SOMETHING'")
    print("=" * 70)

    print(f"\nScenario:")
    print(f"  - {num_detection_methods} possible detection methods exist")
    print(f"  - Each has {base_probability:.3%} chance per year of catching you")
    print(f"  - Running for {years} years")
    print()

    # Probability of evading ONE method for all years
    p_evade_one = (1 - base_probability) ** years
    print(f"Probability of evading ONE method for {years} years: {p_evade_one:.2%}")

    # Probability of evading ALL methods for all years
    p_evade_all = p_evade_one ** num_detection_methods
    print(f"Probability of evading ALL {num_detection_methods} methods: {p_evade_all:.6%}")

    p_caught = 1 - p_evade_all
    print(f"Probability of being caught by SOMETHING: {p_caught:.2%}")

    # Simulate which method catches you
    print(f"\nSimulating 1000 criminals...")

    detection_methods = [
        "Random audit", "Witness comes forward", "Technology evolution",
        "Accomplice confession", "Family member recognition", "DNA database match",
        "Traffic stop", "Journalist investigation", "Cold case review",
        "Deathbed confession", "Documentary investigation", "Social media exposure",
        "Ex-partner revenge", "Insurance investigation", "Tax audit trail",
        "Neighbor suspicion", "Pattern recognition AI", "Satellite imagery review",
        "Phone metadata analysis", "Financial anomaly detection"
    ]
    # Pad with generic methods
    while len(detection_methods) < num_detection_methods:
        detection_methods.append(f"Unknown method #{len(detection_methods)}")

    catch_counts = {method: 0 for method in detection_methods}
    uncaught = 0
    years_to_catch = []

    for _ in range(1000):
        caught = False
        for year in range(1, years + 1):
            for method in detection_methods:
                if random.random() < base_probability:
                    catch_counts[method] += 1
                    years_to_catch.append(year)
                    caught = True
                    break
            if caught:
                break
        if not caught:
            uncaught += 1

    print(f"\nResults:")
    print(f"  Caught: {1000 - uncaught} ({(1000-uncaught)/10:.1f}%)")
    print(f"  Uncaught after {years} years: {uncaught} ({uncaught/10:.1f}%)")

    if years_to_catch:
        print(f"  Average years to catch: {statistics.mean(years_to_catch):.1f}")
        print(f"  Median years to catch: {statistics.median(years_to_catch):.1f}")

    # Top methods that caught people
    print(f"\nTop detection methods:")
    sorted_methods = sorted(catch_counts.items(), key=lambda x: -x[1])[:10]
    for method, count in sorted_methods:
        if count > 0:
            print(f"  {method}: {count} catches")

    print("\n" + "-" * 70)
    print("THE UNABOMBER LESSON:")
    print("-" * 70)
    print("""
  Ted Kaczynski defended against:
    - Forensics (wore gloves, no fingerprints)
    - Witnesses (remote cabin, alone)
    - Pattern analysis (varied targets)
    - FBI profiling (misdirection)

  He didn't defend against:
    - His brother reading the Washington Post
    - His brother remembering childhood phrases
    - His brother having the courage to call the FBI

  He evaded 99 detection methods.
  Method #100 got him anyway.

  That's the fluke. You can't enumerate infinity.
    """)


def time_buffer_simulation(daily_risk: float = 0.001, max_days: int = 365) -> None:
    """
    Simulate the Time Buffer Illusion.

    People holding evidence think they're racing against an investigation.
    They're actually accumulating random encounter risk every day.
    """

    print("\n" + "=" * 70)
    print("TIME BUFFER ILLUSION SIMULATION")
    print("'I'll get rid of it later. I have time.'")
    print("=" * 70)

    print(f"\nScenario: Holding incriminating evidence")
    print(f"Daily random encounter risk: {daily_risk:.2%}")
    print(f"(traffic stop, landlord, domestic call, accident, etc.)")
    print()

    # Show cumulative risk over time
    print("CUMULATIVE RISK BY DAYS HOLDING EVIDENCE:")
    print("-" * 50)

    milestones = [1, 7, 14, 30, 60, 90, 180, 365]
    for days in milestones:
        cumulative = 1 - (1 - daily_risk) ** days
        bar_len = int(cumulative * 40)
        bar = "█" * bar_len
        print(f"  {days:3d} days: {bar} {cumulative:.1%}")

    # Simulate 1000 people holding evidence
    print(f"\nSimulating 1000 people holding evidence for up to {max_days} days...")

    caught_days = []
    uncaught = 0

    for _ in range(1000):
        for day in range(1, max_days + 1):
            if random.random() < daily_risk:
                caught_days.append(day)
                break
        else:
            uncaught += 1

    caught = len(caught_days)

    print(f"\nResults after {max_days} days:")
    print(f"  Caught by random encounter: {caught} ({caught/10:.1f}%)")
    print(f"  Still holding evidence: {uncaught} ({uncaught/10:.1f}%)")

    if caught_days:
        print(f"\n  Average days until caught: {statistics.mean(caught_days):.0f}")
        print(f"  Median days until caught: {statistics.median(caught_days):.0f}")

        # Show distribution
        week1 = len([d for d in caught_days if d <= 7])
        month1 = len([d for d in caught_days if d <= 30])
        month3 = len([d for d in caught_days if d <= 90])

        print(f"\n  Caught within 1 week: {week1} ({week1/10:.1f}%)")
        print(f"  Caught within 1 month: {month1} ({month1/10:.1f}%)")
        print(f"  Caught within 3 months: {month3} ({month3/10:.1f}%)")

    print("\n" + "-" * 70)
    print("THE ERROR:")
    print("-" * 70)
    print("""
  They think:
    [Crime] → [Investigation starts] → [Become suspect] → [Search] → [Caught]
    "I have time before phase 3"

  Reality:
    [Crime] → [Random encounter could happen ANY DAY]

  The traffic stop doesn't wait for the investigation.
  The landlord doesn't wait for the warrant.
  Every day holding evidence = another roll of the dice.
    """)


def show_all_models() -> None:
    """Show all four probability trap models."""

    print("\n" + "█" * 70)
    print("   THE FOUR PROBABILITY TRAPS")
    print("█" * 70)

    print("""
┌─────────────────────────────────────────────────────────────────────┐
│ MODEL 1: COMFORT TRAP (Calculable Randomness)                       │
├─────────────────────────────────────────────────────────────────────┤
│ You:       Repeat risky action N times                              │
│ System:    Random selection at rate P per event                     │
│ Math:      P(caught) = 1 - (1-P)^N                                  │
│ Error:     You calculate per-event odds, not cumulative             │
│ Example:   Flight attendant, CVS cheater, expense fraud             │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ MODEL 2: EXPANDING NET (Network Randomness)                         │
├─────────────────────────────────────────────────────────────────────┤
│ You:       Stop all risky actions, think you're safe                │
│ System:    Detection surface GROWS via others' actions              │
│ Math:      P(caught) = 1 - (1-adoption_rate)^relatives              │
│ Error:     You calculated against static technology                 │
│ Example:   Golden State Killer, cold case DNA matches               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ MODEL 3: INFINITE FLUKE (Chaotic Randomness)                        │
├─────────────────────────────────────────────────────────────────────┤
│ You:       Defend against all KNOWN threats                         │
│ System:    Infinite unknown detection methods exist                 │
│ Math:      P(caught) = 1 - ∏(1-Pᵢ) for i=1 to ∞                     │
│ Error:     You can't enumerate what you can't imagine               │
│ Example:   Unabomber (brother), kiss cam, random encounters         │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ MODEL 4: TIME BUFFER ILLUSION (Temporal Miscalculation)             │
├─────────────────────────────────────────────────────────────────────┤
│ You:       Hold evidence, planning to dispose "later"               │
│ System:    Random encounters happen EVERY DAY, not on a timeline    │
│ Math:      P(caught) = 1 - (1-daily_risk)^days_holding              │
│ Error:     You think you're racing an investigation timeline        │
│ Example:   Weapon in trunk, drugs in glovebox, body in freezer      │
└─────────────────────────────────────────────────────────────────────┘

All four are FLUKES.
The only difference is whether you COULD have calculated the odds.
You get caught either way.
    """)


if __name__ == "__main__":
    main()
    show_all_models()
    fluke_simulation(num_detection_methods=100, base_probability=0.001, years=50)
    time_buffer_simulation(daily_risk=0.001, max_days=365)
