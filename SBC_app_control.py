import requests
import streamlit as st
from urllib.parse import urlparse, parse_qs
from urllib.parse import urlencode
import re
import pandas as pd
import time


st.set_page_config(layout="wide")



st.markdown("""
<style>
/* General small button style */
div[data-testid="stButton"] > button {
    padding: 2px 8px;      /* smaller padding */
    font-size: 12px;       /* smaller text */
    border-radius: 4px;    /* keep rounded corners */
    min-height: 1em;       /* reduce height */
}

/* Specific style for 1x2 Odd buttons */
div[data-testid="stButton"][key*="1x2_odd_"] > button {
    background-color: #3498db; /* blue */
    color: white;
}
div[data-testid="stButton"][key*="1x2_odd_"] > button:hover {
    background-color: #2980b9;
}

/* Specific style for O/U Odd buttons */
div[data-testid="stButton"][key*="ou_btn_"] > button {
    background-color: #9b59b6; /* purple */
    color: white;
}
div[data-testid="stButton"][key*="ou_btn_"] > button:hover {
    background-color: #8e44ad;
}
</style>
""", unsafe_allow_html=True)



st.markdown("""
<style>
/* General small text input style */
div[data-testid="stTextInput"] > div > input {
    padding: 4px 6px;       /* reduce padding */
    font-size: 4px;        /* smaller text */
    height: 2px;           /* reduce height */
    border-radius: 4px;     /* keep rounded corners */
    width: 5px;           /* narrower width */
}

/* Specific style for odds inputs */
div[data-testid="stTextInput"][key*="home_"] > div > input,
div[data-testid="stTextInput"][key*="away_"] > div > input,
div[data-testid="stTextInput"][key*="draw_"] > div > input,
div[data-testid="stTextInput"][key*="ou_odd_input_"] > div > input {
    background-color: #fdfdfd;
    border: 1px solid #ccc;
}
</style>
""", unsafe_allow_html=True)






session = requests.Session()

st.title("SBC Control App")


def parse_gameft(html):
    arrays = re.findall(r"parent\.GameFT\[\d+\]\s*=\s*Array\((.*?)\);", html, re.DOTALL)
    records = []
    for arr in arrays:
        fields = [f.strip(" '") for f in arr.split(",")]
        if len(fields)> 6:
            gid = fields[0].strip("'")
            team1, team2 = fields[5], fields[6]
            matchup = f"{team1} vs {team2}"
            open_status = fields[8]
            receive_status = fields[26]

            ah_status = fields[66]
            ou_status = fields[67]
            ml_status = fields[84]


            records.append({ "gid": gid, "matchup": matchup, "open_status": open_status,
                            "receive_status": receive_status, 'ah_status': ah_status, 'ou_status': ou_status,
                            'ml_status': ml_status})
    return pd.DataFrame(records)




def build_url(start_url, df):
    parsed = urlparse(start_url)
    qs = parse_qs(parsed.query)
    uid = qs.get("uid", [None])[0]
    base =  parsed.scheme + "://" + parsed.netloc + parsed.path
    df['uid'] = uid
    return df




def send_open_close(uid, gid, game_open):
    base_url = "https://uathg778899.com/app/control/ctl_OP/OP_chg_gopen.php"
    params = {
        "uid": uid,
        "ltype": "3",
        "page_no": "",
        "league_id": "",
        "Live_mem_type": "",
        "counterType": "N",
        "rtype": "re",
        "game_open": game_open,   # N = pause/close, Y = open
        "set_wtypeOpen": "gopen",
        "gid": gid
    }
    try:
        response = session.post(base_url, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)




def send_accept_pause(uid, gid, game_receive):
    base_url_2 = "https://uathg778899.com/app/control/ctl_OP/function_OP.php"
    params = {
        "uid": uid,
        "ltype": "3",
        "rtype": "re",
        "counterType": "N",
        "greceive": game_receive,
        "gid": gid,
    }
    try:
        response = session.post(base_url_2, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)







#1x2 Control
def send_odds_1x2(uid, gid, home, away, draw):
    base_url_odds = "https://uathg778899.com/app/control/ctl_OP/OP_ctl_m_ratio.php?Live_mem_type=&grecord_maxid=&showOpen=All&counterType=N&sh_gnum="
    params = {
        'actions': 'chg_ioratio',
        'uid': uid,
        'gid': gid,
        'rtype': 'RM',
        'type': "H",
        'ioratio_DM': '',
        'league_id': '',
        'page_no': '',
        'rtypex': '',
        'ioratio_MH': home,
        'ioratio_MC': away,
        'ioratio_MN': draw,
        'rs_ok': 'Confirm'
    }
    try: 
        response = session.post(base_url_odds, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)




def send_control_1x2(uid, gid, game_open_1x2):
    base_url = "https://uathg778899.com/app/control/ctl_OP/OP_chg_gopen.php"
    params = {
        "uid": uid,
        'rtype': 're',
        'game_open': game_open_1x2,
        'set_wtypeOpen': 'RM',
        'gid': gid,
        'ltype': "3"
    }
    try:
        response = session.post(base_url, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)




#Over/Under Control

def send_odd_ou(uid, gid, total_ou, ou_odd):
    base_url_odds_2 = "https://uathg778899.com/app/control/ctl_OP/OP_chg_ratio.php?Live_mem_type=&grecord_maxid=&counterType=N"
    params = {
        'uid': uid,
        'active': '1',
        'gid': gid,
        'rtype': 'ROU',
        'strong': "C",
        'ioratio_type': 'C',
        'league_id': '',
        'new_odds': total_ou,
        'new_ioratio': ou_odd,
        'rs_ok': 'Confirm'
    }
    try: 
        response = session.post(base_url_odds_2, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)






def send_control_ou(uid, gid, game_open_ou):
    base_url = "https://uathg778899.com/app/control/ctl_OP/OP_chg_gopen.php"
    params = {
        "uid": uid,
        'rtype': 're',
        'game_open': game_open_ou,
        'set_wtypeOpen': 'ROU',
        'gid': gid,
        'ltype': "3"
    }
    try:
        response = session.post(base_url, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)





#Handicap Control

def send_odd_ah(uid, gid, total_ah, ah_odd):
    base_url_odds_2 = "https://uathg778899.com/app/control/ctl_OP/OP_chg_ratio.php?Live_mem_type=&grecord_maxid=&counterType=N"
    params = {
        'uid': uid,
        'active': '1',
        'gid': gid,
        'rtype': 'RE',
        'strong': "H",
        'ioratio_type': 'H',
        'league_id': '',
        'new_odds': total_ah,
        'new_ioratio': ah_odd,
        'rs_ok': 'Confirm'
    }
    try: 
        response = session.post(base_url_odds_2, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)




def send_control_ah(uid, gid, game_open_ah):
    base_url = "https://uathg778899.com/app/control/ctl_OP/OP_chg_gopen.php"
    params = {
        "uid": uid,
        'rtype': 're',
        'game_open': game_open_ah,
        'set_wtypeOpen': 'RE',
        'gid': gid,
        'ltype': "3"
    }
    try:
        response = session.post(base_url, data=params)
        return response.status_code, response.text[:300]
    except Exception as e:
        return None, str(e)





start_url = st.text_input("Enter starting URL:")

if st.button("Find Market", key = 'Find Market'):
    try:
        resp = requests.get(start_url)
        resp.raise_for_status()
        html = resp.text
        df = parse_gameft(html)
        df = build_url(start_url, df)

        #Save session_state so it persistance
        st.session_state['markets_df'] = df
        st.success(f'Found {len(df)} markes')
    except Exception as e:
        st.error(f"Error: {e}")


st.write("")
st.write("")
st.write("")


if "markets_df" in st.session_state:

    df = st.session_state["markets_df"]


    tick_all = st.checkbox("Tick All", key = "tick_all")

    if tick_all:
        for gid in df['gid']:
            st.session_state[f'tick_{gid}'] = True
    else:
        for gid in df['gid']:
            st.session_state[f'tick_{gid}'] = False



    col_action, col_apply, col_1x2_odd, col_ou_odd, col_ah_odd = st.columns([0.1, 0.1, 0.1, 0.1, 0.1])

    with col_action:
        function_choice = st.selectbox("Choose Action", ["", "Open Market", "Close Market", "Accept Market", "Pause Market", "Open 1x2",
                                                         "Close 1x2", "Open O/U", "Close O/U", 
                                                         "Open AH", "Close AH", "Open All", "Close All", "Update 1x2 Odd", "Update O/U Odd",
                                                         " Update AH Odd"],
                                                           index = 0)

    selected_gids = [gid for gid in df['gid'] if st.session_state.get(f"tick_{gid}", False)]


    if function_choice == "Update 1x2 Odd":
        with col_1x2_odd:

            home_odd = st.text_input("Home Odd", value ="")
            away_odd = st.text_input("Away Odd", value ="")
            draw_odd = st.text_input("Draw Odd", value = "")
            if st.button("Send 1x2 Odd"):
                for gid in selected_gids:
                    uid = df.loc[df['gid'] == gid, 'uid'].values[0]
                    status, msg = send_odds_1x2(uid, gid, home_odd, away_odd, draw_odd)
                st.success(f"Send {function_choice} to {len(selected_gids)} fixtures succesfully")


    if function_choice == "Update O/U Odd":
        with col_ou_odd:
            options_ou = ["0", "0.5", "1", "1.5", "2", "2.5", "3", "3.5", "4", "4.5", "5"]

            selected_value_ou = st.selectbox("Chose O/U line", options_ou)

            ou_odd = st.text_input("O/U Odd", value = "")

            if st.button("Send O/U Odd"):
                for gid in selected_gids:
                    uid = df.loc[df['gid'] == gid, 'uid'].values[0]
                    if ".5" in selected_value_ou:
                        total_ou = selected_value_ou + "+100"
                        status, msg = send_odd_ou(uid, gid, total_ou, ou_odd)
                    else:
                        total_ou = selected_value_ou + "+0"
                        status,msg = send_odd_ou(uid, gid, total_ou, ou_odd)
                st.success("Send OU Odd Succesfully")




    with col_apply:
        if not selected_gids or function_choice == "":
            st.button("Apply Action", disabled=True)
        else: 
            if st.button("Apply Action"):
                start_time = time.time()
                for gid in selected_gids:
                    uid = df.loc[df['gid'] == gid, 'uid'].values[0]
                    if function_choice == "Open Market":
                        send_open_close(uid, gid, "Y")
                    elif function_choice == "Close Market":
                        send_open_close(uid, gid, "N")
                    elif function_choice == "Accept Market":
                        send_accept_pause(uid, gid, "Y")
                    elif function_choice == "Pause Market":
                        send_accept_pause(uid, gid, "N")
                    elif function_choice == "Open 1x2":
                        send_control_1x2(uid, gid, "Y")
                    elif function_choice == "Close 1x2":
                        send_control_1x2(uid, gid, "N")
                    elif function_choice == "Open O/U":
                        send_control_ou(uid, gid, "Y")
                    elif function_choice == "Close O/U":
                        send_control_ou(uid, gid, "N")
                    elif function_choice == "Open AH":
                        send_control_ah(uid, gid, "Y")
                    elif function_choice == "Close AH":
                        send_control_ah(uid, gid, "N")
                    elif function_choice == "Open All":
                        send_control_1x2(uid, gid, "Y")
                        send_control_ou(uid, gid, "Y")
                        send_control_ah(uid, gid, "Y")
                        send_open_close(uid, gid, "Y")
                        send_accept_pause(uid, gid, "Y")
                    elif function_choice == "Close All":
                        send_open_close(uid, gid, "N")
                        send_accept_pause(uid, gid, "N")
                end_time = time.time()
                elapsed = end_time - start_time
                st.success(f"Applied {function_choice} to {len(selected_gids)} fixtures succesfully "f"in {elapsed:.2f} seconds")



    header0, header1, header2, header3, header4, header5, header6, header7 = st.columns([0.1, 0.1, 1, 0.3, 
                                                                        0.3, 0.3, 0.3, 0.3])


    with header0:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Tick</div>", unsafe_allow_html=True)
    with header1:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>GID</div>", unsafe_allow_html=True)
    with header2:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Matchup</div>", unsafe_allow_html=True)
    with header3:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Open/Close</div>", unsafe_allow_html=True)
    with header4:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Accept/Pause</div>", unsafe_allow_html=True)
    with header5:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>1x2</div>", unsafe_allow_html=True)
    with header6:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Over/Under</div>", unsafe_allow_html=True)
    with header7:
        st.markdown("<div style='background-color:#f0f2f6; font-weight:bold; text-align:center;'>Handicap</div>", unsafe_allow_html=True)


    st.divider()





    for idx, row in df.iterrows():
        state_key = f'chk_{row['gid']}'

        if state_key not in st.session_state:
            st.session_state[state_key] = False

        col0, col1, col2, col3, col4, col5, col6, col7 = st.columns([0.1, 0.1, 1, 0.3, 0.3, 0.3, 0.3, 0.3])


        st.divider()


        with col0:
            ticked = st.checkbox("", key=f"tick_{row['gid']}")

        with col1:
            st.write(f"{row['gid']}")

        with col2:
            st.write(f"{row['matchup']}")

        #with col3:
            #st.write(f"{row['open_status']}")

        #with col4:
            #st.write(f"{row['receive_status']}")

        #Open/Close column
        with col3:
            if row['open_status'] == 'Y':
                if st.button("Close Market", key = f'close_market_{row['gid']}'):
                    status, msg = send_open_close(row['uid'], row['gid'], "N")
                    if status == 200:
                        st.success("Open successfully")
                        st.session_state['markets_df'].at[idx, "open_status"] = "N"
                        st.session_state['markets_df'].at[idx, 'ou_status'] = "N"
                        st.session_state['markets_df'].at[idx, 'ah_status'] = "N"
                        st.rerun()
                    
            else: 
                if st.button("Open Market", key = f'open_market_{row['gid']}'):
                    status, msg = send_open_close(row['uid'], row['gid'], "Y")
                    if status == 200:
                        st.success("Close succesfully ")
                        st.session_state['markets_df'].at[idx, "open_status"] = "Y"
                        st.rerun()
                    
                  
    
    

        #Accept/Pause column
        with col4:
            if row['receive_status'] == "Y":
                if st.button("Pause Market", key = f'pause_{row['gid']}'):
                    status, msg = send_accept_pause(row['uid'], row['gid'], "N")
                    if status == 200:
                        st.success("Pause sucessfully")
                        st.session_state['markets_df'].at[idx, "receive_status"] = "N"
                        
            else:
                if st.button("Accept Market", key = f'accept_{row['gid']}'):
                    status, msg = send_accept_pause(row['uid'], row['gid'], "Y")
                    if status == 200:
                        st.success("Accept Market")
                        st.session_state['markets_df'].at[idx, "receive_status"] = "Y"
                        

    
        #1x2 column
        with col5:
            if row['ml_status'] == "Y":
                if st.button("Close 1x2", key = f'close_1x2_{row['gid']}'):
                    status, msg = send_control_1x2(row['uid'], row['gid'], "N")
                    if status == 200:
                        st.success("Close 1x2 succesfully")
                        st.session_state['markets_df'].at[idx, "ml_status"] = "N"
                        
            else:
                if st.button("Open 1x2", key =f'open_1x2_{row['gid']}'):
                    status,msg = send_control_1x2(row['uid'], row['gid'], "Y")
                    if status == 200:
                        st.success("Open 1x2")
                        st.session_state['markets_df'].at[idx, 'ml_status'] = "Y"
                        

            home_odd = st.text_input("Home Odd", value ="",  key = f'home_{row['gid']}')
            away_odd = st.text_input("Away Odd", value ="", key = f'away_{row['gid']}')
            draw_odd = st.text_input("Draw Odd", value = "", key = f"draw_{row['gid']}")
            if st.button("Send 1x2 Odd", key = f'1x2_odd_{row['gid']}'):
                status, msg = send_odds_1x2(row['uid'], row['gid'], home_odd, away_odd, draw_odd)
                if status == 200:
                    st.success("Send Odd 1x2 Succesfully")

       
        #O/U column
        with col6:
            if row['ou_status'] == "Y":
                if st.button("Close O/U", key = f'close_ou_{row['gid']}'):
                    status, msg = send_control_ou(row['uid'], row['gid'], "N")
                    if status == 200:
                        st.success("Close OU succesfully")
                        st.session_state['markets_df'].at[idx, 'ou_status'] = "N"
                        
            else:
                if st.button("Open O/U", key = f'open_ou_{row['gid']}'):
                    status, msg = send_control_ou(row['uid'], row['gid'], "Y")
                    if status == 200:
                        st.success("Open OU succesfully")
                        st.session_state['markets_df'].at[idx, 'ou_status'] = "Y"
                        


            options_ou = ["0", "0.5", "1", "1.5", "2", "2.5", "3", "3.5", "4", "4.5", "5"]

            selected_value_ou = st.selectbox("Chose O/U line", options_ou, 
                                             key = f'ou_line_{row['gid']}')

            ou_odd = st.text_input("O/U Odd", value = "", key = f'ou_odd_input_{row['gid']}')

            if st.button("Send O/U Odd", key = f'ou_odd_{row['gid']}'):
                if ".5" in selected_value_ou:
                    total_ou = selected_value_ou + "+100"
                    status, msg = send_odd_ou(row['uid'], row['gid'], total_ou, ou_odd)
                    if status == 200:
                        st.success("Send OU Odd Sucessfully")
                else:
                    total_ou = selected_value_ou + "+0"
                    status,msg = send_odd_ou(row['uid'], row['gid'], total_ou, ou_odd)
                    if status == 200:
                        st.success("Send OU Odd Succesfully")



        #Handicap column
        with col7:
            if row['ah_status'] == "Y":
                if st.button("Close AH", key = f'close_ah_{row['gid']}'):
                    status, msg = send_control_ah(row['uid'], row['gid'], "N")
                    if status == 200:
                        st.success("Close AH successfully")
                        st.session_state['markets_df'].at[idx, 'ah_status'] = "N"
                        
            else:
                if st.button("Open AH", key = f'open_ah{row['gid']}'):
                    status, msg = send_control_ah(row['uid'], row['gid'], "Y")
                    if status == 200:
                        st.success("Open AH succesfully")
                        st.session_state['markets_df'].at[idx, 'ah_status'] = "Y"
                        


            options_ah = ["0", "0.5", "1", "1.5", "2", "2.5", "3", "3.5", "4", "4.5", "5"]

            selected_value_ah = st.selectbox("Chose Handicap Line", options_ah,
                                             key = f'ah_line_{row['gid']}')

            ah_odd = st.text_input("Handicap Odd", value = "", key = f'ah_odd_input_{row['gid']}')

            if st.button("Send A/H Odd", key = f'ah_odd_{row['gid']}'):
                if ".5" in selected_value_ah:
                    total_ah = selected_value_ah + "+100"
                    status, msg = send_odd_ah(row['uid'], row['gid'], total_ah, ah_odd)
                    if status == 200:
                        st.success("Send AH Odd Succesfully")
                else:
                    total_ah = selected_value_ah + "+0"
                    status, msg = send_odd_ah(row['uid'], row['gid'], total_ah, ah_odd)
                    if status == 200:
                        st.success("Send AH Odds Succesfully")

    st.divider()











