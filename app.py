from datetime import datetime
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Sarawak VPP · Autonomous Energy Desk",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- MODERN × OLD MONEY DESIGN SYSTEM ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&display=swap');

        :root {
            --bg-obsidian: #080C0A;
            --bg-forest: #0F1713;
            --bg-card: #121B17;
            --gold: #C9A86A;
            --gold-light: #E2C994;
            --gold-dim: rgba(201, 168, 106, 0.22);
            --emerald: #34D399;
            --ivory: #F3EFE6;
            --muted: #9CA39E;
            --crimson: #E06C75;
        }

        /* Global Canvas */
        .stApp {
            background: radial-gradient(circle at 12% 0%, #14221B 0%, #080C0A 48%, #060907 100%);
            color: var(--ivory);
            font-family: 'Inter', -apple-system, sans-serif;
        }
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 3rem;
            max-width: 1420px
