"""
Agile Attendance System  (single file, no database, no setup)
=============================================================
The app is built the way an agile team would build it: in SPRINTS.
Each sprint delivers a small, working increment. Use the sidebar
"Release" slider to see how the product grew from v1 to v4.

Run locally:  streamlit run app.py
"""
from datetime import date, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Agile Attendance System", page_icon="🗓️", layout="wide")

# =====================================================================
# 1. THE AGILE PART: product backlog (user stories) - edit me freely!
#    status: Backlog -> To Do -> In Progress -> Done
#    done_day: day of the 10-day sprint when the story was finished
# =====================================================================
BACKLOG = [
    # Sprint 1 - MVP: "can I record attendance at all?"
    {"id": "US-1", "story": "As a teacher, I want to add students so I have a class list", "points": 3, "sprint": 1, "status": "Done", "done_day": 3},
    {"id": "US-2", "story": "As a teacher, I want to mark today's attendance so I know who came", "points": 5, "sprint": 1, "status": "Done", "done_day": 8},
    # Sprint 2 - "can I look back and fix mistakes?"
    {"id": "US-3", "story": "As a teacher, I want to pick any date so I can fix a past mistake", "points": 3, "sprint": 2, "status": "Done", "done_day": 4},
    {"id": "US-4", "story": "As a teacher, I want a history table so I can see all days at once", "points": 5, "sprint": 2, "status": "Done", "done_day": 9},
    # Sprint 3 - "can I get insight?"
    {"id": "US-5", "story": "As a teacher, I want attendance % per student for reports", "points": 5, "sprint": 3, "status": "Done", "done_day": 5},
    {"id": "US-6", "story": "As a teacher, I want a low-attendance warning to act early", "points": 3, "sprint": 3, "status": "Done", "done_day": 8},
    # Sprint 4 - "can I keep my data?"
    {"id": "US-7", "story": "As a teacher, I want to export/import CSV so data is not lost", "points": 5, "sprint": 4, "status": "Done", "done_day": 6},
    {"id": "US-8", "story": "As a principal, I want a daily chart to see trends", "points": 3, "sprint": 4, "status": "Done", "done_day": 9},
    # Sprint 5 - in progress / planned
    {"id": "US-9", "story": "As a student, I want to check in with a QR code", "points": 8, "sprint": 5, "status": "In Progress", "done_day": None},
    {"id": "US-10", "story": "As a parent, I want an email when my child is absent", "points": 5, "sprint": 5, "status": "To Do", "done_day": None},
    {"id": "US-11", "story": "As an admin, I want multiple classes", "points": 8, "sprint": None, "status": "Backlog", "done_day": None},
]

RETRO = {
    1: ("Small stories shipped fast; teacher could use the app on day 8.", "No way to fix mistakes.", "Add date picker next sprint."),
    2: ("Demo to the teacher gave instant feedback.", "History table was wider than expected.", "Keep stories under 5 points."),
    3: ("Reports were the most-loved feature.", "Threshold was hard-coded.", "Make the threshold a slider."),
    4: ("CSV export removed fear of losing data.", "Cloud storage is not permanent.", "Plan a database in a later sprint."),
}

DEFINITION_OF_DONE = [
    "Code works and runs with `streamlit run app.py`",
    "Story's acceptance criteria demonstrated in the app",
    "No errors when the class list is empty",
    "Reviewed by a teammate (or yourself tomorrow morning)",
    "Backlog board updated",
]

STATUSES = ["Backlog", "To Do", "In Progress", "Done"]

# =====================================================================
# 2. APP DATA (kept in session - no database needed)
# =====================================================================
def init_state():
    if "students" in st.session_state:
        return
    st.session_state.students = ["Aarav", "Diya", "Kabir", "Meera", "Rohan"]
    rows, day, n = [], date.today(), 0
    while n < 6:  # demo data: last 6 weekdays
        day -= timedelta(days=1)
        if day.weekday() < 5:
            for i, s in enumerate(st.session_state.students):
                absent = (n + i) % 5 == 0 and s in ("Kabir", "Rohan")
                rows.append({"date": str(day), "student": s, "status": "Absent" if absent else "Present"})
            n += 1
    st.session_state.records = pd.DataFrame(rows)


def save_day(day, marks):
    df = st.session_state.records
    df = df[df["date"] != str(day)]
    new = pd.DataFrame([{"date": str(day), "student": s, "status": "Present" if p else "Absent"} for s, p in marks.items()])
    st.session_state.records = pd.concat([df, new], ignore_index=True)


# =====================================================================
# 3. THE PRODUCT: features unlock sprint by sprint
# =====================================================================
def attendance_app(release):
    st.title("🗓️ Attendance System")
    st.caption(f"Running release **v{release}.0** - features below were delivered one sprint at a time.")

    names = ["✅ Mark"]
    if release >= 2: names.append("🕘 History")
    if release >= 3: names.append("📈 Reports")
    if release >= 4: names.append("💾 Data & Trends")
    tabs = st.tabs(names)

    # ---- Sprint 1: add students (US-1) + mark attendance (US-2)
    with tabs[0]:
        with st.expander("➕ Add a student (US-1)"):
            c1, c2 = st.columns([3, 1])
            new = c1.text_input("Name", label_visibility="collapsed", placeholder="Student name")
            if c2.button("Add", width='stretch') and new.strip():
                if new.strip() not in st.session_state.students:
                    st.session_state.students.append(new.strip())
                    st.rerun()

        # Sprint 2 (US-3): any date. Sprint 1 only allowed today.
        day = st.date_input("Date", date.today(), max_value=date.today()) if release >= 2 else date.today()
        if release < 2:
            st.write(f"**Today:** {day:%A, %d %B %Y}")

        existing = st.session_state.records
        existing = existing[existing["date"] == str(day)].set_index("student")["status"].to_dict()

        with st.form("mark"):
            marks = {}
            for s in st.session_state.students:
                marks[s] = st.toggle(s, value=existing.get(s, "Present") == "Present", key=f"{day}-{s}")
            if st.form_submit_button("Save attendance", type="primary"):
                save_day(day, marks)
                st.success(f"Saved {sum(marks.values())}/{len(marks)} present for {day}")

    df = st.session_state.records

    # ---- Sprint 2: history table (US-4)
    if release >= 2:
        with tabs[1]:
            if df.empty:
                st.info("No attendance recorded yet.")
            else:
                grid = df.pivot_table(index="student", columns="date", values="status", aggfunc="first")
                st.dataframe(grid.replace({"Present": "✅", "Absent": "❌"}), width='stretch')

    # ---- Sprint 3: report (US-5) + warning (US-6)
    if release >= 3:
        with tabs[2]:
            if df.empty:
                st.info("Nothing to report yet.")
            else:
                limit = st.slider("Warn below (%)", 50, 100, 75)
                rep = df.assign(p=df["status"].eq("Present")).groupby("student")["p"].agg(["sum", "count"])
                rep.columns = ["Days present", "Days total"]
                rep["Attendance %"] = (rep["Days present"] / rep["Days total"] * 100).round(1)
                st.dataframe(rep, width='stretch')
                low = rep[rep["Attendance %"] < limit].index.tolist()
                if low:
                    st.warning("⚠️ Low attendance: " + ", ".join(low))
                else:
                    st.success("Everyone is above the limit 🎉")

    # ---- Sprint 4: CSV export/import (US-7) + chart (US-8)
    if release >= 4:
        with tabs[3]:
            if not df.empty:
                daily = df.assign(p=df["status"].eq("Present")).groupby("date")["p"].sum()
                st.subheader("Students present per day")
                st.bar_chart(daily)
            c1, c2 = st.columns(2)
            c1.download_button("⬇️ Export CSV", df.to_csv(index=False), "attendance.csv", "text/csv")
            up = c2.file_uploader("⬆️ Import CSV", type="csv")
            if up is not None:
                imp = pd.read_csv(up)
                if {"date", "student", "status"} <= set(imp.columns):
                    st.session_state.records = imp[["date", "student", "status"]].astype(str)
                    for s in imp["student"].unique():
                        if s not in st.session_state.students:
                            st.session_state.students.append(s)
                    st.success("Imported! Switch tabs to see it.")
                else:
                    st.error("CSV needs columns: date, student, status")


# =====================================================================
# 4. THE AGILE BOARD: backlog, sprint board, burndown, retro, DoD
# =====================================================================
def agile_board():
    st.title("📊 Agile Board")
    st.caption("The team's living plan. Edit BACKLOG at the top of app.py to change it.")
    backlog = pd.DataFrame(BACKLOG)

    t1, t2, t3, t4, t5 = st.tabs(["📚 Product Backlog", "🧱 Sprint Board", "🔥 Burndown & Velocity", "🔁 Retrospective", "✔️ Definition of Done"])

    with t1:
        st.write("Everything we *might* build, written as **user stories**. Sprint = which sprint will deliver it.")
        st.dataframe(backlog.rename(columns={"points": "story points"}).drop(columns="done_day"), width='stretch', hide_index=True)

    with t2:
        sprint = st.selectbox("Sprint", [1, 2, 3, 4, 5], index=4)
        board = backlog[backlog["sprint"] == sprint]
        st.write(f"**Sprint {sprint}** - {board['points'].sum()} points planned, {board[board.status == 'Done']['points'].sum()} done.")
        cols = st.columns(len(STATUSES))
        for col, status in zip(cols, STATUSES):
            col.subheader(status)
            for _, r in board[board["status"] == status].iterrows():
                with col.container(border=True):
                    st.markdown(f"**{r['id']}** · {r['points']} pts")
                    st.caption(r["story"])
        unplanned = backlog[backlog["sprint"].isna()]
        if not unplanned.empty:
            st.divider()
            st.write("**Unplanned (still in the backlog):** " + ", ".join(unplanned["id"] + " (" + unplanned["points"].astype(str) + " pts)"))

    with t3:
        sprint = st.selectbox("Sprint", [1, 2, 3, 4], key="bd")
        s = backlog[backlog["sprint"] == sprint]
        total = s["points"].sum()
        days = list(range(0, 11))
        burn = pd.DataFrame({
            "Ideal": [total - total * d / 10 for d in days],
            "Actual": [total - s[s["done_day"] <= d]["points"].sum() for d in days],
        }, index=days)
        burn.index.name = "Sprint day"
        st.subheader(f"Sprint {sprint} burndown (points remaining)")
        st.line_chart(burn)
        st.subheader("Velocity (points finished per sprint)")
        vel = backlog[backlog["status"] == "Done"].groupby("sprint")["points"].sum()
        st.bar_chart(vel)
        st.caption(f"Average velocity: **{vel.mean():.1f} points/sprint** - used to plan the next sprint.")

    with t4:
        sprint = st.selectbox("Sprint", list(RETRO), key="retro")
        good, bad, action = RETRO[sprint]
        st.success(f"**Went well:** {good}")
        st.error(f"**Could improve:** {bad}")
        st.info(f"**Action for next sprint:** {action}")

    with t5:
        st.write("A story is only *Done* when **all** of these are true:")
        for item in DEFINITION_OF_DONE:
            st.checkbox(item, value=True, disabled=True, key=item)


def agile_guide():
    st.sidebar.markdown(
        "**Agile in 30 seconds**\n\n"
        "1. 📚 *Backlog* - list wishes as user stories\n"
        "2. 🏃 *Sprint* - pick a few, build them\n"
        "3. 🚀 *Increment* - ship something working\n"
        "4. 👀 *Review* - show it, get feedback\n"
        "5. 🔁 *Retrospective* - improve, repeat"
    )


# =====================================================================
# 5. NAVIGATION
# =====================================================================
init_state()
st.sidebar.title("Agile Attendance")
page = st.sidebar.radio("Go to", ["🗓️ The Product", "📊 Agile Board"])

if page == "🗓️ The Product":
    release = st.sidebar.slider("Release (sprints delivered)", 1, 4, 4)
    attendance_app(release)
else:
    agile_board()

agile_guide()
if st.sidebar.button("Reset demo data"):
    del st.session_state["students"]
    st.rerun()
