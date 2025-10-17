import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_URL = os.getenv('API_URL', 'http://localhost:8000')

# App title
st.title('💊 AI Prescription Verifier')

# Input fields
text = st.text_area('Paste prescription text', height=200)
age = st.number_input('Patient age (years)', min_value=0, max_value=120, value=30)

# Analyze button
if st.button('Analyze'):
    if not text.strip():
        st.error('Please provide prescription text first.')
    else:
        with st.spinner('Analyzing prescription...'):
            try:
                resp = requests.post(
                    f'{API_URL}/analyze',
                    json={'text': text, 'patient_age': age},
                    timeout=30
                )
            except requests.exceptions.RequestException as e:
                st.error(f'Failed to connect to API: {e}')
                st.stop()

            if resp.status_code != 200:
                try:
                    err = resp.json().get('detail', 'Unknown error')
                except Exception:
                    err = resp.text
                st.error(f'Error from API: {err}')
            else:
                data = resp.json()

                # Display results neatly
                st.success('✅ Analysis complete!')

                st.subheader('🧾 Extracted Drugs')
                st.write(data.get('drugs', []))

                st.subheader('⚠️ Interactions')
                if data.get('interactions'):
                    st.write(data['interactions'])
                else:
                    st.info('No harmful interactions detected.')

                st.subheader('💉 Dosage Checks')
                st.write(data.get('dosage_checks', []))

                st.subheader('🔄 Recommended Alternatives')
                if data.get('alternatives'):
                    st.write(data['alternatives'])
                else:
                    st.info('No alternative suggestions available.')
