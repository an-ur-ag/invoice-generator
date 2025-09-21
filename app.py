# app.py
import streamlit as st
from datetime import datetime
from generate_invoice import generate_invoice

st.set_page_config(page_title="Invoice Generator (Web)")
st.title("Invoice Generator (Web)")

# ---------------- Invoice Details ----------------
invoice_no = st.text_input("Invoice No")
date = st.text_input("Date", value=datetime.today().strftime("%Y-%m-%d"))

# Bill To
bill_to_text = st.text_area("Bill To (one line per address line)")

# ---------------- Items Section ----------------
st.subheader("Items")
n_items = st.number_input("How many items?", min_value=1, max_value=100, value=1)
items = []
for i in range(n_items):
    st.markdown(f"**Item {i+1}**")
    desc = st.text_input(f"Description {i+1}", key=f"desc{i}")
    qty = st.number_input(f"Qty {i+1}", key=f"qty{i}", min_value=0)
    rate = st.number_input(f"Rate {i+1}", key=f"rate{i}", min_value=0.0, format="%.2f")
    amount = qty * rate
    st.write(f"Amount: {amount:.2f}")
    items.append([desc, qty, rate, amount])

# ---------------- Totals Calculation ----------------
total = sum(i[3] for i in items)
if total > 0:
    subtotal = total / 1.05
    tax = total - subtotal
else:
    subtotal = 0.0
    tax = 0.0

st.write(f"**Subtotal:** {subtotal:.2f}")
st.write(f"**Tax (5%):** {tax:.2f}")
st.write(f"**Total:** {total:.2f}")

# ---------------- Advance / Payment Due ----------------
st.subheader("Optional Override")

# Advance numeric input
advance_val = st.number_input("Advance", min_value=0.0, value=0.0, format="%.2f")

# Checkbox to set Advance to NIL
advance_nil = st.checkbox("Set Advance to NIL")
if advance_nil:
    advance_display = "NIL"
else:
    advance_display = f"{advance_val:.2f}"

# Payment Due auto-calculation
if advance_nil:
    payment_due_val = "NIL"
else:
    payment_due_val = f"{total - advance_val:.2f}"

# Optional override for Payment Due to NIL
override_payment_due = st.checkbox("Override Payment Due to NIL")
if override_payment_due:
    payment_due_val = "NIL"

st.write(f"**Advance:** {advance_display}")
st.write(f"**Payment Due:** {payment_due_val}")

# ---------------- Generate PDF ----------------
if st.button("Generate PDF"):
    data = {
        "invoice_no": invoice_no or "",
        "date": date or "",
        "payment_due": payment_due_val,   # can be numeric string or "NIL"
        "bill_to": bill_to_text or "",
        "items": items,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "advance": advance_display,       # can be numeric string or "NIL"
    }

    pdf_bytes = generate_invoice(data)  # returns BytesIO
    st.download_button(
        label="Download Invoice PDF",
        data=pdf_bytes.getvalue(),
        file_name=f"invoice_{invoice_no or 'unnamed'}.pdf",
        mime="application/pdf",
    )