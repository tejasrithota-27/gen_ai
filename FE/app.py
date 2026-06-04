import os
import streamlit as st
import requests

BACKEND_URL = (
    st.secrets.get('be_server_url', '').strip()
    or os.getenv('BE_SERVER_URL', '').strip()
)

if not BACKEND_URL:
    st.error(
        "Missing backend URL. Set 'be_server_url' in fe/.streamlit/secrets.toml or BE_SERVER_URL environment variable."
    )
    st.stop()

st.set_page_config(
    page_title='AI Content Generator',
    layout='wide'
)

st.title('🚀 AI Content Generator')

st.write('Generate Blogs, LinkedIn Posts, Captions, Emails and more')

topic = st.text_input('Enter Topic')

technology = st.selectbox(
    'Select Technology',
    [
        'Python',
        'React',
        'MERN',
        'NodeJS',
        'FastAPI',
        'AI',
        'GenAI'
    ]
)

content_type = st.selectbox(
    'Content Type',
    [
        'LinkedIn Post',
        'Blog',
        'Instagram Caption',
        'Twitter Post',
        'Email',
        'YouTube Description'
    ]
)

tone = st.selectbox(
    'Tone',
    [
        'Professional',
        'Technical',
        'Friendly',
        'Casual',
        'Marketing'
    ]
)

generate = st.button('Generate Content')

if generate:
    if not topic.strip():
        st.warning('Please enter topic')
    else:
        with st.spinner('Generating Content...'):
            try:
                response = requests.post(
                    f'{BACKEND_URL}/generate',
                    params={
                        'topic': topic,
                        'technology': technology,
                        'content_type': content_type,
                        'tone': tone,
                    },
                )
            except requests.RequestException as error:
                st.error(f'Backend request failed: {error}')
            else:
                st.write('Status Code:', response.status_code)
                if response.status_code != 200:
                    try:
                        error_data = response.json()
                        error_message = error_data.get('detail') or error_data
                    except ValueError:
                        error_message = response.text
                    st.error(
                        f'Backend error {response.status_code}: {error_message}'
                    )
                else:
                    try:
                        data = response.json()
                    except ValueError:
                        st.error('Backend returned invalid JSON.')
                    else:
                        content = data.get('content')
                        if content:
                            st.success('Content Generated Successfully')
                            st.subheader('Generated Content')
                            st.write(content)
                        else:
                            st.error('No content returned from backend.')
