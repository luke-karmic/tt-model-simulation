import random
import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple
from collections import defaultdict
import json

SUBSCRIPTION_PRICE = 14.99
PERKS_ALLOCATION = 7.00
COIN_ALLOCATION_VALUE = SUBSCRIPTION_PRICE - PERKS_ALLOCATION
COINS_PER_SUBSCRIBER = 50
MAX_QUIZZES_HOUR_SOFT = 10
MAX_QUIZZES_HOUR_HARD = 15
POWER_USER_SHARE = 0.10
BREAKAGE_RATE = 0.35
PAYOUT_DELAY_DAYS = 7
MARGIN_TARGET_MIN = 0.20
MARGIN_TARGET_MAX = 0.50
MARGIN_TARGET_AIM = 0.35

EARNERS_PER_QUIZ_TYPICAL = 5
EARNERS_PER_QUIZ_MAX = 20
EARNERS_PER_QUIZ_MIN = 1

TARGET_EARNER_HOURLY_RATE_MIN = 2.0
TARGET_EARNER_HOURLY_RATE_MAX = 6.0

@dataclass
class Subscriber:
    utilisation_type: str
    coins: float = COINS_PER_SUBSCRIBER
    coins_spent: float = 0.0
    perks_spent: float = 0.0
    quizzes_created: int = 0
    
    def spend_coins(self) -> float:
        if self.utilisation_type == 'Low':
            self.coins_spent = self.coins * random.uniform(0, 0.3)
        elif self.utilisation_type == 'Medium':
            self.coins_spent = self.coins * 0.5
        else:
            self.coins_spent = self.coins * 0.95
        
        self.quizzes_created = int(self.coins_spent / COINS_PER_SUBSCRIBER)
        return self.coins_spent
    
    def buy_perks(self) -> float:
        r = random.random()
        if r < 0.01:
            self.perks_spent = 300.0
        elif r < 0.11:
            self.perks_spent = random.uniform(50, 100)
        else:
            self.perks_spent = 0.0
        return self.perks_spent

@dataclass
class Earner:
    power_user: bool = False
    quizzes_done: int = 0
    coins_earned: float = 0.0
    coins_pending: float = 0.0
    coins_cashed_out: float = 0.0
    hourly_rate: float = 0.0
    
    def max_quizzes_hour(self) -> int:
        if self.power_user:
            return random.randint(10, MAX_QUIZZES_HOUR_SOFT)
        return random.randint(2, 5)
    
    def can_take_quiz(self, current_hour_quizzes: int) -> bool:
        max_this_hour = self.max_quizzes_hour()
        if current_hour_quizzes >= MAX_QUIZZES_HOUR_HARD:
            return False
        if current_hour_quizzes >= MAX_QUIZZES_HOUR_SOFT and not self.power_user:
            return False
        return current_hour_quizzes < max_this_hour
    
    def earn_coins(self, coins: float):
        self.coins_earned += coins
        self.coins_pending += coins
        if coins > 0:
            self.quizzes_done += 1
    
    def process_payout(self, payout_rate: float, breakage_rate: float):
        if random.random() < breakage_rate:
            self.coins_pending = 0.0
        else:
            payout = self.coins_pending * payout_rate
            self.coins_cashed_out += payout
            self.coins_pending = 0.0

@dataclass
class Quiz:
    creator_id: int
    coins_reward: float
    earners_per_quiz: int
    earners_assigned: List[int] = field(default_factory=list)
    completed: bool = False

class Platform:
    def __init__(self, subscribers: List[Subscriber], earners: List[Earner], month: int = 0):
        self.subscribers = subscribers
        self.earners = earners
        self.month = month
        self.quizzes: List[Quiz] = []
        self.utilisation_history: List[float] = []
        self.payout_rate_history: List[float] = []
        self.margin_history: List[float] = []
        
    def calculate_dynamic_payout_rate(self, utilisation: float, target_margin: float) -> float:
        if utilisation == 0:
            return 0.15
        
        target_earner_hourly = TARGET_EARNER_HOURLY_RATE_MIN + (
            (TARGET_EARNER_HOURLY_RATE_MAX - TARGET_EARNER_HOURLY_RATE_MIN) * 
            (1 - min(utilisation, 1.0))
        )
        
        avg_quizzes_per_hour = utilisation * MAX_QUIZZES_HOUR_SOFT
        if avg_quizzes_per_hour == 0:
            return 0.15
        
        coins_per_hour = avg_quizzes_per_hour * COINS_PER_SUBSCRIBER
        payout_per_coin = target_earner_hourly / coins_per_hour if coins_per_hour > 0 else 0.15
        
        payout_per_coin = max(0.05, min(0.20, payout_per_coin))
        
        return payout_per_coin
    
    def apply_throttling(self, earner: Earner, current_hour_quizzes: int) -> float:
        if current_hour_quizzes >= MAX_QUIZZES_HOUR_HARD:
            return 0.0
        
        if current_hour_quizzes >= MAX_QUIZZES_HOUR_SOFT:
            if earner.power_user:
                return 0.5
            return 0.0
        
        return 1.0
    
    def assign_earners_to_quizzes(self):
        earner_hourly_usage: Dict[int, int] = defaultdict(int)
        
        for quiz in self.quizzes:
            available_earners = [
                (i, e) for i, e in enumerate(self.earners)
                if e.can_take_quiz(earner_hourly_usage[i])
            ]
            
            if not available_earners:
                continue
            
            num_earners = min(
                quiz.earners_per_quiz,
                len(available_earners)
            )
            
            selected = random.sample(available_earners, num_earners)
            
            for earner_idx, earner in selected:
                throttle_mult = self.apply_throttling(earner, earner_hourly_usage[earner_idx])
                coins_earned = (quiz.coins_reward / num_earners) * throttle_mult
                earner.earn_coins(coins_earned)
                earner_hourly_usage[earner_idx] += 1
                quiz.earners_assigned.append(earner_idx)
            
            quiz.completed = True
    
    def calculate_earners_per_quiz(self, coins_per_quiz: float) -> int:
        base_earners = EARNERS_PER_QUIZ_TYPICAL
        coin_multiplier = coins_per_quiz / COINS_PER_SUBSCRIBER
        earners = int(base_earners * coin_multiplier)
        return max(EARNERS_PER_QUIZ_MIN, min(EARNERS_PER_QUIZ_MAX, earners))
    
    def simulate_month(self) -> Dict:
        for sub in self.subscribers:
            sub.spend_coins()
            sub.buy_perks()
        
        total_perks = sum(sub.perks_spent for sub in self.subscribers)
        total_coin_spent = sum(sub.coins_spent for sub in self.subscribers)
        total_subscribers = len(self.subscribers)
        
        utilisation = total_coin_spent / (total_subscribers * COINS_PER_SUBSCRIBER) if total_subscribers > 0 else 0.0
        
        self.quizzes = []
        for sub in self.subscribers:
            if sub.coins_spent > 0:
                quizzes_count = sub.quizzes_created
                coins_per_quiz = sub.coins_spent / quizzes_count if quizzes_count > 0 else COINS_PER_SUBSCRIBER
                for _ in range(quizzes_count):
                    earners_per_quiz = self.calculate_earners_per_quiz(coins_per_quiz)
                    quiz = Quiz(
                        creator_id=id(sub),
                        coins_reward=coins_per_quiz,
                        earners_per_quiz=earners_per_quiz
                    )
                    self.quizzes.append(quiz)
        
        self.assign_earners_to_quizzes()
        
        payout_rate = self.calculate_dynamic_payout_rate(utilisation, MARGIN_TARGET_AIM)
        
        total_coins_earned = sum(e.coins_earned for e in self.earners)
        total_coins_pending = sum(e.coins_pending for e in self.earners)
        
        for earner in self.earners:
            earner.process_payout(payout_rate, BREAKAGE_RATE)
        
        total_payout = sum(e.coins_cashed_out for e in self.earners)
        
        gross_revenue = total_subscribers * SUBSCRIPTION_PRICE
        perks_revenue = total_perks
        total_revenue = gross_revenue + perks_revenue
        
        net_margin = (total_revenue - total_payout) / total_revenue if total_revenue > 0 else 0.0
        
        total_quizzes_completed = sum(1 for q in self.quizzes if q.completed)
        total_earner_activity = sum(e.quizzes_done for e in self.earners)
        
        self.utilisation_history.append(utilisation)
        self.payout_rate_history.append(payout_rate)
        self.margin_history.append(net_margin)
        
        return {
            "month": self.month,
            "subscribers": total_subscribers,
            "earners": len(self.earners),
            "gross_revenue": gross_revenue,
            "perks_revenue": perks_revenue,
            "total_revenue": total_revenue,
            "total_coin_spent": total_coin_spent,
            "total_coins_earned": total_coins_earned,
            "total_payout": total_payout,
            "utilisation": utilisation,
            "payout_rate": payout_rate,
            "net_margin": net_margin,
            "quizzes_created": len(self.quizzes),
            "quizzes_completed": total_quizzes_completed,
            "earner_activity": total_earner_activity,
            "power_users_active": sum(1 for e in self.earners if e.power_user and e.quizzes_done > 0)
        }

class SimulationEngine:
    def __init__(self, subscriber_scale: str = 'medium'):
        self.subscriber_scale = subscriber_scale
        self.subscriber_counts = {
            'low': 200,
            'medium': 2000,
            'high': 100000
        }
        self.earner_ratios = {
            'low': 2.5,
            'medium': 0.25,
            'high': 0.1
        }
    
    def generate_subscribers(self, count: int) -> List[Subscriber]:
        utilisation_dist = [0.45, 0.45, 0.10]
        types = ['Low', 'Medium', 'High']
        return [
            Subscriber(utilisation_type=random.choices(types, utilisation_dist)[0])
            for _ in range(count)
        ]
    
    def generate_earners(self, count: int) -> List[Earner]:
        return [
            Earner(power_user=(random.random() < POWER_USER_SHARE))
            for _ in range(count)
        ]
    
    def run_simulation(self, months: int = 10000) -> List[Dict]:
        subscriber_count = self.subscriber_counts[self.subscriber_scale]
        earner_count = int(subscriber_count * self.earner_ratios[self.subscriber_scale])
        
        subscribers = self.generate_subscribers(subscriber_count)
        earners = self.generate_earners(earner_count)
        
        results = []
        platform = Platform(subscribers, earners, month=0)
        
        for month in range(months):
            platform.month = month
            subscribers = self.generate_subscribers(subscriber_count)
            earners = self.generate_earners(earner_count)
            platform.subscribers = subscribers
            platform.earners = earners
            
            result = platform.simulate_month()
            results.append(result)
        
        return results
    
    def analyze_results(self, results: List[Dict]) -> Dict:
        margins = [r['net_margin'] for r in results]
        revenues = [r['total_revenue'] for r in results]
        payouts = [r['total_payout'] for r in results]
        utilisations = [r['utilisation'] for r in results]
        
        return {
            "avg_margin": np.mean(margins),
            "median_margin": np.median(margins),
            "min_margin": np.min(margins),
            "max_margin": np.max(margins),
            "p5_margin": np.percentile(margins, 5),
            "p95_margin": np.percentile(margins, 95),
            "avg_revenue": np.mean(revenues),
            "avg_payout": np.mean(payouts),
            "avg_utilisation": np.mean(utilisations),
            "margin_std": np.std(margins),
            "months_below_target": sum(1 for m in margins if m < MARGIN_TARGET_MIN),
            "months_above_target": sum(1 for m in margins if m > MARGIN_TARGET_AIM)
        }

if __name__ == "__main__":
    import sys
    
    scale = sys.argv[1] if len(sys.argv) > 1 else 'medium'
    months = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    
    print(f"Running simulation: {scale} scale, {months} months")
    
    engine = SimulationEngine(subscriber_scale=scale)
    results = engine.run_simulation(months=months)
    analysis = engine.analyze_results(results)
    
    print("\n=== Simulation Results ===")
    print(f"Average Net Margin: {analysis['avg_margin']:.2%}")
    print(f"Median Net Margin: {analysis['median_margin']:.2%}")
    print(f"Margin Range: {analysis['min_margin']:.2%} - {analysis['max_margin']:.2%}")
    print(f"5th Percentile Margin: {analysis['p5_margin']:.2%}")
    print(f"95th Percentile Margin: {analysis['p95_margin']:.2%}")
    print(f"Average Revenue: ${analysis['avg_revenue']:,.2f}")
    print(f"Average Payout: ${analysis['avg_payout']:,.2f}")
    print(f"Average Utilisation: {analysis['avg_utilisation']:.2%}")
    print(f"Months Below Target ({MARGIN_TARGET_MIN:.0%}): {analysis['months_below_target']}")
    print(f"Months Above Target ({MARGIN_TARGET_AIM:.0%}): {analysis['months_above_target']}")
    
    with open(f'results_{scale}_{months}.json', 'w') as f:
        json.dump({
            'results': results,
            'analysis': analysis
        }, f, indent=2)
    
    print(f"\nResults saved to results_{scale}_{months}.json")
