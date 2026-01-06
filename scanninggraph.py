import pyodbc
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html
from dash.dependencies import Input, Output


conn_string = (
    r'DRIVER={ODBC Driver 18 for SQL Server};'
    r'SERVER=192.168.3.14,55495;'   # IP + actual port
    r'DATABASE=ILM_SCS_DATA;'
    r'UID=sa;'
    r'PWD=ILM4Corporation;'
    r'Trusted_Connection=no;'
    r'Encrypt=yes;'
    r'TrustServerCertificate=yes;'
)


def get_data():
    conn = pyodbc.connect(conn_string)
    query = """
        SELECT 
            CONVERT(date, DATEADD(WEEK, DATEDIFF(WEEK, 0, DateCreated), 0)) AS WeekStart, 
            SUM(DocCnt) AS TotalDocCnt 
        FROM dbo.batchtable 
        WHERE DateCreated >= DATEADD(WEEK, -4, DATEADD(WEEK, DATEDIFF(WEEK, 0, GETDATE()), 0))
          AND DateCreated < GETDATE()
        GROUP BY DATEADD(WEEK, DATEDIFF(WEEK, 0, DateCreated), 0)
        ORDER BY WeekStart;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

app = Dash(__name__)
server = app.server
app.layout = html.Div(
    children=[
        html.H2("Weekly Scan Count"),
        dcc.Graph(id="weekly-doc-graph"),
        dcc.Interval(
            id="interval",
            interval=60 * 5 * 100,  
            n_intervals=0
        )
    ],
    style={"width": "100vw", "height": "90vh", "padding": "10px"} 
)

@app.callback(
    Output("weekly-doc-graph", "figure"),
    Input("interval", "n_intervals")
)
def update_graph(n):
    df = get_data()
    average_doc_count = df['TotalDocCnt'].mean()
    fig = px.bar(
    df,
    x="WeekStart",
    y="TotalDocCnt",
    text="TotalDocCnt",
    color="WeekStart",  
    labels={
        "WeekStart": "Week Starting",
        "TotalDocCnt": "Total Document Count"
    },
    color_discrete_sequence=px.colors.qualitative.Set2
)

    
    fig.add_hline(
            y=average_doc_count,
            line_dash="dot",
            annotation_text=f"Average: {average_doc_count:.2f}",
            annotation_position="bottom right",
            line_color="red"
        )


    fig.update_layout(
        xaxis_tickformat="%Y-%m-%d",
        showlegend=False,               
        bargap=0.25,
        plot_bgcolor="white"
    )

    fig.update_traces(
    textposition="outside",      
    marker_line_width=1,
    marker_line_color="black"
)


    return fig

if __name__ == '__main__':
    app.run()
