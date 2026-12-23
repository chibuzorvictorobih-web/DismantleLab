"""DismantleLab Streamlit entry point."""
import json
from dataclasses import asdict
import pandas as pd
import plotly.express as px
import streamlit as st
from dismantlelab.model import Equipment, Plan, Assumptions, Limits, evaluate, search, result_row
from dismantlelab.visuals import layout_figure, cylinder_figure, cylinder_isometric_figure

st.set_page_config(page_title="DismantleLab", page_icon="⚙️", layout="wide")
st.title("DismantleLab")
st.caption("Equipment segmentation • conceptual geometry and comparative estimates")

with st.sidebar:
    st.header("Equipment")
    kind = st.selectbox("Geometry", ["Cylindrical shell", "Pipe", "Plate"])
    defaults = {"Cylindrical shell": (4., 1.8, 12.), "Pipe": (6., .3239, 9.5), "Plate": (3., 1.5, 10.)}
    dl, db, dt = defaults[kind]
    length = st.number_input("Length (m)", .001, 1000., dl, .1, key=f"l_{kind}", format="%.3f")
    breadth = st.number_input("Width (m)" if kind=="Plate" else "Outside diameter (m)", .001, 100., db, .01, key=f"b_{kind}", format="%.4f")
    thickness = st.number_input("Thickness (mm)", .01, 10000., dt, .5, key=f"t_{kind}")
    material = st.selectbox("Illustrative density preset", ["Carbon steel", "Stainless steel", "Aluminium", "Custom"])
    densities = {"Carbon steel":7850., "Stainless steel":8000., "Aluminium":2700., "Custom":7850.}
    density = st.number_input("Density (kg/m³)", 1., 30000., densities[material], 50., key=f"d_{material}")
    st.caption("Density presets are approximate; enter a verified value when available.")
    st.header("Segment limits")
    max_mass = st.number_input("Maximum piece mass (kg)", .01, 1e8, 250., 25.)
    max_length = st.number_input("Maximum axial length (m)", .001, 1000., 1.5, .1)
    max_width = st.number_input("Maximum developed width (m)", .001, 1000., 2., .1)
    with st.expander("Time & cost assumptions", expanded=False):
        rate = st.number_input("Effective path rate (m/h)", .001, 1e6, 2., .25)
        allowance = st.number_input("Allowance per seam line (min)", 0., 1e5, 10., 1.)
        currency = st.selectbox("Cost unit", ["CU (generic)", "USD", "EUR", "NGN", "GBP"])
        hourly = st.number_input("Effective hourly cost", 0., 1e9, 50., 5.)
        per_piece = st.number_input("Handling estimate per piece", 0., 1e9, 10., 1.)
        fixed = st.number_input("Fixed estimate", 0., 1e9, 0., 10.)
        st.caption("Illustrative inputs, not validated field rates or market quotations.")

try:
    equipment = Equipment(kind,length,breadth,thickness/1000,density)
    limits = Limits(max_mass,max_length,max_width)
    assumptions = Assumptions(rate,allowance,hourly,per_piece,fixed)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

p1,p2,p3 = st.columns(3)
p1.metric("Equipment mass",f"{equipment.mass:,.2f} kg")
p2.metric("Material volume",f"{equipment.volume:,.4f} m³")
p3.metric("Developed width",f"{equipment.developed_width:,.3f} m")

design, compare, method = st.tabs(["Design plan", "Compare & optimize", "Model & limitations"])

with design:
    st.subheader("Segmentation design")
    a,b = st.columns(2)
    along = a.slider("Axial divisions",1,40,3)
    across = b.slider("Width divisions" if kind=="Plate" else "Circumferential sectors",1,24,3)
    selected = evaluate(equipment, Plan(along,across), assumptions,limits)
    if selected.feasible:
        st.success("Selected plan satisfies all three geometric screening limits.")
    else:
        st.warning("Selected plan exceeds: " + ", ".join(selected.violations) + ".")
    cols = st.columns(4)
    cols[0].metric("Equal pieces", f"{selected.plan.pieces:,}")
    cols[1].metric("Mass per piece", f"{selected.piece_mass:,.2f} kg")
    cols[2].metric("Estimated path", f"{selected.cut_length:,.2f} m")
    cols[3].metric("Estimated total time", f"{selected.total_hours:,.2f} h")
    left,right = st.columns([1.15,1])
    with left:
        st.markdown("**Developed segmentation map**")
        st.plotly_chart(layout_figure(equipment,selected),width="stretch")
        st.caption("Equal divisions; schematic axes are independently scaled. " + ("The dashed cylinder edges represent one shared closing seam when sectors > 1. Distances use the mid-wall surface." if equipment.cylindrical else "Plate coordinates are shown in plan view."))
    with right:
        if equipment.cylindrical:
            interactive_3d = st.session_state.get("interactive_3d", False)
            if interactive_3d:
                st.markdown("**Interactive 3D mid-wall geometry**")
                st.plotly_chart(cylinder_figure(equipment,selected),width="stretch")
            else:
                st.markdown("**Isometric mid-wall geometry**")
                st.plotly_chart(cylinder_isometric_figure(equipment,selected),width="stretch")
                st.caption("Visible surface only; dashed rear rim is open. Schematic proportions may be adjusted for clarity.")
            st.checkbox("Interactive 3D (requires WebGL)", key="interactive_3d")
        else:
            st.markdown("**Plate geometry**")
            st.metric("Plate thickness",f"{thickness:.2f} mm")
            st.markdown("The developed segmentation map represents the actual plate surface in plan view.")
        st.caption("Geometry only: no equipment-specific cut sequence or tool path is prescribed.")
    st.markdown("**Plan screening**")
    checks = pd.DataFrame([
        {"Criterion":"Piece mass (kg)","Value":selected.piece_mass,"Limit":limits.mass},
        {"Criterion":"Axial length (m)","Value":selected.piece_length,"Limit":limits.length},
        {"Criterion":"Developed width (m)","Value":selected.piece_width,"Limit":limits.developed_width},
    ])
    checks["Status"] = ["Exceeded" if x in selected.violations else "Pass" for x in ("Piece mass","Axial length","Developed width")]
    st.dataframe(checks.round(3),hide_index=True,width="stretch")
    c1,c2,c3 = st.columns(3)
    c1.metric("Active path time",f"{selected.active_hours:,.2f} h")
    c2.metric("Seam allowances",f"{selected.allowance_hours:,.2f} h")
    c3.metric("Scenario estimate",f"{selected.estimated_cost:,.2f} {currency.split()[0]}")
    st.caption(f"Model counts {selected.seam_count} continuous boundary lines; actual work breakdown may differ.")
    report = {
        "model": "DismantleLab 1.0.0",
        "equipment_si": asdict(equipment), "limits_si": asdict(limits),
        "assumptions": asdict(assumptions), "currency":currency,
        "result": result_row(selected),
        "total_mass_kg":equipment.mass,
        "limitation":"Conceptual geometry estimates; not an approved dismantling, lifting or radiological work plan."
    }
    x,y = st.columns(2)
    x.download_button("Export selected plan (JSON)",json.dumps(report,indent=2,allow_nan=False),"dismantlelab_plan.json","application/json",width="stretch")
    y.download_button("Export plan results (CSV)",pd.DataFrame([{**asdict(equipment), **asdict(assumptions), "max_mass_kg": limits.mass, "max_length_m": limits.length, "max_developed_width_m": limits.developed_width, "currency": currency, **result_row(selected)}]).to_csv(index=False),"dismantlelab_plan.csv","text/csv",width="stretch")

with compare:
    st.subheader("Bounded scenario search")
    c1,c2,c3 = st.columns(3)
    objective = c1.selectbox("Optimize for",["Estimated cost","Estimated time","Piece count"])
    nmax = c2.slider("Maximum axial divisions",1,40,30)
    mmax = c3.slider("Maximum width / sector divisions",1,24,24)
    ranked = search(equipment,assumptions,limits,nmax,mmax,objective)
    st.caption(f"{nmax*mmax:,} equal-division plans evaluated; {len(ranked):,} passed the specified limits.")
    if ranked:
        best = ranked[0]
        st.success(f"Best within search bounds: {best.plan.along} × {best.plan.across} divisions ({best.plan.pieces} pieces).")
        c1,c2,c3 = st.columns(3)
        c1.metric("Best piece mass",f"{best.piece_mass:,.2f} kg")
        c2.metric("Best estimated time",f"{best.total_hours:,.2f} h",f"{best.total_hours-selected.total_hours:+.2f} h vs selected",delta_color="inverse")
        c3.metric("Best estimated cost",f"{best.estimated_cost:,.2f} {currency.split()[0]}",f"{best.estimated_cost-selected.estimated_cost:+,.2f} vs selected",delta_color="inverse")
        df = pd.DataFrame([result_row(r) for r in ranked])
        st.markdown("**Feasible design space**")
        chart = px.scatter(df,x="Total time (h)",y="Estimated cost",color="Piece mass (kg)",color_continuous_scale="Teal",render_mode="svg",
            hover_data=["Axial divisions","Across divisions","Pieces","Path length (m)"],
            labels={"Estimated cost":f"Estimated cost ({currency.split()[0]})"})
        chart.add_scatter(x=[best.total_hours],y=[best.estimated_cost],mode="markers",
            marker=dict(symbol="star",size=17,color="#d28a23"),name="Best ranked")
        chart.add_scatter(x=[selected.total_hours],y=[selected.estimated_cost],mode="markers",
            marker=dict(symbol="x",size=13,color="#25394b"),name="Selected plan")
        chart.update_layout(height=400,margin=dict(l=16,r=16,t=12,b=16))
        st.plotly_chart(chart,width="stretch")
        st.markdown("**Ranked alternatives**")
        st.dataframe(df.head(25).round(3),hide_index=True,width="stretch")
        st.download_button("Export all feasible scenarios (CSV)",df.to_csv(index=False),"dismantlelab_scenarios.csv","text/csv")
        st.caption("The best ranking is conditional on the stated assumptions, constraints and search bounds; it is not a global field optimum.")
    else:
        st.warning("No feasible equal-division plan in this search range. Increase the division bounds or review the screening limits. Do not treat this as a physical safety verdict.")

with method:
    st.subheader("Geometry and estimates")
    st.markdown("For a uniform open-ended cylindrical shell of outside diameter D, wall thickness t and axial length L, the exact metal volume is the annular cross-section multiplied by length. For a plate, W is its actual width.")
    st.latex(r"W_m=\pi(D-t),\quad V_{cyl}=L W_m t,\quad V_{plate}=L Wt")
    st.latex(r"M=\rho V,\quad N=nm,\quad M_{piece}=M/N")
    st.markdown("Here n and m are the axial and across-width division counts. The mid-wall developed width is used for cylindrical arc distances. Equal pieces conserve the original modeled mass; kerf is ignored.")
    st.latex(r"S=(n-1)W_m+kL")
    st.markdown("For plates substitute W for Wₘ. A plate has k = m − 1; a closed cylinder has k = m if m > 1, otherwise k = 0. Each shared boundary is counted once. The seam-line count is n − 1 + k.")
    st.latex(r"T=S/v+(n-1+k)a/60")
    st.latex(r"C=T c_h+N c_p+c_f")
    st.markdown("The effective rate v is in m/h, allowance a in minutes per modeled line, and costs are in the chosen unit. No fabrication process, real cutting performance, handling duration or radiation exposure is modeled.")
    st.subheader("Scope and limitations")
    st.markdown("""
- Homogeneous constant-density material; ideal open-ended straight pipe/shell or rectangular plate.
- No end caps, nozzles, internals, weld reinforcement, attachments, corrosion gradients or remaining contents.
- No kerf loss, actual cut passes, access conditions, lifting stability, packing, structural integrity or tool selection.
- Developed width is an arc length, not the physical bounding-box dimension of a curved piece.
- Cost estimates are scenario arithmetic, not quotes. Assumed rates are illustrative and must not be treated as real operation parameters.
- No radiation, contamination, dose, site safety or waste classification is evaluated. Use only for preliminary educational comparison, not for an approved dismantling or lifting plan.
    """)
    st.markdown("**Verification case:** a 2 m × 1 m × 10 mm plate at 7,850 kg/m³ has 157 kg mass. A 2 × 2 grid yields four 39.25 kg pieces and 3 m of shared boundary length.")
