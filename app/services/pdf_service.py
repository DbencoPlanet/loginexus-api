from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from app.models.shipment import Shipment

def generate_quote_pdf(shipment: Shipment, estimated_price: float):
    """
    Generates a PDF file in memory.
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # 1. Header
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "LogiNexus Logistics")
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 70, "123 Freight Way, Transport City")
    c.drawString(50, height - 85, "support@loginexus.com")

    # 2. Quote Title
    c.setFont("Helvetica-Bold", 18)
    c.drawRightString(width - 50, height - 50, "OFFICIAL QUOTE")
    
    c.setFont("Helvetica", 12)
    c.drawRightString(width - 50, height - 70, f"Tracking #: {shipment.tracking_number}")
    c.drawRightString(width - 50, height - 85, f"Date: {shipment.created_at.strftime('%Y-%m-%d')}")

    # 3. Line Separator
    c.setLineWidth(1)
    c.line(50, height - 100, width - 50, height - 100)

    # 4. Shipment Details
    y = height - 140
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Shipment Details")
    
    y -= 20
    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Total Weight: {shipment.total_weight} lbs")
    c.drawString(250, y, f"Total Volume: {shipment.total_volume} ft³")

    # 5. Stops
    y -= 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Route Itinerary")
    y -= 20
    
    c.setFont("Helvetica", 10)
    for stop in shipment.stops:
        stop_desc = f"{stop.sequence_number}. {stop.stop_type}: {stop.city}, {stop.state} ({stop.address_line})"
        c.drawString(60, y, stop_desc)
        y -= 15

    # 6. Price Box
    y -= 40
    c.setStrokeColor(colors.black)
    c.rect(50, y - 40, width - 100, 50, fill=0)
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(70, y - 20, "Total Estimated Cost:")
    
    c.setFont("Helvetica-Bold", 20)
    c.drawString(width - 200, y - 20, f"${estimated_price:,.2f} USD")

    # 7. Footer
    c.setFont("Helvetica-Oblique", 10)
    c.drawCentredString(width / 2, 30, "This quote is valid for 48 hours. Subject to carrier availability.")

    # Finalize
    c.showPage()
    c.save()
    
    buffer.seek(0)
    return buffer