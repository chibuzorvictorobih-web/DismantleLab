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


def cylinder_isometric_figure(eq, result):
    """Project the visible mid-wall cylinder onto 2D vector graphics.

    The rear wall is omitted; the dashed upper rear rim identifies the open
    cylinder. Display aspect is limited for unusually slender or short shapes.
    Ordinary Scatter traces use SVG rather than WebGL.
    """
    r = (eq.breadth - eq.thickness) / 2
    display_h = float(np.clip(eq.length / r, 1.0, 7.0))
    elev = np.arctan(1 / np.sqrt(2))
    rise = display_h * np.cos(elev)

    def project(theta, h):
        return np.cos(theta), np.sin(theta) * np.sin(elev) + h * np.cos(elev)

    # Rotate the azimuth so the viewer sees a representative sector boundary.
    # Front half has negative sin(theta); the rear is intentionally hidden.
    m, n = result.plan.across, result.plan.along
    offset = np.pi / 12
    edges = (np.arange(m) * 2 * np.pi / m + offset) % (2 * np.pi)
    front = sorted([float(t) for t in edges if np.pi < t < 2*np.pi]) if m > 1 else []
    angular_bounds = [np.pi, *front, 2*np.pi]
    fig = go.Figure()
    palette = ("#9cc9ca", "#d3e7e5")
    for sector, (lo, hi) in enumerate(zip(angular_bounds[:-1], angular_bounds[1:])):
        theta = np.linspace(lo, hi, max(3, int(80*(hi-lo)/np.pi)+1))
        for i in range(n):
            lower, upper = display_h * i/n, display_h * (i+1)/n
            x1, y1 = project(theta, lower)
            x2, y2 = project(theta[::-1], upper)
            fig.add_trace(go.Scatter(
                x=np.r_[x1,x2,x1[0]], y=np.r_[y1,y2,y1[0]],
                mode="lines", fill="toself", fillcolor=palette[(sector+i)%2],
                line=dict(color="#346c70",width=1), hoverinfo="skip",showlegend=False))
    # Explicitly draw the open upper rim; no cap or interior material is modeled.
    rear = np.linspace(0,np.pi,90)
    rx, ry = project(rear,display_h)
    fig.add_trace(go.Scatter(x=rx,y=ry,mode="lines",line=dict(color="#346c70",width=1.6,dash="dash"),
                             hoverinfo="skip",showlegend=False))
    front_rim = np.linspace(np.pi,2*np.pi,90)
    fx, fy = project(front_rim,display_h)
    fig.add_trace(go.Scatter(x=fx,y=fy,mode="lines",line=dict(color="#164b52",width=2),
                             hoverinfo="skip",showlegend=False))
    fig.add_annotation(x=0,y=rise+np.sin(elev)+.25,text=f"Open rim · OD {eq.breadth:.3g} m",
                       showarrow=False,font=dict(size=12,color="#346c70"))
    fig.add_annotation(x=0,y=-np.sin(elev)-.25,text=f"{n} axial divisions · {m} circumferential sectors",
                       showarrow=False,font=dict(size=11,color="#346c70"))
    fig.update_layout(height=360, margin=dict(l=12,r=12,t=12,b=12),
        xaxis=dict(visible=False,range=[-1.6,1.6],fixedrange=True),
        yaxis=dict(visible=False,range=[-np.sin(elev)-.55,rise+np.sin(elev)+.55],
                   scaleanchor="x",scaleratio=1,fixedrange=True),
        showlegend=False,hovermode=False)
    return fig
