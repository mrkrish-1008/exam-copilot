import streamlit as st
from google import genai
from pypdf import PdfReader

# 1. Setup Page Title
st.title("🎓 Engineering Exam & Viva Copilot")
st.write("Upload your chapter PDF notes to generate exam questions and crash summaries.")

# 2. Connect Gemini AI (Replace with your actual API key)
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 3. Upload PDF File
uploaded_file = st.file_uploader("Upload your Notes PDF", type="pdf")

if uploaded_file is not None:
    # Extract text from the PDF
    reader = PdfReader(uploaded_file)
    pdf_text = ""
    for page in reader.pages:
        pdf_text += page.extract_text() or ""
    
    st.success("PDF loaded successfully! Choose what you need:")

    # 4. Action Buttons
    col1, col2, col3 = st.columns(3)
    
    prompt = ""
    if col1.button("📝 Important Questions"):
        prompt = f"Act as an Indian engineering professor. Based on these notes, generate the 5 most important 3-mark and 7-mark university exam questions with clear, point-wise answers:\n\n{pdf_text[:15000]}"
        
    if col2.button("⚡ 5-Min Summary"):
        prompt = f"Explain these engineering notes in super simple language with real-world examples so a 1st-year student can understand them in 5 minutes:\n\n{pdf_text[:15000]}"
        
    if col3.button("🎤 Viva Questions"):
        prompt = f"Act as a strict external viva examiner. Ask 5 tricky practical viva questions based on these notes, and provide the ideal short answer below each:\n\n{pdf_text[:15000]}"

    # 5. Generate & Display Answer
    if prompt:
        with st.spinner("Analyzing your notes..."):
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )
            st.markdown(response.text)
            