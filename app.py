import streamlit as st

from agents.cognitive_agent import CognitiveAgent
from engine.future_state import FutureState

# ============================================================
# Page
# ============================================================

st.set_page_config(
    page_title="GZ-Core",
    layout="wide",
)

st.title("GZ-Core Cognitive Architecture")

# ============================================================
# Session
# ============================================================

if "agent" not in st.session_state:

    st.session_state.agent = CognitiveAgent()

agent = st.session_state.agent

# ============================================================
# Sidebar
# ============================================================

st.sidebar.header("Future Goal")

goal_name = st.sidebar.text_input(
    "Goal",
    "Learn Machine Learning",
)

goal_description = st.sidebar.text_area(
    "Description",
    "User defined future objective.",
)

if st.sidebar.button("Initialize Goal"):

    goal = FutureState(

        future_state_id="GOAL-001",

        goal_name=goal_name,

        description=goal_description,

    )

    
    agent.initialize_goal(goal)

    st.sidebar.success("Goal Initialized")

# ============================================================
# Main Layout
# ============================================================

left, right = st.columns(2)

# ============================================================
# Left
# ============================================================

with left:

    st.subheader("Current Goal")

    if agent.current_goal is not None:

        st.write(agent.current_goal.goal_name)

        st.progress(agent.current_goal.progress)

        st.write(agent.current_goal.description)

    else:

        st.info("No goal initialized.")

# ============================================================
# Right
# ============================================================

with right:

    st.subheader("Execution")

    if st.button("Run One Cycle"):

        if agent.current_goal is None:

            st.warning("Initialize a goal first.")

        else:

            st.session_state.last = agent.cognitive_cycle()

    if st.button("Run 10 Cycles"):

        if agent.current_goal is None:

            st.warning("Initialize a goal first.")

        else:

            st.session_state.history = agent.run(10)

# ============================================================
# Latest Cycle
# ============================================================

if "last" in st.session_state:

    result = st.session_state.last

    st.divider()

    st.subheader("Latest Cognitive Cycle")

    st.write("Cycle:", result["cycle"])

    st.write("Goal:", result["goal"])

    st.write("Candidate:", result["candidate"])

    st.write("Transformation:", result["transformation"])

    st.write("Planner:", result["planner"])

    st.write("Gap Score:", round(result["gap_score"], 3))

    st.write("Structural Tension:", round(result["tension"], 3))

    st.write("Priority Score:", round(result["priority_score"], 3))

    st.write("Dominant Gap:", result["dominant_gap"])

    st.write("Observation:", result["observation"])

    st.write("Goal Progress:", round(result["goal_progress"], 3))

    st.write("Memory Records:", result["memory_records"])

    st.write("Exploration Mode:", result["exploration_mode"])

    st.write(
        "Exploration Boundary:",
        round(result["exploration_boundary"], 3),
    )

# ============================================================
# History
# ============================================================

if "history" in st.session_state:

    st.divider()

    st.subheader("Execution History")

    st.dataframe(

        st.session_state.history,

        use_container_width=True,

    )

# ============================================================
# Sidebar Statistics
# ============================================================

st.sidebar.divider()

st.sidebar.subheader("State")

st.sidebar.write(

    "Knowledge Items:",

    len(agent.state.knowledge),

)

st.sidebar.write(

    "Memory Records:",

    len(agent.memory.records),

)

stats = agent.explorer.statistics()

st.sidebar.write(

    "Boundary Radius:",

    round(stats["radius"], 3),

)

st.sidebar.write(

    "Exploration Cycles:",

    stats["cycles"],

)

st.sidebar.write(

    "History:",

    len(agent.history),

)

