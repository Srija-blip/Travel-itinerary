# ===== Travel Itinerary Planner Project Bundle (Black Sidebar Edition) =====

import streamlit as st
import pandas as pd
from db import DB
from datetime import datetime, time

st.set_page_config(page_title='🌍 Travel Itinerary Planner', layout='wide', page_icon='✈️')

st.markdown("""
<style>
[data-testid="stSidebar"] {
    background-color: #000000; /* Black sidebar */
    color: white;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
h1, h2, h3 {
    color: #2E8B57;
}
</style>
""", unsafe_allow_html=True)

db = DB()

st.title('🌴 **Travel Itinerary Planner** ✈️')
st.caption('Plan, organize, and visualize your journeys in one place.')

menu = st.sidebar.radio('📋 Menu', ['🏠 Home', '🗓 Create Itinerary', '🧳 Manage Itineraries', '📍 Itinerary Details'])

if menu == '🏠 Home':
    st.image('https://cdn.pixabay.com/photo/2016/11/29/12/54/adventure-1868817_1280.jpg', use_container_width=True)
    st.markdown("### Welcome Explorer!")
    st.write("Use the sidebar to create and manage your personalized itineraries. 🌎")

if menu == '🗓 Create Itinerary':
    st.header('🧭 Create a New Itinerary')
    with st.form('create_itinerary'):
        name = st.text_input('Your Name')
        email = st.text_input('Your Email')
        title = st.text_input('Itinerary Title')
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input('Start Date')
        with col2:
            end_date = st.date_input('End Date')
        notes = st.text_area('Notes')
        submitted = st.form_submit_button('🚀 Create Itinerary')
    if submitted:
        if not (name and email and title):
            st.error('⚠️ Please fill all required fields.')
        else:
            user_id = db.create_user_if_not_exists(name, email)
            it_id = db.create_itinerary(user_id, title, start_date, end_date, notes)
            st.success(f'🎉 Itinerary **{title}** created successfully (ID: {it_id})!')

if menu == '🧳 Manage Itineraries':
    st.header('📜 Manage Your Itineraries')
    email = st.text_input('Enter your email to load itineraries')
    if st.button('🔍 Load'):
        if not email:
            st.warning('Please provide an email.')
        else:
            users = db.execute('SELECT id,name FROM users WHERE email=%s', (email,), fetch=True)
            if not users:
                st.info('No user found. Try creating an itinerary first!')
            else:
                user = users[0]
                its = db.list_itineraries(user['id'])
                if not its:
                    st.info('No itineraries yet.')
                else:
                    st.dataframe(pd.DataFrame(its))

if menu == '📍 Itinerary Details':
    st.header('🗺 View & Add Details')
    it_id = st.number_input('Enter Itinerary ID', min_value=1, step=1)
    if st.button('🧭 Load Details'):
        details = db.get_itinerary_details(int(it_id))
        if not details:
            st.error('No itinerary found.')
        else:
            st.subheader(f"{details['title']} — {details['start_date']} to {details['end_date']}")
            for d in details['destinations']:
                with st.expander(f"📍 Destination: {d['name']}"):
                    st.write('🗓 Arrival:', d.get('arrival_date'), '| Departure:', d.get('departure_date'))
                    if d['accommodations']:
                        st.write('🏨 Accommodations:')
                        st.table(pd.DataFrame(d['accommodations']))
                    if d['activities']:
                        st.write('🎯 Activities:')
                        st.table(pd.DataFrame(d['activities']))