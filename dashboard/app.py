import streamlit as st, pandas as pd, os
st.set_page_config(page_title='Teleshield Dashboard', layout='wide')
st.title('Teleshield v3 Dashboard')

LOG_DIR = 'logs'
MSG_LOG = os.path.join(LOG_DIR, 'message_log.csv')
CALL_LOG = os.path.join(LOG_DIR, 'call_log.csv')

if os.path.exists(MSG_LOG):
    df = pd.read_csv(MSG_LOG)
    st.subheader('Recent Message Flags')
    st.dataframe(df.tail(200))
    st.metric('Total flagged messages', df.shape[0])
else:
    st.info('No message_log.csv found yet.')

if os.path.exists(CALL_LOG):
    df2 = pd.read_csv(CALL_LOG)
    st.subheader('Recent Call Logs')
    st.dataframe(df2.tail(200))
else:
    st.info('No call_log.csv found yet.')

if st.sidebar.button('Export Logs'):
    import zipfile, io
    mem = io.BytesIO()
    with zipfile.ZipFile(mem, 'w') as z:
        for p in [MSG_LOG, CALL_LOG]:
            if os.path.exists(p):
                z.write(p, arcname=os.path.basename(p))
    st.sidebar.download_button('Download Logs', data=mem.getvalue(), file_name='teleshield_logs.zip')
