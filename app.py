from flask import Flask, render_template, request
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Subject keyword validation
subject_keywords = {
    "Maths": ["algebra", "matrix", "calculus", "integration", "differentiation", "trigonometry", "probability", "statistics"],
    "Physics": ["motion", "force", "energy", "wave", "electric", "magnet", "optics", "thermo"],
    "Biology": ["cell", "genetics", "reproduction", "plant", "human", "animal", "physiology", "ecology"],
    "Chemistry": ["reaction", "bond", "thermo", "organic", "inorganic", "equilibrium", "acid", "base"],
    "EDC": ["diode", "transistor", "rectifier", "amplifier", "oscillator"],
    "PPS": ["c", "loop", "array", "function", "pointer", "structure"],
    "EC": ["signal", "system", "laplace", "fourier", "modulation"],
    "Social": ["history", "geography", "civics", "economics", "war", "movement"]
}

@app.route('/')
def index():
    subjects = list(subject_keywords.keys())
    return render_template('index.html', subjects=subjects)
@app.route('/result', methods=['POST'])
def result():
    subject = request.form['subject']
    chapter = request.form['chapter']
    hours = int(request.form['hours'])

    chapter_lower = chapter.lower()

    # Validate chapter belongs to subject
    valid = False
    for keyword in subject_keywords[subject]:
        if keyword in chapter_lower:
            valid = True
            break

    if not valid:
        return render_template('result.html',
                               error=f"The chapter '{chapter}' does not seem related to {subject}.")

    # Auto-generate topics
    topics = [
        f"Introduction to {chapter}",
        f"Core Concepts of {chapter}",
        f"Important Theories / Formulas",
        f"Applications of {chapter}",
        f"Practice Problems"
    ]

    break_minutes = 10
    total_break_time = (len(topics) - 1) * break_minutes / 60
    actual_study_time = hours - total_break_time

    if actual_study_time <= 0:
        return render_template('result.html',
                               error="Not enough hours to include breaks. Increase study time.")

    time_per_topic = actual_study_time / len(topics)

    # Time-wise schedule with breaks
    start_time = datetime.strptime("16:00", "%H:%M")
    schedule = []

    for i, topic in enumerate(topics):
        end_time = start_time + timedelta(hours=time_per_topic)

        schedule.append({
            "topic": topic,
            "start": start_time.strftime("%I:%M %p"),
            "end": end_time.strftime("%I:%M %p"),
            "type": "study"
        })

        start_time = end_time

        # Add break except after last topic
        if i < len(topics) - 1:
            break_end = start_time + timedelta(minutes=break_minutes)
            schedule.append({
                "topic": "Break",
                "start": start_time.strftime("%I:%M %p"),
                "end": break_end.strftime("%I:%M %p"),
                "type": "break"
            })
            start_time = break_end

    # PIE CHART (Only study time)
    plt.figure()
    plt.pie([time_per_topic]*len(topics),
            labels=topics,
            autopct='%1.1f%%')
    plt.title("Study Distribution")
    plt.tight_layout()

    if not os.path.exists("static"):
        os.makedirs("static")

    chart_path = os.path.join("static", "chart.png")
    plt.savefig(chart_path)
    plt.close()

    return render_template("result.html",
                           subject=subject,
                           chapter=chapter,
                           topics=topics,
                           schedule=schedule,
                           chart="chart.png")

if __name__ == '__main__':
    app.run(debug=True)
