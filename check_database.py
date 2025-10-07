import sqlite3
import json

# Connect to database
conn = sqlite3.connect('analysis_results.db')
cursor = conn.cursor()

# Get total count
cursor.execute('SELECT COUNT(*) FROM analysis_results')
total = cursor.fetchone()[0]
print(f"Total Analyses Stored: {total}\n")

# Get recent analyses
cursor.execute('''
    SELECT id, input_text, final_verdict, overall_confidence, timestamp, analysis_details
    FROM analysis_results 
    ORDER BY id DESC 
    LIMIT 3
''')

print("Recent Analyses:")
print("=" * 80)
for row in cursor.fetchall():
    print(f"\nID: {row[0]}")
    print(f"Text: {row[1][:100]}...")
    print(f"Verdict: {row[2]}")
    print(f"Confidence: {row[3]}")
    print(f"Time: {row[4]}")
    if row[5]:
        details = json.loads(row[5])
        print(f"ML Analysis: {'Available' if details.get('ml_analysis') else 'Not Available'}")
        print(f"Heuristic: {'Available' if details.get('heuristic_analysis') else 'Not Available'}")
    print("-" * 80)

conn.close()

