import streamlit as st

# --- SCHEME LOCATIONS AND RATES ---
REGIONS = [
    "Far North", "Whangarei", "Auckland", "Hamilton", "Waikato", "Dunedin", "Clutha", "Southland",
    "Tauranga", "Rotorua", "New Plymouth", "Taranaki", "Central Otago", "South Taranaki", "Timaru", "Waimate", "Gore", "Invercargill City",
    "Gisborne", "Wanganui", "Palmerston North", "Masterton", "Nelson", "Manawatu", "Fiordland", "Westland",
    "Christchurch", "Hurunui", "Canterbury",
    "Kaikoura", "Marlborough", "Blenheim",
    "Wellington", "Lower Hutt", "Upper Hutt", "Porirua", "Kapiti Coast", "South Wairarapa",
    "Hawkes Bay", "East Coast"
]

BUILDING_AGE_BANDS = [
    "2004 onwards", "1992 - 2003", "1977 - 1991", "1966 - 1976", "1935 - 1965", "Pre 1935"
]

ND_RATES = {
    "Auckland":     [0.000370, 0.000390, 0.000440, 0.000470, 0.000530, 0.000530],
    "Rotorua":      [0.000480, 0.000510, 0.000580, 0.000612, 0.000690, 0.000690],
    "Gisborne":     [0.002660, 0.002800, 0.003540, 0.003990, 0.004990, 0.004990],
    "Christchurch": [0.002000, 0.002200, 0.002500, 0.002600, 0.003000, 0.003000],
    "Canterbury":   [0.001690, 0.001790, 0.002020, 0.002150, 0.002450, 0.002450]
}

ND_RATES.update({
    r: ND_RATES["Auckland"] for r in ["Far North", "Whangarei", "Hamilton", "Waikato", "Dunedin", "Clutha", "Southland"]
})
ND_RATES.update({
    r: ND_RATES["Rotorua"] for r in ["Tauranga", "New Plymouth", "Taranaki", "Central Otago", "South Taranaki", "Timaru", "Waimate", "Gore", "Invercargill City"]
})
ND_RATES.update({
    r: ND_RATES["Gisborne"] for r in ["Wanganui", "Palmerston North", "Masterton", "Nelson", "Manawatu", "Fiordland", "Westland"]
})
ND_RATES.update({
    r: ND_RATES["Christchurch"] for r in ["Hurunui"]
})
ND_RATES.update({
    r: ND_RATES["Canterbury"] for r in ["Kaikoura", "Marlborough", "Blenheim"]
})

MIN_PREMIUMS = {
    "Contents and Stock": [(100_000, 150), (200_000, 250), (500_000, 300), (float("inf"), 450)]
}


# --- STREAMLIT UI ---
st.title("Hair & Beauty Insurance Scheme - Premium Calculator")

st.header("1. Insured Details")
sole_trader = st.checkbox("Are you a sole trader?", value=False)
region = st.selectbox("Insured Location", REGIONS)
build_year_band = st.selectbox("Building Age Band", BUILDING_AGE_BANDS)
st.header("2. Material Damage")
st.caption("Note: Scheme cover is subject to maximum $25,000 total for contents/stock and $5,000 per item without referral.")
item_notes = st.text_area("If any individual items exceed $5,000 in value, please list them here for referral:", help="This helps ensure underwriting has full visibility for approval.")
st.caption("Note: Scheme cover is subject to maximum $25,000 total for contents/stock and $5,000 per item without referral.")
fitout = st.number_input("Fitout ($NZD)", min_value=0, step=1000)
stock = st.number_input("Stock Value ($NZD)", min_value=0, step=1000)

# --- CALCULATION FUNCTIONS ---
def get_nd_rate(region, age_band):
    if region not in ND_RATES:
        return None
    index = BUILDING_AGE_BANDS.index(age_band)
    rates = ND_RATES[region]
    return rates[index] if index < len(rates) else None

def get_min_premium(sum_insured):
    for limit, premium in MIN_PREMIUMS["Contents and Stock"]:
        if sum_insured <= limit:
            return premium
    return 450

def calculate_md_premium(region, age_band, fitout, stock):
    total_sum = fitout + stock
    if total_sum == 0:
        return 0, 0, 0, False
    base_rate = 0.0014
    nd_rate = get_nd_rate(region, age_band)
    if nd_rate is None:
        return None, None, None, False
    cp = total_sum * base_rate
    nd = total_sum * nd_rate
    raw = cp + nd
    min_premium = get_min_premium(total_sum)
    final = max(raw, min_premium)
    is_min_applied = raw < min_premium
    return cp, nd, final, is_min_applied

# --- BI CALCULATION FUNCTION ---
def get_bi_cp_rate(gross_profit):
    if gross_profit <= 200_000:
        return 0.00110  # 0.11%
    else:
        return 0.00110  # Same rate, no break in guideline

def get_bi_min_premium(gross_profit):
    if gross_profit <= 200_000:
        return 150
    else:
        return 0

def calculate_bi_premium(region, age_band, gross_profit):
    if gross_profit == 0:
        return 0, 0, 0, False
    cp_rate = get_bi_cp_rate(gross_profit)
    nd_rate = get_nd_rate(region, age_band)
    if nd_rate is None:
        return None, None, None, False
    cp = gross_profit * cp_rate
    nd = gross_profit * nd_rate
    raw_total = cp + nd
    min_premium = get_bi_min_premium(gross_profit)
    final = max(raw_total, min_premium)
    is_min_applied = raw_total < min_premium if min_premium > 0 else False
    return cp, nd, final, is_min_applied

st.header("3. Business Interruption")
gross_profit = st.number_input("Estimated Annual Gross Profit ($NZD)", min_value=0, step=1000)

# --- LIABILITY UI ---
st.header("4. Liability Cover")

liability_limit = st.selectbox("General Liability Limit", [1_000_000, 2_000_000, 5_000_000, 10_000_000])



include_statutory = st.checkbox("Include Statutory Liability", value=True)
include_employers = st.checkbox("Include Employers Liability", value=True)
include_cosmetic = st.checkbox("Include Cosmetic Treatments Cover", value=False)

# --- LIABILITY CALCULATION ---
def calculate_liability_premium(limit, statutory, employers, cosmetic):
    key = (limit, statutory, employers, cosmetic, sole_trader)
    liability_table = {
        (1_000_000, True, True, False, False): 400,
        (1_000_000, True, True, True, False): 500,
        (2_000_000, True, True, False, False): 450,
        (2_000_000, True, True, True, False): 575,
        (5_000_000, True, True, False, False): 500,
        (5_000_000, True, True, True, False): 625,
        (10_000_000, True, True, False, False): 650,
        (10_000_000, True, True, True, False): 800,
        (1_000_000, True, True, False, True): 400,
        (1_000_000, True, True, True, True): 500,
        (2_000_000, True, True, False, True): 450,
        (2_000_000, True, True, True, True): 575,
        (5_000_000, True, True, False, True): 475,
        (5_000_000, True, True, True, True): 600,
        (10_000_000, True, True, False, True): 650,
        (10_000_000, True, True, True, True): 800,
    }
    base = liability_table.get(key, 0)
    hair_upgrade_premium = 150 if hair_endorsement_upgrade else 0
    return base + hair_upgrade_premium

# --- MOVE SL + EL LIMIT SELECTION ABOVE CALCULATION ---
if include_statutory:
    statutory_limit = st.selectbox("Statutory Liability Limit", [500_000, 1_000_000], key="stat")
else:
    statutory_limit = None

if include_employers:
    employers_limit = st.selectbox("Employers Liability Limit", [500_000, 1_000_000], key="emp")
else:
    employers_limit = None

hair_endorsement_upgrade = st.checkbox("Increase Hairdresser/Beauty Endorsement Sub-limit to $250,000 (+$150)", value=False)

# --- CALCULATION TRIGGER ---
if st.button("Calculate Premiums"):
    bi_cp, bi_nd, bi_total, bi_min_applied = calculate_bi_premium(region, build_year_band, gross_profit)
    liability_premium = calculate_liability_premium(liability_limit, include_statutory, include_employers, include_cosmetic)
    cp, nd, total, is_min_applied = calculate_md_premium(region, build_year_band, fitout, stock)
    if cp is None or build_year_band == "Pre 1935":
        st.warning(f"⚠️ Region '{region}' or age band '{build_year_band}' requires underwriting referral. ND premium not available for this area.")
    else:
        st.markdown("### 🧾 Material Damage Summary")
        st.markdown(f"- **Company Premium Component:** ${round(cp)}")
        st.markdown(f"- **Natural Disaster Component:** ${round(nd)}")
        st.markdown(f"- **Total Premium Payable:** ${round(total)}")
        if is_min_applied:
            st.info("Minimum premium applied as calculated premium was below threshold.")
        else:
            st.success("Standard premium rates applied.")

    if bi_cp is not None:
        
        st.markdown("### 🧾 Business Interruption Summary")
        st.markdown(f"- **Company Premium Component:** ${round(bi_cp)}")
        st.markdown(f"- **Natural Disaster Component:** ${round(bi_nd)}")
        st.markdown(f"- **Total Premium Payable:** ${round(bi_total)}")
        if bi_min_applied:
            st.info("Minimum BI premium applied as calculated premium was below threshold.")
        else:
            st.success("Standard BI premium rates applied.")

    if liability_premium > 0:
        st.markdown("### 🛡️ Liability Cover")
        st.markdown(f"- **Total Liability Premium:** ${round(liability_premium)}")
        summary = []
        summary.append(f"General Liability Limit: ${liability_limit:,} ({'Sole Trader' if sole_trader else 'Salon'})")
        if include_cosmetic:
            summary.append("✔ Includes Cosmetic Treatments")
        if include_statutory:
            summary.append(f"✔ Statutory Liability: ${statutory_limit:,}")
        if include_employers:
            summary.append(f"✔ Employers Liability: ${employers_limit:,}")
        if hair_endorsement_upgrade:
            summary.append("✔ Endorsement Sub-limit increased to 250k")
        st.caption("\n".join(summary))
        st.caption("Includes General Liability + selected optional extensions.")

    # --- GRAND TOTAL ---
    if cp is not None and bi_cp is not None:
        grand_total = round(total + bi_total + liability_premium)
        st.markdown("### 🧾 Total Scheme Premium")
        st.markdown(f"- **Grand Total Premium Payable:** ${grand_total}")

        # PDF/Export Options
        import io
from fpdf import FPDF

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Hair & Beauty Insurance Scheme - Premium Summary", ln=True, align='C')
        pdf.ln(10)
        pdf.multi_cell(0, 10, txt=f"Location: {region}
Building Age Band: {build_year_band}
Sole Trader: {'Yes' if sole_trader else 'No'}")
        pdf.ln(4)
        pdf.multi_cell(0, 10, txt=f"Material Damage Premium: ${round(total)}
 - Company Premium: ${round(cp)}
 - Natural Disaster Premium: ${round(nd)}")
        pdf.multi_cell(0, 10, txt=f"Business Interruption Premium: ${round(bi_total)}
 - Company Premium: ${round(bi_cp)}
 - Natural Disaster Premium: ${round(bi_nd)}")
        pdf.multi_cell(0, 10, txt=f"Liability Premium: ${round(liability_premium)}")
        pdf.multi_cell(0, 10, txt=f"Total Scheme Premium: ${grand_total}")
        pdf_output = io.BytesIO()
        pdf.output(pdf_output)
        pdf_output.seek(0)

        st.download_button(
            label="📄 Download PDF Summary",
            data=pdf_output,
            file_name="HairBeautyPremiumSummary.pdf",
            mime="application/pdf",
            help="Download a copy of this summary for recordkeeping or client presentation."
        )

        with st.expander("📧 Send Summary via Email (Coming Soon)"):
            st.text_input("Enter recipient email address")
            st.button("Send Email", disabled=True)

        with st.expander("🔐 Broker-Only Information"):
            st.caption("This area is for broker use only. Contains internal commentary, referral logic, or margin notes. (To be enabled in next update.)")
