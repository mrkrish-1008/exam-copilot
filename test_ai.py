import streamlit as st
from google import genai
from groq import Groq
from pypdf import PdfReader
from PIL import Image

# 1. Setup Page Title & Layout
st.set_page_config(page_title="AI Study & Revision Coach", page_icon="🎓")
st.title("🎓 AI Study & Revision Coach")
st.write("For School & College Students: Upload a PDF or a photo of your textbook/notes!")

# 2. Connect Primary (Gemini) & Backup (Groq) AI safely via Secrets
gemini_client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
groq_client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# 3. Language & Level Selectors
col_lang, col_level = st.columns(2)
language = col_lang.selectbox("🌐 Choose Explanation Language:", ["English", "Hindi", "Gujarati"])
level = col_level.selectbox("📚 Student Level:", ["School (Class 8–12)", "College / Engineering"])

# 4. Upload PDF or Image (Photo of Notes/Textbook)
uploaded_file = st.file_uploader(
    "Upload Notes PDF or Photo (JPG/PNG)", 
    type=["pdf", "jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    file_type = uploaded_file.name.split(".")[-1].lower()
    content_input = []
    pdf_text = ""

    if file_type == "pdf":
        reader = PdfReader(uploaded_file)
        for page in reader.pages:
            pdf_text += page.extract_text() or ""
        content_input.append(pdf_text[:15000])
        st.success("✅ PDF loaded! Choose a study tool below:")
    else:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Study Page", width="stretch")
        content_input.append(image)
        st.success("✅ Image loaded! Choose a study tool below:")

    # 5. Four Study Mode Buttons
    b1, b2, b3, b4 = st.columns(4)
    instruction = ""

    if b1.button("⚡ Simple Summary"):
        instruction = f"You are a friendly Indian teacher for {level} students. Explain the attached study material in very simple {language} using real-life examples and bullet points."
        
    if b2.button("📝 Exam Questions"):
        instruction = f"Act as an Indian board/university examiner for {level}. Based on this material, generate the 5 most important exam questions with structured, full-mark answers in {language}."
        
    if b3.button("🧠 5-MCQ Quiz"):
        instruction = f"Create a 5-question multiple-choice quiz based on this material in {language} for a {level} student. Show all 5 questions first, then list the correct answers with short explanations at the bottom."
        
    if b4.button("🎤 Viva / Oral Prep"):
        instruction = f"Act as a strict external viva/oral examiner for {level}. Ask 5 tricky conceptual questions based on this material and give the ideal short answer below each in {language}."

    # 6. Generate & Display Response (Gemini Primary -> Groq Instant Backup)
    if instruction:
        if file_type == "pdf" and len(pdf_text.strip()) < 20:
            st.error("⚠️ This PDF is a scanned image with no selectable text! Please upload a digital PDF or a photo/screenshot (JPG/PNG) of a page instead.")
        else:
            with st.spinner(f"Preparing your {language} study guide..."):
                try:
                    # Try Gemini Flash Lite first (fast & less crowded)
                    response = gemini_client.models.generate_content(
                        model="gemini-2.5-flash-lite",
                        contents=[instruction] + content_input
                    )
                    st.markdown(response.text)
                except Exception:
                    # Automatic fallback to Groq if Gemini is overloaded
                    if file_type == "pdf":
                        chat_completion = groq_client.chat.completions.create(
                            messages=[{"role": "user", "content": f"{instruction}\n\n{pdf_text[:15000]}"}],
                            model="llama-3.3-70b-versatile",
                        )
                        st.markdown(chat_completion.choices[0].message.content)
                    else:
                        st.warning("⚠️ Image server is temporarily busy! Please wait 10 seconds and click the button again.")
