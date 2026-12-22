from datetime import date
from database import (add_subject, get_subjects, delete_subject,
                      mark_done, done_today, studied_before_today)
from agent import get_advice

import pandas as pd
import streamlit as st

from planner import make_plan

st.set_page_config(page_title="AI Study Planner", page_icon="📚")
st.title("📚 AI Student Study Planner Agent")

name = st.text_input("Enter your name")
hours = st.number_input("Daily available study hours", 1, 24, 4)

if "subjects" not in st.session_state:
    st.session_state.subjects = []

st.header("📖 Subject Management")
with st.form("add_subject", clear_on_submit=True):
    subject = st.text_input("Subject name").strip()
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    exam_date = st.date_input("Exam date", min_value=date.today())
    added = st.form_submit_button("Add Subject")

if added:
    if not subject:
        st.error("Subject name দিন।")
    elif not add_subject(subject, difficulty, exam_date):
        st.warning("এই subject আগেই add করা আছে।")

subjects = get_subjects()
plan = make_plan(subjects, hours, studied_before_today())
if plan:
    st.header(f"🗓️ Today's Plan {('for ' + name) if name else ''}")
    st.dataframe(pd.DataFrame(plan), hide_index=True)

if subjects:
    target = st.selectbox("Delete a subject", [s["name"] for s in subjects])
    if st.button("Delete"):
        delete_subject(target)
        st.rerun()

    st.header("🤖 AI Study Coach")
    question = st.text_input("কোনো প্রশ্ন আছে? (optional)")
    if st.button("Ask Agent"):
        with st.spinner("ভাবছে..."):
            st.session_state.reply = get_advice(plan, question)
        st.rerun()   # table ও progress নতুন করে দেখাবে
    if "reply" in st.session_state:
        st.markdown(st.session_state.reply)

if plan:
    st.header("✅ Progress")
    done = done_today()
    for p in plan:
        if p["name"] in done:
            st.write(f"✔️ {p['name']} শেষ")
        elif st.button(f"Mark done: {p['name']}"):
            mark_done(p["name"], p["study_hours"])
            st.rerun()

    finished = sum(p["name"] in done for p in plan)
    st.progress(finished / len(plan), text=f"{finished}/{len(plan)} completed")