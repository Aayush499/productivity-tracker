import streamlit as st
import pandas as pd
import plotly.express as px

# Setting up the main application page structure
st.set_page_config(page_title="My Daily Time Distribution Tool", layout="wide")
st.title("📊 Dynamic Daily Time Allocator")
st.markdown("""
Use this tool to visualizes your 24 hours. The main chart shows you where your time is going,
including your defined **Project Time** and your daily **Drawing Hygiene** block.
Everything not accounted for is labeled 'Unscheduled Buffer.'
""")

# Define default activities to prevent the app from starting empty.
if 'activities' not in st.session_state:
    st.session_state['activities'] = [
        {'name': 'Sleep', 'hours': 7.0},
        {'name': 'Project Work (SWE/Academic Grinds)', 'hours': 8.0},
        {'name': 'Drawing (Hygiene/Rest)', 'hours': 2.0}, # The specific 2h request
        {'name': 'Daily Essentials (Eating, Chores)', 'hours': 2.0}
    ]

# Create a clean input sidebar on the left
with st.sidebar:
    st.header("1. Define Your Activities")
    
    # Input section to add NEW activities
    with st.expander("Add New Activity", expanded=False):
        new_activity_name = st.text_input("Activity Name:", key="new_name")
        new_activity_hours = st.number_input("Duration (Hours):", min_value=0.1, max_value=24.0, value=1.0, step=0.1, key="new_hours")
        
        if st.button("Add Activity"):
            if new_activity_name and new_activity_name not in [a['name'] for a in st.session_state['activities']]:
                st.session_state['activities'].append({'name': new_activity_name, 'hours': new_activity_hours})
                # Re-run the app to update the sliders instantly
                st.rerun()
            elif not new_activity_name:
                st.error("Please enter an activity name.")
            else:
                st.error("Activity name already exists.")

    st.markdown("---")
    st.header("2. Adjust Daily Hours")
    st.markdown("Use the sliders to tweak the duration of your main tasks:")

    # Container to hold dynamically generated sliders
    updated_activities = []
    total_defined_hours = 0.0
    
    # Iterate through session activities and build interactive sliders
    for i, activity in enumerate(st.session_state['activities']):
        # We dynamic key the slider to ensure individual state is tracked correctly
        new_hours = st.slider(
            f"{activity['name']} ({activity['hours']}h)",
            min_value=0.0,
            max_value=24.0,
            value=float(activity['hours']),
            step=0.1,
            key=f"slider_{activity['name']}_{i}"
        )
        updated_activities.append({'name': activity['name'], 'hours': new_hours})
        total_defined_hours += new_hours

# Update the main data source based on user slider input
st.session_state['activities'] = updated_activities

# --- MAIN DISPLAY AREA: Calculations and Visualizations ---

# 1. Calculate the remainder / "Buffer" time
hours_in_day = 24.0
unscheduled_hours = hours_in_day - total_defined_hours

if unscheduled_hours > 0:
    st.success(f"Excellent. Your defined schedule leaves **{unscheduled_hours:.1f} hours** of truly free 'Unscheduled Buffer' time.")
elif unscheduled_hours < 0:
    st.error(f"⚠️ **Schedule Overrun!** Your activities total **{total_defined_hours:.1f} hours**. You are overdrawn by **{abs(unscheduled_hours):.1f} hours**. Please adjust your sliders.")
else:
    st.warning("Your day is calculated down to the minute. Total time: 24.0 hours.")

st.markdown("---")

# 2. Prepare the data for the Plotly Donut Chart
# A donut chart visualizes composition well without excessive whitespace.
viz_data = []
for act in st.session_state['activities']:
    # Only visualize activities that have hours assigned
    if act['hours'] > 0:
        viz_data.append([act['name'], act['hours']])

# Only add 'Buffer' to the chart if there is positive unscheduled time
if unscheduled_hours > 0:
    viz_data.append(['Unscheduled Buffer', unscheduled_hours])

# Convert list data structure into a usable DataFrame
df = pd.DataFrame(viz_data, columns=['Activity', 'Hours'])

# Create a custom, clean color scheme to keep it from looking aggressive
# (Projects are structured/cool tones; drawing is vibrant; buffer is neutral)
custom_colors = {
    'Unscheduled Buffer': '#CFD8DC',  # Light Grey
    'Sleep': '#455A64',                # Deep Grey-Blue
    'Project Work (SWE/Academic Grinds)': '#3949AB', # Indigo
    'Drawing (Hygiene/Rest)': '#EC407A', # Strong Pink (Your vibrant choice)
    'Daily Essentials (Eating, Chores)': '#FF9800',   # Orange (Maintenance)
}

# If the user adds NEW custom activities, we just assign a standard sequence
color_sequence = px.colors.qualitative.Prism

# Build the interactive Donut Chart
fig = px.pie(df, values='Hours', names='Activity', 
             title='Your 24-Hour Time Distribution',
             hole=0.55, # Makes it a donut, not a pie
             color='Activity',
             color_discrete_map=custom_colors,
             template='plotly_white') # Clean visual background

# Format the labels to show absolute hours and percentage (the dynamic feedback)
fig.update_traces(textposition='inside', textinfo='percent+label')
fig.update_layout(
    showlegend=False, 
    annotations=[dict(text=f'24H<br>Daily Total', x=0.5, y=0.5, font_size=20, showarrow=False)],
    margin=dict(l=20, r=20, t=60, b=20)
)

# Render the interactive chart in the main application window
st.plotly_chart(fig, use_container_width=True)

# Add a raw data summary for analytical clarity
st.markdown("---")
st.header("Daily Stat Summary")
col1, col2, col3 = st.columns(3)
col1.metric("Total Defined Hours", f"{total_defined_hours:.1f}")
col2.metric("Remaining Buffer", f"{max(0, unscheduled_hours):.1f}")
col3.metric("Your 2-Hour Art Quest", f"{st.session_state['activities'][2]['hours']:.1f}") # Access the drawing block specifically