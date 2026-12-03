import pandas as pd
import streamlit as st
from analyzer import parse_ouaf_logs

st.set_page_config(page_title="CC&B / C2M Log Analyzer", layout="wide")
st.title("CC&B / C2M Error Log Analyzer")
st.caption(
    "Upload OUAF logs (`spl_web.log`, `spl_service.log`, batch logs) to group errors, pinpoint `com.splwg.cm` classes, and view fixes."
)

uploaded_files = st.file_uploader(
    "Upload Log File(s)", type=["log", "txt", "out", "stderr"], accept_multiple_files=True
)

if uploaded_files:
    combined_text = "\n".join(
        f.read().decode("utf-8", errors="replace") for f in uploaded_files
    )
    results = parse_ouaf_logs(combined_text)

    if not results:
        st.success("No ERROR or FATAL entries found.")
    else:
        sorted_results = sorted(
            results.items(), key=lambda x: x[1]["count"], reverse=True
        )

        col1, col2 = st.columns(2)
        col1.metric(
            "Total Error Occurrences", sum(v["count"] for v in results.values())
        )
        col2.metric("Unique Error Groups", len(results))

        df = pd.DataFrame(
            [
                {
                    "Count": d["count"],
                    "Category": d["category"],
                    "Culprit Class": d["culprit_class"],
                    "Normalized Signature": sig,
                    "First Seen": d["first_seen"],
                    "Last Seen": d["last_seen"],
                }
                for sig, d in sorted_results
            ]
        )
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download CSV Report",
            df.to_csv(index=False).encode("utf-8"),
            "ccb_error_summary.csv",
            "text/csv",
        )

        st.subheader("Detailed Troubleshooting & Stack Traces")
        for sig, data in sorted_results:
            with st.expander(f"[{data['count']}x] {data['category']} — {sig[:95]}"):
                st.markdown(f"**Culprit Class:** `{data['culprit_class']}`")
                st.markdown(f"**Recommended Action:** {data['suggestion']}")
                st.markdown(
                    f"**Window:** `{data['first_seen']}` to `{data['last_seen']}`"
                )
                st.text_area(
                    "Sample Stack Trace", data["sample_trace"], height=220, key=sig
                )
