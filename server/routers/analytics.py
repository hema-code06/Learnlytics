from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models
from datetime import date, timedelta
from schemas import GoalUpdate

router = APIRouter()


@router.get("/overview")
def learning_overview(db: Session = Depends(get_db)):
    total_hours = db.query(func.sum(models.LearningEntry.hours)).scalar() or 0
    total_sessions = db.query(models.LearningEntry).count()

    return {
"total_hours": float(total_hours),
"total_sessions": total_sessions
}


@router.get("/skills", response_model=list[dict])
def skill_developed(db: Session = Depends(get_db)):

    skills = db.query(
    models.LearningEntry.topic,
    func.sum(models.LearningEntry.hours)
    ).group_by(models.LearningEntry.topic).all()

    return [
{
"name": s[0],
"value": float(s[1])
}
for s in skills
]


@router.get("/topic-breakdown")
def topic_breakdown(db: Session = Depends(get_db)):

    results = db.query(
    models.LearningEntry.topic,
    func.count(models.LearningEntry.id)
    ).group_by(models.LearningEntry.topic).all()

    return [
{
"name": r[0],
"value": r[1]
}
for r in results
]


@router.get("/study-time")
def study_time(mode: str = "daily", db: Session = Depends(get_db)):

    if mode in ("weekly", "monthly"):
        rows = db.query(
        models.LearningEntry.date,
        models.LearningEntry.hours
        ).all()

        totals = {}
        for d, h in rows:
            key = (
            d - timedelta(days=d.weekday())
            if mode == "weekly"
        else d.replace(day=1)
        )
        totals[key] = totals.get(key, 0) + h

        return [
    {"period": str(k), "hours": float(v)}
    for k, v in sorted(totals.items())
    ]

    results = db.query(
    models.LearningEntry.date,
    func.sum(models.LearningEntry.hours)
    ).group_by(models.LearningEntry.date)\
    .order_by(models.LearningEntry.date).all()

    return [
{
"period": str(r[0]),
"hours": float(r[1])
}
for r in results
]


@router.get("/consistency")
def consistency_score(db: Session = Depends(get_db)):

    today = date.today()
    start_of_month = today.replace(day=1)
    days_passed = today.day
    learning_days = db.query(
    func.count(func.distinct(models.LearningEntry.date))
    ).filter(
    models.LearningEntry.date >= start_of_month,
    models.LearningEntry.date <= today
    ).scalar() or 0

    score = round((learning_days / days_passed) * 100, 2)

    message = ""

    if score >= 80:
        message = "🔥 Amazing consistency!"
    elif score >= 40:
        message = "💪 You're doing great, keep pushing!"
    elif score >= 20:
        message = "⚡ Not bad, try to study a little more often!"

        return {
    "score": score,
    "learning_days": learning_days,
    "days_passed": days_passed,
    "message": message
    }


    @router.get("/streak")
    def streak(db: Session = Depends(get_db)):

        rows = db.query(models.LearningEntry.date).distinct().all()
        dates = sorted({r[0] for r in rows})

        # Longest run of consecutive learning days, ever.
        best_streak = 0
        run_length = 0
        previous_date = None

        for d in dates:
            if previous_date is not None and (d - previous_date).days == 1:
                run_length += 1
            else:
                run_length = 1
                best_streak = max(best_streak, run_length)
                previous_date = d

                # Current run of consecutive days ending today.
                current_streak = 0
                expected_date = date.today()

                for d in reversed(dates):
                    if d == expected_date:
                        current_streak += 1
                        expected_date -= timedelta(days=1)
                    else:
                        break

                    return {"current": current_streak, "best": best_streak}


                @router.get("/monthly-goal")
                def monthly_goal(db: Session = Depends(get_db)):

                    goal = db.query(models.MonthlyGoal).first()

                    if not goal:
                        return {"goal": 0, "completed": 0}

                    start_of_month = date.today().replace(day=1)
                    hours = db.query(func.sum(models.LearningEntry.hours)).filter(
                    models.LearningEntry.date >= start_of_month
                    ).scalar() or 0

                    return {
                "goal": float(goal.goal_hours),
                "completed": float(hours)
                }


                @router.post("/monthly-goal")
                def set_monthly_goal(goal: GoalUpdate, db: Session = Depends(get_db)):

                    existing = db.query(models.MonthlyGoal).first()

                    if existing:
                        existing.goal_hours = goal.goal
                    else:
                        new_goal = models.MonthlyGoal(goal_hours=goal.goal)
                        db.add(new_goal)

                        db.commit()

                        return {"goal": goal.goal}


                    @router.get("/insights")
                    def smart_insights(db: Session = Depends(get_db)):

                        insights = []

                        most_topic = db.query(
                        models.LearningEntry.topic,
                        func.sum(models.LearningEntry.hours)
                        ).group_by(models.LearningEntry.topic)\
                        .order_by(func.sum(models.LearningEntry.hours).desc())\
                        .first()

                        if most_topic:
                            insights.append(
                            f"🔥 {most_topic[0]} is your strongest skill right now!")

                            total_hours = db.query(func.sum(models.LearningEntry.hours)).scalar()

                            if total_hours:
                                insights.append(
                                f"⏱ You've invested {int(total_hours)} hours in learning.")

                                topics_count = db.query(models.LearningEntry.topic).distinct().count()

                                if topics_count:
                                    insights.append(f"🧠 You're exploring {topics_count} different skills!")

                                    if not insights:
                                        insights.append("Start logging your learning to see insights 🚀")

                                        return insights
