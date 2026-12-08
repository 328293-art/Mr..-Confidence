import csv
import os
import re
import tempfile
from pathlib import Path

import streamlit as st
from faster_whisper import WhisperModel

# Keep all project files together in the same folder.
APP_FOLDER = Path(__file__).parent
TOPICS_FILE = APP_FOLDER / "confidence_topics.csv"

st.set_page_config(
    page_title="Mr. Confidence",
    page_icon="🎤",
    layout="centered"
)

st.title("🎤 Mr. Confidence")
st.subheader("Your personal confidence coach")
st.write(
    "Practice speaking, review your speaking habits, and build confidence "
    "one step at a time."
)
st.info(
    "Your score is a practice estimate based on speech habits. "
    "It does not measure your worth, personality, or how confident you feel."
)


def load_topics():
    """Read practice topics from confidence_topics.csv."""
    if not TOPICS_FILE.exists():
        return []
    with TOPICS_FILE.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


@st.cache_resource
def load_model():
    # The base model is a practical starting point for this beginner app.
    return WhisperModel("base", device="cpu", compute_type="int8")


# Show practice ideas from the CSV file.
st.header("Choose something to practice")
topics = load_topics()

if topics:
    topic_names = [row["topic"] for row in topics]
    selected_topic = st.selectbox("Practice topic", topic_names)
    selected_row = next(row for row in topics if row["topic"] == selected_topic)
    st.write("**Try this:**", selected_row["prompt"])
else:
    st.warning(
        "The confidence_topics.csv file was not found or has no topics. "
        "Make sure it is in the same folder as app.py."
    )

st.divider()
st.header("Analyze a speaking video")
st.write(
    "Upload a short video of yourself speaking. The app will create a transcript "
    "and give feedback on a few measurable speaking habits."
)
st.caption("Use a short video with clear speech for your first test.")

video = st.file_uploader(
    "Upload your speaking video",
    type=["mp4", "mov", "mkv", "webm"]
)

if st.button("Analyze My Speech", type="primary"):
    if video is None:
        st.warning("Please upload a video before continuing.")
    else:
        temp_path = None
        try:
            suffix = Path(video.name).suffix or ".mp4"

            with tempfile.NamedTemporaryFile(
                delete=False, suffix=suffix
            ) as temp_file:
                temp_file.write(video.getvalue())
                temp_path = temp_file.name

            with st.spinner("Listening to your speech. This may take a few minutes..."):
                model = load_model()
                segments, info = model.transcribe(
                    temp_path,
                    beam_size=5,
                    vad_filter=True
                )
                segments = list(segments)

            transcript = " ".join(
                segment.text.strip() for segment in segments
            ).strip()

            if not transcript:
                st.error(
                    "I couldn't recognize any speech. Try a video with clearer audio."
                )
                st.stop()

            words = re.findall(r"\b[\w']+\b", transcript)
            word_count = len(words)

            duration = max(
                (segment.end for segment in segments),
                default=0
            )
            duration = max(duration, 1)
            pace = word_count / (duration / 60)

            filler_words = ["um", "uh", "erm", "like", "basically", "you know"]
            lower_transcript = transcript.lower()
            filler_count = sum(
                len(re.findall(r"\b" + re.escape(word) + r"\b", lower_transcript))
                for word in filler_words
            )

            has_intro = bool(re.search(
                r"\b(hello|hi|good morning|today|my name)\b",
                lower_transcript
            ))
            has_conclusion = bool(re.search(
                r"\b(thank you|in conclusion|to summarize|that's all)\b",
                lower_transcript
            ))

            pace_score = max(40, min(100, 100 - abs(pace - 130) * 0.7))
            filler_rate = (filler_count / max(word_count, 1)) * 100
            filler_score = max(40, min(100, 100 - filler_rate * 8))

            structure_score = 60
            if has_intro:
                structure_score += 20
            if has_conclusion:
                structure_score += 20

            # This is only a simple estimate based on transcript length.
            clarity_score = 85 if word_count >= 20 else 65
            overall_score = round(
                (pace_score + filler_score + structure_score + clarity_score) / 4
            )

            st.success("Your speech analysis is complete!")
            st.header("Your Results")
            st.metric("Speaking Practice Score", f"{overall_score}/100")
            st.progress(overall_score / 100)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Speaking pace", f"{round(pace)} WPM")
                st.metric("Filler words", filler_count)
            with col2:
                st.metric("Speech structure", f"{structure_score}/100")
                st.metric("Clarity estimate", f"{clarity_score}/100")

            st.subheader("What you did well")
            strengths = []
            if has_intro:
                strengths.append("You started with an introduction.")
            if word_count >= 20:
                strengths.append("You provided enough speech for a useful review.")
            if filler_count <= 3:
                strengths.append("You kept filler words relatively low.")
            if pace_score >= 75:
                strengths.append("Your speaking pace is within a useful practice range.")
            if not strengths:
                strengths.append("You took the first step by practicing your speech.")

            for strength in strengths:
                st.write("✅ " + strength)

            st.subheader("Ways to improve")
            if pace > 160:
                st.write("🐢 Try slowing down and pausing between ideas.")
            elif pace < 90:
                st.write("🎤 Try speaking a little more steadily.")
            else:
                st.write("🎤 Keep practicing your natural speaking pace.")

            if filler_count > 3:
                st.write("💡 Replace filler words with short pauses.")
            if not has_intro:
                st.write("📌 Try opening with a greeting or introducing your topic.")
            if not has_conclusion:
                st.write("🏁 Practice ending with a clear final sentence.")

            st.success(
                "Confidence grows through practice. You do not need to be perfect!"
            )
            with st.expander("See what you said"):
                st.write(transcript)

            st.caption(
                "Scores are estimates based on measurable speech habits. "
                "The app does not truly measure confidence, body language, "
                "or the meaning of what you said."
            )

        except Exception as error:
            st.error("Something went wrong while analyzing your video.")
            st.write(
                "Check that FFmpeg is installed and that your video contains "
                "audible speech."
            )
            st.caption(f"Technical details: {error}")

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

st.divider()
st.write("💙 Mr. Confidence — Practice today. Grow stronger tomorrow.")
