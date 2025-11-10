import streamlit as st
from datetime import datetime, timedelta
import uuid
import mysql.connector as con
import time
from config import Config
#mydb=con.connect(host=Config.DB_HOST,user=Config.DB_USER,password=Config.DB_PASSWORD,port=Config.DB_PORT)
#mycursor=mydb.cursor()


# Page configuration
st.set_page_config(
    page_title="Event Contact System",
    page_icon="🎯",
    layout="wide"
)

def login_signup_page():
    st.title("🎯 Event Contact System")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader("Login to Your Account")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            
            submitted = st.form_submit_button("Login")
            
            if submitted:
                """
                q1= "SELECT * FROM users WHERE username=%s AND password=%s
                val=(username,password)
                mycursor.execute(q1,val)
                usernamef=mycursor.fetchone()
                passwordf=mycursor.fetchone()"""
                if username and password:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.current_page = "events"
                    st.rerun()
                else:
                    st.error("Please enter both username and password!")
    
    with tab2:
        st.subheader("Create New Account")
        
        with st.form("signup_form"):
            name = st.text_input("Full Name")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            mobile_no = st.text_input("Mobile Number")
            
            submitted = st.form_submit_button("Sign Up")
            
            if submitted:
                """
                q2= "INSERT INTO users (name, username, password, mobile_no) VALUES (%s, %s, %s, %s)
                val1=(name,username,password,mobile_no)
                mycursor.execute(q2,val1)
                """
                if all([name, username, password, mobile_no]):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.current_page = "events"
                    st.success("Account created successfully! Redirecting...")
                    st.rerun()
                else:
                    st.error("All fields are required!")

def initialize_sample_events():
    if "events" not in st.session_state:
        st.session_state.events = {
            "event1": {
                "event_id": "event1",
                "event_code": "TECH2024",
                "title": "Tech Conference 2024",
                "description": "Annual technology conference featuring latest innovations",
                "start_date": "2024-02-15",
                "end_date": "2024-02-17",
                "status": "upcoming",
                "organizer": "admin",
                "announcements": [
                    {
                        "id": "ann1",
                        "text": "Welcome to Tech Conference 2024! Registration opens tomorrow.",
                        "author": "admin",
                        "timestamp": "2024-01-10T10:00:00",
                        "has_file": False
                    }
                ],
                "schedules": [
                    {
                        "id": "sched1",
                        "datetime": "2024-02-15 09:00:00",
                        "title": "Opening Ceremony",
                        "description": "Welcome speech and keynote address",
                        "added_by": "admin"
                    }
                ],
                "subevents": {
                    "AI Workshop": {
                        "name": "AI Workshop",
                        "description": "Hands-on AI and Machine Learning workshop",
                        "chat": [
                            {
                                "id": "msg1",
                                "text": "Looking forward to this workshop!",
                                "sender": "user1",
                                "timestamp": "2024-01-10T14:30:00"
                            }
                        ],
                        "created_by": "admin"
                    }
                },
                "general_info": "Welcome to the biggest tech conference of the year!",
                "chat": [
                    {
                        "id": "chat1",
                        "text": "Excited for the conference!",
                        "sender": "user2",
                        "timestamp": "2024-01-10T11:00:00"
                    }
                ]
            },
            "event2": {
                "event_id": "event2",
                "event_code": "MUSIC2024",
                "title": "Music Festival",
                "description": "Summer music festival with multiple stages",
                "start_date": "2024-01-10",
                "end_date": "2024-01-12",
                "status": "ongoing",
                "organizer": "admin",
                "announcements": [
                    {
                        "id": "ann2",
                        "text": "Gates open at 2 PM today! Don't forget your tickets.",
                        "author": "organizer",
                        "timestamp": "2024-01-10T08:00:00",
                        "has_file": False
                    }
                ],
                "schedules": [],
                "subevents": {},
                "general_info": "Enjoy the music and have a great time!",
                "chat": []
            },
            "event3": {
                "event_id": "event3",
                "event_code": "SPORTS2023",
                "title": "Sports Championship",
                "description": "Annual sports competition",
                "start_date": "2023-12-01",
                "end_date": "2023-12-03",
                "status": "completed",
                "organizer": "admin",
                "announcements": [],
                "schedules": [],
                "subevents": {},
                "general_info": "Thank you for participating!",
                "chat": []
            }
        }

def create_event_page():
    """Create a new event"""
    st.subheader("Add New Event")
    
    with st.form("create_event_form"):
        event_id = st.text_input("Event ID")
        event_code = st.text_input("Event Code")
        title = st.text_input("Event Title")
        description = st.text_area("Description")
        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")
        status = st.selectbox("Status", ["upcoming", "ongoing", "completed"])
        
        submitted = st.form_submit_button("Create Event")
        
        if submitted:
            if not all([event_id, event_code, title, description]):
                st.error("All fields are required!")
                return
            
            # Create new event
            st.session_state.events[event_id] = {
                "event_id": event_id,
                "event_code": event_code,
                "title": title,
                "description": description,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "status": status,
                "organizer": st.session_state.username,
                "announcements": [],
                "schedules": [],
                "subevents": {},
                "general_info": "",
                "chat": []
            }
            
            st.success("Event created successfully!")
            st.session_state.current_page = "events"
            st.rerun()

def events_page():
    """Main events page with filtering"""
    st.title("🎯 Events Dashboard")
    
    # Add event button
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("➕ Add Event"):
            st.session_state.current_page = "create_event"
            st.rerun()
    
    # Filter events
    filter_option = st.selectbox(
        "Filter Events:",
        ["All", "Ongoing", "Upcoming", "Completed"]
    )
    
    # Apply filter
    filtered_events = {}
    for event_id, event in st.session_state.events.items():
        if filter_option == "All" or event["status"] == filter_option.lower():
            filtered_events[event_id] = event
    
    # Display events
    if not filtered_events:
        st.info(f"No {filter_option.lower()} events found.")
        return
    
    for event_id, event in filtered_events.items():
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # Status badge with color
                status_color = {
                    "ongoing": "🟢",
                    "upcoming": "🟡", 
                    "completed": "🔴"
                }
                st.subheader(f"{event['title']} {status_color[event['status']]}")
                st.write(f"**Description:** {event['description']}")
                st.write(f"**Dates:** {event['start_date']} to {event['end_date']}")
                st.write(f"**Event Code:** {event['event_code']}")
                
                # Show quick stats
                col_stats1, col_stats2, col_stats3 = st.columns(3)
                with col_stats1:
                    st.metric("Announcements", len(event['announcements']))
                with col_stats2:
                    st.metric("Subevents", len(event['subevents']))
                with col_stats3:
                    st.metric("Schedule Items", len(event['schedules']))
            
            with col2:
                if st.button(f"View Details", key=f"view_{event_id}"):
                    st.session_state.current_event = event_id
                    st.session_state.current_page = "event_details"
                    st.rerun()
            
            st.divider()

def event_details_page():
    """Detailed event view with multiple sections"""
    event_id = st.session_state.get("current_event")
    
    if event_id not in st.session_state.events:
        st.error("Event not found!")
        st.session_state.current_page = "events"
        st.rerun()
        return
    
    event = st.session_state.events[event_id]
    
    # Header with back button
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("← Back to Events"):
            st.session_state.current_page = "events"
            st.rerun()
    
    with col2:
        st.title(f"🎯 {event['title']}")
        st.write(f"*{event['description']}*")
        
        # Event status and info
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.metric("Status", event['status'].title())
        with col_info2:
            st.metric("Event Code", event['event_code'])
        with col_info3:
            st.metric("Organizer", event['organizer'])
    
    # Tabs for different sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📢 Announcements", 
        "📅 Schedules", 
        "🎪 Subevents", 
        "ℹ️ General", 
        "💬 Event Chat"
    ])
    
    # Announcements Tab
    with tab1:
        st.header("📢 Announcements")
        
        # Add announcement
        with st.form("add_announcement"):
            announcement_text = st.text_area("New Announcement", placeholder="Share important updates...")
            announcement_file = st.file_uploader("Attach Image/File", 
                                               type=['png', 'jpg', 'jpeg', 'pdf'],
                                               key="announcement_file")
            submitted = st.form_submit_button("Post Announcement")
            
            if submitted and announcement_text:
                new_announcement = {
                    "id": str(uuid.uuid4()),
                    "text": announcement_text,
                    "author": st.session_state.username,
                    "timestamp": datetime.now().isoformat(),
                    "has_file": announcement_file is not None
                }
                
                if announcement_file:
                    new_announcement["filename"] = announcement_file.name
                    new_announcement["file_type"] = announcement_file.type
                    # In frontend-only, we just show the filename
                
                event["announcements"].insert(0, new_announcement)
                st.success("Announcement posted!")
                st.rerun()
        
        # Display announcements
        if not event["announcements"]:
            st.info("No announcements yet. Be the first to post one!")
        else:
            for announcement in event["announcements"]:
                with st.container():
                    col_ann1, col_ann2 = st.columns([4, 1])
                    with col_ann1:
                        st.write(f"**{announcement['author']}**")
                        st.write(announcement["text"])
                    with col_ann2:
                        st.caption(announcement["timestamp"][:16])
                    
                    if announcement.get("has_file"):
                        st.info(f"📎 Attachment: {announcement.get('filename', 'File')}")
                    
                    st.divider()
    
    # Schedules Tab
    with tab2:
        st.header("📅 Event Schedule")
        
        # Add schedule item
        with st.form("add_schedule"):
            col1, col2 = st.columns(2)
            with col1:
                schedule_time = st.time_input("Time")
            with col2:
                schedule_date = st.date_input("Date")
            schedule_title = st.text_input("Activity Title", placeholder="e.g., Opening Ceremony")
            schedule_desc = st.text_area("Description", placeholder="Activity details...")
            submitted = st.form_submit_button("Add to Schedule")
            
            if submitted and schedule_title:
                new_schedule = {
                    "id": str(uuid.uuid4()),
                    "datetime": f"{schedule_date} {schedule_time}",
                    "title": schedule_title,
                    "description": schedule_desc,
                    "added_by": st.session_state.username
                }
                
                event["schedules"].append(new_schedule)
                # Sort schedules by datetime
                event["schedules"].sort(key=lambda x: x["datetime"])
                st.success("Schedule item added!")
                st.rerun()
        
        # Display schedule
        if not event["schedules"]:
            st.info("No schedule items yet. Add the first activity!")
        else:
            for schedule in event["schedules"]:
                with st.container():
                    st.write(f"**🗓️ {schedule['datetime']}**")
                    st.subheader(schedule["title"])
                    st.write(schedule["description"])
                    st.caption(f"Added by: {schedule['added_by']}")
                    st.divider()
    
    # Subevents Tab
    with tab3:
        st.header("🎪 Subevents")
        
        # Create subevent
        with st.form("create_subevent"):
            subevent_name = st.text_input("Subevent Name", placeholder="e.g., Workshop Session")
            subevent_desc = st.text_area("Description", placeholder="Describe this subevent...")
            submitted = st.form_submit_button("Create Subevent")
            
            if submitted and subevent_name:
                if subevent_name not in event["subevents"]:
                    event["subevents"][subevent_name] = {
                        "name": subevent_name,
                        "description": subevent_desc,
                        "chat": [],
                        "created_by": st.session_state.username,
                        "created_at": datetime.now().isoformat()
                    }
                    st.success("Subevent created!")
                    st.rerun()
                else:
                    st.error("Subevent with this name already exists!")
        
        # Display subevents
        if not event.get("subevents"):
            st.info("No subevents created yet. Create the first one!")
        else:
            for subevent_name, subevent in event["subevents"].items():
                with st.expander(f"🎪 {subevent_name}"):
                    st.write(subevent["description"])
                    st.caption(f"Created by: {subevent['created_by']}")
                    
                    # Subevent chat
                    st.subheader("💬 Chat")
                    
                    # Send message
                    message_col1, message_col2 = st.columns([4, 1])
                    with message_col1:
                        message_text = st.text_input(
                            "Type a message", 
                            key=f"msg_{subevent_name}",
                            placeholder="Send a message..."
                        )
                    with message_col2:
                        if st.button("Send", key=f"send_{subevent_name}") and message_text:
                            new_message = {
                                "id": str(uuid.uuid4()),
                                "text": message_text,
                                "sender": st.session_state.username,
                                "timestamp": datetime.now().isoformat()
                            }
                            subevent["chat"].append(new_message)
                            st.rerun()
                    
                    # Display messages
                    chat_container = st.container()
                    with chat_container:
                        for message in subevent.get("chat", []):
                            col_msg1, col_msg2 = st.columns([4, 1])
                            with col_msg1:
                                st.write(f"**{message['sender']}:** {message['text']}")
                            with col_msg2:
                                st.caption(message['timestamp'][11:16])
                            st.divider()
    
    # General Tab
    with tab4:
        st.header("ℹ️ General Information")
        
        # Edit general info
        with st.form("edit_general"):
            general_info = st.text_area(
                "General Information", 
                value=event.get("general_info", ""),
                placeholder="Add general information about the event...",
                height=200
            )
            submitted = st.form_submit_button("Save Information")
            
            if submitted:
                event["general_info"] = general_info
                st.success("Information updated!")
                st.rerun()
        
        # Display current info
        if event.get("general_info"):
            st.info(event["general_info"])
        else:
            st.info("No general information added yet. Add some details about your event!")
    
    # Chat Tab (Main event chat)
    with tab5:
        st.header("💬 Event Chat")
        
        # Initialize chat if not exists
        if "chat" not in event:
            event["chat"] = []
        
        # Send message
        message_col1, message_col2 = st.columns([4, 1])
        with message_col1:
            message_text = st.text_input(
                "Type a message", 
                key="main_chat",
                placeholder="Send a message to everyone..."
            )
        with message_col2:
            if st.button("Send", key="send_main") and message_text:
                new_message = {
                    "id": str(uuid.uuid4()),
                    "text": message_text,
                    "sender": st.session_state.username,
                    "timestamp": datetime.now().isoformat()
                }
                event["chat"].append(new_message)
                st.rerun()
        
        # Display messages
        chat_container = st.container()
        with chat_container:
            if not event["chat"]:
                st.info("No messages yet. Start the conversation!")
            else:
                for message in event["chat"]:
                    col_msg1, col_msg2 = st.columns([4, 1])
                    with col_msg1:
                        st.write(f"**{message['sender']}:** {message['text']}")
                    with col_msg2:
                        st.caption(message['timestamp'][11:16])
                    st.divider()

def main():
    """Main application logic"""
    
    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    
    if "current_page" not in st.session_state:
        st.session_state.current_page = "login"
    
    # Initialize sample events
    initialize_sample_events()
    
    # Show appropriate page based on login status and current page
    if not st.session_state.logged_in:
        login_signup_page()
    else:
        # Header with user info and logout
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            st.write(f"👋 Welcome, **{st.session_state.username}**!")
        with col3:
            if st.button("🚪 Logout"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
        
        # Show appropriate page
        if st.session_state.current_page == "events":
            events_page()
        elif st.session_state.current_page == "create_event":
            create_event_page()
        elif st.session_state.current_page == "event_details":
            event_details_page()

if __name__ == "__main__":
    main()