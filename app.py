from pathlib import Path
import streamlit as st
from echospace import storage, visualizations as viz
from echospace.acoustic_analysis import analyze
from echospace.audio_loader import FORMATS, AudioError, demo_audio, load_audio
from echospace.comparisons import best_spaces, comparison_table
from echospace.recommendations import explain
from echospace.suitability_scoring import PROFILES

MODES = {"Creator": "Videos, Reels, voiceovers and podcasts",
         "Music": "Vocals, practice and acoustic takes",
         "Study": "Reading and focused work",
         "Meeting": "Interviews, calls and presentations"}
DEMOS = ("Quiet room", "Fan hum", "Busy area")

st.set_page_config(page_title="EchoSpace", page_icon="🎧", layout="wide")
css = (Path(__file__).parent / "assets" / "styles.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def go_analyze():
    st.session_state.page = "Audio analysis"


def run(data, filename, name):
    try:
        with st.spinner("Analyzing..."):
            storage.save(st.session_state, analyze(data, filename, name))
        return True
    except AudioError as exc:
        st.error(f"{filename}: {exc}")
    except Exception:
        st.error(f"{filename}: analysis failed. Try another recording.")
    return False


page = st.sidebar.radio("Navigate", ["Dashboard", "Audio analysis", "Space comparison", "About"], key="page")
mode = st.sidebar.selectbox("Activity mode", list(PROFILES))
if st.sidebar.button("Clear session results"):
    storage.clear(st.session_state)
    st.session_state.pop("current", None)

if page == "Dashboard":
    st.markdown('<div class="hero"><h1>EchoSpace</h1><p>Find your ideal sound space.</p></div>', unsafe_allow_html=True)
    st.write("Upload a short recording of a room and see how well it may suit what you want to do there.")
    for col, (name, text) in zip(st.columns(4), MODES.items()):
        col.subheader(name)
        col.write(text)
    st.button("Analyze a space", type="primary", on_click=go_analyze)

elif page == "Audio analysis":
    st.header("Analyze a space")
    st.caption("Record 10 to 30 seconds of the room without speaking. Upload only audio you have permission to use.")
    source = st.radio("Source", ["Upload a file", "Demo (synthetic)"], horizontal=True)
    data = filename = None
    if source == "Upload a file":
        up = st.file_uploader("Recording (max 20 MB)", type=list(FORMATS))
        if up:
            data, filename = up.getvalue(), up.name
    else:
        demo = st.selectbox("Demo space", DEMOS)
        data, filename = demo_audio(demo), f"{demo}.wav"
    if data:
        st.audio(data, format="audio/" + filename.rsplit(".", 1)[-1].lower().replace("mp3", "mpeg"))
    name = st.text_input("Location name", placeholder="Bedroom desk")
    if st.button("Analyze recording", type="primary", disabled=data is None):
        st.session_state.pop("current", None)
        if run(data, filename, name):
            st.session_state.current = (data, filename, name.strip() or filename)
    if "current" in st.session_state:
        data, filename, key = st.session_state.current
        item = st.session_state.results[key]
        f, result = item["features"], item["scores"][mode]
        info = explain(result, f, mode)
        st.subheader(f"Results for {key}".replace("*", ""))
        st.metric(f"{mode} suitability", "N/A" if result["score"] is None else f"{result['score']:.0f} / 100")
        st.write(info["verdict"])
        cols = st.columns(3)
        for i, (label, k, unit) in enumerate([
                ("Median level", "rms_db", "dBFS"), ("Fluctuation", "variation_db", "dB"),
                ("Zero-crossing rate", "zcr", ""), ("Centroid", "centroid_hz", "Hz"),
                ("Bandwidth", "bandwidth_hz", "Hz"), ("Rolloff", "rolloff_hz", "Hz")]):
            v = f.get(k)
            cols[i % 3].metric(label, "N/A" if v is None else f"{v:.3f}" if k == "zcr" else f"{v:.0f} {unit}")
        st.subheader("Recommendations")
        for tip in info["advice"]:
            st.write("• " + tip)
        with st.expander("Why this score", expanded=True):
            st.write("Score = 100 minus the weighted penalties below.")
            for reason in info["reasons"]:
                st.write(reason)
            if result["parts"]:
                st.pyplot(viz.penalties(result))
        y, sr = load_audio(data, filename)
        for fig in (viz.waveform(y, sr), viz.spectrogram(y, sr), viz.frame_energy(f, sr)):
            st.pyplot(fig)

elif page == "Space comparison":
    st.header("Compare spaces")
    st.caption("Use the same device, gain and duration for a fair comparison. Same names replace earlier results.")
    ups = st.file_uploader("Recordings", type=list(FORMATS), accept_multiple_files=True)
    if st.button("Add recordings", disabled=not ups):
        for i, up in enumerate(ups):
            stem = up.name.rsplit(".", 1)[0]
            dup = [u.name.rsplit(".", 1)[0] for u in ups[:i]].count(stem)
            run(up.getvalue(), up.name, f"{stem} ({dup + 1})" if dup else stem)
    if st.button("Add demo spaces"):
        for demo in DEMOS:
            run(demo_audio(demo), f"{demo}.wav", demo)
    items = storage.all_results(st.session_state)
    if len(items) < 2:
        st.info("Add at least two recordings to compare.")
    else:
        best = best_spaces(items, mode)
        if best:
            st.success(f"Highest {mode.lower()} score: {', '.join(best)}")
        table = comparison_table(items, mode)
        st.dataframe(table, hide_index=True)
        indexed = table.set_index("Location")
        st.subheader("Scores by activity")
        st.bar_chart(indexed[[f"{m} score" for m in PROFILES]], stack=False)
        feature = st.selectbox("Acoustic feature", ["rms_db", "variation_db", "zcr", "centroid_hz", "bandwidth_hz", "rolloff_hz"])
        st.bar_chart(indexed[[feature]])

else:
    st.header("About EchoSpace")
    st.markdown("""
**Method.** Each feature is mapped to a 0 to 1 penalty between fixed limits. Each mode weights the penalties differently. There is no machine learning.

**Limitations.** Levels are dBFS, not calibrated decibels, and depend on the microphone and its gain. EchoSpace cannot identify noise sources or measure reverberation. Scores are experimental and not validated.

**Privacy.** Nothing is recorded automatically, transcribed or sent to external APIs. Audio is processed in the app's memory and not written to disk by EchoSpace. On a hosted copy, uploads travel to that server.
""")
