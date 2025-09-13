import qrcode

import qrcode
from qrcode.constants import ERROR_CORRECT_H

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image

# ---- 1) Use the minimal version that fits + strong ECC
qr = qrcode.QRCode(
    version=None,                     # let the lib choose the smallest version that fits
    error_correction=ERROR_CORRECT_H, # most robust
    box_size=18,                      # pixels per module (bigger modules => easier scans)
    border=8                          # quiet zone in modules (bigger helps when filming screens)
)

qr.add_data("WIFI:T:WPA;S:MyWiFi;P:super_secret;H:false;")
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("wifi-qr.png")
