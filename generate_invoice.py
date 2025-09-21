# generate_invoice.py
import io, textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_invoice(data):
    """Generate invoice PDF as BytesIO for Streamlit"""
    # Register font
    pdfmetrics.registerFont(TTFont("SegoeUI", "segoeui.ttf"))

    items_per_page = 13  # maximum description lines per page
    total_items = len(data["items"])
    total_pages = (total_items // items_per_page) + (1 if total_items % items_per_page else 0)
    if total_pages == 0:
        total_pages = 1

    output = PdfWriter()

    for page_no in range(total_pages):
        packet = io.BytesIO()
        can = canvas.Canvas(packet, pagesize=A4)
        can.setFont("SegoeUI", 12)

        # ---------------- Header (on every page) ----------------
        can.drawString(130, 687, f"{data['invoice_no']}")
        can.drawString(90, 654, f"{data['date']}")
        can.drawString(400, 654, f"{data['payment_due']}")
        text = can.beginText(295, 606)
        for line in data["bill_to"].split("\n"):
            text.textLine(line)
        can.drawText(text)

        # ---------------- Items ----------------
        start = page_no * items_per_page
        end = start + items_per_page
        items_slice = data["items"][start:end]

        y = 480
        sr_no = start + 1
        for item in items_slice:
            desc, qty, rate, amount = item
            try:
                qty = int(qty)
            except:
                qty = 0
            try:
                rate = float(rate)
            except:
                rate = 0.0
            try:
                amount = float(amount)
            except:
                amount = 0.0

            can.drawString(78, y, str(sr_no))

            # Wrap description at ~30 chars per line
            wrapped_lines = textwrap.wrap(str(desc), width=30)
            num_lines = len(wrapped_lines)
            for i, line in enumerate(wrapped_lines):
                can.drawString(110, y - (i * 15), line)

            # Align qty, rate, amount with first line
            can.drawRightString(360, y, str(qty))
            can.drawRightString(450, y, f"{rate:.2f}")
            can.drawRightString(530, y, f"{amount:.2f}")

            # Move Y down by number of description lines
            y -= 15 * num_lines
            sr_no += 1

        # ---------------- Totals ----------------
        if page_no == total_pages - 1:
            # Handle numeric or NIL advance/payment_due
            advance_str = str(data.get("advance", "0.00"))
            payment_due_str = str(data.get("payment_due", "0.00"))

            can.drawRightString(540, 149, f"{data['subtotal']:.2f}")
            can.drawRightString(540, 124, f"{data['tax']:.2f}")
            can.drawRightString(540, 100, f"{data['total']:.2f}")
            can.drawRightString(540, 78, advance_str)
            can.drawRightString(540, 53, payment_due_str)
        else:
            # Placeholder for next page
            can.drawRightString(560, 149, "NEXT PAGE")
            can.drawRightString(560, 124, "NEXT PAGE")
            can.drawRightString(560, 100, "NEXT PAGE")
            can.drawRightString(560, 78, "NEXT PAGE")
            can.drawRightString(560, 53, "NEXT PAGE")

        can.save()
        packet.seek(0)

        # Merge with static PDF layout
        existing_pdf = PdfReader(open("silaigo_invoice_final.pdf", "rb"))
        overlay_pdf = PdfReader(packet)
        base_page = existing_pdf.pages[0]
        base_page.merge_page(overlay_pdf.pages[0])
        output.add_page(base_page)

    # Return PDF as BytesIO
    pdf_bytes = io.BytesIO()
    output.write(pdf_bytes)
    pdf_bytes.seek(0)
    return pdf_bytes