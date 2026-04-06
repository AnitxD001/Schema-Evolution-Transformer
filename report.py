import matplotlib.pyplot as plt

def generate_report(success, failed):
    categories = ['Migrated Successfully', 'Failed/Skipped']
    counts = [success, failed]
    colors = ['#4CAF50', '#F44336'] # Green for success, Red for failure

    plt.figure(figsize=(8, 6))
    bars = plt.bar(categories, counts, color=colors)
    
    # Add labels on top of the bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.1, yval, ha='center', va='bottom', fontweight='bold')

    plt.title('Schema Evolution Transformer: Migration Results', fontsize=14)
    plt.ylabel('Number of Rows')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    print("📊 Generating report... look for the popup window!")
    plt.show()

if __name__ == "__main__":
    # Based on your last run results
    generate_report(success=6, failed=1)