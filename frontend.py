import streamlit as st
from main import get_data_from_database

st.set_page_config(
    page_title="GenAI - Text to SQL",
    page_icon="",
    layout="centered"
)

st.title("GenAI - Text to SQL")
st.markdown("Ask questions about your data.")

user_query = st.text_area("Enter your question:", placeholder="e.g., get customer name with most orders")

if st.button("Analyze"):
    if user_query.strip() == "":
        st.warning("Please enter a question to analyze.")
    else:
        with st.spinner("Analyzing your query..."):
            database_response = get_data_from_database(user_query)
            fixed_answer = f"Here are the results of your query:\n\n**{database_response}**"

        st.success("Analysis complete!")
        st.markdown(fixed_answer)

st.markdown("""
    <style>
    textarea {
        font-size: 16px !important;
    }
    </style>
""", unsafe_allow_html=True)