from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit.errors import StreamlitAPIException

st.set_page_config(page_title="Powermap Intelligence Dashboard", page_icon="PI", layout="wide", initial_sidebar_state="expanded")

BRAND_BLUE = "#4895fc"
BRAND_NAVY = "#1c3c65"
BRAND_SLATE = "#2e3b44"
BRAND_BLACK = "#070b0e"
BRAND_ICE = "#f2f8ff"
BRAND_DEEP_BLUE = "#004095"
CHART_BG = "#ffffff"
CHART_GRID = "rgba(28,60,101,.10)"
CHART_BORDER = "rgba(28,60,101,.14)"
CURRENT_THEME: dict[str, str] = {}

RELATION_COLORS = {
    "representative": BRAND_BLUE,
    "shareholder": BRAND_NAVY,
    "ultimate_owner": BRAND_SLATE,
}


def get_theme_palette(mode: str) -> dict[str, str]:
    if mode.lower() == "dark":
        return {
            "app_bg": "radial-gradient(circle at top right, rgba(72,149,252,.18), transparent 26%), linear-gradient(180deg, #070b0e 0%, #162b42 100%)",
            "app_text": "#edf5ff",
            "muted_text": "#bfd4ec",
            "sidebar_bg": "linear-gradient(180deg, rgba(10,16,23,.98), rgba(28,60,101,.92))",
            "panel_bg": "rgba(17,29,43,.92)",
            "panel_border": "rgba(72,149,252,.18)",
            "hero_bg": "linear-gradient(135deg, rgba(72,149,252,.78), rgba(28,60,101,.96) 58%, rgba(7,11,14,.98))",
            "hero_text": "#f2f8ff",
            "note_bg": "rgba(72,149,252,.14)",
            "note_border": "#4895fc",
            "note_text": "#edf5ff",
            "input_bg": "rgba(15,24,34,.98)",
            "input_text": "#edf5ff",
            "tag_bg": "rgba(72,149,252,.20)",
            "tag_text": "#edf5ff",
            "chart_bg": "#122131",
            "chart_text": "#edf5ff",
            "chart_subtext": "#d1e3f5",
            "chart_border": "rgba(72,149,252,.18)",
            "chart_grid": "rgba(143,193,255,.12)",
            "hover_bg": "#1a314a",
        }
    return {
        "app_bg": "radial-gradient(circle at top right, rgba(72,149,252,.12), transparent 28%), radial-gradient(circle at top left, rgba(28,60,101,.08), transparent 22%), linear-gradient(180deg, #f7fbff 0%, #edf4fc 100%)",
        "app_text": "#15212c",
        "muted_text": "#5a6a78",
        "sidebar_bg": "linear-gradient(180deg, rgba(242,248,255,.99), rgba(228,238,248,.97))",
        "panel_bg": "rgba(255,255,255,.92)",
        "panel_border": "rgba(28,60,101,.10)",
        "hero_bg": "linear-gradient(135deg, rgba(72,149,252,.93), rgba(28,60,101,.96) 56%, rgba(46,59,68,.98))",
        "hero_text": "#f2f8ff",
        "note_bg": "rgba(72,149,252,.10)",
        "note_border": "#004095",
        "note_text": "#1e2d3c",
        "input_bg": "rgba(255,255,255,.98)",
        "input_text": "#1c2c3d",
        "tag_bg": "rgba(72,149,252,.12)",
        "tag_text": "#1c3c65",
        "chart_bg": "#f3f8ff",
        "chart_text": "#243746",
        "chart_subtext": "#39516a",
        "chart_border": "rgba(28,60,101,.14)",
        "chart_grid": "rgba(28,60,101,.10)",
        "hover_bg": "#ffffff",
    }


def set_current_theme(mode: str) -> None:
    global CURRENT_THEME
    CURRENT_THEME = get_theme_palette(mode)


def detect_base_dir() -> Path:
    candidates = []
    if "__file__" in globals():
        candidates.append(Path(__file__).resolve().parent)
    cwd = Path.cwd().resolve()
    candidates.extend([cwd, cwd / "script" / "powermap", cwd.parent / "script" / "powermap"])
    for candidate in candidates:
        if (candidate / "gold_datamart").exists():
            return candidate
    raise FileNotFoundError("Could not find script/powermap/gold_datamart directory.")


BASE_DIR = detect_base_dir()
DATA_DIR = BASE_DIR / "gold_datamart"


def inject_styles(theme_mode: str) -> None:
    theme = get_theme_palette(theme_mode)
    css = """
    <style>
    .stApp { background: __APP_BG__; color: __APP_TEXT__; }
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1380px; }
    .stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp div, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5 { color: __APP_TEXT__; }
    section[data-testid="stSidebar"] { background: __SIDEBAR_BG__; border-right: 1px solid __PANEL_BORDER__; }
    section[data-testid="stSidebar"] * { color: __APP_TEXT__ !important; }
    div[data-testid="stMetric"], .panel { background: __PANEL_BG__; border: 1px solid __PANEL_BORDER__; border-radius: 18px; box-shadow: 0 14px 30px rgba(16,29,45,.06); }
    div[data-testid="stMetric"] { padding: .8rem 1rem; }
    .panel { padding: 1rem 1.1rem; }
    .panel * { color: __APP_TEXT__ !important; }
    .compact-panel { padding: .9rem 1rem !important; }
    .hero { background: __HERO_BG__; color: __HERO_TEXT__; border-radius: 24px; padding: 1.35rem 1.45rem; box-shadow: 0 24px 40px rgba(16,29,45,.16); margin-bottom: 1rem; }
    .hero h1 { font-size: 2rem; margin: 0 0 .35rem 0; letter-spacing: .01em; }
    .hero p { margin: .15rem 0; font-size: .98rem; color: __HERO_TEXT__; }
    .hero code, .hero h1, .hero p { color: __HERO_TEXT__ !important; }
    .small-note { color: __MUTED_TEXT__; font-size: .9rem; }
    .viz-note { background: __NOTE_BG__; border-left: 4px solid __NOTE_BORDER__; border-radius: 12px; padding: .72rem .9rem; margin: .25rem 0 1rem 0; color: __NOTE_TEXT__; line-height: 1.5; font-size: .94rem; }
    .viz-note strong { color: __NOTE_BORDER__ !important; }
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, div[data-testid="stTextInputRootElement"] > div { background: __INPUT_BG__; color: __INPUT_TEXT__ !important; border-color: __PANEL_BORDER__ !important; }
    div[data-baseweb="select"] input, div[data-baseweb="input"] input, div[data-baseweb="select"] span, div[data-baseweb="popover"] * { color: __INPUT_TEXT__ !important; }
    div[data-baseweb="select"] [data-baseweb="tag"] { background: __TAG_BG__ !important; border: 1px solid __PANEL_BORDER__ !important; color: __TAG_TEXT__ !important; }
    div[data-baseweb="select"] [data-baseweb="tag"] span { color: __TAG_TEXT__ !important; }
    div[data-baseweb="popover"] [aria-selected="true"] { background: __TAG_BG__ !important; color: __TAG_TEXT__ !important; }
    div[data-baseweb="popover"] [role="option"]:hover { background: rgba(72,149,252,.08) !important; }
    div[data-baseweb="slider"] * { color: __TAG_TEXT__ !important; }
    div[data-testid="stSidebar"] .stCheckbox label, div[data-testid="stSidebar"] .stMultiSelect label, div[data-testid="stSidebar"] .stSelectbox label, div[data-testid="stSidebar"] .stSlider label { color: __TAG_TEXT__ !important; font-weight: 600; }
    div[data-testid="stSidebar"] [data-baseweb="checkbox"] > div { border-color: __PANEL_BORDER__ !important; }
    button[kind], .stDownloadButton button { background: #004095; color: #f2f8ff !important; border: 1px solid rgba(0,64,149,.35); }
    button[kind]:hover, .stDownloadButton button:hover { background: #1c3c65; color: #ffffff !important; }
    .stTabs [data-baseweb="tab-list"] { gap: .55rem; background: __PANEL_BG__; padding: .4rem; border-radius: 16px; border: 1px solid __PANEL_BORDER__; }
    .stTabs [data-baseweb="tab"] { color: __APP_TEXT__ !important; background: transparent !important; border-radius: 12px !important; padding: .55rem .95rem !important; font-weight: 700 !important; border: 1px solid transparent !important; }
    .stTabs [aria-selected="true"] { background: __TAG_BG__ !important; color: __NOTE_BORDER__ !important; border-color: __PANEL_BORDER__ !important; box-shadow: inset 0 0 0 1px rgba(28,60,101,.06); }
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] { color: __MUTED_TEXT__ !important; }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: __NOTE_BORDER__ !important; }
    .section-title { margin-top: .55rem; margin-bottom: .25rem; color: __TAG_TEXT__; font-size: 1.1rem; font-weight: 800; letter-spacing: .01em; }
    .section-kicker { color: __MUTED_TEXT__; font-size: .92rem; margin-bottom: .75rem; }
    @media (max-width: 900px) {
        .block-container { padding-left: .8rem; padding-right: .8rem; }
        .hero { padding: 1rem 1rem; border-radius: 18px; }
        .hero h1 { font-size: 1.55rem; }
        div[data-testid="column"] { min-width: 100% !important; flex: 1 1 100% !important; }
        div[data-testid="stHorizontalBlock"] { gap: .75rem !important; flex-wrap: wrap !important; }
        .viz-note { font-size: .9rem; }
    }
    </style>
    """
    for key, value in {
        "__APP_BG__": theme["app_bg"],
        "__APP_TEXT__": theme["app_text"],
        "__MUTED_TEXT__": theme["muted_text"],
        "__SIDEBAR_BG__": theme["sidebar_bg"],
        "__PANEL_BG__": theme["panel_bg"],
        "__PANEL_BORDER__": theme["panel_border"],
        "__HERO_BG__": theme["hero_bg"],
        "__HERO_TEXT__": theme["hero_text"],
        "__NOTE_BG__": theme["note_bg"],
        "__NOTE_BORDER__": theme["note_border"],
        "__NOTE_TEXT__": theme["note_text"],
        "__INPUT_BG__": theme["input_bg"],
        "__INPUT_TEXT__": theme["input_text"],
        "__TAG_BG__": theme["tag_bg"],
        "__TAG_TEXT__": theme["tag_text"],
    }.items():
        css = css.replace(key, value)
    st.markdown(css, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_data(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    company = pd.read_csv(data_dir / "powermap_company_master.csv")
    party = pd.read_csv(data_dir / "powermap_party_nodes.csv")
    edges = pd.read_csv(data_dir / "powermap_edges.csv")
    metrics = pd.read_csv(data_dir / "powermap_summary_metrics.csv")
    company["registered_at"] = pd.to_datetime(company["registered_at"], errors="coerce")
    edges["registered_at"] = pd.to_datetime(edges["registered_at"], errors="coerce")
    for column in ["has_main_info", "has_representative", "has_shareholder", "has_ultimate_owner"]:
        company[column] = company[column].astype(str).str.strip().str.lower().map({"true": True, "false": False, "1": True, "0": False}).fillna(False)
    edges["is_foreign"] = edges["is_foreign"].astype(str).str.strip().str.lower().map({"true": True, "false": False, "1": True, "0": False}).fillna(False)
    for column in ["employee_count_final", "network_intensity_score", "representative_count", "shareholder_count", "ultimate_owner_count", "shareholder_foreign_count", "ultimate_owner_foreign_count"]:
        company[column] = pd.to_numeric(company[column], errors="coerce").fillna(0)
    party["connected_companies"] = pd.to_numeric(party["connected_companies"], errors="coerce").fillna(0)
    party["relation_rows"] = pd.to_numeric(party["relation_rows"], errors="coerce").fillna(0)
    for column in ["company_name", "aimag", "strategic_segment", "maturity_segment", "employee_group", "company_address"]:
        company[column] = company[column].fillna("Unknown")
    for column in ["party_name", "country", "dominant_party_category"]:
        party[column] = party[column].fillna("Unknown")
    for column in ["country", "relation_detail", "ownership_mode", "owner_status"]:
        edges[column] = edges[column].fillna("Unknown")
    return company, party, edges, metrics


def format_int(value: float | int) -> str:
    return f"{int(value):,}"


def style_figure(fig: go.Figure, height: int | None = None) -> go.Figure:
    if not CURRENT_THEME:
        set_current_theme("Dark")
    fig.update_layout(
        paper_bgcolor=CURRENT_THEME["chart_bg"],
        plot_bgcolor=CURRENT_THEME["chart_bg"],
        font=dict(color=CURRENT_THEME["chart_text"], size=13),
        title_font=dict(color=CURRENT_THEME["chart_text"], size=18),
        colorway=[BRAND_DEEP_BLUE, BRAND_BLUE, BRAND_NAVY, BRAND_SLATE],
        legend=dict(
            title_font=dict(color=CURRENT_THEME["chart_text"]),
            font=dict(color=CURRENT_THEME["chart_text"]),
            bgcolor=CURRENT_THEME["panel_bg"],
            bordercolor=CURRENT_THEME["chart_border"],
            borderwidth=1,
        ),
        hoverlabel=dict(bgcolor=CURRENT_THEME["hover_bg"], font=dict(color=CURRENT_THEME["chart_text"])),
        coloraxis_colorbar=dict(
            bgcolor=CURRENT_THEME["panel_bg"],
            outlinecolor=CURRENT_THEME["chart_border"],
            outlinewidth=1,
            tickfont=dict(color=CURRENT_THEME["chart_text"], size=12),
            title_font=dict(color=CURRENT_THEME["chart_text"], size=12),
        ),
        margin=dict(l=30, r=20, t=60, b=30),
    )
    if height is not None:
        fig.update_layout(height=height)
    fig.update_xaxes(
        gridcolor=CURRENT_THEME["chart_grid"],
        zerolinecolor="rgba(28,60,101,.16)",
        linecolor=CURRENT_THEME["chart_border"],
        showline=True,
        tickfont=dict(color=CURRENT_THEME["chart_text"], size=12),
        title_font=dict(color=CURRENT_THEME["chart_text"], size=13),
    )
    fig.update_yaxes(
        gridcolor=CURRENT_THEME["chart_grid"],
        zerolinecolor="rgba(28,60,101,.16)",
        linecolor=CURRENT_THEME["chart_border"],
        showline=True,
        tickfont=dict(color=CURRENT_THEME["chart_text"], size=12),
        title_font=dict(color=CURRENT_THEME["chart_text"], size=13),
    )
    fig.update_annotations(font=dict(color=CURRENT_THEME["chart_text"], size=13))
    try:
        fig.update_traces(textfont=dict(color=CURRENT_THEME["chart_text"]))
    except Exception:
        pass
    return fig


def render_definition(text: str) -> None:
    st.markdown(f'<div class="viz-note"><strong>Definition:</strong> {text}</div>', unsafe_allow_html=True)


def render_section(title: str, kicker: str | None = None) -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if kicker:
        st.markdown(f'<div class="section-kicker">{kicker}</div>', unsafe_allow_html=True)


def rerun_explorer() -> None:
    try:
        st.rerun(scope="fragment")
    except StreamlitAPIException:
        st.rerun()


def render_empty_state(title: str, detail: str) -> None:
    st.markdown(
        f'<div class="viz-note"><strong>{title}:</strong> {detail}</div>',
        unsafe_allow_html=True,
    )


def get_heatmap_scale() -> list[str]:
    if CURRENT_THEME and CURRENT_THEME.get("chart_bg") == "#122131":
        return ["#102133", "#1c3c65", "#004095", "#4895fc", "#8ec1ff"]
    return ["#dcecff", BRAND_BLUE, BRAND_DEEP_BLUE, BRAND_NAVY]


def render_methodology() -> None:
    with st.expander("Metric methodology", expanded=False):
        st.markdown(
            "\n".join(
                [
                    "- `Network intensity score = representative_count + shareholder_count * 2 + ultimate_owner_count * 3 + shareholder_foreign_count + ultimate_owner_foreign_count * 2`",
                    "- `Representative count`: тухайн компанитай холбогдсон төлөөлөх эрх бүхий этгээдийн давхардалгүй тоо.",
                    "- `Shareholder count`: давхардалгүй хувьцаа эзэмшигч, гишүүдийн тоо.",
                    "- `Ultimate owner count`: давхардалгүй эцсийн өмчлөгчдийн тоо.",
                    "- `Shareholder coverage / UBO coverage`: одоогийн filter дотор shareholder эсвэл ultimate owner мэдээлэлтэй компанийн хувь.",
                    "- `Party nodes`: компанитай холбоотой хүн, хуулийн этгээд, owner, representative зэрэг target талын unique entity-үүд.",
                    "- `Edges`: company -> party relationship мөрүүдийн тоо.",
                ]
            )
        )


def render_glossary() -> None:
    with st.expander("Terminology guide", expanded=False):
        st.markdown(
            "\n".join(
                [
                    "- `Party`: компанитай холбогдож буй хүн, байгууллага, хувьцаа эзэмшигч, төлөөлөгч, эцсийн өмчлөгч зэрэг target entity.",
                    "- `Party node`: давхардалгүй party entity. Нэг party олон компанитай холбогдож болно.",
                    "- `Edge`: company -> party хоорондын нэг relationship холбоос.",
                    "- `Shared party`: нэгээс олон компанитай холбогдож буй ижил party.",
                    "- `Network intensity score`: тухайн компанийн ownership ба relationship төвөгшил, нягтралыг нэгтгэсэн дотоод үнэлгээ.",
                    "- `Connected companies`: тухайн party хэдэн өөр компанитай холбогдож байгааг илэрхийлнэ.",
                    "- `Foreign link`: улсын нэр нь Монгол Улс биш owner/shareholder/related party холбоос.",
                    "- `Shared-party peer companies`: сонгосон компанитай ижил party-г хуваалцаж буй бусад компаниуд.",
                    "- `Control proximity`: ownership эсвэл shared party давхцлаар сонгосон компанид ойр байрлах магадлалтай entity-үүдийг хэлж байгаа. Энэ нь хууль зүйн баталгаатай control биш, data-based relationship closeness гэсэн утгатай.",
                ]
            )
        )


def extract_selected_entity(selection_state) -> tuple[str | None, str | None]:
    if selection_state is None:
        return None, None
    if isinstance(selection_state, dict):
        points = selection_state.get("selection", {}).get("points", [])
    else:
        selection = getattr(selection_state, "selection", None)
        points = getattr(selection, "points", []) if selection is not None else []
    if not points:
        return None, None
    point = points[0]
    customdata = point.get("customdata") if isinstance(point, dict) else getattr(point, "customdata", None)
    if not customdata or len(customdata) < 2:
        return None, None
    return str(customdata[0]), str(customdata[1])


def scale_sizes(values: pd.Series, min_size: float, max_size: float) -> list[float]:
    numeric = pd.to_numeric(values, errors="coerce").fillna(0)
    if numeric.empty:
        return []
    min_value = float(numeric.min())
    max_value = float(numeric.max())
    if math.isclose(min_value, max_value):
        return [round((min_size + max_size) / 2, 2)] * len(numeric)
    scaled = min_size + (numeric - min_value) * (max_size - min_size) / (max_value - min_value)
    return scaled.round(2).tolist()


def build_company_scope(company: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filter")
    aimag_options = sorted(company["aimag"].dropna().unique().tolist())
    strategic_options = sorted(company["strategic_segment"].dropna().unique().tolist())
    maturity_options = sorted(company["maturity_segment"].dropna().unique().tolist())
    employee_options = sorted(company["employee_group"].dropna().unique().tolist())
    selected_aimags = st.sidebar.multiselect("Aimag / region", aimag_options)
    selected_strategic = st.sidebar.multiselect("Strategic segment", strategic_options)
    selected_maturity = st.sidebar.multiselect("Maturity segment", maturity_options)
    selected_employee_groups = st.sidebar.multiselect("Employee group", employee_options)
    score_min = int(company["network_intensity_score"].min())
    score_max = int(company["network_intensity_score"].max())
    score_range = st.sidebar.slider("Network intensity score", min_value=score_min, max_value=score_max, value=(score_min, score_max))
    has_shareholder = st.sidebar.checkbox("Only companies with shareholder info", value=False)
    has_ubo = st.sidebar.checkbox("Only companies with ultimate owner info", value=False)
    has_foreign = st.sidebar.checkbox("Only companies with foreign links", value=False)
    scoped = company.copy()
    if selected_aimags:
        scoped = scoped.loc[scoped["aimag"].isin(selected_aimags)]
    if selected_strategic:
        scoped = scoped.loc[scoped["strategic_segment"].isin(selected_strategic)]
    if selected_maturity:
        scoped = scoped.loc[scoped["maturity_segment"].isin(selected_maturity)]
    if selected_employee_groups:
        scoped = scoped.loc[scoped["employee_group"].isin(selected_employee_groups)]
    scoped = scoped.loc[scoped["network_intensity_score"].between(score_range[0], score_range[1], inclusive="both")]
    if has_shareholder:
        scoped = scoped.loc[scoped["has_shareholder"]]
    if has_ubo:
        scoped = scoped.loc[scoped["has_ultimate_owner"]]
    if has_foreign:
        scoped = scoped.loc[(scoped["shareholder_foreign_count"] + scoped["ultimate_owner_foreign_count"]) > 0]
    return scoped


def build_edge_scope(company_scope: pd.DataFrame, party: pd.DataFrame, edges: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, list[str]]:
    relation_options = sorted(edges["relation_type"].dropna().unique().tolist())
    selected_relations = st.sidebar.multiselect("Relation type", relation_options, default=relation_options)
    edge_scope = edges.loc[edges["source_company_register"].isin(set(company_scope["register"]))].copy()
    if selected_relations:
        edge_scope = edge_scope.loc[edge_scope["relation_type"].isin(selected_relations)]
    party_scope = party.loc[party["party_key"].isin(set(edge_scope["target_party_key"]))].copy()
    if not edge_scope.empty:
        company_scope = company_scope.loc[company_scope["register"].isin(set(edge_scope["source_company_register"]))].copy()
    else:
        company_scope = company_scope.iloc[0:0].copy()
    return company_scope, party_scope, edge_scope, selected_relations


def build_insight_lines(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> list[str]:
    if company_scope.empty:
        return ["Current filter дээр харуулах дата алга."]
    top_aimag = company_scope.groupby("aimag")["register"].nunique().sort_values(ascending=False).head(1)
    top_segment = company_scope.groupby("strategic_segment")["register"].nunique().sort_values(ascending=False).head(1)
    top_company = company_scope.sort_values(["network_intensity_score", "employee_count_final"], ascending=[False, False]).head(1)
    foreign_edges = edge_scope.loc[edge_scope["is_foreign"]]
    top_country = foreign_edges.groupby("country")["edge_id"].nunique().sort_values(ascending=False).head(1) if not foreign_edges.empty else pd.Series(dtype="int64")
    top_party = party_scope.sort_values(["connected_companies", "relation_rows"], ascending=[False, False]).head(1) if not party_scope.empty else pd.DataFrame()
    shareholder_rate = 100 * company_scope["has_shareholder"].mean()
    ubo_rate = 100 * company_scope["has_ultimate_owner"].mean()
    lines = [
        f"Top төвлөрсөн бүс: **{top_aimag.index[0]}** ({format_int(top_aimag.iloc[0])} компани)" if not top_aimag.empty else "Top aimag insight алга.",
        f"Dominant strategic segment: **{top_segment.index[0]}** ({format_int(top_segment.iloc[0])} компани)" if not top_segment.empty else "Strategic insight алга.",
        f"Shareholder coverage: **{shareholder_rate:.1f}%**, ultimate owner coverage: **{ubo_rate:.1f}%**",
    ]
    if not top_company.empty:
        row = top_company.iloc[0]
        lines.append(f"Хамгийн өндөр network intensity: **{row['company_name']}** (score {int(row['network_intensity_score'])}, reg {row['register']})")
    if not top_country.empty:
        lines.append(f"Foreign link хамгийн их улс: **{top_country.index[0]}** ({format_int(top_country.iloc[0])} edge)")
    if not top_party.empty:
        row = top_party.iloc[0]
        lines.append(f"Хамгийн олон компанитай холбогдсон party: **{row['party_name']}** ({format_int(row['connected_companies'])} компани)")
    return lines


def build_powermap_snapshot(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> go.Figure:
    top_companies = company_scope.sort_values(["network_intensity_score", "employee_count_final"], ascending=[False, False]).head(12)[["register", "company_name", "network_intensity_score"]]
    edge_subset = edge_scope.loc[edge_scope["source_company_register"].isin(set(top_companies["register"]))].copy()
    shared_party_counts = edge_subset.groupby("target_party_key")["source_company_register"].nunique().sort_values(ascending=False)
    shared_keys = shared_party_counts.loc[shared_party_counts >= 2].head(18).index.tolist()
    if not shared_keys:
        shared_keys = shared_party_counts.head(18).index.tolist()
    edge_subset = edge_subset.loc[edge_subset["target_party_key"].isin(shared_keys)].copy()
    party_subset = party_scope.loc[party_scope["party_key"].isin(shared_keys)].sort_values(["connected_companies", "relation_rows"], ascending=[False, False]).copy()
    fig = go.Figure()
    if edge_subset.empty or party_subset.empty or top_companies.empty:
        fig.add_annotation(text="Powermap snapshot гаргах relationship хүрэлцэхгүй байна.", showarrow=False)
        return style_figure(fig, height=560)
    company_positions = {}
    party_positions = {}
    company_y = [1 - ((idx + 1) / (len(top_companies) + 1)) for idx in range(len(top_companies))]
    for idx, row in enumerate(top_companies.itertuples(index=False)):
        company_positions[row.register] = (0.12, company_y[idx], row.company_name)
    party_y = [1 - ((idx + 1) / (len(party_subset) + 1)) for idx in range(len(party_subset))]
    for idx, row in enumerate(party_subset.itertuples(index=False)):
        party_positions[row.party_key] = (0.88, party_y[idx], row.party_name)
    for relation_type, relation_df in edge_subset.groupby("relation_type"):
        x_points, y_points, hover_text = [], [], []
        for row in relation_df.itertuples(index=False):
            company_info = company_positions.get(row.source_company_register)
            party_info = party_positions.get(row.target_party_key)
            if not company_info or not party_info:
                continue
            x_points.extend([company_info[0], party_info[0], None])
            y_points.extend([company_info[1], party_info[1], None])
            hover_text.extend([f"{company_info[2]} -> {party_info[2]}<br>Relation: {relation_type}", f"{company_info[2]} -> {party_info[2]}<br>Relation: {relation_type}", None])
        fig.add_trace(go.Scatter(x=x_points, y=y_points, mode="lines", line=dict(color=RELATION_COLORS.get(relation_type, "#7a7a7a"), width=1.4), opacity=0.55, name=relation_type.replace("_", " ").title(), hoverinfo="text", text=hover_text))
    company_sizes = scale_sizes(top_companies["network_intensity_score"], 18, 34)
    fig.add_trace(go.Scatter(x=[company_positions[row.register][0] for row in top_companies.itertuples(index=False)], y=[company_positions[row.register][1] for row in top_companies.itertuples(index=False)], mode="markers+text", text=top_companies["company_name"], textposition="middle left", textfont=dict(size=11, color=CURRENT_THEME["chart_text"]), marker=dict(size=company_sizes, color=BRAND_DEEP_BLUE, line=dict(color=BRAND_ICE, width=2)), name="Companies", hovertemplate="<b>%{text}</b><br>Network score: %{customdata}<extra></extra>", customdata=top_companies["network_intensity_score"]))
    party_sizes = scale_sizes(party_subset["connected_companies"], 14, 28)
    fig.add_trace(go.Scatter(x=[party_positions[row.party_key][0] for row in party_subset.itertuples(index=False)], y=[party_positions[row.party_key][1] for row in party_subset.itertuples(index=False)], mode="markers+text", text=party_subset["party_name"], textposition="middle right", textfont=dict(size=11, color=CURRENT_THEME["chart_text"]), marker=dict(size=party_sizes, color=BRAND_BLUE, line=dict(color=BRAND_ICE, width=2)), name="Parties", hovertemplate="<b>%{text}</b><br>Connected companies: %{customdata}<extra></extra>", customdata=party_subset["connected_companies"]))
    fig.add_annotation(x=0.12, y=1.05, text="Companies", showarrow=False, font=dict(size=15, color=CURRENT_THEME["chart_text"]))
    fig.add_annotation(x=0.88, y=1.05, text="Shared parties", showarrow=False, font=dict(size=15, color=CURRENT_THEME["chart_text"]))
    fig.update_xaxes(visible=False, range=[0, 1])
    fig.update_yaxes(visible=False, range=[-0.03, 1.08])
    fig.update_layout(title="Powermap snapshot: high-intensity companies and their shared parties")
    return style_figure(fig, height=560)


def build_company_powermap(company_row: pd.Series, company_scope: pd.DataFrame, company_edges: pd.DataFrame, edge_scope: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    if company_edges.empty:
        fig.add_annotation(text="Selected company-д relationship edge алга.", showarrow=False)
        return style_figure(fig, height=620)
    focal_parties = (
        company_edges.groupby(["target_party_key", "target_party_name"], as_index=False)
        .agg(
            link_count=("edge_id", "nunique"),
            relation_mix=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
        )
        .sort_values(["link_count", "target_party_name"], ascending=[False, True])
        .head(12)
    )
    focal_keys = focal_parties["target_party_key"].tolist()
    peer_edges = edge_scope.loc[edge_scope["target_party_key"].isin(focal_keys)].copy()
    peer_edges = peer_edges.loc[peer_edges["source_company_register"] != company_row["register"]]
    peer_summary = (
        peer_edges.groupby("source_company_register", as_index=False)
        .agg(
            shared_links=("edge_id", "nunique"),
            shared_parties=("target_party_key", "nunique"),
        )
        .merge(
            company_scope[["register", "company_name", "network_intensity_score"]],
            left_on="source_company_register",
            right_on="register",
            how="left",
        )
        .sort_values(["shared_links", "network_intensity_score"], ascending=[False, False])
        .head(10)
    )
    center_x, center_y = 0.5, 0.5
    party_coords = {}
    for idx, row in enumerate(focal_parties.itertuples(index=False)):
        angle = (2 * math.pi * idx / max(len(focal_parties), 1)) - (math.pi / 2)
        party_coords[row.target_party_key] = (center_x + 0.27 * math.cos(angle), center_y + 0.27 * math.sin(angle), row.target_party_name)
    peer_coords = {}
    for idx, row in enumerate(peer_summary.itertuples(index=False)):
        angle = (2 * math.pi * idx / max(len(peer_summary), 1)) - (math.pi / 2)
        peer_coords[row.source_company_register] = (center_x + 0.48 * math.cos(angle), center_y + 0.48 * math.sin(angle), row.company_name)
    for relation_type, relation_df in company_edges.loc[company_edges["target_party_key"].isin(focal_keys)].groupby("relation_type"):
        x_points, y_points = [], []
        for row in relation_df.itertuples(index=False):
            party_info = party_coords.get(row.target_party_key)
            if not party_info:
                continue
            x_points.extend([center_x, party_info[0], None])
            y_points.extend([center_y, party_info[1], None])
        fig.add_trace(go.Scatter(x=x_points, y=y_points, mode="lines", line=dict(color=RELATION_COLORS.get(relation_type, "#7a7a7a"), width=1.6), opacity=0.7, name=f"Primary {relation_type}", hoverinfo="skip"))
    x_points, y_points = [], []
    for row in peer_edges.loc[peer_edges["source_company_register"].isin(peer_coords.keys())].itertuples(index=False):
        party_info = party_coords.get(row.target_party_key)
        peer_info = peer_coords.get(row.source_company_register)
        if not party_info or not peer_info:
            continue
        x_points.extend([party_info[0], peer_info[0], None])
        y_points.extend([party_info[1], peer_info[1], None])
    fig.add_trace(go.Scatter(x=x_points, y=y_points, mode="lines", line=dict(color="rgba(125,77,58,.35)", width=1.0), name="Shared-party peer links", hoverinfo="skip"))
    fig.add_trace(
        go.Scatter(
            x=[center_x],
            y=[center_y],
            mode="markers+text",
            text=[company_row["company_name"]],
            textposition="bottom center",
            textfont=dict(size=12, color=CURRENT_THEME["chart_text"]),
            marker=dict(size=34, color=BRAND_DEEP_BLUE, line=dict(color=BRAND_ICE, width=3)),
            name="Selected company",
            hovertemplate=f"<b>{company_row['company_name']}</b><br>Register: {company_row['register']}<br>Company center node<extra></extra>",
            customdata=[["company", str(company_row["register"])]],
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[value[0] for value in party_coords.values()],
            y=[value[1] for value in party_coords.values()],
            mode="markers+text",
            text=focal_parties["target_party_name"],
            textposition="middle center",
            textfont=dict(size=10, color=CURRENT_THEME["chart_text"]),
            marker=dict(size=18, color=BRAND_BLUE, line=dict(color=BRAND_ICE, width=2)),
            name="Direct parties",
            hovertemplate="<b>%{text}</b><br>Link rows: %{customdata[2]}<br>Relations: %{customdata[3]}<br>Click to open party powermap<extra></extra>",
            customdata=[
                ["party", str(row.target_party_key), int(row.link_count), row.relation_mix]
                for row in focal_parties.itertuples(index=False)
            ],
        )
    )
    if peer_coords:
        fig.add_trace(
            go.Scatter(
                x=[value[0] for value in peer_coords.values()],
                y=[value[1] for value in peer_coords.values()],
                mode="markers+text",
                text=peer_summary["company_name"],
                textposition="middle center",
                textfont=dict(size=10, color=CURRENT_THEME["chart_text"]),
                marker=dict(size=15, color=BRAND_SLATE, line=dict(color=BRAND_ICE, width=2)),
                name="Peer companies",
                hovertemplate="<b>%{text}</b><br>Shared links: %{customdata[2]}<br>Shared parties: %{customdata[3]}<br>Click to jump to this company<extra></extra>",
                customdata=[
                    ["company", str(row.source_company_register), int(row.shared_links), int(row.shared_parties)]
                    for row in peer_summary.itertuples(index=False)
                ],
            )
        )
    fig.update_xaxes(visible=False, range=[-0.05, 1.05])
    fig.update_yaxes(visible=False, range=[-0.05, 1.05])
    fig.update_layout(title="Selected company powermap", showlegend=True)
    return style_figure(fig, height=620)


def build_party_powermap(
    selected_party_key: str,
    party_scope: pd.DataFrame,
    company_scope: pd.DataFrame,
    edge_scope: pd.DataFrame,
) -> tuple[go.Figure, pd.DataFrame, pd.Series | None]:
    fig = go.Figure()
    party_match = party_scope.loc[party_scope["party_key"].astype(str) == str(selected_party_key)]
    party_row = party_match.iloc[0] if not party_match.empty else None
    party_edges = edge_scope.loc[edge_scope["target_party_key"].astype(str) == str(selected_party_key)].copy()
    if party_edges.empty:
        fig.add_annotation(text="Selected party-тай холбоотой company edge алга.", showarrow=False)
        return style_figure(fig, height=560), party_edges, party_row
    company_summary = (
        party_edges.groupby("source_company_register", as_index=False)
        .agg(
            relation_rows=("edge_id", "nunique"),
            relation_mix=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
        )
        .merge(
            company_scope[["register", "company_name", "aimag", "network_intensity_score", "strategic_segment"]],
            left_on="source_company_register",
            right_on="register",
            how="left",
        )
        .sort_values(["relation_rows", "network_intensity_score"], ascending=[False, False])
        .head(18)
    )
    if company_summary.empty:
        fig.add_annotation(text="Selected party-д холбогдсон company summary алга.", showarrow=False)
        return style_figure(fig, height=560), party_edges, party_row
    center_x, center_y = 0.5, 0.5
    company_coords = {}
    for idx, row in enumerate(company_summary.itertuples(index=False)):
        angle = (2 * math.pi * idx / max(len(company_summary), 1)) - (math.pi / 2)
        company_coords[row.source_company_register] = (center_x + 0.38 * math.cos(angle), center_y + 0.38 * math.sin(angle), row.company_name)
    for relation_type, relation_df in party_edges.loc[party_edges["source_company_register"].isin(company_coords.keys())].groupby("relation_type"):
        x_points, y_points = [], []
        for row in relation_df.itertuples(index=False):
            company_info = company_coords.get(row.source_company_register)
            if not company_info:
                continue
            x_points.extend([center_x, company_info[0], None])
            y_points.extend([center_y, company_info[1], None])
        fig.add_trace(go.Scatter(x=x_points, y=y_points, mode="lines", line=dict(color=RELATION_COLORS.get(relation_type, "#7a7a7a"), width=1.5), opacity=0.7, name=relation_type.replace("_", " ").title(), hoverinfo="skip"))
    party_name = party_row["party_name"] if party_row is not None else str(selected_party_key)
    fig.add_trace(
        go.Scatter(
            x=[center_x],
            y=[center_y],
            mode="markers+text",
            text=[party_name],
            textposition="bottom center",
            textfont=dict(size=12, color=CURRENT_THEME["chart_text"]),
            marker=dict(size=30, color=BRAND_BLUE, line=dict(color=BRAND_ICE, width=3)),
            name="Selected party",
            hovertemplate=f"<b>{party_name}</b><br>Connected companies: {int(party_edges['source_company_register'].nunique())}<extra></extra>",
            customdata=[["party", str(selected_party_key)]],
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[value[0] for value in company_coords.values()],
            y=[value[1] for value in company_coords.values()],
            mode="markers+text",
            text=company_summary["company_name"],
            textposition="middle center",
            textfont=dict(size=10, color=CURRENT_THEME["chart_text"]),
            marker=dict(size=scale_sizes(company_summary["network_intensity_score"], 16, 26), color=BRAND_DEEP_BLUE, line=dict(color=BRAND_ICE, width=2)),
            name="Connected companies",
            hovertemplate="<b>%{text}</b><br>Relation rows: %{customdata[2]}<br>Types: %{customdata[3]}<br>Click to open company explorer<extra></extra>",
            customdata=[
                ["company", str(row.source_company_register), int(row.relation_rows), row.relation_mix]
                for row in company_summary.itertuples(index=False)
            ],
        )
    )
    fig.update_xaxes(visible=False, range=[-0.02, 1.02])
    fig.update_yaxes(visible=False, range=[-0.02, 1.02])
    fig.update_layout(title="Selected party powermap", showlegend=True)
    return style_figure(fig, height=560), party_edges, party_row


def make_explorer_entity_id(entity_type: str, entity_key: str) -> str:
    return f"{entity_type}::{entity_key}"


def parse_explorer_entity_id(entity_id: str | None) -> tuple[str, str | None]:
    if not entity_id:
        return "company", None
    if "::" not in str(entity_id):
        return "company", str(entity_id)
    entity_type, entity_key = str(entity_id).split("::", 1)
    return entity_type, entity_key


@st.cache_data(show_spinner=False)
def build_explorer_candidates(company_scope: pd.DataFrame, party_scope: pd.DataFrame) -> pd.DataFrame:
    company_candidates = (
        company_scope[["company_name", "register", "aimag"]]
        .drop_duplicates()
        .assign(
            entity_type="company",
            entity_key=lambda df: df["register"].astype(str),
            entity_name=lambda df: df["company_name"].astype(str),
            entity_subtitle=lambda df: "Register " + df["register"].astype(str) + " | " + df["aimag"].astype(str),
        )
    )
    company_candidates["entity_id"] = company_candidates["entity_type"] + "::" + company_candidates["entity_key"]
    company_candidates["entity_search"] = (
        company_candidates["entity_name"].astype(str) + " " + company_candidates["entity_subtitle"].astype(str)
    ).str.lower()
    company_candidates["entity_label"] = "Company | " + company_candidates["entity_name"] + " [" + company_candidates["entity_key"] + "]"
    company_candidates["entity_jump_label"] = company_candidates["entity_label"]

    party_candidates = (
        party_scope[["party_name", "party_key", "dominant_party_category", "country"]]
        .drop_duplicates()
        .assign(
            entity_type="party",
            entity_key=lambda df: df["party_key"].astype(str),
            entity_name=lambda df: df["party_name"].astype(str),
            entity_subtitle=lambda df: df["dominant_party_category"].astype(str) + " | " + df["country"].astype(str),
        )
    )
    party_candidates["entity_id"] = party_candidates["entity_type"] + "::" + party_candidates["entity_key"]
    party_candidates["entity_search"] = (
        party_candidates["entity_name"].astype(str) + " " + party_candidates["entity_subtitle"].astype(str)
    ).str.lower()
    party_candidates["entity_label"] = "Party | " + party_candidates["entity_name"] + " [" + party_candidates["entity_subtitle"] + "]"
    party_candidates["entity_jump_label"] = party_candidates["entity_label"] + " {" + party_candidates["entity_key"] + "}"

    return pd.concat(
        [
            company_candidates[["entity_id", "entity_type", "entity_key", "entity_name", "entity_subtitle", "entity_search", "entity_label", "entity_jump_label"]],
            party_candidates[["entity_id", "entity_type", "entity_key", "entity_name", "entity_subtitle", "entity_search", "entity_label", "entity_jump_label"]],
        ],
        ignore_index=True,
    ).sort_values(["entity_name", "entity_type", "entity_key"], ascending=[True, True, True])


def get_jump_options(candidates: pd.DataFrame, current_entity_id: str, query: str, limit: int = 40) -> pd.DataFrame:
    scoped = candidates.copy()
    normalized_query = str(query).strip().lower()
    if normalized_query:
        scoped = scoped.assign(
            starts_name=scoped["entity_name"].astype(str).str.lower().str.startswith(normalized_query),
            starts_label=scoped["entity_label"].astype(str).str.lower().str.startswith(normalized_query),
            contains_name=scoped["entity_name"].astype(str).str.lower().str.contains(normalized_query, na=False),
            contains_any=scoped["entity_search"].astype(str).str.contains(normalized_query, na=False),
        )
        scoped = scoped.loc[scoped["contains_any"]].copy()
        scoped = scoped.sort_values(
            ["starts_name", "starts_label", "contains_name", "entity_name", "entity_type"],
            ascending=[False, False, False, True, True],
        )
    else:
        scoped = scoped.loc[scoped["entity_id"] == current_entity_id].copy()
    if current_entity_id not in set(scoped["entity_id"]):
        current_row = candidates.loc[candidates["entity_id"] == current_entity_id]
        if not current_row.empty:
            scoped = pd.concat([current_row, scoped], ignore_index=True)
    return scoped.drop_duplicates(subset=["entity_id"]).head(limit)


def build_overview_charts(company_scope: pd.DataFrame, edge_scope: pd.DataFrame, party_scope: pd.DataFrame) -> None:
    render_section("Powermap Network Snapshot", "High-intensity companies and shared relationship entities")
    render_definition("Энэ visual нь одоогийн filter-д орсон өндөр network intensity-тэй компаниудыг зүүн талд, тэдэнтэй shared relationship үүсгэж буй party-уудыг баруун талд харуулна. Шугамын өнгө нь relationship type, node-ийн хэмжээ нь нөлөөллийн хэмжээг илэрхийлнэ.")
    st.plotly_chart(build_powermap_snapshot(company_scope, party_scope, edge_scope), use_container_width=True)
    left, right = st.columns([1.08, 0.92], gap="large")
    with left:
        top_aimags = company_scope.groupby("aimag")["register"].nunique().sort_values(ascending=False).head(12).reset_index(name="companies")
        if top_aimags.empty:
            render_empty_state("Region chart unavailable", "Одоогийн filter дээр бүсээр харуулах company data алга.")
        else:
            fig_aimag = px.bar(top_aimags, x="companies", y="aimag", orientation="h", color="companies", color_continuous_scale=[BRAND_BLUE, BRAND_NAVY], title="Top regions by company count")
            fig_aimag.update_layout(coloraxis_showscale=False, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(style_figure(fig_aimag, height=380), use_container_width=True)
        render_definition("Компанийн тоо аль бүсэд хамгийн төвлөрч байгааг харуулна. Бар урт их байх тусам тухайн бүсэд account concentration өндөр байна.")
        heatmap = company_scope.groupby(["strategic_segment", "maturity_segment"])["register"].nunique().reset_index(name="companies")
        if heatmap.empty:
            render_empty_state("Strategic x maturity unavailable", "Одоогийн filter дээр strategic ба maturity огтлолцлын data алга.")
        else:
            fig_heatmap = px.density_heatmap(
                heatmap,
                x="strategic_segment",
                y="maturity_segment",
                z="companies",
                histfunc="sum",
                text_auto=True,
                color_continuous_scale=get_heatmap_scale(),
                title="Strategic x maturity concentration",
            )
            fig_heatmap.update_layout(coloraxis_colorbar=dict(title="Company count"))
            fig_heatmap.update_traces(
                textfont=dict(
                    color="#f2f8ff" if CURRENT_THEME.get("chart_bg") == "#122131" else BRAND_BLACK,
                    size=12,
                ),
                hovertemplate="Strategic: %{x}<br>Maturity: %{y}<br>Companies: %{z}<extra></extra>",
            )
            st.plotly_chart(style_figure(fig_heatmap, height=380), use_container_width=True)
        render_definition("Strategic segment ба maturity segment-ийн огтлолцол бүрт хэдэн компани байгааг харуулна. Илүү бараан нүд нь тухайн cluster-д компани олон байгааг илэрхийлнэ.")
    with right:
        relation_mix = edge_scope.groupby("relation_type")["edge_id"].nunique().sort_values(ascending=False).reset_index(name="edges")
        if relation_mix.empty:
            render_empty_state("Relationship mix unavailable", "Одоогийн filter дээр relationship edge алга.")
        else:
            fig_relation = px.pie(
                relation_mix,
                names="relation_type",
                values="edges",
                hole=0.56,
                color_discrete_sequence=[BRAND_DEEP_BLUE, BRAND_BLUE, BRAND_SLATE],
                title="Relationship mix",
            )
            st.plotly_chart(style_figure(fig_relation, height=380), use_container_width=True)
        render_definition("Powermap edge-үүд ямар төрлийн холбоосоос бүрдэж байгааг харуулна. Representative, shareholder, ultimate owner аль нь давамгай байгааг хурдан уншина.")
        top_parties = party_scope.sort_values(["connected_companies", "relation_rows"], ascending=[False, False]).head(15).sort_values("connected_companies")
        if top_parties.empty:
            render_empty_state("Top connected parties unavailable", "Одоогийн filter дээр олон компанитай холбогдсон party олдсонгүй.")
        else:
            fig_party = px.bar(
                top_parties,
                x="connected_companies",
                y="party_name",
                color="dominant_party_category",
                orientation="h",
                title="Top connected parties",
                color_discrete_sequence=[BRAND_DEEP_BLUE, BRAND_NAVY, BRAND_BLUE, BRAND_SLATE],
            )
            st.plotly_chart(style_figure(fig_party, height=380), use_container_width=True)
        render_definition("Олон компанитай давхар холбогдсон party-уудыг харуулна. Эдгээр нь shared owner, shared controller, эсвэл influence hub байж болно.")


def build_foreign_and_company_charts(company_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> None:
    render_section("Geography And Ranking", "Foreign-linked relationships and top-ranked companies")
    left, right = st.columns(2, gap="large")
    with left:
        foreign_country = edge_scope.loc[edge_scope["is_foreign"]].groupby("country").agg(edges=("edge_id", "nunique"), companies=("source_company_register", "nunique")).reset_index().sort_values(["edges", "companies"], ascending=[False, False]).head(15)
        if foreign_country.empty:
            render_empty_state("Foreign relationship unavailable", "Одоогийн filter дээр гадаад улсын холбоос илрээгүй.")
        else:
            fig_country = px.bar(
                foreign_country,
                x="edges",
                y="country",
                color="companies",
                orientation="h",
                color_continuous_scale=["#dcecff", BRAND_BLUE, BRAND_NAVY],
                title="Foreign relationship by country",
            )
            fig_country.update_layout(coloraxis_colorbar=dict(title="Company count"), yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(style_figure(fig_country, height=400), use_container_width=True)
            render_definition("Гадаад улсын party-тай холбогдсон relationship edge-үүдийг улсаар нь харуулна. Барын урт нь edge-ийн тоо, өнгө нь холбоотой компанийн тоог илэрхийлнэ.")
    with right:
        top_companies = company_scope.sort_values(["network_intensity_score", "employee_count_final"], ascending=[False, False]).head(20).sort_values("network_intensity_score")
        if top_companies.empty:
            render_empty_state("Top companies unavailable", "Одоогийн filter дээр rank хийх company data алга.")
        else:
            fig_company = px.bar(
                top_companies,
                x="network_intensity_score",
                y="company_name",
                color="strategic_segment",
                orientation="h",
                title="Top companies by network intensity",
                color_discrete_sequence=[BRAND_DEEP_BLUE, BRAND_BLUE, BRAND_NAVY, BRAND_SLATE],
            )
            st.plotly_chart(style_figure(fig_company, height=400), use_container_width=True)
        render_definition("Network intensity score өндөр компаниудыг харуулна. Формул нь: representative_count + shareholder_count*2 + ultimate_owner_count*3 + shareholder_foreign_count + ultimate_owner_foreign_count*2.")


@st.fragment
def build_company_explorer(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> None:
    render_section("Company Explorer", "Inspect one company, its direct parties, and its shared-party neighbors")
    options = company_scope[["company_name", "register"]].drop_duplicates().sort_values(["company_name", "register"])
    if options.empty:
        render_empty_state("Company Explorer", "Одоогийн filter дээр explorer-д ашиглах компани үлдээгүй байна.")
        return
    option_map = {str(row.register): f"{row.company_name} [{row.register}]" for row in options.itertuples(index=False)}
    if str(st.session_state.get("company_explorer_register", "")) not in option_map:
        st.session_state["company_explorer_register"] = str(options.iloc[0]["register"])
    selected_register = st.selectbox(
        "Company explorer",
        options=list(option_map.keys()),
        format_func=lambda value: option_map.get(str(value), str(value)),
        key="company_explorer_register",
    )
    company_match = company_scope.loc[company_scope["register"].astype(str) == str(selected_register)]
    if company_match.empty:
        render_empty_state("Selection changed", "Сонгосон компани одоогийн filter дээр үлдээгүй байна. Өөр компани сонгоно уу.")
        return
    company_row = company_match.iloc[0]
    company_edges = edge_scope.loc[edge_scope["source_company_register"].astype(str) == str(selected_register)].copy()
    valid_party_keys = set(company_edges["target_party_key"].astype(str))
    selected_party_key = str(st.session_state.get("selected_party_key", "")) if st.session_state.get("selected_party_key") else None
    if selected_party_key and selected_party_key not in valid_party_keys:
        st.session_state["selected_party_key"] = None
        selected_party_key = None
    profile_left, profile_right = st.columns([0.72, 1.28], gap="medium")
    with profile_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(company_row["company_name"])
        st.caption(f"Register: {company_row['register']}")
        st.write(f"Aimag: `{company_row['aimag']}`")
        st.write(f"Strategic segment: `{company_row['strategic_segment']}`")
        st.write(f"Maturity segment: `{company_row['maturity_segment']}`")
        st.write(f"Employee group: `{company_row['employee_group']}`")
        st.write(f"Network intensity: `{int(company_row['network_intensity_score'])}`")
        st.write(f"Address: `{company_row['company_address']}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with profile_right:
        if company_edges.empty:
            render_empty_state("No relationship graph", "Энэ компанид company explorer дээр харуулах relationship edge алга.")
        else:
            render_definition("Энэ бол тухайн компанийн power map. Төвд компани, дотор тойрогт direct party-ууд, гадаад тойрогт эдгээр party-уудтай давхцаж буй peer company-ууд харагдана. Party node дээр дарвал party explorer, peer company дээр дарвал тухайн company explorer рүү шууд шилжинэ.")
            selection_state = st.plotly_chart(
                build_company_powermap(company_row, company_scope, company_edges, edge_scope),
                use_container_width=True,
                on_select="rerun",
                selection_mode="points",
                key=f"company_powermap_{selected_register}",
            )
            entity_type, entity_key = extract_selected_entity(selection_state)
            if entity_type == "party" and entity_key and entity_key != selected_party_key:
                st.session_state["selected_party_key"] = entity_key
                st.rerun()
            if entity_type == "company" and entity_key and entity_key != str(selected_register):
                st.session_state["company_explorer_register"] = entity_key
                st.session_state["selected_party_key"] = None
                st.rerun()
    if not company_edges.empty:
        render_definition("Sankey flow нь тухайн компанийн relationship composition-ийг урсгал байдлаар харуулна. Аль party ямар relationship type-ээр холбогдож байгааг хурдан задлана.")
        sankey_df = company_edges.assign(source_label=company_row["company_name"], target_label=company_edges["target_party_name"] + " | " + company_edges["relation_type"])
        top_sankey = sankey_df.head(24).copy()
        node_labels = [company_row["company_name"]] + top_sankey["target_label"].tolist()
        fig_sankey = go.Figure(data=[go.Sankey(arrangement="snap", node=dict(pad=14, thickness=16, line=dict(color="rgba(28,60,101,.25)", width=0.6), label=node_labels, color=[BRAND_DEEP_BLUE] + [BRAND_BLUE] * len(top_sankey)), link=dict(source=[0] * len(top_sankey), target=list(range(1, len(top_sankey) + 1)), value=[1] * len(top_sankey), color=["rgba(28,60,101,.24)"] * len(top_sankey)))])
        fig_sankey.update_layout(title="Selected company relationship flow", height=420)
        st.plotly_chart(style_figure(fig_sankey, height=420), use_container_width=True)
    detail_left, detail_right = st.columns(2, gap="large")
    with detail_left:
        render_definition("Selected company-тэй шууд холбогдсон party-уудын мөр түвшний жагсаалт. Relationship type, country, ownership mode, owner status-ийг эндээс шалгана.")
        connected_parties = company_edges[["target_party_name", "relation_type", "relation_detail", "country", "ownership_mode", "owner_status"]].sort_values(["relation_type", "target_party_name"]).rename(columns={"target_party_name": "party_name"})
        if connected_parties.empty:
            render_empty_state("No direct parties", "Selected company дээр direct party мэдээлэл алга.")
        else:
            st.dataframe(connected_parties, use_container_width=True, hide_index=True)
    with detail_right:
        if company_edges.empty:
            render_empty_state("No peer analysis", "Shared party analysis хийх edge алга.")
        else:
            render_definition("Selected company-ийн party-уудтай давхцаж буй бусад компаниудыг харуулна. Shared link их байх тусам ownership эсвэл relationship overlap өндөр, өөрөөр хэлбэл сонгосон компанитай data-level хувьд ойр холбоотой байна гэсэн үг.")
            peer_edges = edge_scope.loc[edge_scope["target_party_key"].isin(set(company_edges["target_party_key"]))].copy()
            peer_edges = peer_edges.loc[peer_edges["source_company_register"].astype(str) != str(selected_register)]
            peer_summary = peer_edges.groupby(["source_company_register", "target_party_name"]).size().reset_index(name="shared_links").merge(company_scope[["register", "company_name", "aimag", "strategic_segment"]], left_on="source_company_register", right_on="register", how="left").sort_values(["shared_links", "company_name"], ascending=[False, True]).head(30)
            if peer_summary.empty:
                render_empty_state("No peer companies", "Shared party-гаар холбогдох өөр компани энэ filter дээр олдсонгүй.")
            else:
                st.dataframe(peer_summary[["company_name", "aimag", "strategic_segment", "target_party_name", "shared_links"]], use_container_width=True, hide_index=True)
    render_section("Party Drill-Down", "Open a direct party from the company powermap and continue into its connected companies")
    if not selected_party_key:
        render_empty_state("Party view inactive", "Selected company powermap дээрх цэнхэр party node дээр дарахад тухайн party-ийн network энд нээгдэнэ.")
        return
    party_fig, party_edges, party_row = build_party_powermap(selected_party_key, party_scope, company_scope, edge_scope)
    party_left, party_right = st.columns([0.62, 1.38], gap="medium")
    with party_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(party_row["party_name"] if party_row is not None else selected_party_key)
        st.caption(f"Party key: {selected_party_key}")
        if party_row is not None:
            st.write(f"Dominant category: `{party_row['dominant_party_category']}`")
            st.write(f"Country: `{party_row['country']}`")
            st.write(f"Connected companies: `{int(party_row['connected_companies'])}`")
            st.write(f"Relation rows: `{int(party_row['relation_rows'])}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with party_right:
        render_definition("Party-centered powermap. Төвд selected party, гадна талд түүнтэй холбогдсон компаниуд харагдана. Company node дээр дарвал explorer тухайн company руу шууд шилжинэ.")
        party_selection_state = st.plotly_chart(
            party_fig,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"party_powermap_{selected_party_key}",
        )
        entity_type, entity_key = extract_selected_entity(party_selection_state)
        if entity_type == "company" and entity_key and entity_key != str(selected_register):
            st.session_state["company_explorer_register"] = entity_key
            st.session_state["selected_party_key"] = None
            st.rerun()
    render_definition("Selected party-д холбогдсон company-уудын дэлгэрэнгүй жагсаалт. Relation rows нь тухайн company-party хосын relationship мөрийн тоо, relation types нь ямар холбоогоор холбогдсоныг илэрхийлнэ.")
    party_company_table = (
        party_edges.groupby("source_company_register", as_index=False)
        .agg(
            relation_rows=("edge_id", "nunique"),
            relation_types=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
        )
        .merge(
            company_scope[["register", "company_name", "aimag", "strategic_segment", "network_intensity_score"]],
            left_on="source_company_register",
            right_on="register",
            how="left",
        )
        .sort_values(["relation_rows", "network_intensity_score"], ascending=[False, False])
    )
    if party_company_table.empty:
        render_empty_state("No connected companies", "Selected party-д холбогдсон company summary алга.")
    else:
        st.dataframe(
            party_company_table[["company_name", "aimag", "strategic_segment", "network_intensity_score", "relation_rows", "relation_types"]],
            use_container_width=True,
            hide_index=True,
        )

def build_company_explorer(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> None:
    render_section("Company Explorer", "Start from a company, then continue by clicking nodes inside the same powermap")
    candidates = build_explorer_candidates(company_scope, party_scope)
    if candidates.empty:
        render_empty_state("Company Explorer", "Одоогийн filter дээр explorer-д ашиглах entity үлдээгүй байна.")
        return
    valid_entity_ids = set(candidates["entity_id"])
    pending_entity_id = st.session_state.pop("explorer_pending_entity_id", None)
    if pending_entity_id in valid_entity_ids:
        st.session_state["explorer_selected_entity_id"] = pending_entity_id
    company_defaults = candidates.loc[candidates["entity_type"] == "company", "entity_id"]
    default_entity_id = company_defaults.iloc[0] if not company_defaults.empty else candidates.iloc[0]["entity_id"]
    if st.session_state.get("explorer_selected_entity_id") not in valid_entity_ids:
        st.session_state["explorer_selected_entity_id"] = default_entity_id
    current_entity_id = st.session_state.get("explorer_selected_entity_id", default_entity_id)
    company_jump_candidates = candidates.loc[candidates["entity_type"] == "company"].copy()
    if company_jump_candidates.empty:
        render_empty_state("Company Explorer", "Одоогийн filter дээр explorer-д ашиглах company үлдээгүй байна.")
        return
    jump_option_labels = company_jump_candidates["entity_jump_label"].drop_duplicates().tolist()
    entity_id_to_jump_label = dict(zip(company_jump_candidates["entity_id"], company_jump_candidates["entity_jump_label"]))
    jump_label_to_entity_id = dict(zip(company_jump_candidates["entity_jump_label"], company_jump_candidates["entity_id"]))
    default_jump_label = jump_option_labels[0]
    current_jump_label = entity_id_to_jump_label.get(current_entity_id, st.session_state.get("explorer_jump_label", default_jump_label))
    if current_jump_label not in jump_label_to_entity_id:
        current_jump_label = default_jump_label
    if st.session_state.get("explorer_jump_label") not in jump_label_to_entity_id or pending_entity_id in entity_id_to_jump_label:
        st.session_state["explorer_jump_label"] = current_jump_label
    selected_jump_label = st.selectbox(
        "Jump to company",
        options=jump_option_labels,
        key="explorer_jump_label",
        placeholder="Type company name or register",
    )
    selected_jump_entity = jump_label_to_entity_id.get(str(selected_jump_label), current_entity_id)
    if selected_jump_entity != st.session_state.get("explorer_selected_entity_id"):
        st.session_state["explorer_selected_entity_id"] = selected_jump_entity
    selected_entity_id = st.session_state.get("explorer_selected_entity_id", default_entity_id)
    entity_type, entity_key = parse_explorer_entity_id(selected_entity_id)
    if entity_type == "company":
        company_match = company_scope.loc[company_scope["register"].astype(str) == str(entity_key)]
        if company_match.empty:
            render_empty_state("Selection changed", "Сонгосон company одоогийн filter дээр үлдээгүй байна.")
            return
        company_row = company_match.iloc[0]
        company_edges = edge_scope.loc[edge_scope["source_company_register"].astype(str) == str(entity_key)].copy()
        profile_left, profile_right = st.columns([0.72, 1.28], gap="medium")
        with profile_left:
            st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
            st.subheader(company_row["company_name"])
            st.caption(f"Company | Register: {company_row['register']}")
            st.write(f"Aimag: `{company_row['aimag']}`")
            st.write(f"Strategic segment: `{company_row['strategic_segment']}`")
            st.write(f"Maturity segment: `{company_row['maturity_segment']}`")
            st.write(f"Employee group: `{company_row['employee_group']}`")
            st.write(f"Network intensity: `{int(company_row['network_intensity_score'])}`")
            st.write(f"Address: `{company_row['company_address']}`")
            st.markdown("</div>", unsafe_allow_html=True)
        with profile_right:
            if company_edges.empty:
                render_empty_state("No relationship graph", "Энэ company-д explorer дээр харуулах relationship edge алга.")
            else:
                render_definition("Company-centered powermap. Төвд компани, дотор тойрогт direct party-ууд, гадна тойрогт shared-party peer company-ууд байна. Аль ч node дээр дарвал selected entity тэр node руу шууд солигдоно.")
                selection_state = st.plotly_chart(
                    build_company_powermap(company_row, company_scope, company_edges, edge_scope),
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key=f"entity_powermap_company_{entity_key}",
                )
                clicked_type, clicked_key = extract_selected_entity(selection_state)
                if clicked_type and clicked_key:
                    clicked_entity_id = make_explorer_entity_id(clicked_type, clicked_key)
                    if clicked_entity_id != selected_entity_id:
                        st.session_state["explorer_pending_entity_id"] = clicked_entity_id
                        rerun_explorer()
        if not company_edges.empty:
            render_definition("Sankey flow нь тухайн компанийн relationship composition-ийг урсгал байдлаар харуулна. Аль party ямар relationship type-ээр холбогдож байгааг хурдан задлана.")
            sankey_df = company_edges.assign(source_label=company_row["company_name"], target_label=company_edges["target_party_name"] + " | " + company_edges["relation_type"])
            top_sankey = sankey_df.head(24).copy()
            node_labels = [company_row["company_name"]] + top_sankey["target_label"].tolist()
            fig_sankey = go.Figure(data=[go.Sankey(arrangement="snap", node=dict(pad=14, thickness=16, line=dict(color="rgba(28,60,101,.25)", width=0.6), label=node_labels, color=[BRAND_DEEP_BLUE] + [BRAND_BLUE] * len(top_sankey)), link=dict(source=[0] * len(top_sankey), target=list(range(1, len(top_sankey) + 1)), value=[1] * len(top_sankey), color=["rgba(28,60,101,.24)"] * len(top_sankey)))])
            fig_sankey.update_layout(title="Selected company relationship flow", height=420)
            st.plotly_chart(style_figure(fig_sankey, height=420), use_container_width=True)
        detail_left, detail_right = st.columns(2, gap="large")
        with detail_left:
            render_definition("Selected company-тэй шууд холбогдсон party-уудын мөр түвшний жагсаалт. Relationship type, country, ownership mode, owner status-ийг эндээс шалгана.")
            connected_parties = company_edges[["target_party_name", "relation_type", "relation_detail", "country", "ownership_mode", "owner_status"]].sort_values(["relation_type", "target_party_name"]).rename(columns={"target_party_name": "party_name"})
            if connected_parties.empty:
                render_empty_state("No direct parties", "Selected company дээр direct party мэдээлэл алга.")
            else:
                st.dataframe(connected_parties, use_container_width=True, hide_index=True)
        with detail_right:
            if company_edges.empty:
                render_empty_state("No peer analysis", "Shared party analysis хийх edge алга.")
            else:
                render_definition("Selected company-ийн party-уудтай давхцаж буй бусад компаниудыг харуулна. Shared link их байх тусам relationship overlap өндөр байна гэсэн үг.")
                peer_edges = edge_scope.loc[edge_scope["target_party_key"].isin(set(company_edges["target_party_key"]))].copy()
                peer_edges = peer_edges.loc[peer_edges["source_company_register"].astype(str) != str(entity_key)]
                peer_summary = peer_edges.groupby(["source_company_register", "target_party_name"]).size().reset_index(name="shared_links").merge(company_scope[["register", "company_name", "aimag", "strategic_segment"]], left_on="source_company_register", right_on="register", how="left").sort_values(["shared_links", "company_name"], ascending=[False, True]).head(30)
                if peer_summary.empty:
                    render_empty_state("No peer companies", "Shared party-гаар холбогдох өөр компани энэ filter дээр олдсонгүй.")
                else:
                    st.dataframe(peer_summary[["company_name", "aimag", "strategic_segment", "target_party_name", "shared_links"]], use_container_width=True, hide_index=True)
        return
    party_match = party_scope.loc[party_scope["party_key"].astype(str) == str(entity_key)]
    if party_match.empty:
        render_empty_state("Selection changed", "Сонгосон party одоогийн filter дээр үлдээгүй байна.")
        return
    party_fig, party_edges, party_row = build_party_powermap(str(entity_key), party_scope, company_scope, edge_scope)
    profile_left, profile_right = st.columns([0.62, 1.38], gap="medium")
    with profile_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(party_row["party_name"])
        st.caption(f"Party | Key: {entity_key}")
        st.write(f"Category: `{party_row['dominant_party_category']}`")
        st.write(f"Country: `{party_row['country']}`")
        st.write(f"Connected companies: `{int(party_row['connected_companies'])}`")
        st.write(f"Relation rows: `{int(party_row['relation_rows'])}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with profile_right:
        render_definition("Party-centered powermap. Энэ нь хувь хүн, owner, representative эсвэл бусад party entity-тэй ямар компаниуд холбогдож байгааг харуулна. Company node дээр дарвал selected entity тухайн company руу солигдоно.")
        selection_state = st.plotly_chart(
            party_fig,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"entity_powermap_party_{entity_key}",
        )
        clicked_type, clicked_key = extract_selected_entity(selection_state)
        if clicked_type and clicked_key:
            clicked_entity_id = make_explorer_entity_id(clicked_type, clicked_key)
            if clicked_entity_id != selected_entity_id:
                st.session_state["explorer_pending_entity_id"] = clicked_entity_id
                rerun_explorer()
    detail_left, detail_right = st.columns(2, gap="large")
    with detail_left:
        render_definition("Selected party-д холбогдсон company-уудын нийлбэр view. Relation rows нь тухайн company-party хосын relationship мөрийн тоо, relation types нь ямар холбоогоор холбогдсоныг илэрхийлнэ.")
        party_company_table = (
            party_edges.groupby("source_company_register", as_index=False)
            .agg(
                relation_rows=("edge_id", "nunique"),
                relation_types=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
            )
            .merge(
                company_scope[["register", "company_name", "aimag", "strategic_segment", "network_intensity_score"]],
                left_on="source_company_register",
                right_on="register",
                how="left",
            )
            .sort_values(["relation_rows", "network_intensity_score"], ascending=[False, False])
        )
        if party_company_table.empty:
            render_empty_state("No connected companies", "Selected party-д холбогдсон company summary алга.")
        else:
            st.dataframe(
                party_company_table[["company_name", "aimag", "strategic_segment", "network_intensity_score", "relation_rows", "relation_types"]],
                use_container_width=True,
                hide_index=True,
            )
    with detail_right:
        render_definition("Selected party оролцсон relationship мөрүүдийн дэлгэрэнгүй жагсаалт. Ямар company, ямар relation type, ямар owner status-аар холбогдож байгааг record level дээр үзүүлнэ.")
        party_relation_detail = (
            party_edges.merge(
                company_scope[["register", "company_name", "aimag", "strategic_segment"]],
                left_on="source_company_register",
                right_on="register",
                how="left",
            )[["company_name", "aimag", "strategic_segment", "relation_type", "relation_detail", "ownership_mode", "owner_status", "country"]]
            .sort_values(["company_name", "relation_type", "relation_detail"], ascending=[True, True, True])
        )
        if party_relation_detail.empty:
            render_empty_state("No party detail rows", "Selected party-д холбогдсон detail row алга.")
        else:
            st.dataframe(party_relation_detail, use_container_width=True, hide_index=True)


def build_company_explorer(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> None:
    render_section("Company Explorer", "Select one company and inspect its direct parties and shared-party neighbors")
    company_options = company_scope[["company_name", "register"]].drop_duplicates().sort_values(["company_name", "register"])
    if company_options.empty:
        render_empty_state("Company Explorer", "Одоогийн filter дээр explorer-д ашиглах company үлдээгүй байна.")
        return
    option_map = {str(row.register): f"{row.company_name} [{row.register}]" for row in company_options.itertuples(index=False)}
    if str(st.session_state.get("company_explorer_register", "")) not in option_map:
        st.session_state["company_explorer_register"] = str(company_options.iloc[0]["register"])
    selected_register = st.selectbox(
        "Jump to company",
        options=list(option_map.keys()),
        format_func=lambda value: option_map.get(str(value), str(value)),
        key="company_explorer_register",
    )
    company_match = company_scope.loc[company_scope["register"].astype(str) == str(selected_register)]
    if company_match.empty:
        render_empty_state("Selection changed", "Сонгосон company одоогийн filter дээр үлдээгүй байна.")
        return
    company_row = company_match.iloc[0]
    company_edges = edge_scope.loc[edge_scope["source_company_register"].astype(str) == str(selected_register)].copy()
    profile_left, profile_right = st.columns([0.72, 1.28], gap="medium")
    with profile_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(company_row["company_name"])
        st.caption(f"Register: {company_row['register']}")
        st.write(f"Aimag: `{company_row['aimag']}`")
        st.write(f"Strategic segment: `{company_row['strategic_segment']}`")
        st.write(f"Maturity segment: `{company_row['maturity_segment']}`")
        st.write(f"Employee group: `{company_row['employee_group']}`")
        st.write(f"Network intensity: `{int(company_row['network_intensity_score'])}`")
        st.write(f"Address: `{company_row['company_address']}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with profile_right:
        if company_edges.empty:
            render_empty_state("No relationship graph", "Энэ company-д explorer дээр харуулах relationship edge алга.")
        else:
            render_definition("Энэ бол тухайн компанийн power map. Төвд компани, дотор тойрогт direct party-ууд, гадаад тойрогт эдгээр party-уудтай давхцаж буй peer company-ууд харагдана.")
            st.plotly_chart(build_company_powermap(company_row, company_scope, company_edges, edge_scope), use_container_width=True)
    if not company_edges.empty:
        render_definition("Sankey flow нь тухайн компанийн relationship composition-ийг урсгал байдлаар харуулна. Аль party ямар relationship type-ээр холбогдож байгааг хурдан задлана.")
        sankey_df = company_edges.assign(source_label=company_row["company_name"], target_label=company_edges["target_party_name"] + " | " + company_edges["relation_type"])
        top_sankey = sankey_df.head(24).copy()
        node_labels = [company_row["company_name"]] + top_sankey["target_label"].tolist()
        fig_sankey = go.Figure(data=[go.Sankey(arrangement="snap", node=dict(pad=14, thickness=16, line=dict(color="rgba(28,60,101,.25)", width=0.6), label=node_labels, color=[BRAND_DEEP_BLUE] + [BRAND_BLUE] * len(top_sankey)), link=dict(source=[0] * len(top_sankey), target=list(range(1, len(top_sankey) + 1)), value=[1] * len(top_sankey), color=["rgba(28,60,101,.24)"] * len(top_sankey)))])
        fig_sankey.update_layout(title="Selected company relationship flow", height=420)
        st.plotly_chart(style_figure(fig_sankey, height=420), use_container_width=True)
    detail_left, detail_right = st.columns(2, gap="large")
    with detail_left:
        render_definition("Selected company-тэй шууд холбогдсон party-уудын мөр түвшний жагсаалт. Relationship type, country, ownership mode, owner status-ийг эндээс шалгана.")
        connected_parties = company_edges[["target_party_name", "relation_type", "relation_detail", "country", "ownership_mode", "owner_status"]].sort_values(["relation_type", "target_party_name"]).rename(columns={"target_party_name": "party_name"})
        if connected_parties.empty:
            render_empty_state("No direct parties", "Selected company дээр direct party мэдээлэл алга.")
        else:
            st.dataframe(connected_parties, use_container_width=True, hide_index=True)
    with detail_right:
        if company_edges.empty:
            render_empty_state("No peer analysis", "Shared party analysis хийх edge алга.")
        else:
            render_definition("Selected company-ийн party-уудтай давхцаж буй бусад компаниудыг харуулна. Shared link их байх тусам relationship overlap өндөр байна гэсэн үг.")
            peer_edges = edge_scope.loc[edge_scope["target_party_key"].isin(set(company_edges["target_party_key"]))].copy()
            peer_edges = peer_edges.loc[peer_edges["source_company_register"].astype(str) != str(selected_register)]
            peer_summary = peer_edges.groupby(["source_company_register", "target_party_name"]).size().reset_index(name="shared_links").merge(company_scope[["register", "company_name", "aimag", "strategic_segment"]], left_on="source_company_register", right_on="register", how="left").sort_values(["shared_links", "company_name"], ascending=[False, True]).head(30)
            if peer_summary.empty:
                render_empty_state("No peer companies", "Shared party-гаар холбогдох өөр компани энэ filter дээр олдсонгүй.")
            else:
                st.dataframe(peer_summary[["company_name", "aimag", "strategic_segment", "target_party_name", "shared_links"]], use_container_width=True, hide_index=True)
    render_section("Direct Party Powermap", "View a powermap for any party directly connected to the selected company")
    if company_edges.empty:
        render_empty_state("No direct party powermap", "Selected company дээр direct party байхгүй тул party-centered powermap харуулах боломжгүй.")
        return
    direct_party_options = (
        company_edges.groupby(["target_party_key", "target_party_name"], as_index=False)
        .agg(
            relation_rows=("edge_id", "nunique"),
            relation_types=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
        )
        .sort_values(["relation_rows", "target_party_name"], ascending=[False, True])
    )
    direct_party_label_map = {
        str(row.target_party_key): f"{row.target_party_name} | {row.relation_types} | {int(row.relation_rows)} link"
        for row in direct_party_options.itertuples(index=False)
    }
    party_state_key = f"company_party_powermap_{selected_register}"
    valid_party_keys = [str(value) for value in direct_party_options["target_party_key"].tolist()]
    if st.session_state.get(party_state_key) not in valid_party_keys:
        st.session_state[party_state_key] = valid_party_keys[0]
    selected_party_key = st.selectbox(
        "View party powermap",
        options=valid_party_keys,
        format_func=lambda value: direct_party_label_map.get(str(value), str(value)),
        key=party_state_key,
    )
    party_fig, party_edges, party_row = build_party_powermap(selected_party_key, party_scope, company_scope, edge_scope)
    party_left, party_right = st.columns([0.62, 1.38], gap="medium")
    with party_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(party_row["party_name"] if party_row is not None else selected_party_key)
        st.caption(f"Party key: {selected_party_key}")
        if party_row is not None:
            st.write(f"Category: `{party_row['dominant_party_category']}`")
            st.write(f"Country: `{party_row['country']}`")
            st.write(f"Connected companies: `{int(party_row['connected_companies'])}`")
            st.write(f"Relation rows: `{int(party_row['relation_rows'])}`")
        selected_party_summary = direct_party_options.loc[direct_party_options["target_party_key"].astype(str) == str(selected_party_key)]
        if not selected_party_summary.empty:
            st.write(f"Direct links from selected company: `{int(selected_party_summary.iloc[0]['relation_rows'])}`")
            st.write(f"Direct relation types: `{selected_party_summary.iloc[0]['relation_types']}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with party_right:
        render_definition("Selected company-тэй шууд холбогдсон party-ийн party-centered powermap. Төвд party, гадна талд энэ entity-тэй холбоотой компаниуд харагдана.")
        st.plotly_chart(party_fig, use_container_width=True)
    render_section("Peer Company Powermap", "View a powermap for companies that share direct parties with the selected company")
    peer_company_edges = edge_scope.loc[edge_scope["target_party_key"].isin(set(company_edges["target_party_key"]))].copy()
    peer_company_edges = peer_company_edges.loc[peer_company_edges["source_company_register"].astype(str) != str(selected_register)]
    peer_company_options = (
        peer_company_edges.groupby("source_company_register", as_index=False)
        .agg(
            shared_links=("edge_id", "nunique"),
            shared_parties=("target_party_key", "nunique"),
            relation_types=("relation_type", lambda series: ", ".join(sorted(set(series.astype(str))))),
        )
        .merge(
            company_scope[["register", "company_name", "aimag", "strategic_segment", "network_intensity_score"]],
            left_on="source_company_register",
            right_on="register",
            how="left",
        )
        .sort_values(["shared_links", "network_intensity_score", "company_name"], ascending=[False, False, True])
        .head(30)
    )
    if peer_company_options.empty:
        render_empty_state("No peer company powermap", "Selected company-тэй shared party-гаар холбогдох peer company олдсонгүй.")
        return
    peer_state_key = f"peer_company_powermap_{selected_register}"
    valid_peer_keys = [str(value) for value in peer_company_options["source_company_register"].tolist()]
    if st.session_state.get(peer_state_key) not in valid_peer_keys:
        st.session_state[peer_state_key] = valid_peer_keys[0]
    peer_label_map = {
        str(row.source_company_register): f"{row.company_name} | {int(row.shared_links)} shared link | {int(row.shared_parties)} shared party"
        for row in peer_company_options.itertuples(index=False)
    }
    selected_peer_register = st.selectbox(
        "View peer company powermap",
        options=valid_peer_keys,
        format_func=lambda value: peer_label_map.get(str(value), str(value)),
        key=peer_state_key,
    )
    selected_peer_match = company_scope.loc[company_scope["register"].astype(str) == str(selected_peer_register)]
    if selected_peer_match.empty:
        render_empty_state("Peer selection unavailable", "Selected peer company одоогийн filter дээр үлдээгүй байна.")
        return
    selected_peer_row = selected_peer_match.iloc[0]
    selected_peer_edges = edge_scope.loc[edge_scope["source_company_register"].astype(str) == str(selected_peer_register)].copy()
    peer_left, peer_right = st.columns([0.62, 1.38], gap="medium")
    with peer_left:
        st.markdown('<div class="panel compact-panel">', unsafe_allow_html=True)
        st.subheader(selected_peer_row["company_name"])
        st.caption(f"Peer register: {selected_peer_register}")
        st.write(f"Aimag: `{selected_peer_row['aimag']}`")
        st.write(f"Strategic segment: `{selected_peer_row['strategic_segment']}`")
        st.write(f"Network intensity: `{int(selected_peer_row['network_intensity_score'])}`")
        selected_peer_summary = peer_company_options.loc[peer_company_options["source_company_register"].astype(str) == str(selected_peer_register)]
        if not selected_peer_summary.empty:
            st.write(f"Shared links with selected company: `{int(selected_peer_summary.iloc[0]['shared_links'])}`")
            st.write(f"Shared parties with selected company: `{int(selected_peer_summary.iloc[0]['shared_parties'])}`")
            st.write(f"Relation types: `{selected_peer_summary.iloc[0]['relation_types']}`")
        st.markdown("</div>", unsafe_allow_html=True)
    with peer_right:
        render_definition("Selected company-тэй shared party-гаар холбогдсон peer company-ийн company-centered powermap. Энэ нь peer талын ownership болон relationship context-ийг тусад нь харуулна.")
        st.plotly_chart(build_company_powermap(selected_peer_row, company_scope, selected_peer_edges, edge_scope), use_container_width=True)


def build_data_section(company_scope: pd.DataFrame, party_scope: pd.DataFrame, edge_scope: pd.DataFrame) -> None:
    render_section("Filtered Data Export", "Download or inspect the exact records behind the current view")
    render_definition("Одоогийн filter-д үлдсэн company, party, edge дата-г экспортлох болон record level-ээр шалгах хэсэг.")
    dl_left, dl_mid, dl_right = st.columns(3)
    with dl_left:
        st.download_button("Download companies CSV", data=company_scope.to_csv(index=False).encode("utf-8-sig"), file_name="filtered_powermap_companies.csv", mime="text/csv")
    with dl_mid:
        st.download_button("Download parties CSV", data=party_scope.to_csv(index=False).encode("utf-8-sig"), file_name="filtered_powermap_parties.csv", mime="text/csv")
    with dl_right:
        st.download_button("Download edges CSV", data=edge_scope.to_csv(index=False).encode("utf-8-sig"), file_name="filtered_powermap_edges.csv", mime="text/csv")
    if company_scope.empty:
        st.info("Одоогийн filter дээр company data алга.")
        return
    st.dataframe(company_scope[["register", "company_name", "aimag", "strategic_segment", "maturity_segment", "employee_group", "network_intensity_score", "has_shareholder", "has_ultimate_owner"]].sort_values(["network_intensity_score", "company_name"], ascending=[False, True]), use_container_width=True, hide_index=True, height=420)


def main() -> None:
    default_theme = st.session_state.get("dashboard_theme", "Dark")
    theme_mode = st.sidebar.selectbox("Dashboard theme", ["Dark", "Light"], index=0 if default_theme == "Dark" else 1, key="dashboard_theme")
    set_current_theme(theme_mode)
    inject_styles(theme_mode)
    st.markdown(
        """
        <div class="hero">
            <h1>Powermap Intelligence Dashboard</h1>
            <p>Company-party relationship map, ownership insights, strategic concentration, and foreign-link analysis.</p>
            <p>Data source: <code>script/powermap/gold_datamart</code></p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not DATA_DIR.exists():
        st.error("gold_datamart folder олдсонгүй. Эхлээд app.py notebook pipeline-г ажиллуулна уу.")
        return
    company, party, edges, metrics = load_data(DATA_DIR)
    company_scope = build_company_scope(company)
    company_scope, party_scope, edge_scope, selected_relations = build_edge_scope(company_scope, party, edges)
    if company_scope.empty:
        st.warning("Одоогийн filter дээр харуулах компани алга.")
        return
    render_section("Executive Summary", "Top metrics, methodology, and key readings for the current filter")
    top_row_1 = st.columns(3)
    top_row_2 = st.columns(3)
    top_row_1[0].metric("Companies", format_int(company_scope["register"].nunique()))
    top_row_1[1].metric("Party nodes", format_int(party_scope["party_key"].nunique()))
    top_row_1[2].metric("Edges", format_int(edge_scope["edge_id"].nunique()))
    top_row_2[0].metric("Shareholder coverage", f"{company_scope['has_shareholder'].mean() * 100:.1f}%")
    top_row_2[1].metric("UBO coverage", f"{company_scope['has_ultimate_owner'].mean() * 100:.1f}%")
    top_row_2[2].metric("Avg network score", f"{company_scope['network_intensity_score'].mean():.1f}")
    render_methodology()
    render_glossary()
    insight_lines = build_insight_lines(company_scope, party_scope, edge_scope)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("### Key insights")
    for line in insight_lines:
        st.markdown(f"- {line}")
    st.markdown(f'<div class="small-note">Active relation filters: {", ".join(selected_relations) if selected_relations else "None"}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    render_section("Navigation", "Overview = aggregate patterns, Company Explorer = one-company deep dive, Data = raw records behind the visuals")
    overview_tab, explorer_tab, data_tab = st.tabs(["Overview", "Company Explorer", "Data"])
    with overview_tab:
        build_overview_charts(company_scope, edge_scope, party_scope)
        build_foreign_and_company_charts(company_scope, edge_scope)
        render_section("Quick Data Pulse", "Compact tables for detail-level validation")
        pulse_left, pulse_right = st.columns(2, gap="large")
        with pulse_left:
            render_definition("Relationship type ба relation detail-ийн комбинацийн давтамж. Ямар төрлийн owner/controller pattern олон байгааг харуулна.")
            relation_detail = edge_scope.groupby(["relation_type", "relation_detail"])["edge_id"].nunique().reset_index(name="edges").sort_values(["relation_type", "edges"], ascending=[True, False]).head(25)
            st.dataframe(relation_detail, use_container_width=True, hide_index=True, height=320)
        with pulse_right:
            render_definition("Datamart-ийн ерөнхий хэмжээсүүд. Raw row, valid register, company coverage, party node, edge count-ийг харуулна.")
            metrics_view = metrics.copy()
            metrics_view["value"] = metrics_view["value"].map(format_int)
            st.dataframe(metrics_view, use_container_width=True, hide_index=True, height=320)
    with explorer_tab:
        build_company_explorer(company_scope, party_scope, edge_scope)
    with data_tab:
        build_data_section(company_scope, party_scope, edge_scope)


if __name__ == "__main__":
    main()
