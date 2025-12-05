# MSB
RGB0 = False
RGB1 = False
RGB2 = False
RGB3 = False
RGB4 = False
RGB5 = False
RGB6 = False
RGB7 = False
#LSB

inter1 = ((RGB1 and RGB2) or RGB4) and RGB3

out = ((not RGB0) and inter1) and (inter1 or (inter1 or (RGB5 and (RGB6 ^ RGB7))))