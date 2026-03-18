import streamlit as st
import google.generativeai as genai
import PyPDF2
from docx import Document
from PIL import Image
import io

# Custom page configuration - Playful & Vibrant!
st.set_page_config(
    page_title="Magic Lesson Planner",
    page_icon="🎨",
    layout="wide",
)

# --- Custom CSS for K-6 Art & PE Vibes ---
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #f4fafe;
    }
    
    /* Header Style */
    h1 {
        color: #ff5757;
        font-family: 'Comic Sans MS', 'Chalkboard SE', sans-serif;
        text-shadow: 2px 2px #ffe1e1;
    }
    h2, h3 {
        color: #4CAF50;
    }
    
    /* Input Fields */
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #ffca28;
    }
    
    /* Button */
    .stButton>button {
        background-color: #ff5757;
        color: white;
        border-radius: 15px;
        border: none;
        padding: 10px 24px;
        font-size: 18px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #ff3333;
        transform: scale(1.05);
        color: white;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #fff9c4;
    }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file):
    doc = Document(file)
    return "\n".join([para.text for para in doc.paragraphs])

# --- APP UI ---
st.title("Hi Jennifer!")
st.write("Let's make some amazing lesson plans! Just fill out the details below and let the magic happen.")

# --- SIDEBAR (API KEY) ---
with st.sidebar:
    st.header("⚙️ Setup")
    st.write("To use this for free, get a Google Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/apikey).")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    
    st.markdown("---")
    st.write("### How it works")
    st.write("1. Get a Free Gemini API Key")
    st.write("2. Fill out the class details")
    st.write("3. Upload any worksheets or inspiration")
    st.write("4. Hit Generate!")

# --- MAIN FORM ---
col1, col2 = st.columns(2)

with col1:
    subject = st.selectbox("Subject", ["Art 🎨", "P.E. 🏃‍♂️", "Music 🎵", "Other"])
    grade_level = st.selectbox("Grade Level", ["Kindergarten", "1st Grade", "2nd Grade", "3rd Grade", "4th Grade", "5th Grade", "6th Grade"])
    topic = st.text_input("Topic / Main Idea (e.g. 'Watercolor landscapes' or 'Basketball dribbling')")

with col2:
    class_size = st.number_input("Class Size (Number of Students)", min_value=1, max_value=100, value=25)
    duration = st.number_input("Duration (Minutes)", min_value=15, max_value=120, value=45)
    room_layout = st.text_input("Room/Space Layout (e.g., 'Gym with half court', 'Tables of 4')")

st.markdown("---")
st.subheader("📎 Upload Materials (Optional)")
st.write("Upload worksheets, curriculum guidelines, or reference images to help shape the lesson plan.")
uploaded_files = st.file_uploader("Upload PDFs, Word Docs, or Images", type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg'], accept_multiple_files=True)

# --- GENERATION LOGIC ---
if st.button("🪄 Generate Magic Lesson Plan!"):
    if not api_key:
        st.error("Oops! You forgot to enter your API Key in the sidebar! 🔑")
    elif not topic:
        st.error("Please enter a Topic! 📝")
    else:
        with st.spinner("Brewing up some teacher magic... 🪄✨"):
            try:
                # Setup Gemini
                genai.configure(api_key=api_key)
                # Using gemini-1.5-flash as it is free, fast, and great at this!
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                # Process Uploads
                context_text = ""
                images = []
                
                if uploaded_files:
                    for file in uploaded_files:
                        if file.name.endswith('.pdf'):
                            context_text += f"\n--- Content from {file.name} ---\n"
                            context_text += extract_text_from_pdf(file)
                        elif file.name.endswith('.docx'):
                            context_text += f"\n--- Content from {file.name} ---\n"
                            context_text += extract_text_from_docx(file)
                        elif file.name.endswith('.txt'):
                            context_text += f"\n--- Content from {file.name} ---\n"
                            context_text += file.getvalue().decode("utf-8")
                        elif file.name.lower().endswith(('.png', '.jpg', '.jpeg')):
                            img = Image.open(file)
                            images.append(img)

                # Construct the Prompt
                prompt = f"""
                You are an expert, creative, and engaging K-6 teacher. Create a detailed, fun, and highly structured lesson plan.
                
                Class Details:
                - Subject: {subject}
                - Grade Level: {grade_level}
                - Topic: {topic}
                - Class Size: {class_size} students
                - Duration: {duration} minutes
                - Space/Room Layout: {room_layout}
                """
                
                if context_text:
                    prompt += f"\n\nAdditional Context/Materials Provided:\n{context_text}"
                
                prompt += """
                
                Please format the lesson plan clearly using Markdown with the following sections:
                1. 🎯 Objectives (What will they learn/do?)
                2. ✂️ Materials Needed
                3. 👋 Introduction/Warm-up (Fun hook!)
                4. 🏃‍♂️ Main Activity/Instruction (Step-by-step, accounting for the room layout and class size)
                5. 🛑 Modifications (For advanced students and those needing extra help)
                6. 🧹 Wrap-up & Clean-up
                
                Make it engaging, age-appropriate, and creative!
                """
                
                # Call Gemini API
                content_parts = [prompt] + images
                response = model.generate_content(content_parts)
                
                # Display Result
                st.success("Tada! Here is your lesson plan! 🎉")
                st.markdown("---")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"Oh no! Something went wrong: {str(e)}")
