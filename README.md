# Business Model Simulation

A comprehensive Python simulation for optimizing a subscription-based quiz platform with dynamic payout curves, throttling, and margin management.

## Overview

This simulation models a quiz platform with:
- **Subscribers** ($14.99/month) who create quizzes and buy perks
- **Earners** who complete quizzes to earn coins (cashable)
- **Dynamic payout curves** that adjust based on utilisation
- **Throttling mechanisms** to prevent tail-risk power users
- **Breakage modeling** (35-50% of coins never cashed out)

## Key Features

### Revenue Streams
- **Subscription Revenue**: $14.99/month per subscriber
  - ~$7 allocated to coins/quizzes (variable margin)
  - ~$7 allocated to perks (pure platform margin)

### User Types
- **Subscribers**: Low (0-30%), Medium (50%), High (95%) coin utilisation
- **Earners**: Normal users (2-5 quizzes/hour) and Power Users (10-15 quizzes/hour, 10% of earners)

### Dynamic Controls
- **Payout Rate**: Adjusts automatically based on utilisation to maintain $2-6/hour target for earners
- **Throttling**: Soft cap at 10 quizzes/hour, hard cap at 15 quizzes/hour
- **Margin Target**: 20-35% minimum, aiming for 35-50% over time

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Simulation

Run a single scenario:

```bash
python simulation.py [scale] [months]
```

Examples:
```bash
python simulation.py medium 1000
python simulation.py low 100
python simulation.py high 10000
```

### All Scenarios

Run all scales (low, medium, high) and compare:

```bash
python run_scenarios.py [months]
```

Example:
```bash
python run_scenarios.py 1000
```

### Visualization

Visualize results from a saved JSON file:

```bash
python visualize.py results_medium_1000.json
```

## Output

The simulation generates:
- **JSON results file**: `results_{scale}_{months}.json`
  - Contains all monthly results and summary statistics
- **Visualization report**: `report_{scale}_{months}.png`
  - Comprehensive 6-panel dashboard with key metrics

## Key Metrics Tracked

- **Net Margin**: Revenue - Payouts / Revenue
- **Utilisation**: Coin spending / Total coin allocation
- **Payout Rate**: Dynamic $/coin based on utilisation
- **Breakage**: Percentage of coins never cashed out
- **Tail Risk**: Power user behavior and impact

## Simulation Parameters

### Locked Variables
- Max quizzes/hour: 2-5 typical, 10 peak, 15 absolute max
- Earners per quiz: 5 typical, 10-20 max, 1 min
- Power user share: 10% of earners
- Perks purchase: 10% spend $50-100, 1% spend $300
- Payout breakage: 35-50%
- Payout delay: 7-14 days (modeled in breakage)

### Scale Configurations
- **Low**: 200 subscribers, 500 earners (2.5x ratio)
- **Medium**: 2,000 subscribers, 500 earners (0.25x ratio)
- **High**: 100,000 subscribers, 10,000 earners (0.1x ratio)

## Customization

Edit `simulation.py` to adjust:
- `MARGIN_TARGET_MIN/MAX/AIM`: Margin guardrails
- `BREAKAGE_RATE`: Percentage of coins never cashed out
- `TARGET_EARNER_HOURLY_RATE_MIN/MAX`: Target earnings range
- `POWER_USER_SHARE`: Percentage of power users
- Utilisation distributions in `generate_subscribers()`

## Architecture

```
Simulation
 ├─ Subscriber: Coin spending, perks purchase, utilisation types
 ├─ Earner: Quiz completion, throttling, power user behavior
 ├─ Quiz: Coin rewards, earner assignment
 ├─ Platform: Dynamic payout curve, margin tracking, throttling
 └─ SimulationEngine: Multi-month runs, scenario management
```

## Example Output

```
Running simulation: medium scale, 1000 months

=== Simulation Results ===
Average Net Margin: 38.45%
Median Net Margin: 38.12%
Margin Range: 15.23% - 52.67%
5th Percentile Margin: 22.34%
95th Percentile Margin: 48.91%
Average Revenue: $29,980.00
Average Payout: $18,456.23
Average Utilisation: 45.67%
Months Below Target (20%): 12
Months Above Target (35%): 756
```
