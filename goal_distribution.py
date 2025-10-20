import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os 
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from pathlib import Path
import plotly.express as px


# Environment Setup
# -------------------
env_path = Path(__file__).resolve().parent / ".env"

print("Loading environment variables from:", env_path)
load_dotenv(dotenv_path=env_path, override=True)

db_user = os.getenv("db_user")
db_password = os.getenv("db_password")
db_host = os.getenv("db_host")
db_port = os.getenv("db_port")

print(db_user, db_password, db_host, db_port)
db_name = os.getenv("db_name")


if not all([db_user, db_password, db_host, db_port, db_name]):
        raise ValueError("Variables de entorno incompletas.")

engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}")

df = pd.read_sql_query("SELECT * FROM mergeddatabasesall;", con=engine)




df = df[df['game_time_seconds'].notna() & (df['game_time_seconds'] != 0)]
df.loc[df['game_time_seconds'] < 480, 'Quarter'] = 1
df.loc[(df['game_time_seconds'] >= 480) & (df['game_time_seconds'] < 960), 'Quarter'] = 2
df.loc[(df['game_time_seconds'] >= 960) & (df['game_time_seconds'] < 1440), 'Quarter'] = 3
df.loc[(df['game_time_seconds'] >= 1440), 'Quarter'] = 4

df_goals = df[df['shot_isGoal'] == 1]

fig = px.histogram(
    df_goals,
    x='game_time_seconds',
    color='Quarter',
    color_discrete_sequence=['#1f77b4','#ff7f0e','#2ca02c','#d62728'],
    title='Goals scored over time with quarter highlights',
    labels={'game_time_seconds':'Time (seconds)'},
    nbins=None,  # ignore nbins
    barmode='stack'
)

# Set fixed bin size to 60 seconds
fig.update_traces(xbins=dict(start=0, end=df['game_time_seconds'].max(), size=60),
                  marker=dict(line=dict(color='black', width=1.5)))

fig.update_layout(
    yaxis_title='Goals scored',   # Y-axis label
    xaxis_title='Time (seconds)'  # optional X-axis label
)

# Add vertical lines for quarter ends
for qe in [480, 960, 1440]:
    fig.add_vline(x=qe, line_dash="dash", line_color="red")

fig.show()
