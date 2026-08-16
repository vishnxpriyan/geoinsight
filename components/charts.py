import plotly.express as px
def accessibility_chart(grid):
    return px.histogram(grid, x="accessibility_score", title="Calculated accessibility-score distribution")
