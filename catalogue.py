from io import BytesIO

from PIL import Image
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas


def pdf(data, biz, file):
    c = Canvas(str(file), pagesize=(595, 842), invariant=1)
    c.setTitle("Mahajan Traders | Abrasives catalogue")
    photo = BytesIO()
    Image.open("assets/images/hero-abrasives.webp").convert("RGB").save(
        photo, "JPEG", quality=76, optimize=True
    )
    logo = ImageReader(
        Image.open("assets/logo-mahajan-traders.webp")
        .convert("RGBA")
        .resize((440, 116))
    )
    for i in range(0, len(data), 4):
        c.setFillColor("#f8f4ec")
        c.rect(0, 0, 595, 842, fill=1, stroke=0)
        c.drawImage(logo, 35, 748, 186, 49, mask="auto")
        c.setFillColor("#983924")
        c.setFont("Helvetica-Bold", 11)
        c.drawRightString(
            560, 770, "ABRASIVES   /   PRODUCT CATALOGUE      %02d" % (i // 4 + 1)
        )
        y = 720
        for p in data[i : i + 4]:
            c.setFillColor("#983924")
            c.setFont("Helvetica-Bold", 16)
            c.drawString(35, y, p["name"])
            c.linkURL(
                biz["domain"] + "/products/" + p["slug"], (35, y - 4, 560, y + 18)
            )
            y -= 21
            c.setFillColor("#24211f")
            c.setFont("Helvetica", 10)
            for line in simpleSplit(p["description"], "Helvetica", 10, 522):
                c.drawString(35, y, line)
                y -= 13
            y -= 5
            for r in p["items"]:
                for x, v in zip(
                    [35, 179, 277, 473], [r["name"], r["grade"], r["grain"], r["mode"]]
                ):
                    c.setFont(
                        "Helvetica",
                        min(9, 1850 / max(1, c.stringWidth(v, "Helvetica", 10)))
                        if x == 277
                        else 9,
                    )
                    c.drawString(x, y, v)
                y -= 15
            y -= 18
        if i == 12:
            c.drawImage(
                ImageReader(photo),
                35,
                200,
                517,
                350,
                preserveAspectRatio=True,
            )
        c.setFont("Helvetica-Bold", 12)
        c.drawString(
            35, 110, "For prices, confirm grade, size, quantity and delivery city."
        )
        c.setFont("Helvetica", 10)
        c.drawString(
            35,
            90,
            "Reference ranges only. Please confirm stock.    +"
            + biz["phone"]
            + "    "
            + biz["email"],
        )
        c.drawString(35, 72, biz["street"] + ", " + biz["city"] + " " + biz["pin"])
        c.drawString(
            35,
            54,
            biz["domain"] + "    |    GSTIN " + biz["gst"] + "    |    " + biz["udyam"],
        )
        c.showPage()
    c.save()
