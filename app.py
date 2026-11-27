
import streamlit as st

from database import create_table
from auth import show_authentication, logout
from pdf_utils import extract_pdf_text, detect_chapters
from generator import generate_questions

st.set_page_config(
    page_title="AI Exam Paper Generator",
    page_icon="📚",
    layout="wide"
)

create_table()

# Authentication
if "user" not in st.session_state:
    show_authentication()
    st.stop()

user = st.session_state["user"]

# Sidebar
st.sidebar.title("📚 AI Exam Generator")
st.sidebar.write(f"Welcome, {user['name']}")

st.sidebar.divider()

st.sidebar.subheader("Dashboard")

if st.sidebar.button("Logout", use_container_width=True):
    logout()

# Main dashboard
st.title("📚 AI Exam Paper Generator")

st.write(
    "Upload your study materials and generate "
    "AI-powered questions with answers and explanations."
)

st.divider()

# PDF upload
st.subheader("1. Upload Study Material")

uploaded_file = st.file_uploader(
    "Upload your syllabus or study material",
    type=["pdf"]
)

if uploaded_file:

    if uploaded_file.size > 20 * 1024 * 1024:
        st.error("PDF size must be below 20 MB.")
        st.stop()

    try:
        with st.spinner("Extracting PDF content..."):

            pdf_text = extract_pdf_text(uploaded_file)
            chapters = detect_chapters(pdf_text)

        if not any(text.strip() for text in chapters.values()):
            st.error("No readable text found in the PDF.")
            st.stop()

        st.success("PDF uploaded successfully!")

        # Chapter selection
        st.subheader("2. Select Chapter or Units")

        chapter_names = list(chapters.keys())

        selected_chapter = st.selectbox(
            "Choose chapter, combination or full document",
            chapter_names
        )

        st.caption(
            "You can select an individual chapter, "
            "a combination of two chapters, or the full document."
        )

        # Question configuration
        st.subheader("3. Configure Question Paper")

        col1, col2 = st.columns(2)

        with col1:
            difficulty = st.selectbox(
                "Select Difficulty",
                ["Easy", "Medium", "Difficult"]
            )

        with col2:
            question_type = st.selectbox(
                "Select Question Type",
                ["MCQ", "Descriptive", "Both"]
            )

        # Dynamic question count boxes
        st.subheader("4. Select Number of Questions")

        mcq_count = 0
        descriptive_count = 0

        if question_type in ["MCQ", "Both"]:

            mcq_count = st.number_input(
                "Number of MCQ Questions",
                min_value=1,
                max_value=50,
                value=10,
                step=1
            )

        if question_type in ["Descriptive", "Both"]:

            descriptive_count = st.number_input(
                "Number of Descriptive Questions",
                min_value=1,
                max_value=50,
                value=5,
                step=1
            )

        # Summary
        st.divider()

        st.subheader("Question Paper Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Difficulty", difficulty)
        col2.metric("MCQs", mcq_count)
        col3.metric("Descriptive", descriptive_count)

        # Generate button
        if st.button(
            "✨ Generate Question Paper",
            type="primary",
            use_container_width=True
        ):

            selected_text = chapters[selected_chapter]

            if len(selected_text.strip()) < 100:

                st.warning(
                    "The selected content is too short. "
                    "Please select another chapter."
                )

            else:

                try:
                    with st.spinner(
                        "Gemini AI is generating your questions..."
                    ):

                        result = generate_questions(
                            selected_text,
                            selected_chapter,
                            difficulty,
                            question_type,
                            int(mcq_count),
                            int(descriptive_count)
                        )

                    st.session_state["generated_result"] = result
                    st.session_state["generated_chapter"] = selected_chapter
                    st.session_state["generated_difficulty"] = difficulty
                    st.session_state["generated_type"] = question_type

                    st.success(
                        "Question paper generated successfully!"
                    )

                except Exception as e:
                    st.error(f"Generation failed: {e}")

    except Exception as e:
        st.error(f"PDF processing failed: {e}")


# Display generated questions
if "generated_result" in st.session_state:

    result = st.session_state["generated_result"]

    st.divider()

    st.header("5. Generated Question Paper")

    st.write(
        f"**Chapter:** {st.session_state['generated_chapter']}"
    )

    st.write(
        f"**Difficulty:** {st.session_state['generated_difficulty']}"
    )

    # MCQ section
    mcqs = result.get("mcqs", [])

    if mcqs:

        st.subheader("Section A: Multiple Choice Questions")

        for i, question in enumerate(mcqs, 1):

            with st.container(border=True):

                st.markdown(
                    f"**Q{i}. {question['question']}**"
                )

                for option in question["options"]:
                    st.write(f"- {option}")

                with st.expander("View Answer and Explanation"):

                    st.success(
                        f"Correct Answer: {question['answer']}"
                    )

                    st.write(
                        f"**Explanation:** {question['explanation']}"
                    )

    # Descriptive section
    descriptive = result.get("descriptive", [])

    if descriptive:

        st.subheader("Section B: Descriptive Questions")

        for i, question in enumerate(descriptive, 1):

            with st.container(border=True):

                st.markdown(
                    f"**Q{i}. {question['question']}**"
                )

                with st.expander("View Answer"):

                    st.write(question["answer"])

    # Download question paper
    paper = []

    paper.append("AI EXAM PAPER GENERATOR")
    paper.append("=" * 40)

    paper.append(
        f"Chapter: {st.session_state['generated_chapter']}"
    )

    paper.append(
        f"Difficulty: {st.session_state['generated_difficulty']}"
    )

    if mcqs:

        paper.append("\nSECTION A: MCQ QUESTIONS")

        for i, q in enumerate(mcqs, 1):

            paper.append(f"\nQ{i}. {q['question']}")

            for option in q["options"]:
                paper.append(option)

            paper.append(f"Answer: {q['answer']}")
            paper.append(f"Explanation: {q['explanation']}")

    if descriptive:

        paper.append("\nSECTION B: DESCRIPTIVE QUESTIONS")

        for i, q in enumerate(descriptive, 1):

            paper.append(f"\nQ{i}. {q['question']}")
            paper.append(f"Answer: {q['answer']}")

    st.download_button(
        label="📥 Download Question Paper",
        data="\n".join(paper),
        file_name="AI_Question_Paper.txt",
        mime="text/plain",
        use_container_width=True
    )
