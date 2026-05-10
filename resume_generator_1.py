import streamlit as st
import anthropic

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume & Cover Letter Generator",
    page_icon="📄",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'DM Serif Display', serif; }

    .block-container { max-width: 780px; padding-top: 2rem; }

    .hero { text-align: center; padding: 2rem 0 1rem; }
    .hero h1 { font-size: 2.6rem; color: #1a1a2e; margin-bottom: 0.4rem; }
    .hero p  { color: #666; font-size: 1rem; }

    .output-box {
        background: #f8f8f2;
        border: 1px solid #e0e0d8;
        border-radius: 12px;
        padding: 1.5rem 1.8rem;
        font-size: 0.92rem;
        line-height: 1.85;
        white-space: pre-wrap;
        color: #1a1a2e;
        margin-top: 1rem;
    }

    .section-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #999;
        margin-bottom: 0.3rem;
    }

    div[data-testid="stTextArea"] textarea { font-family: 'DM Sans', sans-serif; font-size: 0.9rem; }
    div[data-testid="stTextInput"] input  { font-family: 'DM Sans', sans-serif; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>📄 Resume & Cover Letter Generator</h1>
    <p>Fill in your details and let AI craft a tailored, professional document in seconds.</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Sidebar – API key ─────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    st.caption("Your key is never stored. [Get one here](https://console.anthropic.com/)")
    st.divider()
    doc_type = st.radio("Generate", ["Resume", "Cover Letter", "Both"])
    tone = st.select_slider(
        "Tone",
        options=["Concise", "Professional", "Confident", "Enthusiastic", "Creative"],
        value="Professional",
    )

# ── Main form ─────────────────────────────────────────────────────────────────
with st.form("main_form"):
    st.subheader("👤 Personal Info")
    col1, col2 = st.columns(2)
    with col1:
        name       = st.text_input("Full Name",          placeholder="Alex Johnson")
        experience = st.text_input("Years of Experience", placeholder="5 years")
    with col2:
        role       = st.text_input("Target Role",        placeholder="Senior Product Manager")
        industry   = st.text_input("Industry",           placeholder="Fintech / SaaS")

    st.subheader("🛠️ Skills & Achievements")
    skills     = st.text_input("Key Skills (comma-separated)",
                               placeholder="Python, SQL, Team Leadership, Product Strategy")
    highlights = st.text_area("Work Highlights / Achievements",
                              placeholder="Led a team of 12 to launch a product with 200K users, grew revenue by 35%…",
                              height=120)

    if doc_type in ("Cover Letter", "Both"):
        st.subheader("🏢 Job Details")
        job_desc = st.text_area("Job Description / Company Info (for tailoring)",
                                placeholder="Paste the job description or company info here…",
                                height=150)
    else:
        job_desc = ""

    submitted = st.form_submit_button("✨ Generate", use_container_width=True, type="primary")

# ── Generation ────────────────────────────────────────────────────────────────
def build_prompt(doc_type, name, role, experience, industry, skills, highlights, job_desc, tone):
    job_desc_line = f"Job Description/Company Info:\n{job_desc}" if job_desc else ""
    context = f"""
Name: {name or 'Not specified'}
Target Role: {role}
Experience: {experience or 'Not specified'}
Industry: {industry or 'Not specified'}
Skills: {skills or 'Not specified'}
Achievements/Highlights: {highlights or 'Not specified'}
{job_desc_line}
Tone: {tone}
""".strip()

    if doc_type == "Resume":
        return (
            f"You are an expert resume writer. Generate a polished, ATS-friendly resume in {tone} tone.\n\n"
            f"{context}\n\n"
            "Write the full resume with sections: Professional Summary, Skills, Work Experience "
            "(with bullet-point achievements), and Education (use placeholder if not provided). "
            "Make it compelling and specific. Plain text only, no markdown symbols."
        )
    elif doc_type == "Cover Letter":
        return (
            f"You are an expert cover letter writer. Generate a compelling cover letter in {tone} tone.\n\n"
            f"{context}\n\n"
            "Write a 3-4 paragraph cover letter: open with a strong hook, highlight 2-3 key achievements, "
            "show genuine enthusiasm for the role and company, close with a confident call to action. "
            "Plain text only, no markdown symbols."
        )
    else:  # Both
        return (
            f"You are an expert career coach and writer. Generate a full resume AND a cover letter in {tone} tone.\n\n"
            f"{context}\n\n"
            "First write the complete resume (Professional Summary, Skills, Work Experience with bullet points, Education). "
            "Then write '---' on its own line. "
            "Then write a 3-4 paragraph cover letter. Plain text only, no markdown symbols."
        )


if submitted:
    if not api_key:
        st.error("Please enter your Anthropic API key in the sidebar.")
    elif not role:
        st.error("Target Role is required.")
    else:
        prompt = build_prompt(doc_type, name, role, experience, industry, skills, highlights, job_desc, tone)

        client = anthropic.Anthropic(api_key=api_key)

        if doc_type == "Both":
            st.subheader("📄 Resume")
            resume_placeholder = st.empty()
            st.subheader("✉️ Cover Letter")
            cover_placeholder  = st.empty()

            full_text = ""
            with st.spinner("Generating…"):
                with client.messages.stream(
                    model="claude-opus-4-5",
                    max_tokens=1800,
                    messages=[{"role": "user", "content": prompt}],
                ) as stream:
                    for text in stream.text_stream:
                        full_text += text
                        parts = full_text.split("\n---\n", 1)
                        resume_placeholder.markdown(
                            f'<div class="output-box">{parts[0]}</div>', unsafe_allow_html=True
                        )
                        if len(parts) > 1:
                            cover_placeholder.markdown(
                                f'<div class="output-box">{parts[1]}</div>', unsafe_allow_html=True
                            )

            # Download buttons
            parts = full_text.split("\n---\n", 1)
            col1, col2 = st.columns(2)
            with col1:
                st.download_button("⬇️ Download Resume", parts[0], file_name="resume.txt", mime="text/plain")
            with col2:
                if len(parts) > 1:
                    st.download_button("⬇️ Download Cover Letter", parts[1], file_name="cover_letter.txt", mime="text/plain")

        else:
            label = "📄 Resume" if doc_type == "Resume" else "✉️ Cover Letter"
            st.subheader(label)
            output_placeholder = st.empty()
            full_text = ""

            with st.spinner("Generating…"):
                with client.messages.stream(
                    model="claude-opus-4-5",
                    max_tokens=1200,
                    messages=[{"role": "user", "content": prompt}],
                ) as stream:
                    for text in stream.text_stream:
                        full_text += text
                        output_placeholder.markdown(
                            f'<div class="output-box">{full_text}</div>', unsafe_allow_html=True
                        )

            fname = "resume.txt" if doc_type == "Resume" else "cover_letter.txt"
            st.download_button(f"⬇️ Download {doc_type}", full_text, file_name=fname, mime="text/plain")
