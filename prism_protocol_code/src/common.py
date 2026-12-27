# -*- coding: utf-8 -*-
"""共享路径、版本与写入工具。
接口依据：HOI4 Wiki Modding / Localisation；本机 1.20.2.1 documentation/*.md；VNR v3.6。
"""
import os
MOD = r"C://Users//zhaoc//Documents//Paradox Interactive//Hearts of Iron IV//mod//prism_protocol"
OUTER_MOD = r"C://Users//zhaoc//Documents//Paradox Interactive//Hearts of Iron IV//mod//prism_protocol.mod"
MOD_PATH = "C:/Users/zhaoc/Documents/Paradox Interactive/Hearts of Iron IV/mod/prism_protocol"
GAME = r"D://STEAM//steamapps//common//Hearts of Iron IV"
VNR = r"D://STEAM//steamapps//workshop//content//394360//2993772482"
BASE = r"C://Users//zhaoc//3D Objects//thumb"
VER = "0.10.2"

def w(rel, text, bom=False, crlf=False):
    path = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("\r\n", "\n")
    if crlf:
        text = text.replace("\n", "\r\n")
    data = text.encode("utf-8-sig" if bom else "utf-8")
    with open(path, "wb") as f:
        f.write(data)
    print("written", rel, len(data), "bytes")


