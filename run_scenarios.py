import json
import sys
from simulation import SimulationEngine
from visualize import create_comprehensive_report

def run_all_scenarios(months: int = 1000):
    scales = ['low', 'medium', 'high']
    all_results = {}
    
    for scale in scales:
        print(f"\n{'='*60}")
        print(f"Running {scale.upper()} scale simulation ({months} months)")
        print(f"{'='*60}")
        
        engine = SimulationEngine(subscriber_scale=scale)
        results = engine.run_simulation(months=months)
        analysis = engine.analyze_results(results)
        
        all_results[scale] = {
            'results': results,
            'analysis': analysis
        }
        
        print(f"\n{scale.upper()} Scale Results:")
        print(f"  Average Margin: {analysis['avg_margin']:.2%}")
        print(f"  Median Margin: {analysis['median_margin']:.2%}")
        print(f"  5th Percentile: {analysis['p5_margin']:.2%}")
        print(f"  95th Percentile: {analysis['p95_margin']:.2%}")
        print(f"  Average Revenue: ${analysis['avg_revenue']:,.2f}")
        print(f"  Months Below Target: {analysis['months_below_target']}")
        
        with open(f'results_{scale}_{months}.json', 'w') as f:
            json.dump(all_results[scale], f, indent=2)
        
        create_comprehensive_report(results, analysis, scale, months)
    
    print(f"\n{'='*60}")
    print("All scenarios completed!")
    print(f"{'='*60}")
    
    with open(f'results_all_scenarios_{months}.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    
    return all_results

def compare_scenarios(all_results: dict):
    print("\n" + "="*60)
    print("SCENARIO COMPARISON")
    print("="*60)
    
    for scale in ['low', 'medium', 'high']:
        if scale in all_results:
            analysis = all_results[scale]['analysis']
            print(f"\n{scale.upper()} Scale:")
            print(f"  Avg Margin: {analysis['avg_margin']:.2%} (std: {analysis['margin_std']:.2%})")
            print(f"  Margin Range: {analysis['min_margin']:.2%} - {analysis['max_margin']:.2%}")
            print(f"  Avg Revenue: ${analysis['avg_revenue']:,.2f}")
            print(f"  Avg Utilisation: {analysis['avg_utilisation']:.2%}")
            print(f"  Risk (months < 20%): {analysis['months_below_target']}")

if __name__ == "__main__":
    months = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    
    print(f"Running all scenarios with {months} months each...")
    all_results = run_all_scenarios(months=months)
    compare_scenarios(all_results)
