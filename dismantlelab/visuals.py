"""Interactive geometric visualizations; no operational sequencing."""
import numpy as np
import plotly.graph_objects as go


def layout_figure(eq, result):
    n, m = result.plan.along, result.plan.across
    x = np.linspace(0, eq.length, n + 1)
    y = np.linspace(0, eq.developed_width, m + 1)
    z = np.fromfunction(lambda i, j: (i+j) % 2, (m, n))
    ids = [[f"{j+1}.{i+1}" for j in range(n)] for i in range(m)]
    fig = go.Figure(go.Heatmap(x=(x[:-1]+x[1:])/2, y=(y[:-1]+y[1:])/2, z=z,
        customdata=ids, colorscale=[[0,"#b0d8d9"],[1,"#e1efed"]], showscale=False,
        xgap=1, ygap=1, hovertemplate="Piece %{customdata}<br>%{x:.2f} m / %{y:.2f} m<extra></extra>"))
    for xx in x[1:-1]:
        fig.add_vline(x=xx, line_color="#146b70", line_width=1.5)
    for yy in y[1:-1]:
        fig.add_hline(y=yy, line_color="#146b70", line_width=1.5)
    if eq.cylindrical and m>1:
        for yy in (0, eq.developed_width):
            fig.add_hline(y=yy, line_color="#146b70", line_dash="dash")
    if n*m <= 60:
        for i in range(m):
            for j in range(n):
                fig.add_annotation(x=(x[j]+x[j+1])/2,y=(y[i]+y[i+1])/2,
                    text=ids[i][j],showarrow=False,font={"size":11,"color":"#154d52"})
    fig.update_layout(height=360, margin=dict(l=10,r=10,t=24,b=10),
        xaxis_title="Axial length (m)", yaxis_title="Developed width (m)" if eq.cylindrical else "Plate width (m)")
    fig.update_xaxes(range=[0,eq.length])
    fig.update_yaxes(range=[0,eq.developed_width])
    return fig


def cylinder_figure(eq, result):
    radius = (eq.breadth-eq.thickness)/2
    theta = np.linspace(0,2*np.pi,181)
    heights = np.linspace(0,eq.length,25)
    th, zz = np.meshgrid(theta,heights)
    fig = go.Figure(go.Surface(x=radius*np.cos(th),y=radius*np.sin(th),z=zz,
        colorscale=[[0,"#74aeb2"],[1,"#74aeb2"]], surfacecolor=np.zeros_like(zz),
        showscale=False, opacity=.86, hoverinfo="skip"))
    for h in np.linspace(0,eq.length,result.plan.along+1):
        fig.add_trace(go.Scatter3d(x=radius*np.cos(theta),y=radius*np.sin(theta),
            z=np.full_like(theta,h),mode="lines",line={"color":"#164b52","width":4},
            showlegend=False,hoverinfo="skip"))
    if result.plan.across>1:
        for t in np.linspace(0,2*np.pi,result.plan.across,endpoint=False):
            fig.add_trace(go.Scatter3d(x=[radius*np.cos(t)]*2,y=[radius*np.sin(t)]*2,
                z=[0,eq.length],mode="lines",line={"color":"#164b52","width":4},
                showlegend=False,hoverinfo="skip"))
    fig.update_layout(height=390,margin=dict(l=0,r=0,t=0,b=0),
        scene=dict(aspectmode="data", xaxis_title="X (m)",yaxis_title="Y (m)",zaxis_title="Length (m)"))
    return fig
