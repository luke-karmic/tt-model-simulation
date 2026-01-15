import matplotlib.pyplot as plt
import numpy as np
import json
from typing import List, Dict
from simulation import SimulationEngine

def plot_margin_over_time(results: List[Dict], save_path: str = None):
    months = [r['month'] for r in results]
    margins = [r['net_margin'] for r in results]
    
    plt.figure(figsize=(12, 6))
    plt.plot(months, margins, alpha=0.6, linewidth=0.5)
    plt.axhline(y=0.35, color='g', linestyle='--', label='Target Margin (35%)')
    plt.axhline(y=0.20, color='r', linestyle='--', label='Minimum Margin (20%)')
    plt.fill_between(months, margins, alpha=0.3)
    plt.xlabel('Month')
    plt.ylabel('Net Margin')
    plt.title('Net Margin Over Time')
    plt.legend()
    plt.grid(True, alpha=0.3)
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def plot_revenue_breakdown(results: List[Dict], save_path: str = None):
    months = [r['month'] for r in results]
    gross_revenue = [r['gross_revenue'] for r in results]
    perks_revenue = [r['perks_revenue'] for r in results]
    payouts = [r['total_payout'] for r in results]
    
    plt.figure(figsize=(12, 6))
    plt.plot(months, gross_revenue, label='Subscription Revenue', linewidth=2)
    plt.plot(months, perks_revenue, label='Perks Revenue', linewidth=2)
    plt.plot(months, payouts, label='Payouts', linewidth=2, linestyle='--')
    plt.xlabel('Month')
    plt.ylabel('Revenue ($)')
    plt.title('Revenue Breakdown Over Time')
    plt.legend()
    plt.grid(True, alpha=0.3)
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def plot_utilisation_vs_payout_rate(results: List[Dict], save_path: str = None):
    utilisations = [r['utilisation'] for r in results]
    payout_rates = [r['payout_rate'] for r in results]
    
    plt.figure(figsize=(10, 6))
    plt.scatter(utilisations, payout_rates, alpha=0.5, s=10)
    plt.xlabel('Utilisation')
    plt.ylabel('Payout Rate ($/coin)')
    plt.title('Dynamic Payout Rate vs Utilisation')
    plt.grid(True, alpha=0.3)
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def plot_margin_distribution(results: List[Dict], save_path: str = None):
    margins = [r['net_margin'] for r in results]
    
    plt.figure(figsize=(10, 6))
    plt.hist(margins, bins=50, alpha=0.7, edgecolor='black')
    plt.axvline(x=0.35, color='g', linestyle='--', linewidth=2, label='Target Margin (35%)')
    plt.axvline(x=0.20, color='r', linestyle='--', linewidth=2, label='Minimum Margin (20%)')
    plt.axvline(x=np.mean(margins), color='b', linestyle='-', linewidth=2, label=f'Mean ({np.mean(margins):.2%})')
    plt.xlabel('Net Margin')
    plt.ylabel('Frequency')
    plt.title('Net Margin Distribution')
    plt.legend()
    plt.grid(True, alpha=0.3)
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def plot_activity_metrics(results: List[Dict], save_path: str = None):
    months = [r['month'] for r in results]
    quizzes_created = [r['quizzes_created'] for r in results]
    quizzes_completed = [r['quizzes_completed'] for r in results]
    earner_activity = [r['earner_activity'] for r in results]
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    ax1.plot(months, quizzes_created, label='Quizzes Created', alpha=0.7)
    ax1.plot(months, quizzes_completed, label='Quizzes Completed', alpha=0.7)
    ax1.set_xlabel('Month')
    ax1.set_ylabel('Count')
    ax1.set_title('Quiz Activity Over Time')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    ax2.plot(months, earner_activity, label='Earner Activity', color='orange', alpha=0.7)
    ax2.set_xlabel('Month')
    ax2.set_ylabel('Total Quizzes Taken')
    ax2.set_title('Earner Activity Over Time')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()

def create_comprehensive_report(results: List[Dict], analysis: Dict, scale: str, months: int):
    fig = plt.figure(figsize=(16, 12))
    
    months_list = [r['month'] for r in results]
    margins = [r['net_margin'] for r in results]
    revenues = [r['total_revenue'] for r in results]
    payouts = [r['total_payout'] for r in results]
    utilisations = [r['utilisation'] for r in results]
    payout_rates = [r['payout_rate'] for r in results]
    
    ax1 = plt.subplot(3, 2, 1)
    ax1.plot(months_list, margins, alpha=0.6, linewidth=0.5)
    ax1.axhline(y=0.35, color='g', linestyle='--', label='Target (35%)')
    ax1.axhline(y=0.20, color='r', linestyle='--', label='Min (20%)')
    ax1.set_xlabel('Month')
    ax1.set_ylabel('Net Margin')
    ax1.set_title('Net Margin Over Time')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    ax2 = plt.subplot(3, 2, 2)
    ax2.hist(margins, bins=50, alpha=0.7, edgecolor='black')
    ax2.axvline(x=0.35, color='g', linestyle='--', linewidth=2)
    ax2.axvline(x=np.mean(margins), color='b', linestyle='-', linewidth=2)
    ax2.set_xlabel('Net Margin')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Margin Distribution')
    ax2.grid(True, alpha=0.3)
    
    ax3 = plt.subplot(3, 2, 3)
    ax3.plot(months_list, revenues, label='Total Revenue', linewidth=2)
    ax3.plot(months_list, payouts, label='Payouts', linewidth=2, linestyle='--')
    ax3.set_xlabel('Month')
    ax3.set_ylabel('$')
    ax3.set_title('Revenue vs Payouts')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    ax4 = plt.subplot(3, 2, 4)
    ax4.scatter(utilisations, payout_rates, alpha=0.5, s=10)
    ax4.set_xlabel('Utilisation')
    ax4.set_ylabel('Payout Rate ($/coin)')
    ax4.set_title('Dynamic Payout Curve')
    ax4.grid(True, alpha=0.3)
    
    ax5 = plt.subplot(3, 2, 5)
    ax5.plot(months_list, utilisations, alpha=0.7)
    ax5.set_xlabel('Month')
    ax5.set_ylabel('Utilisation')
    ax5.set_title('Utilisation Over Time')
    ax5.grid(True, alpha=0.3)
    
    ax6 = plt.subplot(3, 2, 6)
    ax6.text(0.1, 0.9, f'Scale: {scale.upper()}', transform=ax6.transAxes, fontsize=14, fontweight='bold')
    ax6.text(0.1, 0.8, f'Months: {months}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.7, f'Avg Margin: {analysis["avg_margin"]:.2%}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.6, f'Median Margin: {analysis["median_margin"]:.2%}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.5, f'P5 Margin: {analysis["p5_margin"]:.2%}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.4, f'P95 Margin: {analysis["p95_margin"]:.2%}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.3, f'Avg Revenue: ${analysis["avg_revenue"]:,.0f}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.2, f'Avg Payout: ${analysis["avg_payout"]:,.0f}', transform=ax6.transAxes, fontsize=12)
    ax6.text(0.1, 0.1, f'Below Target: {analysis["months_below_target"]} months', transform=ax6.transAxes, fontsize=12)
    ax6.axis('off')
    ax6.set_title('Summary Statistics')
    
    plt.suptitle(f'Business Model Simulation Report - {scale.upper()} Scale', fontsize=16, fontweight='bold')
    plt.tight_layout()
    
    save_path = f'report_{scale}_{months}.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Report saved to {save_path}")
    plt.show()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python visualize.py <results_file.json>")
        sys.exit(1)
    
    results_file = sys.argv[1]
    
    with open(results_file, 'r') as f:
        data = json.load(f)
        results = data['results']
        analysis = data['analysis']
    
    scale = results_file.split('_')[1] if '_' in results_file else 'unknown'
    months = int(results_file.split('_')[2].split('.')[0]) if '_' in results_file else len(results)
    
    create_comprehensive_report(results, analysis, scale, months)
