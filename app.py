import dash
from dash import dcc, html, dash_table, Input, Output
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
import random

# ── Seed ──────────────────────────────────────────────────────────────────────
random.seed(42)
np.random.seed(42)

# ── Data generation ───────────────────────────────────────────────────────────
regions  = ["Northeast", "Southeast", "Midwest", "Southwest", "West Coast"]
products = ["Enterprise", "Professional", "Starter", "Add-ons"]
reps     = ["Alex Johnson", "Maria Garcia", "James Lee", "Sarah Chen",
            "Tom Williams", "Emma Davis", "Carlos Rivera", "Nina Patel"]

dates = pd.date_range(start="2023-01-01", end="2024-12-31", freq="W")
rows  = []
for date in dates:
    for region in regions:
        for product in products:
            base     = {"Enterprise": 14000, "Professional": 5200, "Starter": 1400, "Add-ons": 900}[product]
            seasonal = 1 + 0.22 * np.sin((date.month - 3) * np.pi / 6)
            revenue  = base * seasonal * np.random.uniform(0.72, 1.32)
            units    = int(revenue / base * np.random.randint(3, 15))
            rows.append({"date": date, "region": region, "product": product,
                         "rep": random.choice(reps), "revenue": round(revenue, 2),
                         "units": units, "deals": np.random.randint(1, 8),
                         "leads": np.random.randint(8, 40)})

df = pd.DataFrame(rows)
df["conversion"] = (df["deals"] / df["leads"] * 100).round(1)
df["ticket"]     = (df["revenue"] / df["units"]).round(2)
df["year"]       = df["date"].dt.year
df["month"]      = df["date"].dt.to_period("M").astype(str)

# ── Design tokens ─────────────────────────────────────────────────────────────
C = {
    "bg":      "#0A0E1A", "surface": "#111827", "surface2": "#1A2235",
    "border":  "#1F2D45", "primary": "#3B82F6", "accent":   "#06B6D4",
    "gold":    "#F59E0B", "green":   "#10B981",  "red":      "#EF4444",
    "text":    "#F1F5F9", "subtext": "#64748B",  "muted":    "#334155",
}
CHART_COLORS = ["#3B82F6", "#06B6D4", "#8B5CF6", "#10B981", "#F59E0B"]

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="'DM Sans', sans-serif", color=C["text"], size=12),
    margin=dict(t=48, b=36, l=48, r=24),
    xaxis=dict(showgrid=False, linecolor=C["border"], tickcolor=C["border"],
               tickfont=dict(color=C["subtext"], size=11)),
    yaxis=dict(gridcolor=C["border"], linecolor="rgba(0,0,0,0)",
               tickfont=dict(color=C["subtext"], size=11), zeroline=False),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["subtext"], size=11),
                orientation="h", y=-0.18, x=0),
    hoverlabel=dict(bgcolor=C["surface2"], bordercolor=C["border"],
                    font=dict(color=C["text"], size=12)),
)

def chart_title(text):
    return dict(text=text, font=dict(size=13, color=C["subtext"],
                family="'DM Sans', sans-serif"), x=0.0, xanchor="left")

# ── CSS — defined BEFORE app ──────────────────────────────────────────────────
GLOBAL_CSS = (
    "* { box-sizing: border-box; margin: 0; padding: 0; }"
    "body { background: #0A0E1A; font-family: 'DM Sans', sans-serif; color: #F1F5F9; }"
    "::-webkit-scrollbar { width: 6px; height: 6px; }"
    "::-webkit-scrollbar-track { background: #0A0E1A; }"
    "::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }"
    ".dark-dropdown .Select-control { background: #ffffff !important; border: 1px solid #CBD5E0 !important; border-radius: 8px !important; color: #1A202C !important; min-height: 36px !important; } .dark-dropdown .Select-value-label { color: #1A202C !important; } .dark-dropdown input { color: #1A202C !important; } .dark-dropdown .Select-placeholder { color: #718096 !important; } .dark-dropdown .Select-menu-outer { background: #ffffff !important; border: 1px solid #CBD5E0 !important; border-radius: 8px !important; z-index: 9999 !important; } .dark-dropdown .Select-option { background: #ffffff !important; color: #1A202C !important; font-size: 13px; } .dark-dropdown .Select-option:hover, .dark-dropdown .Select-option.is-focused { background: #EDF2F7 !important; color: #1A202C !important; } .dark-dropdown .Select-arrow { border-top-color: #718096 !important; }"
    ".dark-dropdown .Select-menu-outer { background: #2D3748 !important; border: 1px solid #4A5568 !important; border-radius: 8px !important; }"
    ".dark-dropdown .Select-option { background: #2D3748 !important; color: #F1F5F9 !important; font-size: 13px; }"
    ".dark-dropdown .Select-option:hover, .dark-dropdown .Select-option.is-focused { background: #4A5568 !important; }"
    ".dark-dropdown .Select-value-label { color: #F1F5F9 !important; font-size: 13px; }"
    ".dark-dropdown .Select-arrow { border-top-color: #A0AEC0 !important; }"
    ".dark-dropdown .Select-placeholder { color: #A0AEC0 !important; font-size: 13px; }"
    ".dash-table-container .dash-header { background: #1A2235 !important; color: #64748B !important; font-size: 10px !important; font-weight: 600 !important; letter-spacing: 1px !important; text-transform: uppercase !important; border-bottom: 1px solid #1F2D45 !important; }"
    ".dash-table-container .dash-cell { background: #111827 !important; color: #F1F5F9 !important; border-bottom: 1px solid #1F2D45 !important; font-size: 13px !important; }"
    ".dash-table-container .dash-cell:hover { background: #1A2235 !important; }"
    ".dash-table-container .previous-next-container button { background: #1A2235 !important; color: #64748B !important; border: 1px solid #1F2D45 !important; border-radius: 6px !important; }"
)

# ── App — after GLOBAL_CSS ────────────────────────────────────────────────────
app = dash.Dash(
    __name__, title="Sales Dashboard",
    external_stylesheets=[
        "https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap"
    ]
)
app.index_string = (
    "<!DOCTYPE html><html><head>{%metas%}<title>{%title%}</title>{%favicon%}{%css%}"
    "<style>" + GLOBAL_CSS + "</style>"
    "</head><body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body></html>"
)

# ── Component helpers ─────────────────────────────────────────────────────────
def badge(text, color=None):
    col = color or C["accent"]
    return html.Span(text, style={
        "fontSize": "10px", "fontWeight": "600", "letterSpacing": "1.2px",
        "textTransform": "uppercase", "color": col,
        "border": "1px solid " + col + "44", "background": col + "11",
        "padding": "3px 8px", "borderRadius": "4px",
    })

def kpi_card(id_suffix, title, icon):
    return html.Div([
        html.Div([
            html.Span(icon, style={"fontSize": "18px", "marginRight": "8px"}),
            html.Span(title, style={"fontSize": "11px", "fontWeight": "600",
                      "letterSpacing": "0.8px", "textTransform": "uppercase",
                      "color": C["subtext"]}),
        ], style={"display": "flex", "alignItems": "center", "marginBottom": "12px"}),
        html.Div(id="kpi-value-" + id_suffix, style={
            "fontSize": "32px", "fontWeight": "700", "color": C["text"],
            "fontFamily": "'DM Mono', monospace", "letterSpacing": "-1px", "marginBottom": "6px",
        }),
        html.Div(id="kpi-delta-" + id_suffix),
    ], style={
        "background": C["surface"], "border": "1px solid " + C["border"],
        "borderRadius": "12px", "padding": "20px 24px",
        "flex": "1", "minWidth": "200px",
    })

def card(children, style=None):
    base = {"background": C["surface"], "border": "1px solid " + C["border"],
            "borderRadius": "12px", "padding": "20px"}
    if style:
        base.update(style)
    return html.Div(children, style=base)

def dd(id_, options, value, label):
    return html.Div([
        html.Label(label, style={"fontSize": "10px", "fontWeight": "600",
                   "letterSpacing": "1px", "textTransform": "uppercase",
                   "color": C["subtext"], "display": "block", "marginBottom": "6px"}),
        dcc.Dropdown(id=id_, options=options, value=value, clearable=False,
                     style={"width": "180px", "color": "#1A202C"},
                     optionHeight=36,
                     className="dark-dropdown"),
    ])

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = html.Div([

    html.Div([
        html.Div([
            html.Div([
                html.Div(style={"width": "8px", "height": "8px", "borderRadius": "50%",
                                "background": C["primary"], "boxShadow": "0 0 12px " + C["primary"],
                                "marginRight": "10px", "marginTop": "6px"}),
                html.Div([
                    html.H1("Sales Intelligence", style={"fontSize": "18px", "fontWeight": "700",
                            "letterSpacing": "-0.3px", "color": C["text"]}),
                    html.P("Performance Dashboard · 2023–2024", style={"fontSize": "11px",
                           "color": C["subtext"], "marginTop": "1px"}),
                ]),
            ], style={"display": "flex", "alignItems": "flex-start"}),
            html.Div([
                badge("● LIVE", C["green"]),
                html.Span("Portfolio Demo", style={"fontSize": "11px", "color": C["subtext"], "marginLeft": "12px"}),
            ], style={"display": "flex", "alignItems": "center"}),
        ], style={"maxWidth": "1400px", "margin": "0 auto",
                  "display": "flex", "justifyContent": "space-between", "alignItems": "center"}),
    ], style={"background": C["surface"], "borderBottom": "1px solid " + C["border"],
              "padding": "16px 32px", "position": "sticky", "top": "0", "zIndex": "100"}),

    html.Div([
        html.Div([
            html.Div([
                dd("f-region",
                   [{"label": "All Regions", "value": "ALL"}] + [{"label": r, "value": r} for r in regions],
                   "ALL", "Region"),
                dd("f-product",
                   [{"label": "All Products", "value": "ALL"}] + [{"label": p, "value": p} for p in products],
                   "ALL", "Product"),
                dd("f-year",
                   [{"label": "All Years", "value": 0}, {"label": "2023", "value": 2023}, {"label": "2024", "value": 2024}],
                   0, "Period"),
            ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap"}),
            html.Div(id="last-updated", style={"fontSize": "11px", "color": C["subtext"],
                                               "fontFamily": "'DM Mono', monospace"}),
        ], style={"display": "flex", "justifyContent": "space-between", "alignItems": "flex-end",
                  "marginBottom": "24px", "padding": "16px 20px",
                  "background": C["surface"], "border": "1px solid " + C["border"],
                  "borderRadius": "12px"}),

        html.Div([
            kpi_card("rev",   "Total Revenue",   "💰"),
            kpi_card("deals", "Deals Closed",    "🤝"),
            kpi_card("ticket","Avg. Ticket",     "🎫"),
            kpi_card("conv",  "Conversion Rate", "📈"),
        ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginBottom": "20px"}),

        html.Div([
            card([dcc.Graph(id="g-trend", config={"displayModeBar": False}, style={"height": "300px"})],
                 {"flex": "2.2", "minWidth": "360px"}),
            card([dcc.Graph(id="g-mix",   config={"displayModeBar": False}, style={"height": "300px"})],
                 {"flex": "1",   "minWidth": "240px"}),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        html.Div([
            card([dcc.Graph(id="g-region",  config={"displayModeBar": False}, style={"height": "280px"})],
                 {"flex": "1",   "minWidth": "240px"}),
            card([dcc.Graph(id="g-heatmap", config={"displayModeBar": False}, style={"height": "280px"})],
                 {"flex": "1.4", "minWidth": "320px"}),
            card([dcc.Graph(id="g-scatter", config={"displayModeBar": False}, style={"height": "280px"})],
                 {"flex": "1",   "minWidth": "240px"}),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        card([
            html.Div([
                html.H3("Sales Rep Leaderboard", style={"fontSize": "13px", "fontWeight": "600",
                        "color": C["subtext"], "letterSpacing": "0.5px", "textTransform": "uppercase"}),
                badge("All time", C["gold"]),
            ], style={"display": "flex", "justifyContent": "space-between",
                      "alignItems": "center", "marginBottom": "16px"}),
            dash_table.DataTable(
                id="t-reps",
                style_table={"overflowX": "auto"},
                style_header={"backgroundColor": C["surface2"], "color": C["subtext"], "border": "none",
                              "fontWeight": "600", "fontSize": "10px", "letterSpacing": "1px",
                              "textTransform": "uppercase", "padding": "10px 16px"},
                style_cell={"backgroundColor": C["surface"], "color": C["text"], "border": "none",
                            "borderBottom": "1px solid " + C["border"], "fontSize": "13px",
                            "padding": "10px 16px", "fontFamily": "'DM Sans', sans-serif"},
                style_data_conditional=[
                    {"if": {"column_id": "Revenue"}, "fontFamily": "'DM Mono', monospace",
                     "color": C["primary"], "fontWeight": "600"},
                    {"if": {"column_id": "Conv.%"}, "color": C["green"], "fontWeight": "500"},
                    
                ],
                page_size=8, sort_action="native",
            ),
        ]),

    ], style={"maxWidth": "1400px", "margin": "0 auto", "padding": "24px 32px"}),

], style={"minHeight": "100vh", "background": C["bg"]})


# ── Helpers ───────────────────────────────────────────────────────────────────
def filt(region, product, year):
    d = df.copy()
    if region  != "ALL": d = d[d["region"]  == region]
    if product != "ALL": d = d[d["product"] == product]
    if year    != 0:     d = d[d["year"]    == year]
    return d

def delta_span(val, suffix="%"):
    color = C["green"] if val >= 0 else C["red"]
    arrow = "↑" if val >= 0 else "↓"
    return html.Span(arrow + " " + str(round(abs(val), 1)) + suffix + " vs prev. period",
                     style={"color": color, "fontSize": "12px", "fontWeight": "500",
                            "fontFamily": "'DM Mono', monospace"})

# ── Callback ──────────────────────────────────────────────────────────────────
@app.callback(
    Output("kpi-value-rev",    "children"), Output("kpi-value-deals",  "children"),
    Output("kpi-value-ticket", "children"), Output("kpi-value-conv",   "children"),
    Output("kpi-delta-rev",    "children"), Output("kpi-delta-deals",  "children"),
    Output("kpi-delta-ticket", "children"), Output("kpi-delta-conv",   "children"),
    Output("g-trend",   "figure"), Output("g-mix",     "figure"),
    Output("g-region",  "figure"), Output("g-heatmap", "figure"),
    Output("g-scatter", "figure"),
    Output("t-reps", "data"), Output("t-reps", "columns"),
    Output("last-updated", "children"),
    Input("f-region", "value"), Input("f-product", "value"), Input("f-year", "value"),
)
def update(region, product, year):
    d      = filt(region, product, year)
    d_prev = filt(region, product, 2023 if year == 2024 else 2024)

    total_rev   = d["revenue"].sum()
    total_deals = d["deals"].sum()
    avg_ticket  = d["ticket"].mean()
    avg_conv    = d["conversion"].mean()

    prev_rev    = d_prev["revenue"].sum()
    prev_deals  = d_prev["deals"].sum()
    prev_ticket = d_prev["ticket"].mean()
    prev_conv   = d_prev["conversion"].mean()

    rev_d    = (total_rev   / prev_rev    - 1) * 100 if prev_rev    else 0
    deals_d  = (total_deals / prev_deals  - 1) * 100 if prev_deals  else 0
    ticket_d = (avg_ticket  / prev_ticket - 1) * 100 if prev_ticket else 0
    conv_d   = avg_conv - prev_conv

    # Trend
    trend = d.groupby("month")["revenue"].sum().reset_index()
    trend["dt"] = pd.to_datetime(trend["month"])
    trend = trend.sort_values("dt")
    trend["ma"] = trend["revenue"].rolling(4, min_periods=1).mean()
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Bar(x=trend["month"], y=trend["revenue"], name="Revenue",
                               marker_color=C["primary"], marker_line_width=0, opacity=0.5))
    fig_trend.add_trace(go.Scatter(x=trend["month"], y=trend["ma"], name="4-wk MA",
                                   line=dict(color=C["accent"], width=2.5), mode="lines"))
    fig_trend.update_layout(title=chart_title("Revenue Trend"), **PLOTLY_THEME, barmode="overlay")

    # Donut
    mix = d.groupby("product")["revenue"].sum().reset_index()
    fig_mix = go.Figure(go.Pie(labels=mix["product"], values=mix["revenue"], hole=0.62,
                               marker_colors=CHART_COLORS, textinfo="percent", textfont_size=11,
                               hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<extra></extra>"))
    fig_mix.update_layout(
        title=chart_title("Product Mix"),
        **{k: v for k, v in PLOTLY_THEME.items() if k not in ("xaxis", "yaxis", "legend", "margin")},
        annotations=[dict(text="$" + str(round(total_rev/1e6, 1)) + "M", x=0.5, y=0.5,
                          showarrow=False, font=dict(size=18, color=C["text"], family="DM Mono"))],
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["subtext"], size=11),
                    orientation="v", x=1, y=0.5),
        margin=dict(t=48, b=16, l=16, r=80),
    )

    # Region
    reg = d.groupby("region")["revenue"].sum().reset_index().sort_values("revenue")
    fig_reg = go.Figure(go.Bar(
        x=reg["revenue"], y=reg["region"], orientation="h",
        marker=dict(color=reg["revenue"], colorscale=[[0, C["muted"]], [1, C["primary"]]], line_width=0),
        text=["$" + str(round(v/1e3)) + "k" for v in reg["revenue"]],
        textposition="outside", textfont=dict(color=C["subtext"], size=11),
        hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>",
    ))
    fig_reg.update_layout(title=chart_title("Revenue by Region"), **PLOTLY_THEME)
    fig_reg.update_xaxes(showticklabels=False, showgrid=False)

    # Revenue by Quarter & Product (replaces heatmap)
    qtr = d.copy()
    qtr["quarter"] = pd.to_datetime(qtr["month"]).dt.to_period("Q").astype(str)
    qtr_grp = qtr.groupby(["quarter", "product"])["revenue"].sum().reset_index()
    quarters = sorted(qtr_grp["quarter"].unique())

    fig_heat = go.Figure()
    all_quarters = pd.DataFrame({"quarter": quarters})
    for i, prod in enumerate(products):
        sub = qtr_grp[qtr_grp["product"] == prod][["quarter", "revenue"]]
        sub = all_quarters.merge(sub, on="quarter", how="left").fillna(0)
        fig_heat.add_trace(go.Bar(
            name=prod, x=sub["quarter"], y=sub["revenue"],
            marker_color=CHART_COLORS[i % len(CHART_COLORS)],
            marker_line_width=0,
            hovertemplate="<b>" + prod + "</b><br>%{x}<br>$%{y:,.0f}<extra></extra>",
        ))
    fig_heat.update_layout(
        title=chart_title("Revenue by Quarter & Product"),
        **{k: v for k, v in PLOTLY_THEME.items() if k not in ("xaxis", "yaxis", "legend")},
        barmode="group",
        xaxis=dict(showgrid=False, linecolor=C["border"],
                   tickfont=dict(color=C["subtext"], size=11)),
        yaxis=dict(gridcolor=C["border"], tickfont=dict(color=C["subtext"], size=11),
                   zeroline=False, linecolor="rgba(0,0,0,0)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=C["subtext"], size=11),
                    orientation="h", y=-0.18, x=0),
    )

    # Scatter
    rs    = d.groupby("rep").agg(revenue=("revenue","sum"), conv=("conversion","mean"),
                                  deals=("deals","sum")).reset_index()
    sizes = (rs["deals"] / rs["deals"].max() * 32 + 10).tolist()
    fig_scatter = go.Figure()
    for i, row in rs.iterrows():
        fig_scatter.add_trace(go.Scatter(
            x=[row["conv"]], y=[row["revenue"]], mode="markers+text",
            text=[row["rep"].split()[0]], textposition="top center",
            textfont=dict(size=10, color=C["subtext"]),
            marker=dict(size=sizes[i], color=CHART_COLORS[i % len(CHART_COLORS)],
                        opacity=0.85, line=dict(color=C["bg"], width=2)),
            hovertemplate="<b>" + row["rep"] + "</b><br>Conv: " + str(round(row["conv"],1)) + "%<br>$" + str(int(row["revenue"])) + "<extra></extra>",
            showlegend=False,
        ))
    fig_scatter.update_layout(title=chart_title("Rep: Conversion vs Revenue"), **PLOTLY_THEME)
    fig_scatter.update_xaxes(title_text="Conversion Rate (%)", title_font=dict(size=11, color=C["subtext"]))
    fig_scatter.update_yaxes(title_text="Revenue ($)",         title_font=dict(size=11, color=C["subtext"]))

    # Table
    tbl = d.groupby("rep").agg(Revenue=("revenue","sum"), Deals=("deals","sum"),
                                Units=("units","sum")).reset_index()
    tbl["Conv.%"] = d.groupby("rep")["conversion"].mean().values.round(1)
    tbl["Ticket"] = (tbl["Revenue"] / tbl["Units"]).round(0)
    tbl = tbl.sort_values("Revenue", ascending=False).rename(columns={"rep": "Sales Rep"})
    tbl["Revenue"] = tbl["Revenue"].apply(lambda x: "$" + f"{x:,.0f}")
    tbl["Ticket"]  = tbl["Ticket"].apply(lambda x:  "$" + f"{x:,.0f}")
    tbl["Conv.%"]  = tbl["Conv.%"].apply(lambda x:  f"{x:.1f}%")
    cols = [{"name": c, "id": c} for c in ["Sales Rep","Revenue","Deals","Ticket","Conv.%"]]

    return (
        "$" + f"{total_rev/1e6:.2f}M",
        f"{total_deals:,}",
        "$" + f"{avg_ticket:,.0f}",
        f"{avg_conv:.1f}%",
        delta_span(rev_d), delta_span(deals_d), delta_span(ticket_d), delta_span(conv_d),
        fig_trend, fig_mix, fig_reg, fig_heat, fig_scatter,
        tbl[["Sales Rep","Revenue","Deals","Ticket","Conv.%"]].to_dict("records"), cols,
        "Updated " + datetime.now().strftime("%H:%M:%S"),
    )


if __name__ == "__main__":
    app.run(debug=True, port=8050)
