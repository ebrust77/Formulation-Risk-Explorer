
import streamlit as st
import pandas as pd
from io import StringIO
from datetime import date

st.set_page_config(page_title="Formulation Risk Explorer", page_icon="🧫", layout="wide")
st.title("🧫 Formulation Risk Explorer")
st.write("Identify **common formulation risks** by modality and composition, with **phase-appropriate mitigations**. (Illustrative only; not regulatory advice.)")

# -------------------------
# Inputs
# -------------------------
MODALITY = st.selectbox("Product Type / Modality", ["Monoclonal Antibody (mAb)", "AAV Vector", "LVV Vector", "Cell Therapy Drug Product"])

colA, colB, colC = st.columns(3)
with colA:
    conc = st.number_input("Target Concentration (mg/mL)", min_value=0.0, max_value=400.0, value=100.0, step=1.0)
    pH = st.number_input("Formulation pH", min_value=3.0, max_value=9.5, value=6.0, step=0.1, format="%.1f")
    buffer = st.selectbox("Buffer System", ["Phosphate", "Citrate", "Acetate", "Histidine", "Tris", "None/Other"])
with colB:
    surfactant = st.selectbox("Surfactant", ["None", "Polysorbate 80", "Polysorbate 20", "Pluronic F68"])
    tonicity = st.selectbox("Tonicity/Excipient", ["NaCl", "Sucrose", "Trehalose", "Mannitol", "None"])
    device = st.selectbox("Primary Container / Device", ["Vial", "Prefilled Syringe", "IV Bag/Infusion Set", "Cartridge"])
with colC:
    material = st.selectbox("Container Material", ["Type I Glass", "COP/COC", "Polymer Bag/Set"])
    route = st.selectbox("Route of Administration", ["IV", "SC"])
    storage = st.selectbox("Intended Storage", ["2–8 °C", "Frozen (≤ -20 °C)", "Frozen (≤ -80 °C)", "LN2 Vapor"])

light_protect = st.checkbox("Light protection not planned (risk for photosensitive APIs)", value=False)
freeze_thaw = st.checkbox("Multiple freeze–thaw cycles expected during handling", value=False)

st.markdown("---")

# -------------------------
# Risk engine
# -------------------------

def add_risk(risks, name, rationale, mitigation, severity, likelihood, category):
    score_map = {"Low":1, "Med":2, "High":3}
    rpn = score_map.get(severity,1) * score_map.get(likelihood,1)
    risks.append({
        "Category": category,
        "Risk": name,
        "Rationale": rationale,
        "Mitigation (Examples)": mitigation,
        "Severity": severity,
        "Likelihood": likelihood,
        "RPN": rpn
    })

def evaluate():
    risks = []

    # ---------------- mAb rules ----------------
    if MODALITY == "Monoclonal Antibody (mAb)":
        if conc >= 100 and route == "SC":
            add_risk(risks, "High viscosity / injection feasibility",
                     "Subcutaneous delivery at high concentration can exceed practical injection force/volume.",
                     "Lower concentration or volume; consider hyaluronidase co-formulation; add viscosity-reducing excipients (e.g., arginine, glycine).",
                     "High","Med","Rheology/Device")
        if conc >= 100:
            add_risk(risks, "Aggregation at high concentration",
                     "Protein–protein interactions increase with concentration, raising opalescence/aggregation risk.",
                     "Screen pH/excipients; optimize ionic strength; add stabilizers (sugars, amino acids); gentle mixing.",
                     "Med","Med","Physical Stability")
        if buffer == "Phosphate" and ("Frozen" in storage or storage == "LN2 Vapor"):
            add_risk(risks, "pH shift on freezing (phosphate)",
                     "Phosphate buffers can undergo phase separation during freezing, causing pH drift and instability.",
                     "Use histidine/citrate/Tris for frozen storage; control freezing rate; minimize freeze–thaw.",
                     "Med","Med","Chemical Stability")
        if surfactant in ["Polysorbate 80","Polysorbate 20"]:
            add_risk(risks, "Surfactant degradation / peroxides",
                     "Polysorbates can hydrolyze/oxidize generating peroxides that trigger protein oxidation/particles.",
                     "Tight control of PS quality (peroxide/aldehyde limits); chelators (e.g., EDTA) where appropriate; evaluate alternatives (e.g., poloxamers).",
                     "Med","Med","Chemical Stability")
        if device == "Prefilled Syringe":
            add_risk(risks, "Silicone oil/tungsten interactions",
                     "Protein adsorption/particle formation from silicone oil droplets or tungsten residues.",
                     "Use baked-on silicone or low-silicone PFS; low-tungsten needles; gentle handling; evaluate COP cartridges.",
                     "Med","Med","Device/Container")
        if material in ["COP/COC","Polymer Bag/Set"]:
            add_risk(risks, "Extractables & leachables (E&L)",
                     "Polymeric systems may contribute leachables interacting with proteins.",
                     "Perform phase-appropriate E&L; select pharma-grade components; evaluate compatibility.",
                     "Med","Med","Device/Container")

    # ---------------- AAV rules ----------------
    if MODALITY == "AAV Vector":
        if surfactant == "None":
            add_risk(risks, "Surface adsorption / titer loss",
                     "AAV can adsorb to glass/plastic/air–liquid interfaces causing loss.",
                     "Include a non-ionic surfactant (e.g., Pluronic F68 at low %); minimize interfaces; pre-wet surfaces.",
                     "Med","Med","Physical Stability")
        if buffer == "Phosphate" and ("Frozen" in storage or storage == "LN2 Vapor"):
            add_risk(risks, "pH shift on freezing (phosphate)",
                     "Phosphate buffers can shift pH on freezing, affecting capsid stability.",
                     "Prefer Tris or citrate for frozen storage; control freezing rate; add sugars (trehalose/sucrose).",
                     "Med","Med","Chemical Stability")
        if freeze_thaw:
            add_risk(risks, "Freeze–thaw titer loss",
                     "Multiple cycles can damage capsids and reduce infectivity.",
                     "Aliquot to single-use; rapid thaw at 2–8 °C or room temp; avoid refreezing; include cryoprotectants.",
                     "High","Med","Physical Stability")
        if device in ["IV Bag/Infusion Set"]:
            add_risk(risks, "Adsorption to bag/tubing",
                     "Vector can adsorb to infusion bags and lines during administration.",
                     "Use low-binding sets/bags; add surfactant where appropriate; flush lines.",
                     "Med","Med","Device/Container")

    # ---------------- LVV rules ----------------
    if MODALITY == "LVV Vector":
        add_risk(risks, "Shear sensitivity / titer loss",
                 "Enveloped vectors are sensitive to shear and mixing, leading to loss of infectivity.",
                 "Use gentle mixing/low shear pumps; minimize holds; select low-binding plastics; consider BSA-free alternatives.",
                 "High","Med","Physical Stability")
        if freeze_thaw or ("Frozen" in storage):
            add_risk(risks, "Freeze–thaw damage",
                     "Enveloped vectors are particularly sensitive to ice–liquid interfaces and freezing stress.",
                     "Single-use aliquots; rapid thaw; include cryoprotectants (e.g., sucrose/trehalose); avoid repeated cycles.",
                     "High","Med","Physical/Chemical")
        if surfactant == "None":
            add_risk(risks, "Interface-induced inactivation",
                     "Lack of surfactant increases risk at air–liquid and material interfaces.",
                     "Add low levels of suitable non-ionic surfactant after risk assessment.",
                     "Med","Med","Physical Stability")

    # ---------------- Cell Therapy DP rules ----------------
    if MODALITY == "Cell Therapy Drug Product":
        if storage in ["LN2 Vapor", "Frozen (≤ -80 °C)"]:
            add_risk(risks, "Cryoprotectant cytotoxicity / residual DMSO",
                     "DMSO is necessary for cryo but is cytotoxic; residuals at infusion can cause reactions.",
                     "Control DMSO load (e.g., 5–10%); validated dilution/wash steps; strict thaw-to-infuse time.",
                     "High","Med","Safety/Handling")
        add_risk(risks, "Osmolality / viability loss",
                 "Improper osmolality during formulation/wash can reduce viability.",
                 "Verify osmolality; use isotonic excipients (NaCl, sugars); control temperature and timings.",
                 "Med","Med","Physical Stability")
        if device in ["IV Bag/Infusion Set"] and material == "Polymer Bag/Set":
            add_risk(risks, "E&L and adsorption in plastics",
                     "Cells and cytokines may interact with plasticizers or adsorb to tubing/bags.",
                     "Use cell-therapy validated sets/bags; phase-appropriate E&L; minimize line length; line flushing.",
                     "Med","Med","Device/Container")

    # ---------------- General rules ----------------
    if light_protect:
        add_risk(risks, "Photodegradation risk",
                 "Aromatic residues and excipients can degrade with light exposure.",
                 "Use amber vials/syringes; light-protective packaging; minimize light during handling.",
                 "Med","Med","Chemical Stability")
    if surfactant in ["Polysorbate 80","Polysorbate 20"] and storage == "2–8 °C":
        add_risk(risks, "Subvisible particles (agitation)",
                 "Agitation during transport can form particles in PS-containing formulations.",
                 "Qualified shipping; reduce headspace; evaluate alternative surfactants; agitation studies.",
                 "Med","Low","Physical Stability")
    if device == "IV Bag/Infusion Set" and route == "SC":
        add_risk(risks, "Device/route mismatch",
                 "IV bags/sets are not intended for SC administration.",
                 "Use appropriate delivery system for SC (syringe/auto-injector).",
                 "High","Low","Device/Container")

    # Build DataFrame
    df = pd.DataFrame(risks)
    if df.empty:
        return pd.DataFrame([{
            "Category":"Info",
            "Risk":"No major common risks flagged by the current heuristics.",
            "Rationale":"Adjust inputs or enable stress flags to explore scenarios.",
            "Mitigation (Examples)":"—",
            "Severity":"Low",
            "Likelihood":"Low",
            "RPN":1
        }])
    # sort by RPN desc then category
    return df.sort_values(["RPN","Category","Risk"], ascending=[False, True, True]).reset_index(drop=True)

df = evaluate()

# -------------------------
# Display
# -------------------------
st.subheader("Risks & Mitigations (Illustrative)")
st.caption("Scoring: RPN = Severity × Likelihood (Low=1, Med=2, High=3). Use as a discussion starter—tailor to your program.")

# Group by category in expanders
for cat, sub in df.groupby("Category"):
    with st.expander(f"{cat} ({len(sub)})", expanded=True):
        st.dataframe(sub[["Risk","Rationale","Mitigation (Examples)","Severity","Likelihood","RPN"]], use_container_width=True)

# Export
st.markdown("---")
st.subheader("Export")
csv_buf = StringIO()
df.to_csv(csv_buf, index=False)
st.download_button("⬇️ Download CSV", data=csv_buf.getvalue().encode("utf-8"),
                   file_name=f"Formulation_Risk_Report_{date.today().isoformat()}.csv",
                   mime="text/csv", use_container_width=True)

md_lines = [f"# Formulation Risk Report — {date.today().isoformat()}",""]
for _, r in df.iterrows():
    md_lines.append(f"- **[{r['Category']}] {r['Risk']}** — {r['Rationale']}  ")
    md_lines.append(f"  *Mitigations:* {r['Mitigation (Examples)']}  ")
    md_lines.append(f"  *Severity:* {r['Severity']} · *Likelihood:* {r['Likelihood']} · *RPN:* {int(r['RPN'])}")
md_text = "\\n".join(md_lines)
st.download_button("⬇️ Download Markdown", data=md_text.encode("utf-8"),
                   file_name=f"Formulation_Risk_Report_{date.today().isoformat()}.md",
                   mime="text/markdown", use_container_width=True)

st.caption("Disclaimer: Educational prototype. Not a substitute for product-specific development or regulatory guidance.")
